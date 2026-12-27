# Optimization — Industrial Engineering

Operational analysis layer: translates detected faults into KPI impact and
operational decisions for the TEP anomaly-detection system.

## Contents

- `operation_strategy_document.md` — fault-by-fault operating response
  (3 rules: immediate stop / monitor / slow-down), based on fault severity
  and persistence (fault_scenario_document_v6).
- `bottleneck_analysis_document.md` — which process unit becomes the
  constraint under each fault (reactor vs separator), via Theory of Constraints.
- `kpi_oee.py` — OEE computation, redefined for a continuous process using
  sensor proxies.
- `kpi_energy.py` / `energy_summary.md` — energy KPI analysis.
- `dashboard_kpi_design.md` / `dashboard_kpi_check.py` — KPI panel design for
  the dashboard.
- `quantification_summary.md` — numerical summary of fault statistics.
- `verification_report_v6.md` — cross-check of the above against v6.
- `detection_value_analysis.md` — translates detection latency (median 33 min)
  into operational value via sensitivity analysis.

## Method notes

- OEE redefined for a continuous process: Availability = time within safe
  operating range (reactor pressure), Performance = product flow (xmeas_17)
  vs normal, Quality = product purity (xmeas_40) vs normal.
- Severity/persistence values are taken from the chemical-engineering fault
  document (v6); the operational mappings are added here.
- Where plant data is unavailable (e.g. baseline detection time), results are
  given as explicit assumptions with sensitivity analysis.
