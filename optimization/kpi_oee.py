"""OEE (Overall Equipment Effectiveness) for the continuous TEP process.

OEE = Availability x Performance x Quality

TEP does not count individual products, so the count-based OEE does not apply.
The three terms are redefined with sensors (industrial engineering design):

  Availability = share of time with reactor pressure (xmeas_7) inside its normal range
  Performance  = mean product flow (xmeas_17) / normal mean
  Quality      = mean product G composition (xmeas_40) / normal mean

Everything else follows the team's existing work:

  Normal range of xmeas_7  : eda/fault_scenario_document_v6.md, Section 2
  Runs, windows, matching  : eda/fault_run_level_validation.py (50 runs, each
                             faulty run compared with the normal run of the same number)
  Data files               : README.md, "Dataset"

Run from the repository root, with the data files in data/:
    python optimization/kpi_oee.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

FAULTS = [1, 2, 4, 6, 7, 8, 11, 12, 13, 14]

# Same runs and post-fault window as eda/fault_run_level_validation.py
RUNS = list(range(1, 501, 10))
START, END = 160, 960

# Normal Min and Normal Max of xmeas_7 (kPa) in the v6 document, Section 2.
# This is the range seen in normal data, not an official operating limit.
NORMAL_RANGE = (2667.8, 2736.9)

PRESSURE, FLOW, PRODUCT_G = "xmeas_7", "xmeas_17", "xmeas_40"
COLUMNS = ["faultNumber", "simulationRun", "sample", PRESSURE, FLOW, PRODUCT_G]


def select(df):
    """Keep only the faults, runs, samples and columns used here."""
    keep = (
        df["faultNumber"].isin([0] + FAULTS)
        & df["simulationRun"].isin(RUNS)
        & df["sample"].between(START, END)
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


def calculate_oee(fault_run, normal_run):
    """Compare one faulty run with the normal run of the same number."""
    availability = fault_run[PRESSURE].between(*NORMAL_RANGE).mean()
    performance = fault_run[FLOW].mean() / normal_run[FLOW].mean()
    quality = fault_run[PRODUCT_G].mean() / normal_run[PRODUCT_G].mean()
    return {
        "availability": availability,
        "performance": performance,
        "quality": quality,
        "oee": availability * performance * quality,
    }


def main():
    data = pd.concat([load("TEP_FaultFree_Testing"), load("TEP_Faulty_Testing")])
    normal_runs = {
        run: df for run, df in data[data["faultNumber"] == 0].groupby("simulationRun")
    }

    rows = []
    for (fault, run), df in data.groupby(["faultNumber", "simulationRun"]):
        rows.append({
            "fault": int(fault),
            "run": int(run),
            **calculate_oee(df, normal_runs[run]),
        })

    per_run = pd.DataFrame(rows)
    output = Path(__file__).with_name("oee_results.csv")
    per_run.to_csv(output, index=False)

    summary = per_run.drop(columns="run").groupby("fault").mean() * 100
    print(f"OEE by fault, mean of {len(RUNS)} runs (%), fault 0 = normal")
    print(summary.round(1).to_string())
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
