# TEP Fault Bottleneck Analysis Document
## Prepared by: Industrial Engineering
## Based on: fault_scenario_document_v6.md (Chemical Engineering)

**Scope note**: This is a document-based logical mapping of which process
unit becomes the bottleneck under each fault, derived from v6's fault
category and sensor-response descriptions. Unit level sensors were then checked on
the team testing data, with the same 50 runs and Full window (samples 160-960) as v6.
"(hypothesis)" marks a claim that the current data does not confirm.

---

## 1. What Is Bottleneck Analysis Here

The main TEP flow, with the compressor on the gas recycle loop:

```
Feed -> [Reactor] -> [Condenser] -> [Separator] -> [Stripper] -> Product
Separator gas -> [Compressor] -> Reactor (recycle)
```

Per the Theory of Constraints (TOC), overall throughput is set by the slowest
stage — the bottleneck. In normal TEP operation the design is balanced, so no
single unit is a standing bottleneck. The relevant question for this project is:
**when a fault occurs, which unit becomes the constraint?**

Identifying this matters because the operational response depends on it:
a reactor bottleneck, a separator bottleneck, and a feed constraint each call
for different load-balancing and maintenance decisions.

---

## 2. How the Bottleneck Is Identified (Sensor Basis)

Each unit has level and pressure sensors. Accumulation (rising level or
pressure that will not clear) is direct evidence that flow cannot pass to the
next stage — i.e., that unit is the constraint.

| Unit | Level Sensor | Pressure Sensor | Temperature Sensor |
|------|--------------|-----------------|--------------------|
| Reactor | xmeas_8 | xmeas_7 | xmeas_9 |
| Separator | xmeas_12 | xmeas_13 | xmeas_11 |
| Stripper | xmeas_15 | xmeas_16 | xmeas_18 |

**Note on verification**: The mapping in Section 3 is based on which unit's sensors v6
reports as disturbed. The level check gave these results (std ratio = fault / normal):

- Mean levels in the reactor, separator and stripper stay within 0.6% of normal for nine faults.
  For Fault 6 they stay within 1.2%, but its late signals are fixed values (v6 Section 3.2).
- Reactor level std ratio: Fault 12 4.7, Fault 8 3.1, Fault 13 2.8, Fault 7 2.7, Fault 1 1.8; others about 1.0 or lower.
- Separator and stripper level std ratios are 1.15 or lower for every fault.
- No lasting level buildup was found, so the mapping rests on sensor instability, not on accumulation.

---

## 3. Fault -> Bottleneck Unit Mapping (Core)

Bottleneck unit inferred from v6 Section 4 (Category) and the unit whose
sensors are reported as disturbed. 'Constraint type' describes how the unit
becomes limiting.

| Fault | Category | Bottleneck Unit | Evidence (from v6) | Constraint Type |
|-------|----------|-----------------|--------------------|-----------------|
| 1 | Feed | Reactor (input side) | xmeas_1/4/7 disturbed; A/C ratio into reactor broken | Input constraint — wrong feed mix disturbs reaction stoichiometry |
| 2 | Feed | Reactor (input side) | Early feed and purge B response (xmeas_24, xmeas_30) that largely fades; persistent late rise in purge G (xmeas_35) | Gradual input constraint (hypothesis) — composition disturbance may reduce effective capacity |
| 4 | Cooling | Reactor (potential) | xmv_10 opens about 9% wider and compensates; reactor temperature and pressure stay near normal | Potential cooling constraint — not limiting while the valve has margin (about 45% open) |
| 6 | Feed | Reactor | xmeas_1 drops to ~0, xmeas_7 rises about 10% and then freezes at an abnormal value | Hard constraint — feed loss + pressure buildup, reactor cannot pass flow |
| 7 | Feed | Reactor (input side) | Early feed pressure transient; mean effect fades | Temporary constraint — early transient, no lasting bottleneck, residual variability remains |
| 8 | Feed | Reactor (input side) | xmeas_1/4/7 all show persistent high variance; multi-component feed unstable | Fluctuating input constraint — unstable feed caps sustainable rate |
| 11 | Cooling | Reactor | xmeas_9/xmv_10 variance elevated; temperature control unstable | Cooling constraint (unstable) — irregular heat removal limits steady operation |
| 12 | Cooling | Separator | Separator temperature and pressure (xmeas_11/22/13) strongly variable; reactor temperatures stay near normal | Downstream constraint (hypothesis) — unstable separator pressure and temperature; level buildup is not observed |
| 13 | Reaction | Reactor | xmeas_7 standard deviation about 12x normal and larger in the late window; product flow (xmeas_17) stays near normal | Reaction constraint (hypothesis) — pressure instability limits steady operation; an output loss is not yet observed |
| 14 | Cooling | Reactor | xmeas_9/21 strong variance with near-zero mean effect; cooling valve sticking | Cooling constraint (hypothesis) — temperature oscillation may force reduced load; reactor pressure stays near normal |

---

## 4. Bottleneck by Location

**Reactor bottleneck (9 of 10 faults):** Fault 1, 2, 4, 6, 7, 8, 11, 13, 14
- Fault 4 is a potential constraint; Faults 2, 13 and 14 are hypotheses.
- The reactor is the most constraint-prone unit — most faults either feed into
  it (feed faults) or affect its temperature control (cooling/reaction faults).
- Operational implication: reactor is the primary unit to protect and to
  prioritize for maintenance. It is the system's dominant constraint point.

**Separator bottleneck (1 of 10 faults):** Fault 12
- The only fault whose constraint sits downstream of the reactor.
- Operational implication: reduce separator load; expect queue buildup before
  the stripper (hypothesis; separator level stays near normal so far). Reactor can
  keep running, so a full stop is unnecessary. Reactor temperature stays near normal;
  reactor pressure was checked on the team data: mean +0.96%, std ratio 11.6.

**No lasting bottleneck:** Fault 7 (counted under the reactor above)
- Early transient; the mean effect fades and residual variability remains. Monitor
  and log only.

---

## 5. Link to Operation Strategy

The bottleneck unit supports the operation strategy already defined:

| Fault | Bottleneck | Why the chosen operation response follows |
|-------|-----------|-------------------------------------------|
| 6 | Reactor (hard) | Reactor cannot pass flow + abnormal pressure rise -> consider immediate line stop (R1) |
| 12 | Separator (hypothesis) | Constraint appears downstream, reactor temperature near normal -> reduce separator load, not full stop (R3) |
| 14 | Reactor (cooling, hypothesis) | Reactor throughput limited by unstable cooling -> slow down + prioritize valve maintenance (R3) |
| 7 | None (transient) | No lasting constraint, residual variability remains -> monitor only (R2) |

This closes the loop: bottleneck analysis explains *where* the constraint is,
and the operation strategy says *what to do* about it.

---

