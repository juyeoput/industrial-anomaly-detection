# Energy Summary: Energy-Related Changes by Fault

Prepared by: Industrial Engineering / Code: `kpi_energy.py`

## 1. Key Results

- **Compressor work changes little on average.** Over the Full window the mean stays within about 0.7% of normal for nine of the ten faults. Fault 6 is the exception (-9.4%).
- **Stripper steam flow changes much more.** It rises for Fault 1 (+19.8%), Fault 13 (+17.7%) and Fault 12 (+14.7%), and falls for Fault 2 (-39.5%).
- **Fault 6 values must not be read as energy use in operation.** In all 50 runs every continuous sensor stops changing from about sample 275-282, so most of the window is a fixed value.
- Faults 4, 11 and 14 show no change in either sensor.

## 2. Definitions and Sources

| Item used | Team source |
|-----------|-------------|
| Compressor work, xmeas_20 (kW): "Energy consumption of recycle compressor" | v6 Section 2 |
| Stripper steam flow, xmeas_19 (kg/hr): "Steam flow supplying heat to stripper reboiler" | v6 Section 2 |
| 50 runs (1, 11, ..., 491); Early 160-260, Late 300-960, Full 160-960 | v6 Section 3.1, `eda/fault_run_level_validation.py` |
| Comparing each faulty run with the normal run of the same number | `eda/fault_run_level_validation.py` |
| Data files | `README.md`, Dataset |

The normal mean is 341.4 kW for compressor work and 232.2 kg/hr for steam flow (v6 Section 2). The two sensors have different units. They are not added into one energy figure, because that would need a conversion the team has not defined.

## 3. Results by Fault (mean of 50 runs)

Each cell shows mean change / std ratio (fault / normal).

### Compressor work (xmeas_20)

| Fault | Early | Late | Full |
|-------|------:|-----:|-----:|
| 1 | -2.25% / 5.86 | -0.16% / 2.45 | -0.30% / 3.57 |
| 2 | +0.80% / 2.08 | -0.06% / 1.00 | +0.06% / 1.29 |
| 4 | +0.00% / 1.00 | +0.00% / 1.00 | +0.00% / 1.00 |
| 6 | -6.03% / 8.30 | -9.85% / 0.00 | -9.39% / 3.65 |
| 7 | -0.61% / 13.41 | +0.04% / 2.90 | -0.06% / 5.02 |
| 8 | +0.02% / 3.92 | +0.59% / 7.84 | +0.50% / 7.33 |
| 11 | +0.00% / 1.02 | +0.00% / 1.01 | +0.00% / 1.01 |
| 12 | -0.06% / 5.96 | +0.87% / 11.12 | +0.67% / 10.70 |
| 13 | -0.13% / 2.77 | -0.02% / 7.33 | -0.05% / 6.83 |
| 14 | +0.00% / 1.00 | +0.00% / 1.00 | +0.00% / 1.00 |

### Stripper steam flow (xmeas_19)

| Fault | Early | Late | Full |
|-------|------:|-----:|-----:|
| 1 | +32.59% / 9.55 | +16.19% / 1.75 | +19.77% / 3.45 |
| 2 | -6.27% / 3.29 | -44.89% / 1.15 | -39.47% / 3.20 |
| 4 | -0.02% / 1.01 | +0.00% / 1.00 | +0.00% / 1.00 |
| 6 | +26.24% / 10.01 | +99.49% / 0.00 | +90.17% / 5.88 |
| 7 | -15.24% / 8.76 | +1.95% / 2.73 | +2.23% / 4.41 |
| 8 | -0.02% / 2.92 | +4.08% / 7.33 | +3.80% / 6.83 |
| 11 | -0.01% / 1.00 | +0.02% / 1.01 | +0.01% / 1.00 |
| 12 | +0.70% / 2.38 | +17.45% / 7.10 | +14.70% / 6.79 |
| 13 | -2.45% / 5.36 | +21.84% / 12.13 | +17.69% / 11.73 |
| 14 | -0.02% / 1.00 | +0.03% / 1.00 | +0.02% / 1.00 |

## 4. Reading the Results

- **Faults 8, 12 and 13:** mean compressor work is close to normal, but its std ratio is about 7 to 11. The load swings around the normal level.
- **Fault 7:** the changes are largest in the early window, which matches the early transient described in v6.
- **Fault 2:** steam flow stays about 45% lower in the late window. This is an observed change, not evidence of an energy saving.
- **Runs with fixed values:** 8 of 50 runs for Fault 12 and 3 of 50 for Fault 13 also end in the fixed-value state. Without them the Full-window changes are:

| Fault | Compressor work | Steam flow |
|-------|----------------:|-----------:|
| 12 | -0.13% | +10.43% |
| 13 | -0.20% | +15.51% |

The rise in steam flow for Faults 12 and 13 therefore remains without those runs.

## 5. Limitations

- These are sensor changes, not total plant energy or cost. Cooling water and other energy uses are not covered.
- Treating steam flow as an energy indicator is an industrial engineering choice, based on its description in v6.
- The meaning of the fixed-value state is still open (`verification_report_v6.md`, Section 7).
- The data contains no corrective actions, so it does not show how a response would change energy use.
