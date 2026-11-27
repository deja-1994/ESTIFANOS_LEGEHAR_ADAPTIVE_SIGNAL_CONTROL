# Research Continuity Log

**Project:** Transition from Fixed-Time to Adaptive Traffic Signal Control: A Coordination Framework for the Estifanos–Legehar Corridor, Addis Ababa, Ethiopia  
**Created:** 27 November 2026  
**Latest technical checkpoint represented:** 26 November 2026  
**Target thesis completion:** 31 January 2027  
**Repository:** https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL  
**Branch:** `research-continuity/2026-11-26`

> This file is the short handover index for future ChatGPT conversations and research sessions. It records evidence and open work; it is not a claim that the model or any controller has passed validation. Detailed evidence is retained in the linked project records below.

## 1. Research scope and study locations

The study corridor contains three signalised intersections:

| Study intersection | SUMO TLS ID |
|---|---|
| Legehar | `Legehar` |
| St. Joseph | `St.Joseph` |
| St. Estifanos | `St.Stephen` |

The user confirmed that SUMO TLS ID `St.Stephen` represents St. Estifanos. Preserve the exact SUMO ID in scripts and configuration.

## 2. Research sequence and experiment plan

Required controller-development sequence:

1. Fixed-Time Baseline.
2. Simple Adaptive Benchmark.
3. Movement-Level Max Pressure.
4. Corridor Coordination.
5. DQN / Reinforcement Learning.
6. Constrained LLM-Assisted Coordination.
7. Comparative Evaluation and Thesis Finalisation.

Experiments:

| ID | Experiment | Readiness at latest checkpoint |
|---|---|---|
| E1 | Fixed-Time | PARTIAL; not accepted as validated |
| E2 | Simple Adaptive | NOT READY |
| E3 | Independent local Max Pressure | NOT READY |
| E4 | Coordinated Max Pressure | NOT READY |
| E5 | Max Pressure + LLM | BLOCKED |
| E6 | Independent local DQN | BLOCKED |
| E7 | Coordinated DQN | BLOCKED |
| E8 | DQN + LLM | BLOCKED |

Do not skip model, demand, movement, or observer validation. Do not begin DQN or LLM implementation before the movement-level Max Pressure observer and corridor coordination have passed their acceptance gates.

### Planned research schedule

| Period | Planned stage |
|---|---|
| 16–31 Oct 2026 | Network geometry and setup |
| 1–15 Nov 2026 | Signals, demand and fixed-time baseline |
| 16–30 Nov 2026 | Simple adaptive benchmark |
| 1–15 Dec 2026 | Movement-level Max Pressure |
| 16–31 Dec 2026 | Corridor coordination |
| 1–20 Jan 2027 | DQN / Reinforcement Learning |
| 21–31 Jan 2027 | LLM-assisted control and thesis finalisation |

These are target dates, not evidence of completion. Update status only when supported by files, commands, and outputs.

## 3. Latest model identity: do not mix versions

The 26 November continuity checkpoint identifies the following as the current **Silence5 diagnostic candidate** on this branch:

Folder: `Silence5_OSM_Rebuild/03_Traffic_Signals/Silence5_FT90_Visual_Editor_v01`

- Network: `Silence5_FT90_working.net.xml`
- Network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`
- Visual-editor routes: `Silence5_8506_working.rou.xml`
- Route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`
- Route inventory: 8,506 vehicles, 81 distinct route sequences, departures 0.03–3,599.84 s.
- TLS programs: Legehar, St.Joseph and St.Stephen; 10 phases per TLS, 90-second cycle and zero offsets in this diagnostic copy.

**Important version discrepancy:** earlier project instructions identify the working model as Silence 4. The 26 November GitHub checkpoint identifies Silence5 as the latest candidate. Do not assume Silence4 and Silence5 are interchangeable. Before running or editing anything, confirm the exact local network path and SHA-256 with the user. Do not reuse mappings from another network snapshot.

**Status:** Silence5 FT90 is a visual/diagnostic copy, not an accepted or calibrated fixed-time baseline. A 90-second cycle alone does not establish a valid baseline.

## 4. Demand identity and provenance

Two route files must remain distinct:

1. Visual-editor candidate: `Silence5_8506_working.rou.xml`, SHA-256 `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.
2. InitV2 reconciled demand: `demand_reconciled.rou.xml`, SHA-256 `fa8f64a99338b1f136d4a2524029bdbe170bceead7686ceb3297636d8772848f`.

A prior comparison reported 957 route-sequence differences among 8,506 vehicles while vehicle IDs and departure times matched. Select and record one exact network/route pair for each test. Do not silently substitute one demand file for the other.

Distinguish field-observed counts, estimated flows, and synthetic/simulated demand in all analysis. The previously discussed 117 veh/h Legehar–St. Joseph flow is an estimate, not an observed count. Synthetic warm-up trips are assumptions, not field observations.

## 5. Static connection-audit evidence (26 November 2026)

The original uploaded connection-audit archive targeted a different network hash: `eff48259e6cfcff92458abbaf28857a60c952f6d4710767e3b2fecba3ec85376`. Its original CSV mappings must not be reused for the current Silence5 network. The audit script was rerun against the network identified above.

Reported static inventory:
- 172 edge elements (60 external, 112 internal)
- 68 junctions
- 393 connection records
- 3 TLS programs
- Zero structural mapping-count errors

| TLS | Incoming lanes | Lane connections | Controlled | Uncontrolled | Partial groups | TLS links | Phases | Cycle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Legehar | 15 | 23 | 16 | 7 | 0 | 16 | 10 | 90 s |
| St.Joseph | 13 | 20 | 16 | 4 | 0 | 16 | 10 | 90 s |
| St.Stephen | 16 | 20 | 17 | 3 | 1 | 17 | 10 | 90 s |

### Unresolved signal compatibility finding

The static audit flagged St.Joseph phase index 7 (6 seconds), state `rrrrrrrGGrrrrrGG`, as a protected-green conflict between:
- TLS link 7: Gotera-Incoming lane 1 → Legehar-Outgoing lane 2.
- TLS link 14: Ghion-Incoming lane 1 → St.Joseph-Outgoing lane 2.

No signal change was approved or applied in that checkpoint. Recheck the exact current network, link mapping, loaded SUMO phase, junction conflict logic and clearance sequence before proposing a correction. Yellow-green foe overlaps are clearance-review flags; they do not, by themselves, prove unsafe runtime behaviour.

**Audit limitation:** this is static XML analysis. It did not establish runtime loading, route intentions, turning proportions, terminal-link behaviour, vehicle-to-movement assignment, or live queue reconciliation.

## 6. Configuration and runtime validation status

The Silence5 visual-editor `Silence5_FT90_Visual.sumocfg` references network and route files but does not explicitly specify begin/end time, step length, additional files, or output files. The PowerShell launcher prints “Opening 0–5400s”; that text does not establish the effective SUMO simulation horizon.

The 26 November checkpoint marked SUMO 1.27.1 runtime load as **NOT RUN in that sync**. Resolve the intended horizon and verify effective runtime settings on the Windows machine before treating a run as reproducible.

An InitV2 initialization pilot was described with warm-up durations 0/15/30/45 minutes, seeds 42–45, 60-minute measurement and 30-minute clearance. Synthetic warm-up traffic is assumed. Earlier review reported no teleports in W15/W30 across four seeds and one teleport-affected run each for W0/W45. This is pilot evidence only, not proof of equivalence or final baseline acceptance.

## 7. Immediate next action

Continue from the latest evidence, but first confirm which local model the user intends to execute (Silence4 or the Silence5 candidate recorded above).

For the Silence5 checkpoint, the next sequence is:

1. Confirm the intended simulation horizon; do not infer it from launcher text.
2. Preserve the original files. If needed, create a separately named/versioned SUMO configuration.
3. Verify the installed SUMO 1.27.1 executable and run a controlled runtime smoke test using the exact network and explicitly selected route file.
4. Record the command, configuration, SUMO version, seed, begin/end/step length, warnings, teleports, collisions, departures, arrivals and unfinished vehicles.
5. Verify St.Joseph phase index 7 and TLS link indices in the loaded model without changing signal logic.
6. Rerun route connectivity and lane-level movement mapping against the exact selected network/route pair.
7. Develop or continue a **read-only movement-level Max Pressure observer** only after the inputs and mappings are verified.

If the user instead confirms Silence4 as the active model, request the current Silence4 network, route/configuration files and latest audit output. Do not apply Silence5 audit mappings to Silence4.

## 8. Movement-level Max Pressure observer acceptance gate

Use Varaiya (2013), *Max Pressure Control of a Network of Signalized Intersections*, as the theoretical foundation. The observer must demonstrate:

1. Actual SUMO lane-to-lane connections define incoming/outgoing movements.
2. Vehicle route intentions identify the next movement.
3. Each vehicle is assigned to no more than one movement queue at an observation instant.
4. Controlled and uncontrolled movements are identified separately.
5. Downstream links and terminal-link handling are explicit and correct.
6. Turning proportions are calculated from the selected demand and reported with their denominator and coverage.
7. TLS linkIndex values are reconciled with actual SUMO connections and signal states.
8. Observer queue counts reconcile against live SUMO vehicle IDs, lanes and routes.
9. Saturation-flow weights are supported by defensible data or explicitly left uncalibrated.

Do not treat a simplified upstream queue minus downstream queue expression as sufficient proof of canonical Max Pressure. Start with an observer, not a controller.

## 9. Corridor coordination and evaluation

Corridor coordination must explicitly model interactions among Legehar, St. Joseph and St. Estifanos, including downstream spillback, shared links, progression and queue transfer. Compare controllers under identical network, demand, simulation horizon, seeds and measurement definitions.

Planned evaluation measures include travel time, waiting time, time loss, queues, throughput, arrivals, departures, remaining vehicles and relevant safety-related indicators. Do not attribute safety effects without evidence.

LLM-assisted decisions must remain constrained by deterministic signal-safety rules. No LLM may bypass legal signal stages, conflict constraints, intergreen/clearance rules or controller feasibility checks.

## 10. Environment and preservation rules

- OS: Windows 11.
- SUMO / SUMO-GUI / NetEdit: 1.27.1.
- Python, TraCI and PyCharm.
- Earlier project instruction recorded the Python executable as `.venv\\Scripts\\python.exe`; verify the active environment before execution.
- Preserve original network, demand, configuration and result files.
- Do not overwrite files or make signal changes without an explicit, versioned decision.
- Never invent field data, audit outputs, simulation results or references.
- Report PASS, PARTIAL, OPEN or NOT RUN accurately; a successful GUI load is not baseline validation.
- Inspect current files and hashes before relying on any prior mapping.

## 11. Git and documentation handover

This log is being created on `research-continuity/2026-11-26`, the branch containing the 26 November continuity checkpoint. The default `master` branch is intentionally left unchanged by this update.

Use these detailed records as supporting documents:
- `00_Project_Management/MASTER_RESEARCH_STATE.md`
- `00_Project_Management/NEXT_ACTION.md`
- `00_Project_Management/TECHNICAL_DECISION_LOG.md`
- `00_Project_Management/VALIDATION_STATUS.md`
- `00_Project_Management/FILE_VERSION_REGISTER.csv`
- `Silence5_OSM_Rebuild/06_Validation/Current_Network_Static_Connection_Audit_2026-11-26.md`
- `chat_backups/2026-11-26_PROJECT_HANDOVER.md`

At the start of a new ChatGPT conversation, ask it to read this file and the latest validation/audit records, inspect the current files, and continue from the first unresolved task. Do not treat this log as a substitute for the actual network, demand, audit CSVs or runtime outputs.

---

**Research principle:** Validated models → Reliable comparisons → Credible results → Practical contribution.
