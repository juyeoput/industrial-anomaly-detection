"""Energy-related changes by fault for the TEP process.

Two sensors are compared with normal operation and kept separate, because
they have different units and cannot be added without extra assumptions:

  xmeas_20 = compressor work (kW), "energy consumption of recycle compressor"
  xmeas_19 = stripper steam flow (kg/hr), heat supplied to the stripper reboiler

Sensor meanings  : eda/fault_scenario_document_v6.md, Section 2
Runs and windows : eda/fault_run_level_validation.py (50 runs, each faulty run
                   compared with the normal run of the same number)
Data files       : README.md, "Dataset"

Run from the repository root, with the data files in data/:
    python optimization/kpi_energy.py
"""

from pathlib import Path

import pandas as pd

from kpi_oee import DATA_DIR, FAULTS, RUNS

WINDOWS = {"early": (160, 260), "late": (300, 960), "full": (160, 960)}
SENSORS = ["xmeas_20", "xmeas_19"]

# Used only to find runs whose sensor values stop changing (see is_frozen)
CONTINUOUS = [f"xmeas_{i}" for i in range(1, 23)]
COLUMNS = ["faultNumber", "simulationRun", "sample"] + CONTINUOUS


def select(df):
    """Keep only the faults, runs, samples and columns used here."""
    keep = (
        df["faultNumber"].isin([0] + FAULTS)
        & df["simulationRun"].isin(RUNS)
        & (df["sample"] >= 160)
    )
    return df.loc[keep, COLUMNS]


def load(name):
    """Read one team data file, as csv or RData."""
    csv_path = DATA_DIR / f"{name}.csv"
    if csv_path.exists():
        parts = pd.read_csv(csv_path, usecols=COLUMNS, chunksize=500_000)
        return pd.concat([select(part) for part in parts])

    import pyreadr  # loads the whole file at once, so it needs a lot of memory
    tables = pyreadr.read_r(str(DATA_DIR / f"{name}.RData"))
    return pd.concat([select(table) for table in tables.values()])


def is_frozen(run):
    """True if all 22 continuous sensors are constant over the last 10 samples."""
    return bool((run[CONTINUOUS].tail(10).nunique() == 1).all())


def compare(fault_run, normal_run, sensor, window):
    """Mean change and variability of one sensor against the matched normal run."""
    start, end = WINDOWS[window]
    fault = fault_run.loc[fault_run["sample"].between(start, end), sensor]
    normal = normal_run.loc[normal_run["sample"].between(start, end), sensor]
    return {
        "change": fault.mean() - normal.mean(),
        "pct_change": (fault.mean() / normal.mean() - 1) * 100,
        "std_ratio": fault.std() / normal.std(),
    }


def main():
    data = pd.concat([load("TEP_FaultFree_Testing"), load("TEP_Faulty_Testing")])
    data = data.sort_values(["faultNumber", "simulationRun", "sample"])
    normal_runs = {
        run: df for run, df in data[data["faultNumber"] == 0].groupby("simulationRun")
    }

    rows = []
    faulty = data[data["faultNumber"] != 0]
    for (fault, run), df in faulty.groupby(["faultNumber", "simulationRun"]):
        frozen = is_frozen(df)
        for sensor in SENSORS:
            for window in WINDOWS:
                rows.append({
                    "fault": int(fault),
                    "run": int(run),
                    "frozen": frozen,
                    "sensor": sensor,
                    "window": window,
                    **compare(df, normal_runs[run], sensor, window),
                })

    per_run = pd.DataFrame(rows)
    output = Path(__file__).with_name("energy_results.csv")
    per_run.to_csv(output, index=False)

    keys = ["sensor", "fault", "window"]  # rows are already in window order
    values = ["change", "pct_change", "std_ratio"]
    print(f"Mean of {len(RUNS)} runs, change against the matched normal run")
    print(per_run.groupby(keys, sort=False)[values].mean().round(2).to_string())
    print("\nSame, without runs whose sensor values stop changing")
    moving = per_run[~per_run["frozen"]]
    print(moving.groupby(keys, sort=False)[values].mean().round(2).to_string())
    print("\nRuns whose sensor values stop changing")
    print(per_run.drop_duplicates(["fault", "run"]).groupby("fault")["frozen"].sum().to_string())
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
