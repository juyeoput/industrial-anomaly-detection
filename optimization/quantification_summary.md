# Quantification Summary: Measured OEE by Fault

Prepared by: Industrial Engineering / Code: `kpi_oee.py`

## 1. Key Results

- OEE was computed for the 10 selected faults on the team's testing data, with the same runs and window as the v6 fault scenario document.
- **Availability separates the faults. Performance and Quality do not.** Product flow stays at 98.6% of normal or higher, and product G composition at 99.9% or higher.
- OEE is lowest for Fault 6 (3.4%), Fault 13 (30.3%), Fault 12 (35.7%) and Fault 8 (49.1%).
- Faults 4, 11 and 14 show no OEE effect. In v6 their key sensors are the cooling valve (xmv_10), reactor temperature (xmeas_9) and cooling water outlet temperature (xmeas_21), which are not part of this OEE.

## 2. Definitions and Sources

TEP does not count individual products, so the count-based OEE does not apply. Industrial engineering redefined the three terms with sensors.

| Term | Definition | Sensor |
|------|------------|--------|
| Availability | Share of time with reactor pressure inside the v6 normal range (2667.8-2736.9 kPa) | xmeas_7 |
| Performance | Mean product flow / normal mean | xmeas_17 |
| Quality | Mean product G composition / normal mean | xmeas_40 |

| Item used | Team source |
|-----------|-------------|
| Data files | `README.md`, Dataset |
| The 10 faults | v6 Section 4 |
| Sensor names and meaning | v6 Section 2 |
| Normal range of xmeas_7 | v6 Section 2, Normal Min and Normal Max |
| 50 runs (1, 11, ..., 491), Full window (samples 160-960) | v6 Section 3.1, `eda/fault_run_level_validation.py` |
| Comparing each faulty run with the normal run of the same number | `eda/fault_run_level_validation.py` |
| Severity | v6 Section 4 |
| R1/R2/R3 rules | `operation_strategy_document.md` (industrial engineering design) |

v6 states that its values are not official operating limits. The normal range is therefore a reference for stable operation, not a safety limit.

## 3. Results by Fault (mean of 50 runs)

| Fault | Severity (v6) | Rule | Availability | Performance | Quality | OEE |
|-------|---------------|------|-------------:|------------:|--------:|----:|
| Normal | - | - | 100.0% | 100.0% | 100.0% | 100.0% |
| 1 | High | R3 | 86.0% | 100.0% | 100.2% | 86.1% |
| 2 | Medium | R3 | 92.9% | 100.0% | 100.0% | 92.9% |
| 4 | Medium | R3 | 100.0% | 100.0% | 100.0% | 100.0% |
| 6 | Critical | R1 | 3.4% | 98.6% | 101.4% | 3.4% |
| 7 | Medium | R2 | 83.2% | 100.0% | 100.0% | 83.2% |
| 8 | High | R3 | 49.1% | 100.0% | 100.0% | 49.1% |
| 11 | Medium | R3 | 100.0% | 100.0% | 100.0% | 100.0% |
| 12 | High | R3 | 35.7% | 100.0% | 99.9% | 35.7% |
| 13 | Medium | R3 | 30.3% | 99.9% | 100.1% | 30.3% |
| 14 | High | R3 | 100.0% | 100.0% | 100.0% | 100.0% |

Performance and Quality are ratios to normal, so they can be slightly above 100%.

## 4. Reading the Results

- **Low Availability means unstable pressure, not stopped production.** For Fault 8, pressure is inside the normal range about half of the time while product flow stays at 100% of normal.
- **Fault 6:** v6 Section 3.2 reports that several late signals become fixed and that fixed values are abnormal, not recovery. Product flow also becomes fixed, so its 98.6% Performance must not be read as real production.
- **Faults 12 and 13:** the same fixed-value state appears in 8 of 50 runs for Fault 12 and 3 of 50 runs for Fault 13. In these runs all 22 continuous sensors are constant over the last 10 samples.
- **Fault 7:** Availability is 83.2%. v6 describes an early transient with residual variability, which is consistent with this value.

## 5. Limitations

- The OEE definition is a project design, not an industry standard.
- xmeas_40 is Product G Composition in v6, not a purity value. Other product components are not covered.
- The data contains no corrective actions, so it does not show the effect of the operating strategy.
