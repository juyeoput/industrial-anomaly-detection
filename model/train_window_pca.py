import numpy as np
import pandas as pd

from autoencoder import SENSOR_COLS
from data_split import load_and_split
from window_pca import WINDOW, WindowPCA, alarms, alarms_per_day, find_threshold

TARGET_PER_DAY = 0.5   # allowed false alarms per day on normal data
ONSET = 160            # sample where the fault starts in the testing data
TEST_RUNS = 90         # runs per fault used for evaluation
OUTPUT = "model/window_pca.npz"


def split_runs(df):
    df = df.sort_values(["faultNumber", "simulationRun", "sample"])
    return [g[SENSOR_COLS].to_numpy() for _, g in df.groupby(["faultNumber", "simulationRun"])]


def main():
    train_df, val_df = load_and_split("TEP_FaultFree_Training.csv")
    print("Training...")
    model = WindowPCA.fit(split_runs(train_df), SENSOR_COLS)
    print(f"  components: {model.components.shape[1]}")

    val = np.stack([model.score(r) for r in split_runs(val_df)])
    model.threshold = find_threshold(val, TARGET_PER_DAY)
    model.save(OUTPUT)
    print(f"  threshold: {model.threshold:.4f}, saved to {OUTPUT}")

    print("Reloading the saved model and evaluating on test data...")
    model = WindowPCA.load(OUTPUT)
    normal_df = pd.read_csv("data/TEP_FaultFree_Testing.csv")
    normal = np.stack([model.score(r) for r in split_runs(normal_df)])
    faulty_df = pd.concat(
        chunk[chunk["simulationRun"] <= TEST_RUNS]
        for chunk in pd.read_csv("data/TEP_Faulty_Testing.csv", chunksize=200_000))
    faulty = np.stack([model.score(r) for r in split_runs(faulty_df)])
    onset = ONSET - WINDOW   # index of sample 160 in the score array
    recall = alarms(faulty, model.threshold)[:, onset:].mean()
    print(f"  false alarms per day: {alarms_per_day(normal, model.threshold):.2f}")
    print(f"  recall: {recall * 100:.1f}%")


if __name__ == "__main__":
    main()
