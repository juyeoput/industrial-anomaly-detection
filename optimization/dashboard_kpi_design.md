# Dashboard KPI Design (Draft)

Prepared by: Industrial Engineering / Check code: `dashboard_kpi_check.py`

This draft defines which indicators the dashboard should show, how each is calculated, and what is still needed from the team. It does not cover the dashboard code. Building the dashboard is a joint team step (project overview, Section 10).

Labels used below:

- **[Measured]** calculated from the team's testing data
- **[Assumption]** an industrial engineering choice, listed in Section 7 for confirmation
- **[Waiting]** needs model output that is not in the repository yet

## 1. Key Points

- **Show OEE for two periods: since the fault started, and the last hour.** Faults 1, 2 and 7 end with a last-hour Availability of 100%, although their pressure was unstable earlier. One number alone would hide either the past or the present.
- **OEE alone is not enough.** It stays at 100% for Faults 4, 11 and 14. The screen also needs the key sensors from v6 and the anomaly model status.
- **Mark frozen values.** When all sensors stop changing, the KPIs must not be read as real operation. This happens in every Fault 6 run.
- **Show severity and OEE side by side, without a combined priority score.** The team has not agreed on the ranking basis.

## 2. Screen Layout

```
+----------------------------------------------------------------------+
| A. STATUS   Run / time | Anomaly status [Waiting] | Frozen-value flag |
+----------------------------------------------------------------------+
| B. OEE            since fault start | last hour                       |
|    OEE   =   Availability   x   Performance   x   Quality             |
+-----------------------------------+----------------------------------+
| C. TRENDS                         | D. KEY SENSORS                   |
|    Reactor pressure + normal range|    v6 key sensors of the fault   |
|    Product flow                   |    + normal range                |
|    Compressor work                |    + time outside the range      |
|    Stripper steam flow            |                                  |
+-----------------------------------+----------------------------------+
| E. FAULT AND RESPONSE                                                |
|    Candidate fault [Waiting] | Severity | Rule | Bottleneck unit     |
|    LLM explanation: causes and diagnostic checks [Waiting]           |
|    Proposed operating response (for human review)                    |
+----------------------------------------------------------------------+
```

The order follows the questions a user asks: Is something wrong? How much does it affect operation? Where does it show? What should be reviewed?

**First version without model output:** the user picks a fault and a run from the testing data and the screen replays it. The known scenario is shown as "Selected scenario", not as a model prediction. Panels A (except anomaly status), B, C and D work this way today. In panel E, severity, rule, bottleneck unit and response can be shown for the selected scenario.

## 3. Indicator Definitions

| Panel | Indicator | Calculation | Source |
|-------|-----------|-------------|--------|
| A | Frozen-value flag | On when all 22 continuous sensors (xmeas_1 to xmeas_22) are constant for 10 samples | `kpi_energy.py` |
| B | Availability | Share of time with reactor pressure (xmeas_7) inside 2667.8-2736.9 kPa | `kpi_oee.py`, v6 Section 2 |
| B | Performance | Mean product flow (xmeas_17) / 22.947 m3/hr | `kpi_oee.py`, v6 Section 2 |
| B | Quality | Mean product G composition (xmeas_40) / 53.726 mol% | `kpi_oee.py`, normal mean from fault-free training data |
| B | OEE | Availability x Performance x Quality | `kpi_oee.py` |
| C | Compressor work | Last-hour mean of xmeas_20 / 341.418 kW | `energy_summary.md`, v6 Section 2 |
| C | Stripper steam flow | Last-hour mean of xmeas_19 / 232.215 kg/hr | `energy_summary.md`, v6 Section 2 |
| D | Time outside normal range | Share of time a key sensor is outside its v6 Normal Min and Max | v6 Sections 2 and 4 |

Notes:

- **Periods.** "Since fault start" begins at sample 160, the fault introduction time in the testing data. "Last hour" is the latest 20 samples, because the data has one sample every 3 minutes. **[Assumption]**
- **Fixed normal means.** `kpi_oee.py` compares each faulty run with the normal run of the same number. A dashboard has no such run, so it divides by a fixed normal mean. Section 4 shows that the results are the same.
- **Energy.** The two sensors have different units and are not added together.
- **Fault 2 composition sensors.** xmeas_24, xmeas_30 and xmeas_35 are key sensors in v6, but v6 gives no normal range for them. They cannot be shown with a range yet.
- **Wording on the screen.** Availability should carry the note "share of time with stable pressure, not uptime". The v6 range is the range seen in normal data, not an operating limit.

## 4. Data Checks [Measured]

50 runs per fault, the same runs as v6 Section 3.1.

### 4.1 OEE with fixed normal means

| Fault | OEE since fault start | Availability, first hour | Availability, last hour of the run |
|-------|----------------------:|-------------------------:|-----------------------------------:|
| 1 | 86.1% | 44.4% | 100.0% |
| 2 | 92.9% | 99.9% | 100.0% |
| 4 | 100.0% | 100.0% | 100.0% |
| 6 | 3.4% | 100.0% | 0.0% |
| 7 | 83.2% | 6.1% | 100.0% |
| 8 | 49.1% | 100.0% | 36.4% |
| 11 | 100.0% | 100.0% | 100.0% |
| 12 | 35.7% | 94.2% | 26.0% |
| 13 | 30.3% | 99.6% | 26.1% |
| 14 | 100.0% | 100.0% | 100.0% |

- The OEE column matches `quantification_summary.md` for all ten faults, so the fixed means are safe to use.
- Fault 6 still shows 100% in the first hour. OEE reacts after the fault has started, so it cannot replace the anomaly model.

### 4.2 Normal movement of the last-hour values

In normal data, 99% of the last-hour means fall in these ranges:

| Indicator | Normal movement (% of normal mean) |
|-----------|-----------------------------------:|
| Product flow (Performance) | 98.5 to 101.5 |
| Product G composition (Quality) | 98.8 to 101.2 |
| Compressor work | 98.9 to 101.1 |
| Stripper steam flow | 88.7 to 111.5 |

These ranges can be drawn as a grey band, so that a small movement is not mistaken for a problem. They describe normal data and are not alarm limits. Reactor pressure never left the v6 normal range in these normal runs.

### 4.3 Key sensors for the faults that OEE does not show

| Fault | Key sensor (v6) | Time outside the v6 normal range |
|-------|-----------------|---------------------------------:|
| 4 | xmv_10, reactor cooling valve | 99.2% |
| 11 | xmv_10, reactor cooling valve | 53.6% |
| 11 | xmeas_9, reactor temperature | 24.8% |
| 14 | xmeas_9, reactor temperature | 83.2% |
| 14 | xmeas_21, reactor cooling water outlet temperature | 78.4% |

Panel D therefore covers what panel B misses. For Fault 2 it does not: xmeas_1 stays inside its range and xmeas_4 is outside only 6.9% of the time. The clearer sign for Fault 2 is steam flow in panel C, which stays about 45% lower in the late window (`energy_summary.md`).

### 4.4 Frozen-value flag

| Data | Runs with the flag on | First sample with the flag on |
|------|----------------------:|------------------------------:|
| Normal | 0 of 50 | - |
| Fault 6 | 50 of 50 | 284 to 291 |
| Fault 12 | 8 of 50 | 436 to 916 |
| Fault 13 | 3 of 50 | 362 to 888 |

The flag did not turn on for any other fault. When it is on, the screen should show "Sensor values frozen: KPI not valid" and grey out panels B and C. v6 states that this state is abnormal, not recovery.

## 5. Display Rules

1. **No red, yellow or green levels for OEE yet.** The team has no agreed limits. The screen shows the value, the normal range and the trend only.
2. **Severity comes from v6 Section 4** and is labeled "project severity, not an official hazard rating".
3. **LLM text and operating responses stay in separate boxes.** The LLM gives causes and diagnostic checks only (v6 Section 8). The operating response comes from `operation_strategy_document.md` and is labeled "for human review".
4. **Hypotheses stay marked.** A response or bottleneck marked "(hypothesis)" in our documents keeps that mark on the screen.
5. **Model results and measured values look different,** so that a prediction is not read as a measurement.

## 6. What Is Needed From the Model [Waiting]

| Needed | Used for |
|--------|----------|
| Anomaly score per sample (fault, run, sample, score) and the threshold | Anomaly status and score trend in panel A |
| Alarm rule: how many samples above the threshold make an alarm | Anomaly status. `autoencoder.py` sets the threshold at a 5% false-positive rate per sample, which is about one false alarm per hour (1 in 20 samples) if every sample counts |
| Candidate faults with calibrated probabilities | Panel E |
| Features behind the result | LLM explanation (project overview, Section 9) |

With alarm times, the dashboard can also show the time between the first alarm and the first drop in Availability. This is the "detected before the KPI drops" item in the project overview, Section 8.

## 7. Choices to Confirm

These are industrial engineering proposals, not team decisions.

| # | Choice in this draft | Alternative |
|---|----------------------|-------------|
| 1 | "Last hour" is 20 samples | A longer period is smoother but reacts later |
| 2 | Two periods for OEE | One period only |
| 3 | The first version replays testing data | Wait for the model output |
| 4 | The Quality baseline is 53.726 mol% from fault-free training data | A value given by the chemical engineering member |
| 5 | Panels B and C are greyed out when values are frozen | Show the values with a warning |

## 8. Points Left Open for the Team

The dashboard shows both sides of these points and does not settle them (`verification_report_v6.md`, Section 7).

- **Priority basis:** severity and OEE give different orders. Fault 13 is Medium with an OEE of 30.3%, and Fault 14 is High with 100.0%.
- **Frozen values in Faults 12 and 13:** what this state means in the process.
- **Bottleneck basis:** no lasting accumulation was found, so the bottleneck unit rests on sensor instability.
- **Safe range for Availability:** v6 gives a normal range, not an operating limit.

## 9. Limitations

- The checks use 50 runs per fault and cover 10 of the 20 faults.
- OEE is a project definition, not an industry standard.
- The data contains no corrective actions, so the dashboard cannot show the effect of a response.
