# TEP Fault Operation Strategy Document
## Prepared by: Industrial Engineering
## Based on: fault_scenario_document_v6.md (Chemical Engineering)

**Scope note**: This document extends the diagnostic checks in Section 5 of the
fault scenario document from an equipment-inspection view into an operational
decision view. Severity is taken from v6 Section 4 (Project Severity), which is a
prioritization aid for this portfolio, not an official hazard rating. Persistence
is an industrial engineering reading of v6 Sections 3 and 5. The operating
responses are industrial engineering proposals; they are not v6 recommendations,
control commands, or approved plant procedures.
Cross-checked against v6: all 10 severity levels are unchanged from v4, so the
rule assignments (R1/R2/R3) are unchanged. v6 describes Fault 7 as an early
transient with residual variability, not complete recovery.

**Hypothesis label**: "(hypothesis)" marks a claim that the current data does not
confirm. "Expected" OEE impacts are industrial engineering judgments. Measured values are in
Section 3 and `quantification_summary.md`.

---

## 1. Purpose — Why This Document Exists

The fault scenario document answers: *what broke, which sensors react,
and how to inspect the equipment.* That is a **process/equipment view**.

This document adds the next step: *given the fault, how should we operate the
plant?* That is the **industrial engineering (operations) view**.

```
Chemical Engineering            Industrial Engineering   <- this document
"Cooling valve is sticking,      "So what about production?
 inspect the valve"        ->     Stop the line? Slow down?
                                 Maintenance priority?"
```

Two downstream uses:
1. Background for the LLM explanation. The LLM gives the likely cause and diagnostic
   checks only, not operating commands (v6 Section 8). The operating responses below are
   scenarios for people to review, not LLM output.
2. Provides the basis for the dashboard KPI panel (each fault's OEE impact).

---

## 2. Three Basic Operating Rules

All fault responses are classified by three rules, decided by the combination
of Severity and Persistence.

| Rule | Condition | Proposed response (for human review) | Reason |
|------|-----------|--------------------------|--------|
| **R1. Immediate stop** | Critical + runaway/safety threat | Consider line stop, review safety system status | Safety over production, even at high loss |
| **R2. Monitor only** | Early transient; mean returns to near normal and residual variability stays small | No action, monitor + log | Overreaction (needless stop) costs more |
| **R3. Slow / adjust** | Persistent but not dangerous | Slow down / rebalance load + raise maintenance priority | Full stop is excessive. Keep producing while responding |

---

## 3. OEE Linkage

OEE = Availability x Performance x Quality

Each fault is expected to degrade a different one of these three. This is the core
of the dashboard KPI panel.

| Fault character | OEE component expected to degrade | Explanation |
|-----------------|------------------------|-------------|
| Line-stop type (e.g. Fault 6) | **Availability** | Equipment stops, uptime drops |
| Slow-down type (e.g. Fault 14) | **Performance** | Runs slower than rated speed |
| Quality-loss type (e.g. Fault 1) | **Quality** | Reaction imbalance may raise defects/byproduct (hypothesis) |
| Minor/transient (e.g. Fault 7) | Almost none | Mean effect fades after the early window; residual variability remains, KPI impact expected to be small |

### Measured OEE

Computed with `kpi_oee.py` on the team testing data, using the same 50 runs and Full window
(samples 160-960) as v6 Section 3. The OEE definition is an industrial engineering design:

- Availability: share of time with reactor pressure (xmeas_7) inside the v6 normal range, 2667.8-2736.9 kPa (v6 Section 2)
- Performance: mean product flow (xmeas_17) / normal mean
- Quality: mean product G composition (xmeas_40) / normal mean

| Fault | Availability | Performance | Quality | OEE |
|-------|-------------:|------------:|--------:|----:|
| Normal | 100.0% | 100.0% | 100.0% | 100.0% |
| 1 | 86.0% | 100.0% | 100.2% | 86.1% |
| 2 | 92.9% | 100.0% | 100.0% | 92.9% |
| 4 | 100.0% | 100.0% | 100.0% | 100.0% |
| 6 | 3.4% | 98.6% | 101.4% | 3.4% |
| 7 | 83.2% | 100.0% | 100.0% | 83.2% |
| 8 | 49.1% | 100.0% | 100.0% | 49.1% |
| 11 | 100.0% | 100.0% | 100.0% | 100.0% |
| 12 | 35.7% | 100.0% | 99.9% | 35.7% |
| 13 | 30.3% | 99.9% | 100.1% | 30.3% |
| 14 | 100.0% | 100.0% | 100.0% | 100.0% |

The v6 normal range is the range seen in normal data, not an operating limit. Low Availability
therefore means unstable pressure, not stopped production.

Energy-related changes are in `energy_summary.md`.

---

## 4. Fault Operation Strategy Table (Core)

| Fault | Fault description | Affected unit | Severity | Persistence | Rule | Expected OEE impact | Proposed operation strategy (IE, for human review) |
|-------|-------------------|---------------|----------|-------------|------|------------|-------------------------|
| **6** | A feed loss, reactor pressure rises about 10% and then freezes at an abnormal value | Reactor (Feed) | Critical | Persistent | **R1** | Availability crash | **Consider immediate line stop.** Review pressure safety system status. Check the A feed line and xmv_3 before any restart. Rebuild production schedule |
| **1** | A/C feed ratio breakdown, byproduct may rise (hypothesis; product composition not yet tested) | Reactor (Feed) | High | Persistent | R3 | Quality drop (hypothesis) | **Keep producing but downgrade quality management.** Consider isolating off-spec output, raise priority on A/C ratio controller maintenance |
| **8** | A/B/C simultaneous variation, sustained oscillation | Reactor (Feed) | High | Persistent | R3 | Quality + Performance drop | **Slow-rate operation.** Compound feed problem, lower throughput until stable. Check feed supply quality, inspect mixing system |
| **12** | Separator cooling disturbance, separator temperature and pressure unstable | Separator (Cooling) | High | Persistent | R3 | Performance drop (hypothesis) | **Reduce separator load.** Prepare for downstream stripper queue buildup (hypothesis; separator level xmeas_12 stays near normal so far). Raise priority on separator cooling (xmv_11) maintenance |
| **14** | Reactor cooling valve sticking, temperature oscillation | Reactor (Cooling) | High | Persistent | R3 | Performance drop (hypothesis) | **Slow-rate operation + top maintenance priority.** Temperature control unstable (standard deviation about 13x normal, mean near normal); lower load to suppress oscillation (hypothesis). Propose the cooling valve (xmv_10) as the first inspection item |
| **2** | B composition change; early composition response that largely fades | Reactor (Feed) | Medium | Persistent (slow) | R3 | Availability 92.9%, Performance and Quality about 100% (measured) | **Continue normal operation, planned maintenance.** Not urgent. Review feed and purge composition analyzers and xmv_6 behavior at the next maintenance cycle |
| **4** | Cooling water temp rise (step), controller compensating | Reactor (Cooling) | Medium | Persistent | R3 | Minor (compensated) | **Increased monitoring + planned maintenance.** Controller is holding: xmv_10 opens about 9% wider (roughly 41% to 45% open). Add cooling tower check to planned maintenance, watch for compensation margin exhaustion |
| **11** | Cooling water temp irregular, temperature wandering | Reactor (Cooling) | Medium | Persistent | R3 | Performance small drop | **Increased monitoring.** Control still tracking but unstable. Add cooling water supply/pump check to planned maintenance |
| **13** | Reaction kinetics change; reactor pressure variability grows | Reactor (Reaction) | Medium | Persistent (worsening) | R3 | Availability first, via pressure excursions; progressive Performance drop (hypothesis) | **Plan maintenance.** Worsens over time, so review catalyst condition and feed purity and schedule catalyst replacement. Product flow (xmeas_17) stays near normal in the current data. Monitor the pressure variability trend |
| **7** | C feed pressure early spike, mean effect fades | Reactor (Feed) | Medium | **Early transient, residual variability** | **R2** | Almost none | **No action, monitor + log.** Track recurrence and residual variability. If repeated, inspect C feed regulator |

---

## 5. Strategy Summary (Grouped by Rule)

**R1 — Immediate stop (1 fault)**
- Fault 6: the only Critical. Reactor pressure rises to an abnormal frozen state -> consider line stop + review safety system status

**R2 — Monitor only (1 fault)**
- Fault 7: the only early-transient fault. Mean effect fades but residual variability remains, so monitor + log

**R3 — Slow / adjust (8 faults)**
- Quality management: Fault 1 (downgrade quality tier)
- Slow-rate operation: Fault 8, 14 (lower throughput to stabilize; for Fault 14 also top maintenance priority)
- Load rebalancing: Fault 12 (reduce separator load, hypothesis)
- Planned maintenance: Fault 2, 4, 11, 13 (not urgent, fold into maintenance cycle)

