# Verification Report: Strategy and Bottleneck Documents vs. Fault Scenario v6

Prepared by: Industrial Engineering

Documents checked: `operation_strategy_document.md`, `bottleneck_analysis_document.md`

This report uses only the team's own material: the v6 fault scenario document, the validation files in `eda/`, and the testing data listed in `README.md`.

## 1. Conclusions

- All 10 severity levels and cause categories are the same in v4 and v6, and the strategy document uses the same severity. The R1/R2/R3 assignment is unchanged.
- The figures cited in the two documents match the v6 validation data.
- The data and method reproduce the chemical engineering results. All sensor and window results for the measured variables (xmeas) in `eda/fault_run_level_validation.csv` were recalculated, and every mean change (%) and std ratio agreed within 0.001.
- The measured OEE supports some of the expected effects in the strategy document and not others. These points are listed in Section 7 for team review. No operating response was changed because of the OEE results.

## 2. Severity and Rule Check

Sources: v4 and v6 Section 4, `operation_strategy_document.md` Section 4.

| Fault | v4 | v6 | Strategy document | Rule | Result |
|-------|----|----|-------------------|------|--------|
| 1 | High | High | High | R3 | Match |
| 2 | Medium | Medium | Medium | R3 | Match |
| 4 | Medium | Medium | Medium | R3 | Match |
| 6 | Critical | Critical | Critical | R1 | Match |
| 7 | Medium | Medium | Medium | R2 | Match |
| 8 | High | High | High | R3 | Match |
| 11 | Medium | Medium | Medium | R3 | Match |
| 12 | High | High | High | R3 | Match |
| 13 | Medium | Medium | Medium | R3 | Match |
| 14 | High | High | High | R3 | Match |

## 3. Cited Figures Check

Source: `eda/fault_run_level_validation.csv` (50 runs), except Fault 2, which uses `eda/fault2_composition_multi_run_summary.csv` (10 runs).

| Fault | Statement in our documents | Validation data | Result |
|-------|----------------------------|-----------------|--------|
| 2 | Early composition response largely fades | xmeas_30 mean from +6.99% (early) to -0.11% (late) | Match |
| 4 | xmv_10 opens about 9% wider | +9.15% | Match |
| 6 | Reactor pressure rises about 10%, then freezes | Full window +9.96%; late std ratio 0 | Match |
| 6 | xmeas_1 drops to almost 0 | -99.9% | Match |
| 7 | Mean effect fades, variability remains | xmeas_4 late mean -0.001%, late std ratio 1.53 | Match |
| 12 | Separator level stays near normal | xmeas_12 late mean -0.10%, std ratio 1.08 | Match |
| 13 | Pressure variability about 12x, larger in the late window | xmeas_7 std ratio: full 12.3, early 8.4, late 12.5 | Match |
| 13 | Product flow stays near normal | xmeas_17 mean -0.08%, std ratio 1.04 | Match |
| 14 | Temperature variability about 13x, pressure near normal | std ratio: xmeas_9 13.4, xmeas_7 1.01 | Match |

## 4. Expected vs. Measured OEE Impact

"Expected" is from `operation_strategy_document.md`. "Measured" is from `kpi_oee.py` (50 runs, samples 160-960).

| Fault | Expected | Measured | Result |
|-------|----------|----------|--------|
| 6 | Availability crash | Availability 3.4% | Supported |
| 13 | Availability first, via pressure excursions; then Performance (hypothesis) | Availability 30.3%, Performance 99.9% | Availability supported, Performance not observed |
| 4 | Minor | OEE 100.0% | Supported |
| 2 | To be measured | Availability 92.9% | Measured |
| 7 | Almost none | Availability 83.2% | Larger than expected |
| 12 | Performance drop (hypothesis) | Availability 35.7%, Performance 100.0% | Appears in Availability instead |
| 8 | Quality and Performance drop | Availability 49.1%, both others 100.0% | Appears in Availability instead |
| 1 | Quality drop (hypothesis) | Quality 100.2%, Availability 86.0% | Quality drop not observed |
| 11 | Small Performance drop | Performance 100.0% | Not observed |
| 14 | Performance drop (hypothesis) | Performance 100.0% | Not observed |

## 5. Level Sensor Check for the Bottleneck Document

The bottleneck document had left the level sensors as a follow-up. They were checked with the v6 method (50 matched runs, Full window).

| Fault | Reactor level (xmeas_8) | Separator level (xmeas_12) | Stripper level (xmeas_15) |
|-------|------------------------:|---------------------------:|--------------------------:|
| 1 | +0.09% / 1.83 | -0.03% / 1.00 | -0.11% / 1.00 |
| 2 | -0.05% / 1.02 | -0.34% / 1.00 | -0.04% / 1.00 |
| 4 | +0.00% / 1.00 | +0.00% / 1.00 | +0.00% / 1.00 |
| 6 | -1.20% / 0.93 | +0.52% / 0.40 | -0.78% / 0.39 |
| 7 | -0.20% / 2.70 | +0.00% / 1.01 | -0.01% / 1.01 |
| 8 | -0.01% / 3.12 | +0.01% / 1.01 | -0.01% / 1.02 |
| 11 | +0.00% / 1.00 | +0.00% / 1.00 | +0.00% / 1.00 |
| 12 | -0.21% / 4.71 | -0.09% / 1.08 | -0.15% / 1.15 |
| 13 | +0.00% / 2.77 | +0.06% / 1.00 | -0.08% / 1.00 |
| 14 | +0.00% / 1.00 | +0.00% / 1.00 | +0.00% / 1.00 |

Each cell shows mean change / std ratio. No unit shows lasting accumulation. Reactor level becomes more variable under Faults 1, 7, 8, 12 and 13.

## 6. Operating Responses Compared with the v4-Based Version

Industrial engineering's original responses are kept. The wording differs only where v6 gives a reason.

| Fault | Difference from the v4-based version | v6 basis |
|-------|--------------------------------------|----------|
| 2 | "Purge-rate adjustment" became a review of analyzers and xmv_6 | Section 5, Fault 2: do not prescribe a new purge setting from this analysis alone |
| 6 (and rule R1) | "Stop line" became "consider line stop"; "engage safety systems" became "review safety system status" | Section 5, closing note: checks must not be used as automatic control commands |
| 1 | "Isolate off-spec output" became "consider isolating off-spec output" | Same closing note |
| 14 | "Dispatch maintenance immediately" became a proposal to inspect the cooling valve first | Same closing note |
| All | The LLM gives causes and diagnostic checks only; operating responses are for human review | Section 8: diagnostic checks only, not operating commands |
| 7 | "Self-recovers" removed; residual variability is also tracked | Section 5, Fault 7: early transient with residual variance, not complete recovery |
| 13 | Review of catalyst condition and feed purity added before the planned replacement | Section 5, Fault 13, diagnostic checks |

The responses for Faults 4, 8, 11 and 12 are the original ones. For Faults 1 and 14 only the wording above changed. For Faults 4, 12 and 14, sensor facts from the validation data were added next to them.

## 7. Open Points for Team Review

These points cannot be settled from the team's material alone, so the documents were left as they are.

1. **Safe range for Availability.** v6 gives a normal range but no operating limit. If the team agrees on a limit, Availability should be recalculated with it.
2. **Faults 12 and 13.** The fixed-value state that v6 describes for Fault 6 also appears in 8 and 3 of 50 runs. In all 500 runs of the testing data it appears in 99 runs for Fault 12 and 46 for Fault 13 (500 for Fault 6), each time with reactor pressure at about 3000 kPa. v6 does not mention this. The bottleneck document says the reactor can keep running under Fault 12, which depends on this answer. The chemical engineering member should confirm what it means before severity or rules are reconsidered.
3. **Fault 1.** Product G composition did not fall. Whether "downgrade quality management" should stay needs a decision.
4. **Fault 7.** The expected impact is "almost none", but pressure is outside the normal range 16.8% of the time.
5. **Faults 8, 11, 12 and 14.** The expected Performance drop was not observed in product flow.
6. **Faults 12 and 14.** Two assumptions behind the responses are not confirmed by the data: queue buildup before the stripper (Fault 12) and lower load suppressing the oscillation (Fault 14).
7. **Severity and OEE order.** Fault 13 is Medium with an OEE of 30.3%, while Fault 14 is High with 100.0%. The maintenance ranking needs an agreed basis.
8. **Bottleneck definition.** The bottleneck document treats accumulation as direct evidence, but no lasting accumulation was found (Section 5). The mapping rests on sensor instability.
