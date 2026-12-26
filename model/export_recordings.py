from pathlib import Path

import pandas as pd

from autoencoder import SENSOR_COLS

OUT_DIR = Path("backend/src/main/resources/recordings")
# faults 3, 9 and 15 are left out, no model here can detect them
FAULTS = [f for f in range(1, 21) if f not in (3, 9, 15)]
NORMAL_RUN = 1
FAULT_RUN = 46   # first confirmation run, the same for every fault


def load_runs(filename, run):
    """All rows of one simulation run, for every fault number in the file."""
    chunks = pd.read_csv(Path("data") / filename, chunksize=200_000)
    return pd.concat(chunk[chunk["simulationRun"] == run] for chunk in chunks)


def save(name, rows):
    rows.sort_values("sample")[SENSOR_COLS].to_csv(OUT_DIR / f"{name}.csv", index=False)
    print(f"{name}: {len(rows)} rows")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    save("normal", load_runs("TEP_FaultFree_Testing.csv", NORMAL_RUN))
    faulty = load_runs("TEP_Faulty_Testing.csv", FAULT_RUN)  # the big file is read only once
    for fault in FAULTS:
        save(f"fault{fault}", faulty[faulty["faultNumber"] == fault])


if __name__ == "__main__":
    main()
