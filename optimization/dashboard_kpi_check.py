"""Data checks behind dashboard_kpi_design.md.

A dashboard sees one run as it happens. It has no matched normal run to compare
with, so this script checks that the team's KPIs still work in that setting:

  1. normal : how far each KPI moves in normal data over the last hour
  2. kpi    : OEE terms against fixed normal means, run to date and last hour
  3. sensors: share of time each v6 key sensor is outside its v6 normal range
  4. frozen : when the "values stopped changing" flag would first turn on

Normal ranges and key sensors : eda/fault_scenario_document_v6.md, Sections 2 and 4
Runs and post-fault window    : eda/fault_run_level_validation.py (50 runs, 160-960)
OEE and frozen-value rules    : kpi_oee.py, kpi_energy.py

Run from the repository root, with the data files in data/:
    python optimization/dashboard_kpi_check.py
"""

import pandas as pd

from kpi_energy import CONTINUOUS
from kpi_oee import DATA_DIR, END, FAULTS, NORMAL_RANGE, RUNS, START

LAST_HOUR = 20      # samples; the data has one sample every 3 minutes
FROZEN_SAMPLES = 10  # same length as is_frozen in kpi_energy.py

# Normal means used as 100%. The first three are from v6 Section 2. v6 gives no
# normal mean for xmeas_40, so main() takes it from the fault-free training data.
NORMAL_MEAN = {"xmeas_17": 22.947, "xmeas_19": 232.215, "xmeas_20": 341.418}

# Normal Min and Normal Max, v6 Section 2
SENSOR_RANGE = {
    "xmeas_1": (0.123, 0.390),
    "xmeas_4": (8.936, 9.749),
    "xmeas_6": (41.441, 43.250),
    "xmeas_7": NORMAL_RANGE,
    "xmeas_9": (120.31, 120.49),
    "xmeas_11": (79.05, 81.217),
    "xmeas_13": (2594.7, 2666.7),
    "xmeas_21": (93.979, 95.227),
    "xmeas_22": (76.005, 78.554),
    "xmv_10": (38.557, 43.601),
}

# Key sensors, v6 Section 4. The Fault 2 composition sensors (xmeas_24, 30, 35)
# are left out because v6 gives no normal range for them.
KEY_SENSORS = {
    1: ["xmeas_1", "xmeas_4", "xmeas_7"],
    2: ["xmeas_1", "xmeas_4"],
    4: ["xmv_10"],
    6: ["xmeas_1", "xmeas_7"],
    7: ["xmeas_4", "xmeas_7"],
    8: ["xmeas_1", "xmeas_4", "xmeas_7"],
    11: ["xmeas_9", "xmv_10"],
    12: ["xmeas_11", "xmeas_13", "xmeas_22"],
    13: ["xmeas_7", "xmeas_6"],
    14: ["xmeas_9", "xmeas_21"],
}

COLUMNS = ["faultNumber", "simulationRun", "sample"] + CONTINUOUS + ["xmeas_40", "xmv_10"]


def load(name, runs=RUNS):
    """Read one team data file, as csv or RData, keeping the rows used here."""
    def select(df):
        keep = df["faultNumber"].isin([0] + FAULTS)
        if runs is not None:
            keep &= df["simulationRun"].isin(runs)
        return df.loc[keep, COLUMNS]

    csv_path = DATA_DIR / f"{name}.csv"
    if csv_path.exists():
        parts = pd.read_csv(csv_path, usecols=COLUMNS, chunksize=500_000)
        data = pd.concat([select(part) for part in parts])
    else:
        import pyreadr  # loads the whole file at once, so it needs a lot of memory
        tables = pyreadr.read_r(str(DATA_DIR / f"{name}.RData"))
        data = pd.concat([select(table) for table in tables.values()])
    return data.sort_values(["faultNumber", "simulationRun", "sample"])


def first_frozen_sample(run):
    """First sample at which all 22 continuous sensors have repeated for 10 samples."""
    unchanged = (run[CONTINUOUS].diff() == 0).all(axis=1)
    frozen = unchanged.rolling(FROZEN_SAMPLES - 1).sum() == FROZEN_SAMPLES - 1
    return run.loc[frozen, "sample"].min()  # NaN if it never happens


def main():
    training = load("TEP_FaultFree_Training", runs=None)
    normal = load("TEP_FaultFree_Testing")
    faulty = load("TEP_Faulty_Testing")
    means = {**NORMAL_MEAN, "xmeas_40": training["xmeas_40"].mean()}
    print(f"Normal mean of xmeas_40, fault-free training data: {means['xmeas_40']:.3f}")

    print("\n1. Last-hour mean in normal data, % of normal mean (99% of values)")
    by_run = normal.groupby("simulationRun")
    for sensor, mean in means.items():
        last_hour = by_run[sensor].rolling(LAST_HOUR).mean().dropna() / mean * 100
        low, high = last_hour.quantile([0.005, 0.995])
        print(f"  {sensor}: {low:.1f} to {high:.1f}")
    outside = ~normal["xmeas_7"].between(*NORMAL_RANGE)
    print(f"  xmeas_7 outside the v6 normal range: {outside.mean():.2%} of samples")

    kpi, sensors, frozen = [], [], []
    for (fault, run), df in faulty.groupby(["faultNumber", "simulationRun"]):
        fault = int(fault)
        frozen.append({"fault": fault, "first_sample": first_frozen_sample(df)})
        df = df[df["sample"].between(START, END)]
        inside = df["xmeas_7"].between(*NORMAL_RANGE)
        performance = df["xmeas_17"].mean() / means["xmeas_17"]
        quality = df["xmeas_40"].mean() / means["xmeas_40"]
        kpi.append({
            "fault": fault,
            "availability": inside.mean(),
            "performance": performance,
            "quality": quality,
            "oee": inside.mean() * performance * quality,
            "availability_first_hour": inside.iloc[1:LAST_HOUR + 1].mean(),
            "availability_last_hour": inside.tail(LAST_HOUR).mean(),
        })
        for sensor in KEY_SENSORS[fault]:
            share = (~df[sensor].between(*SENSOR_RANGE[sensor])).mean()
            sensors.append({"fault": fault, "sensor": sensor, "outside": share})

    print("\n2. KPIs against fixed normal means, mean of 50 runs (%)")
    print((pd.DataFrame(kpi).groupby("fault").mean() * 100).round(1).to_string())
    print("\n3. Time outside the v6 normal range, mean of 50 runs (%)")
    print((pd.DataFrame(sensors).groupby(["fault", "sensor"]).mean() * 100).round(1).to_string())
    print("\n4. First sample with the frozen-value flag on")
    print(pd.DataFrame(frozen).groupby("fault")["first_sample"].agg(["count", "min", "max"]).to_string())
    normal_flags = [first_frozen_sample(df) for _, df in by_run]
    print(f"  normal runs with the flag on: {pd.Series(normal_flags).notna().sum()} of {len(normal_flags)}")


if __name__ == "__main__":
    main()
