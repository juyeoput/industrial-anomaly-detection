"""Check two open points of fault scenario v7 across 50 simulation runs.

Fault 7:  does the A/C feed valve (xmv_4) stay open after the flow recovers?
Fault 12: do the reactor sensors (xmeas_9, xmeas_21) also become unstable?

Same runs, windows and matching as fault_run_level_validation.py.
"""
import os

import pandas as pd

from plot_fault import load_data

SAMPLE_RUNS = list(range(1, 501, 10))
WINDOWS = {"early": (160, 260), "late": (300, 960), "full": (160, 960)}
CONTINUOUS = [f"xmeas_{i}" for i in range(1, 23)]

# The first sensors of each fault are already in fault_run_level_validation.csv,
# so they show whether this script reproduces the earlier results.
CHECKS = {
    7: ["xmeas_4", "xmeas_7", "xmv_4"],
    12: ["xmeas_11", "xmeas_13", "xmeas_9", "xmeas_21"],
}


def is_frozen(run_df):
    """True if all continuous sensors are constant over the last 10 samples."""
    last = run_df.sort_values("sample")[CONTINUOUS].tail(10)
    return bool((last.nunique() == 1).all())


print("Loading data (this can take a few minutes)...")
normal, faulty = load_data()
normal = normal[normal["simulationRun"].isin(SAMPLE_RUNS)]
faulty = faulty[
    faulty["faultNumber"].isin(CHECKS) & faulty["simulationRun"].isin(SAMPLE_RUNS)
]

# Stop if the data files are incomplete
expected = len(SAMPLE_RUNS) * 960
sizes = {"normal": len(normal)}
sizes.update({f"fault {f}": int((faulty["faultNumber"] == f).sum()) for f in CHECKS})
for name, size in sizes.items():
    print(f"  {name}: {size} rows (expected {expected})")
    if size != expected:
        raise SystemExit("Data file is incomplete, stopped.")

normal_by_run = dict(list(normal.groupby("simulationRun")))
rows = []

for fault, sensors in CHECKS.items():
    fault_by_run = dict(list(faulty[faulty["faultNumber"] == fault].groupby("simulationRun")))

    for run in SAMPLE_RUNS:
        n_run, f_run = normal_by_run[run], fault_by_run[run]
        frozen = is_frozen(f_run)

        for window, (start, end) in WINDOWS.items():
            n_win = n_run[n_run["sample"].between(start, end)]
            f_win = f_run[f_run["sample"].between(start, end)]

            for sensor in sensors:
                n, f = n_win[sensor], f_win[sensor]
                rows.append({
                    "fault": fault, "run": run, "frozen": frozen,
                    "sensor": sensor, "window": window,
                    "normal_mean": n.mean(), "fault_mean": f.mean(),
                    "pct_change": (f.mean() - n.mean()) / n.mean() * 100,
                    "std_ratio": f.std() / n.std(),
                })

per_run = pd.DataFrame(rows)


def summarize(df):
    return df.groupby(["fault", "sensor", "window"], sort=False).agg(
        n_runs=("run", "size"),
        normal_mean=("normal_mean", "mean"),
        fault_mean=("fault_mean", "mean"),
        pct_change=("pct_change", "mean"),
        mean_up_rate=("pct_change", lambda x: (x > 0).mean()),
        std_ratio=("std_ratio", "mean"),
        std_ratio_min=("std_ratio", "min"),
        std_up_rate=("std_ratio", lambda x: (x > 1).mean()),
    ).round(3).reset_index()


summary = summarize(per_run)
output = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fault7_12_check.csv")
summary.to_csv(output, index=False)

print("\n=== All 50 runs ===")
print(summary.to_string(index=False))

frozen_runs = per_run[per_run["frozen"]].groupby("fault")["run"].unique()
print("\nRuns that end in a frozen state:")
for fault in CHECKS:
    found = [int(r) for r in frozen_runs.get(fault, [])]
    print(f"  fault {fault}: {len(found)} {found}")

if per_run["frozen"].any():
    print("\n=== Without frozen runs ===")
    print(summarize(per_run[~per_run["frozen"]]).to_string(index=False))

print(f"\nSaved: {output}")
