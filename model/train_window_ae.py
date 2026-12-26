import numpy as np
import pandas as pd
import torch
import torch.nn as nn

from autoencoder import SENSOR_COLS
from data_split import load_and_split
from train_window_pca import ONSET, TARGET_PER_DAY, TEST_RUNS, split_runs
from window_ae import WindowAE
from window_pca import WINDOW, alarms, alarms_per_day, find_threshold

BOTTLENECK = 512
EPOCHS = 50
BATCH_SIZE = 256
OUTPUT = "model/window_ae.npz"
DEVICE = torch.device("mps" if torch.backends.mps.is_available() else "cpu")


def train(x):
    """x: (runs, time, sensors), standardized normal data. Returns the trained network."""
    torch.manual_seed(42)
    size = x.shape[2] * WINDOW
    net = nn.Sequential(
        nn.Linear(size, 1024), nn.ReLU(), nn.Linear(1024, BOTTLENECK),
        nn.Linear(BOTTLENECK, 1024), nn.ReLU(), nn.Linear(1024, size)).to(DEVICE)
    optimizer = torch.optim.Adam(net.parameters(), lr=5e-4)

    # A view over the runs, so windows are not copied and never cross two runs.
    # Each window is flattened sensor by sensor, the same layout as make_windows().
    windows = torch.from_numpy(x).unfold(1, WINDOW, 1)
    n_runs, per_run = windows.shape[0], windows.shape[1]

    best_loss, best_state = float("inf"), None
    for epoch in range(EPOCHS):
        order = torch.randperm(n_runs * per_run)
        total = 0.0
        for i in range(0, len(order), BATCH_SIZE):
            idx = order[i:i + BATCH_SIZE]
            batch = windows[idx // per_run, idx % per_run].flatten(1).to(DEVICE)
            loss = nn.functional.mse_loss(net(batch), batch)
            optimizer.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            optimizer.step()
            total += loss.item() * len(idx)
        total /= len(order)
        print(f"  epoch {epoch + 1}/{EPOCHS} loss {total:.4f}", flush=True)
        if total < best_loss:  # keep the weights of the best epoch
            best_loss = total
            best_state = {k: v.detach().clone() for k, v in net.state_dict().items()}
    net.load_state_dict(best_state)
    return net


def main():
    train_df, val_df = load_and_split("TEP_FaultFree_Training.csv")
    runs = split_runs(train_df)
    rows = np.concatenate(runs)
    center, scale = rows.mean(axis=0), rows.std(axis=0)
    scale[scale == 0] = 1.0

    print("Training...")
    net = train(np.stack([((r - center) / scale).astype(np.float32) for r in runs]))
    linears = [layer for layer in net if isinstance(layer, nn.Linear)]
    model = WindowAE(SENSOR_COLS, center, scale,
                     [layer.weight.detach().cpu().numpy() for layer in linears],
                     [layer.bias.detach().cpu().numpy() for layer in linears])

    print("Setting the threshold on validation runs...")
    val = np.stack([model.score(r) for r in split_runs(val_df)])
    model.threshold = find_threshold(val, TARGET_PER_DAY)
    model.save(OUTPUT)
    print(f"  threshold: {model.threshold:.4f}, saved to {OUTPUT}")

    print("Reloading the saved model and evaluating on test data...")
    model = WindowAE.load(OUTPUT)
    normal_df = pd.read_csv("data/TEP_FaultFree_Testing.csv")
    normal = np.stack([model.score(r) for r in split_runs(normal_df)])
    faulty_df = pd.concat(
        chunk[chunk["simulationRun"] <= TEST_RUNS]
        for chunk in pd.read_csv("data/TEP_Faulty_Testing.csv", chunksize=200_000))
    faulty = np.stack([model.score(r) for r in split_runs(faulty_df)])
    onset = ONSET - WINDOW   # index of sample 160 in the score array
    hits = alarms(faulty, model.threshold)[:, onset:]
    faults = np.repeat(np.arange(1, 21), TEST_RUNS)  # split_runs sorts by fault, then run
    print(f"  false alarms per day: {alarms_per_day(normal, model.threshold):.2f}")
    print(f"  recall: {hits.mean() * 100:.1f}%")
    for fault in (10, 16):
        print(f"  fault {fault} recall: {hits[faults == fault].mean() * 100:.1f}%")


if __name__ == "__main__":
    main()
