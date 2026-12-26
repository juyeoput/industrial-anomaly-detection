from pathlib import Path

import pandas as pd

from autoencoder import SENSOR_COLS

OUT_DIR = Path("backend/src/main/resources/recordings")
RECORDINGS = {  # name: (source file, fault number, run)
    "normal": ("TEP_FaultFree_Testing.csv", 0, 1),
    "fault1": ("TEP_Faulty_Testing.csv", 1, 46),
    "fault6": ("TEP_Faulty_Testing.csv", 6, 46),
}


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, (filename, fault, run) in RECORDINGS.items():
        rows = pd.concat(
            chunk[(chunk["faultNumber"] == fault) & (chunk["simulationRun"] == run)]
            for chunk in pd.read_csv(Path("data") / filename, chunksize=200_000))
        rows.sort_values("sample")[SENSOR_COLS].to_csv(OUT_DIR / f"{name}.csv", index=False)
        print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
