# Detection Latency Value Analysis
## Prepared by: Industrial Engineering
## Based on: anomaly-detection evaluation (detection latency) + fault_scenario_document_v6.md

**Purpose**: Translate the technical detection result (median detection latency
≈ 33 min) into operational value — i.e., "if we catch a fault in 33 minutes,
what is that worth on a real plant?"

**Note on assumptions**: The baseline (how long a fault would go unnoticed
WITHOUT this system) is not available as measured data. It is treated as an
explicit assumption and handled with a sensitivity analysis, not a single
fixed number.

---

## 1. Technical Result

- Sampling interval: 3 min per sample (Rieth TEP dataset).
- Alarm rule: confirmed after 2 consecutive out-of-limit samples (persistence
  rule) to suppress sensor noise and transient spikes.
- Detection latency = (first confirmed-alarm sample − fault-onset sample) x 3 min.
- Median detection latency across faults ≈ **33 min (≈ 11 samples)**.

The persistence rule adds ~6 min but removes false alarms from noise and from
transient disturbances such as Fault 7 (self-recovering). This is a deliberate
speed-vs-reliability trade-off.

---

## 2. Baseline (no system) — assumption

Without automated monitoring, a fault is noticed only when a variable crosses a
hard alarm limit, when product goes off-spec, or during a manual round. Time to
that point depends on fault type:

| Fault type | Examples | Why baseline differs | Assumed baseline |
|---|---|---|---|
| Fast / safety-critical | Fault 6 | Hard safety trips catch it quickly | ~45 min |
| Moderate | Fault 1, 8, 12, 14 | Drift / off-spec within a couple hours | ~2 h |
| Slow / variance-only | Fault 2, 4, 11, 13 | Mean barely moves; easily missed by a human | ~4 h |

These are assumptions. The analysis is about the *gap*, not the absolute baseline.

---

## 3. Value Model

**Earlier-intervention window = baseline − 33 min.** Value accrues on four axes:
1. Production loss avoided (less off-spec/byproduct before intervention)
2. Energy waste avoided (less energy on a degraded process)
3. Safety & equipment damage avoided (especially Critical faults, e.g. Fault 6)
4. Maintenance response (earlier/planned instead of emergency)

---

## 4. Sensitivity Analysis

| Assumed baseline | Earlier-intervention window |
|---|---|
| 1 h | 27 min |
| 2 h | 87 min |
| 4 h | 207 min |

Illustrative production impact (placeholder figures, not measured):
- Product flow ≈ 22.9 (xmeas_17, from OEE baseline).
- Off-spec avoided per event ≈ window(h) x 22.9:
  - 1 h baseline → ~10 units
  - 2 h baseline → ~33 units
  - 4 h baseline → ~79 units

(Unit cost is a placeholder; multiply by plant-specific cost per unit for money.)

---

## 5. Fault-type Differentiation

- Early detection is worth most for **slow/variance faults** (2, 4, 11, 13):
  the model catches a pattern the human eye would miss for hours.
- For **Critical faults (Fault 6)**, time savings are smaller (safety systems
  also catch it), but the **safety-margin** value is highest.
- Mirrors the operation-strategy document: variance faults → monitor/slow-down;
  Critical → immediate stop.

---

## 6. Limitations

- Baseline is assumed, not measured — handled via the sensitivity grid.
- Cost figures are illustrative placeholders; real values need plant-specific
  throughput and pricing.
- The 33-min latency depends on the 2-consecutive alarm rule; changing it
  shifts the number.

---

## 7. Talking Points

- We didn't stop at "33-minute detection" — we translated it into an
  earlier-intervention window and valued it under multiple baseline assumptions.
- No baseline data, so we used sensitivity analysis instead of guessing one
  number; the conclusion holds across 1–4 h baselines.
- Value is fault-dependent: biggest for slow variance faults where a human
  would miss it.
