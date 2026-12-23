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
confirm. All OEE impacts are expected effects until OEE is computed from raw data.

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
1. Feeds the LLM prompt so the AI outputs *cause + operational action*.
2. Provides the basis for the dashboard KPI panel (each fault's OEE impact).

---

## 2. Three Basic Operating Rules

All fault responses are classified by three rules, decided by the combination
of Severity and Persistence.

| Rule | Condition | Default operating policy | Reason |
|------|-----------|--------------------------|--------|
| **R1. Immediate stop** | Critical + runaway/safety threat | Stop line, engage safety systems | Safety over production. Stop even at high loss |
| **R2. Monitor only** | Early transient; mean returns to near normal and residual variability stays small | No action, monitor + log; escalate to R3 if it recurs | Overreaction (needless stop) costs more |
| **R3. Slow / adjust** | Persistent but not dangerous | Slow down / rebalance load + raise maintenance priority | Full stop is excessive. Keep producing while responding |

---

## 3. OEE Linkage

OEE = Availability x Performance x Quality

Each fault is expected to degrade a different one of these three. This is the core
of the dashboard KPI panel.

| Fault character | OEE component expected to degrade | Explanation |
|-----------------|------------------------|-------------|
| Line-stop type (e.g. Fault 6) | **Availability** | Equipment stops, uptime drops |
| Slow-down type (e.g. Fault 8) | **Performance** | Runs slower than rated speed |
| Quality-loss type (e.g. Fault 1) | **Quality** | Reaction imbalance may raise defects/byproduct (hypothesis) |
| Minor/transient (e.g. Fault 7) | Almost none | Mean effect fades after the early window; residual variability remains, KPI impact expected to be small |

---

## 4. Fault Operation Strategy Table (Core)

| Fault | Fault description | Affected unit | Severity | Persistence | Rule | Expected OEE impact | Operation strategy (IE) |
|-------|-------------------|---------------|----------|-------------|------|------------|-------------------------|
| **6** | A feed loss, reactor pressure rises about 10% and then freezes at an abnormal value | Reactor (Feed) | Critical | Persistent | **R1** | Availability crash | **Consider immediate line stop.** Engage pressure safety systems. A feed line and xmv_3 must be cleared before restart. Rebuild production schedule |
| **1** | A/C feed ratio breakdown, byproduct may rise (hypothesis; product composition not yet tested) | Reactor (Feed) | High | Persistent | R3 | Quality drop (hypothesis) | **Keep producing but downgrade quality management.** Isolate off-spec output, raise priority on A/C ratio controller maintenance |
| **8** | A/B/C simultaneous variation, sustained oscillation | Reactor (Feed) | High | Persistent | R3 | Quality + Performance drop | **Slow-rate operation.** Compound feed problem, lower throughput until stable. Check feed supply quality, inspect mixing system |
| **12** | Separator cooling disturbance, separator temperature and pressure unstable | Separator (Cooling) | High | Persistent | R3 | Performance drop (hypothesis) | **Reduce separator load.** Downstream buildup before the stripper is a hypothesis: separator level (xmeas_12) stays near normal, so watch separator pressure (xmeas_13) first. Raise priority on separator cooling (xmv_11) maintenance |
| **14** | Reactor cooling valve sticking, temperature oscillation | Reactor (Cooling) | High | Persistent | R3 | Performance drop (hypothesis) | **Top maintenance priority; slow-rate operation only if pressure or flow also becomes unstable.** Temperature standard deviation is about 13x normal, but mean temperature and reactor pressure stay near normal. That lower load would suppress the oscillation is a hypothesis. Dispatch maintenance to cooling valve (xmv_10) immediately |
| **2** | B composition change; early composition response that largely fades | Reactor (Feed) | Medium | Persistent (slow) | R3 | To be measured | **Continue normal operation, planned maintenance.** Not urgent. Review feed and purge composition analyzers and xmv_6 behavior at the next maintenance cycle |
| **4** | Cooling water temp rise (step), controller compensating | Reactor (Cooling) | Medium | Persistent | R3 | Minor (compensated) | **Increased monitoring + planned maintenance.** Controller is holding: xmv_10 opens about 9% wider (roughly 41% to 45% open). Add cooling tower check to planned maintenance, watch for compensation margin exhaustion |
| **11** | Cooling water temp irregular, temperature wandering | Reactor (Cooling) | Medium | Persistent | R3 | Performance small drop | **Increased monitoring.** Control still tracking but unstable. Add cooling water supply/pump check to planned maintenance |
| **13** | Reaction kinetics change; reactor pressure variability grows | Reactor (Reaction) | Medium | Persistent (worsening) | R3 | Availability first, via pressure excursions; progressive Performance drop (hypothesis) | **Plan maintenance.** Review catalyst condition and feed purity before deciding on replacement. Product flow (xmeas_17) stays near normal in the current data. Monitor the pressure variability trend |
| **7** | C feed pressure early spike, mean effect fades | Reactor (Feed) | Medium | **Early transient, residual variability** | **R2** | Almost none | **No action, monitor + log.** Track recurrence and residual variability. If the transient recurs or variability does not keep falling, escalate to R3 and inspect the C feed regulator |

---

## 5. Strategy Summary (Grouped by Rule)

**R1 — Immediate stop (1 fault)**
- Fault 6: the only Critical. Reactor pressure rises to an abnormal frozen state -> consider line stop + safety systems

**R2 — Monitor only (1 fault)**
- Fault 7: the only early-transient fault. Mean effect fades but residual variability remains, so monitor + log, and escalate if it recurs

**R3 — Slow / adjust (8 faults)**
- Quality management: Fault 1 (downgrade quality tier)
- Slow-rate operation: Fault 8 (lower throughput to stabilize)
- Top maintenance priority, conditional slow-down: Fault 14 (hypothesis)
- Load rebalancing: Fault 12 (reduce separator load, hypothesis)
- Planned maintenance: Fault 2, 4, 11, 13 (not urgent, fold into maintenance cycle)

