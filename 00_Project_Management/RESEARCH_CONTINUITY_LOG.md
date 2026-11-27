# Research Continuity Log

**Project:** Transition from Fixed-Time to Adaptive Traffic Signal Control: A Coordination Framework for the Estifanos–Legehar Corridor, Addis Ababa, Ethiopia  
**Created:** 27 November 2026  
**Latest technical checkpoint represented:** 27 November 2026  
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


## Addendum — 27 November 2026

### A. Silence5 runtime TLS startup audit

A later user-supplied Windows PowerShell record (26 November 2026, after the static-audit checkpoint) documents a SUMO 1.27.1 / TraCI startup-time audit against the exact Silence5 visual-editor pair:

- Network: `Silence5_FT90_working.net.xml`
- Network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`
- Routes: `Silence5_8506_working.rou.xml`
- Route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`
- SUMO started through TraCI using the visual-editor config and `--end 1`.
- Runtime TLS IDs returned: `Legehar`, `St.Joseph`, `St.Stephen`.
- Controlled-link groups returned: Legehar 16, St.Joseph 16, St.Stephen 17; all matched the expected counts.
- All three TLS programs returned 10 phases and 90-second cycles.
- The audit checked phase-state string length against controlled-link group count and ended with: `PASSED: Runtime TLS mapping matches expected counts.`

**Status interpretation:** PASS for SUMO startup/TraCI access and the tested controlled-link-count / phase-state-length assertions on this exact Silence5 network-route pair. This is not a full simulation validation. The captured script starts SUMO with `--end 1` and queries TLS objects; it does not demonstrate a multi-step traffic run, vehicle departures/arrivals, route connectivity, movement intention, queue reconciliation, phase-conflict safety, or the intended 5,400-second horizon.

The St.Joseph phase-7 finding remains OPEN. The runtime listing shows the phase and link mapping, but the script does not evaluate the junction foe matrix or establish whether the apparent protected-green overlap is operationally conflicting. No signal edit is authorised by this result.

This runtime audit is for Silence5 only. It must not be transferred to Silence4.

### B. Repository branch state

A current GitHub check found `f2f769e580462af7a28eeb18a6cb5f18d374747c` (`all`, 26 November 2026) as the latest repository commit. The default branch reflects this commit's changes, including deletion of 91 tracked paths and modifications to the `Silence` model/output files. A previously supplied local Git status showed this commit as one commit ahead of `origin/master`; the later GitHub state now exposes it as the latest repository commit.

The continuity branch contains the Silence5 checkpoint and this continuity log. Comparing master `f2f769e580462af7a28eeb18a6cb5f18d374747c` with continuity head `d6031b88b38c51d5956007f42bbd49afa51919eb` showed divergence from common ancestor `f1885072c74560f8eee28ebf953bb03a708b110c`: at the time of comparison, the continuity branch was two commits ahead and one behind master. Do not merge, rebase, force-push, or cherry-pick automatically. Review the 91-path cleanup and decide which local working files must be retained before reconciling branches.

### C. Active model remains to be confirmed

The project-level working-model instruction identifies Silence4, while the 26 November continuity package and runtime TLS startup audit identify a Silence5 diagnostic candidate. Both are present in the broader local project context. They are not interchangeable. Before any new audit, observer execution, or file modification, identify the active network by its local path and SHA-256 and select the matching route/configuration pair.

### D. Updated next action

1. Confirm whether the active study model is Silence4 or Silence5.
2. For the selected exact model, inspect the current network, route and configuration files and compute their hashes.
3. If Silence5 is selected, resolve the missing explicit simulation horizon in `Silence5_FT90_Visual.sumocfg`; preserve the original and create a versioned run configuration.
4. Run a multi-step SUMO 1.27.1 smoke test with explicit begin/end/step/seed and outputs; record warnings, teleports, collisions, departures, arrivals and unfinished vehicles.
5. Recheck St.Joseph phase 7 against the loaded TLS links and junction conflict matrix without changing signal logic.
6. Continue the route-intention, movement assignment, downstream/terminal-link and live-queue reconciliation needed for the read-only movement-level Max Pressure observer.

The Max Pressure observer and corridor-coordination gates remain prerequisites for DQN and LLM work.


### E. Independent static-only run of Silence5 observer v0.1 — 27 November 2026

The user-uploaded observer script and README were preserved on this continuity branch under:

`Silence5_OSM_Rebuild/05_MaxPressure_Observer/Silence5_MovementLevel_Observer_v01/`

The script was syntax-compiled and executed in `--static-only` mode using temporary copies of the exact Silence5 network, route and configuration files. Original uploads were not modified.

Static result:
- 8,506 route vehicles; 81 distinct route sequences.
- 60 external edges; 95 external edge-to-edge movement groups across the network.
- Study movement groups: Legehar 15, St.Joseph 11, St.Stephen 11.
- Study queue groups: Legehar 15, St.Joseph 11, St.Stephen 15.
- 35,819 route-transition occurrences; 35,819 mapped; zero unmatched.
- 8,506 route-terminal occurrences.
- 37 study movement-mapping rows, 41 movement-queue rows and 41 downstream-movement rows.
- Route-turn proportions plus terminal shares sum to 1.0 for every source edge with route departures; zero consistency failures.
- No route-final edge terminates on an edge whose downstream node is one of the three study TLS junctions.
- One protected-green conflict record.

The exact input hashes are unchanged from Sections 3–4. The independent static report is stored at:
`Silence5_OSM_Rebuild/05_MaxPressure_Observer/Silence5_MovementLevel_Observer_v01/STATIC_AUDIT_REPORT_2026-11-27.md`.

**Interpretation:** static mapping partial pass only. No SUMO process was started in this static-only execution. The full TraCI observer run, dynamic movement queues and queue reconciliation remain NOT RUN.

### F. More precise St.Joseph phase-7 finding

The observer's static phase-conflict report groups parallel TLS links by junction request index:
- St.Joseph phase 7, 6 s, state `rrrrrrrGGrrrrrGG`.
- Request index 9: TLS links 7 and 8; Gotera-Incoming lanes 1 and 2 → Legehar-Outgoing lanes 2 and 3.
- Request index 17: TLS links 14 and 15; Ghion-Incoming lanes 1 and 2 → St.Joseph-Outgoing lanes 2 and 3.
- Both request directions are marked as foes in the network request matrix.

This remains an unresolved static protected-green conflict flag. It is not evidence of an observed collision or unsafe runtime event. No signal change has been made.

### G. Uploaded 188 s / 140 s timing and GEH workbook — separate candidate

The uploaded `Fixed_Time_Signal_Timings_and_GEH_Validation.xlsx` contains:
- Signal timing totals of 188 s for the original plan and 140 s for the optimized plan at Saint Estifanos, Saint Joseph and Legehar.
- 48 movement-level GEH rows. Recalculation of the standard GEH statistic matched the stored values to rounding; maximum stored GEH was 0.90 and all 48 rows were below 5.

However, the workbook does not identify the exact network/route SHA-256, count date/window, simulation run provenance, or whether the simulated volumes were independently produced from a separate calibrated model. Its 188 s / 140 s plans do not match the Silence5 FT90 network's 90 s cycle. Treat it as a separate timing/validation candidate until its model snapshot and data provenance are established. Do not use it as evidence that Silence5 FT90 is calibrated or validated.

### H. Current observer code-review limitations

Silence5 observer v0.1 is preserved unchanged. Before accepting its dynamic output:
1. Add an explicit seed argument and record the seed.
2. Add the 49/49 exact runtime controlled-link lane-tuple comparison to the script's own runtime pre-check. The 26 November runtime output was independently compared with the exact network XML and all 49 groups matched, but v0.1 itself currently checks only counts and phase-state widths.
3. Treat the current phase-conflict checker as a protected-`G` review only; it is not a complete permissive-`g` or intergreen safety audit.
4. Run the full TraCI observer on Windows SUMO 1.27.1 and inspect live queue reconciliation, unmatched events, lane compatibility, teleports, arrivals, departures and remaining vehicles.

The active study model is still not confirmed: project-level instructions identify Silence4, while the current uploaded observer and runtime evidence are Silence5. Confirm the active model before applying any mappings or starting a full observer run.


### I. Silence5 observer v0.2 prepared and statically verified — 27 November 2026

A new versioned candidate was created without overwriting v0.1:

`Silence5_OSM_Rebuild/05_MaxPressure_Observer/Silence5_MovementLevel_Observer_v02/`

Changes in v0.2:
- Explicit `--seed` argument, default 42, recorded in the run summary.
- Static check that each TLS XML linkIndex set is contiguous and matches expected link-group counts.
- Static check that all TLS phase-state widths match the expected link-group count.
- Runtime comparison of every `getControlledLinks()` group against the exact XML incoming-lane, outgoing-lane and `via`-lane tuple for that linkIndex.
- Check that the active runtime program exists among the loaded program logics.

Verification performed:
- Python syntax compilation: PASS.
- CLI help / seed argument: PASS.
- Static-only execution against the exact Silence5 hashes: PASS.
- Static mapping results unchanged: 35,819/35,819 route transitions mapped, zero unmatched, one St.Joseph phase-7 protected-green conflict.
- The v0.2 expected-link mapping helper was compared with the user's recorded SUMO/TraCI output: 49/49 link groups matched, zero mismatches.

**Important limitation:** the 49/49 comparison uses the user's recorded runtime listing; v0.2 has not yet been run live against TraCI on Windows. The full dynamic observer and queue reconciliation remain NOT RUN. The v0.2 static-only run does not prove the runtime pre-check or dynamic queue accounting passes on the Windows SUMO installation.

Use v0.2 for the next Silence5 full observer test only if Silence5 is confirmed as the active study model. Preserve v0.1 unchanged.


### J. v0.2 queue semantics and migrated-workspace review — 27 November 2026

A source-level technical review of `Silence5_MovementLevel_MP_Observer_v02.py` has been committed at:

`00_Project_Management/OBSERVER_V02_TECHNICAL_REVIEW_2026-11-27.md`

Key conclusions:

- v0.2 static mapping is PASS: 8,506 routes, 81 route sequences, 35,819/35,819 route transitions mapped, zero unmatched, and 49/49 expected TLS controlled-link tuples matched against the user's recorded runtime listing.
- The v0.2 live TraCI pre-check and full dynamic observer run remain NOT RUN.
- The static XML contains 15 Legehar, 11 St.Joseph and 11 St.Stephen edge-to-edge movement groups. The queue groups are 15, 11 and 15 respectively.
- Many controlled movement groups have incoming lanes that do not connect to that particular outgoing movement. This is expected in turn-specific lane layouts and is not, by itself, a network defect.
- However, v0.2 currently counts every halting route-intent vehicle in the movement queue and movement weight, including vehicles whose current lane has no legal connection for that movement. It records lane-incompatible halting vehicles but does not exclude them. This leaves the distinction between route-intent queue and lane-serviceable queue OPEN. Do not accept the calculated weights as canonical movement pressures until the queue definition is justified and applied consistently to upstream and downstream terms.
- The static conflict checker remains limited to protected `G` indications. Permissive `g`, yellow clearance and intergreen safety review remain OPEN.
- The v0.2 script's default `MODEL_DIR` points to the original source folder and its default `OUTPUT_ROOT` points to a v0.1 output folder. For the migrated workspace, explicitly set `EL_MODEL_DIR` and `EL_OBSERVER_OUTPUT_ROOT` as shown in the technical review.

### K. Local file-copy and Git branch identity

The user's 26 November PowerShell hash comparison identified the migrated fixed-time copy as the Silence5 pair expected by v0.2:

`C:\Users\Administrator\PyCharmMiscProject\EL_Research\03_Fixed_Time_Baseline\Silence5_FT90_Visual_Editor_v01`

- Network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.

The separate local copy under `EL_Research\Silence5_OSM_Rebuild\03_Traffic_Signals\Silence5_FT90_Visual_Editor_v01` had different network and route hashes (prefixes `9D671F...` and `9A9EC2...`). Do not run the v0.2 observer against that copy. Recompute full hashes before execution.

The migration rules place the legacy `Silence 4\` material under `archive\Silence4\` and the Silence5 visual-editor model under `03_Fixed_Time_Baseline\`. This is evidence that Silence5 is the current working candidate after reorganisation, but the exact local path and hashes must still be checked at execution.

A GitHub branch comparison returned status `diverged`, with the continuity branch diverged from master (one commit behind at the last comparison) from common ancestor; its ahead count changes as documentation commits are added `f1885072c74560f8eee28ebf953bb03a708b110c`. The remote branch search currently finds `research-continuity/2026-11-26`; the local branch name `research/reorganized-2026-11-26` shown in the supplied terminal record was not found as a remote branch. Do not assume the reorganized local branch is published, and do not merge/rebase/force-push automatically.

### L. Updated immediate next action

1. Treat the migrated Silence5 FT90 copy as the current candidate, subject to a fresh local SHA-256 check.
2. Confirm that the v0.2 script exists in the active checkout. The migration rules shown in the supplied terminal record did not explicitly copy the Silence5 Max-Pressure observer folder.
3. Set `EL_MODEL_DIR` to the migrated fixed-time model folder, `SUMO_HOME` to the verified SUMO 1.27.1 installation, and `EL_OBSERVER_OUTPUT_ROOT` to a v0.2-specific output directory.
4. Run the v0.2 read-only dynamic observer with an explicit seed only after script path and hashes match. Its CLI sets a 1-second step and 7,200-second ceiling.
5. Review the run summary, edge reconciliation, lane-incompatible halting counts, route assignment, teleports, arrivals, departures and remaining vehicles.
6. Decide and document whether movement pressure uses route-intent queues or lane-serviceable queues; preserve both diagnostics. If code changes are required, create v0.3 and preserve v0.1/v0.2 unchanged.
7. Complete the permissive-`g` and intergreen review before any signal-stage selection or controller implementation.

The Max-Pressure observer remains a read-only research gate. DQN and LLM implementation remain blocked until movement-level observer validation and corridor coordination are complete.


### M. Independent review of v0.2 queue semantics and acceptance logic — 27 November 2026

A further source-level review compared the v0.2 implementation with Varaiya (2013) and SUMO's official TraCI definition of halting vehicles.

- v0.2 uses vehicles with speed <0.1 m/s for both upstream and downstream terms. SUMO defines this as a halting-vehicle count. Varaiya's (x(l,m)) is a movement-specific point-queue state; the paper does not define it as a halting-only count. The current output is therefore a halting-queue proxy weight, not validated canonical Varaiya movement weight.
- The script also reports total route-intent vehicles but does not use them in its movement weight. Total route-intent count is a candidate queue approximation, not automatically accepted; lane serviceability and lane-incompatible vehicles remain open.
- Current dynamic reconciliation compares aggregate counts by incoming edge. It does not compare exact lane vehicle-ID sets against assigned movement IDs, so count equality alone cannot prove correct one-to-one movement assignment.
- The final console success condition omits sampled unmatched study vehicle events, sampled unmatched network vehicle events and sampled terminal-study vehicle events. Inspect all these counters in `run_summary.json`; do not rely on the final RESULT line for acceptance.
- The runtime TLS pre-check verifies active program presence and phase-state width but does not compare the full loaded phase sequence/durations against XML or record current phase/state at each sample.

**Decision:** preserve v0.1 and v0.2 unchanged. v0.2 may be used diagnostically after exact local path/hash checks, but its movement weights are not accepted as canonical Max-Pressure evidence. A future v0.3 should expose parallel route-intent and halting queue definitions, separate lane-serviceable and lane-incompatible vehicles, add lane-level vehicle-ID reconciliation, tighten the runtime acceptance gate, and compare loaded TLS program details exactly.

Supporting technical review: `00_Project_Management/OBSERVER_V02_TECHNICAL_REVIEW_2026-11-27.md`.

References:
- Varaiya, P. (2013). Max pressure control of a network of signalized intersections. *Transportation Research Part C: Emerging Technologies, 36*, 177–195. https://doi.org/10.1016/j.trc.2013.08.014
- Eclipse SUMO. (n.d.). *Lane value retrieval*. https://sumo.dlr.de/docs/TraCI/Lane_Value_Retrieval.html


### N. 27 November PowerShell preflight result and fixed-time baseline gate

The user supplied the local PowerShell output for the attempted Silence5 migrated-workspace preflight.

- Network SHA-256 matched the registered candidate: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Visual-editor route SHA-256 matched the registered route: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.
- Local SUMO config SHA-256 was `d991f62bec8049493593d83b18c54168ac6acce6e7498f8105fbe6036a06aad9`, which differs from the registered source config hash `333c952bb697b558e9e5bb50cf5888d2f03c938cab70c00af4d65b3d78263fb`. The local config content and effective settings must be inspected.
- The v0.2 observer file was absent at the expected local path. Python returned `can't open file`; the static-only observer did not run.
- Python 3.14.0 and SUMO 1.27.1 were detected. This does not establish TraCI compatibility or a successful observer run.
- The user continued entering commands after the missing-file exception. The later manually printed "Preflight checks passed" message is not evidence of a passed preflight.

**No new static-only or dynamic observer evidence was produced by this PowerShell session.**

#### Fixed-time baseline and corridor interpretation

E1 remains **PARTIAL / NOT ACCEPTED AS VALIDATED**.

The current Silence5 FT90 network contains the three study TLS programs (Legehar, St.Joseph, St.Stephen), each with ten static phases, a 90-second cycle and zero offset. This supports describing it as a three-intersection corridor network. It does not support describing it as a validated coordinated fixed-time corridor plan. Equal cycles and zero offsets do not demonstrate progression; the St.Joseph phase-7 protected-green foe conflict remains unresolved. No accepted full-horizon fixed-time performance run has been established in the current evidence.

The 188 s / 140 s timing and GEH workbook remains a separate candidate because its network/route identity and field/simulation provenance are not established and its cycle lengths differ from the FT90 network.

Next work must prioritise inspection of the local config, confirmation of the demand source, explicit run horizon and measurement windows, signal conflict/clearance review, and a reproducible full E1 run. Do not proceed to adaptive-controller comparison until E1 acceptance criteria are met.


### O. Legehar route coverage and downstream-link audit — 27 November 2026

The user executed the read-only audit_legehar_routes_downstream_v01.py in Windows PowerShell against the exact Silence5 FT90 pair in Silence5_OSM_Rebuild/03_Traffic_Signals/Silence5_FT90_Visual_Editor_v01.

Input identity:
- Network: Silence5_FT90_working.net.xml; SHA-256 b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f.
- Routes: Silence5_8506_working.rou.xml; SHA-256 45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba.

Both hashes matched the script's expected values. The script reported that source files were not modified.

#### O.1 Static route and movement audit

- 4 incoming edges and 4 outgoing edges at Legehar.
- 23 lane-level connections: 16 controlled and 7 uncontrolled.
- 8,506 vehicle route elements; 0 unresolved vehicle routes.
- 15 edge-to-edge movement groups; all 15 have route demand.
- 0 unmapped route movement pairs.
- Sum of route_vehicle_count across movement groups: 4,174. This is a movement-group sum, not yet a proven globally unique count of vehicles passing Legehar. Cross-group ID uniqueness and repeated intersection traversals remain OPEN.

Route-derived approach assignment totals and shares:
- Bherawi: 1,299 (31.12%).
- Cherkos: 749 (17.94%).
- Mexico: 1,260 (30.19%).
- Stadium: 866 (20.75%).

Within-approach route-derived movement proportions (SUMO connection dir classifications):
- Bherawi: straight 25.33%, left 55.43%, right 17.40%, U-turn 1.85%.
- Cherkos: straight 71.03%, left 22.16%, right 4.27%, U-turn 2.54%.
- Mexico: straight 75.63%, left 16.19%, right 5.48%, U-turn 2.70%.
- Stadium: straight 51.27%, left 42.61%, right 0.00%, U-turn 6.12%.

These are simulated route-derived proportions, not field-observed turning proportions. SUMO dir labels do not establish the physical or legal permissibility of a turn in the real intersection.

#### O.2 Full downstream connection findings from network XML

The v01 downstream CSV was checked against the exact network XML. Its one-level look-ahead is insufficient for corridor analysis.

- Bherawi-Outgoing has three lane connections to E11. E11 has three lanes of 142.83 m and no further external-edge connection in this network.
- Cherkos-Outgoing has three lanes of 113.62 m and no outgoing external-edge connection represented.
- Mexico-Outgoing has three lanes of 273.97 m and no outgoing external-edge connection represented.
- Stadium-Outgoing has three lanes of 94.77 m. It connects straight to 1176305611#0 on all three lanes and has a left branch from lane 2 to E12 lane 1.
- 1176305611#0 has three lanes of 84.89 m. It connects straight to Legehar-Incoming on lanes 0, 1 and 2 and has a left branch to -163598660#1.
- Legehar-Incoming has three lanes of 400.33 m. Its straight connections to St.Joseph-Outgoing lanes 0, 1 and 2 are controlled by TLS St.Joseph, link indices 9, 10 and 11 respectively.
- E12 has two lanes of 255.05 m and no further external-edge connection represented.

The main straight continuation from Legehar's Stadium-Outgoing approach reaches the next controlled junction, St.Joseph, through:
Stadium-Outgoing → 1176305611#0 → Legehar-Incoming → St.Joseph-Outgoing.

This is direct network-XML evidence of a movement-specific Legehar-to-St.Joseph corridor connection.

The blank downstream_TLS field for 1176305611#0 in the v01 CSV is a limitation of the one-level look-ahead. It is not evidence that no downstream signal exists. The v01 route_destination_vehicles field counts routes by global final route edge and is not conditioned on the specific Legehar outgoing path; do not use it as a Legehar-specific flow count. Repeated Bherawi and Stadium rows are lane-level records, not distinct road links.

"Terminal" here means terminal in the current network representation only; it does not prove physical termination in the real world. Downstream queue/storage treatment must be explicitly validated and must not be set to zero solely because an edge has no continuation in the current network.

#### O.3 Status and next action

PASS: exact input hash checks; Legehar approach identification; 23 lane-level connections; 16 controlled and 7 uncontrolled connections; 15/15 movement groups with route demand; zero unresolved vehicle routes; zero unmapped Legehar route pairs.

OPEN: global unique vehicle IDs across movement groups; repeated Legehar traversals; route-conditioned downstream path counts; full downstream graph trace to next TLS or terminal network boundary; St.Joseph phase validation for links 9–11; dynamic queue observation and vehicle-ID reconciliation; terminal-link queue/storage treatment; real-world validation of uncontrolled right turns and U-turns.

Next task: prepare a versioned read-only downstream and route audit v02. It must trace lane-level paths to the first downstream TLS, terminal network edge, loop or depth limit; identify St.Joseph links 9–11; calculate route-conditioned path counts; distinguish globally unique vehicles from movement-transition occurrences; and preserve v01 unchanged. Then validate St.Joseph links 9–11 against its phase program before continuing the passive movement-level Max Pressure observer.

No controller was developed or run. DQN and LLM remain blocked pending observer validation and corridor coordination.

Supporting conversation checkpoint: chat_backups/2026-11-27_LEGEHAR_ROUTE_DOWNSTREAM_AUDIT_v01.md.

#### O.4 Windows PowerShell session preservation

The user requested that research continuity and Windows PowerShell sessions be preserved. A PowerShell transcript captures terminal commands and output only from the time Start-Transcript is invoked; it does not capture the ChatGPT conversation or recover prior terminal commands.

Recommended session transcript directory:
00_Project_Management/PowerShell_Transcripts

Use a timestamped, no-overwrite transcript file and call Stop-Transcript at session end. Keep the ChatGPT continuity checkpoint, PowerShell transcript, scripts, inputs, and audit CSVs as separate evidence artifacts.


### P. Legehar downstream audit v02 prepared — 27 November 2026

After reviewing the user's v01 output CSVs and the exact Silence5 FT90 network XML, a new read-only script, audit_legehar_routes_downstream_v02.py, was generated and Python syntax compilation passed.

The script has NOT been executed against the user's Windows files. Its intended placement is alongside the exact Silence5 FT90 network and route files in the active visual-editor folder. It writes only to a new folder:
01_Audit_Outputs/Legehar_RouteDownstream_v02
and stops if that output folder already exists.

The v02 script is designed to:
1. Recheck exact network and route hashes.
2. Trace lane-level downstream paths through successive external edges to the first downstream TLS, network-terminal lane, loop or depth limit.
3. Distinguish movement-transition occurrences from globally unique vehicle IDs.
4. Identify vehicles with multiple Legehar transitions.
5. Calculate route-derived within-approach proportions from transition occurrences.
6. Compute route-conditioned downstream outcomes, rather than interpreting global final-edge counts as Legehar-specific.
7. Export separate movement coverage, lane-path trace, route downstream outcomes, vehicle traversal, and unmapped-pair CSVs.
8. Preserve v01 and all input files.

Windows execution and all v02 results remain NOT RUN until the user runs the script and supplies the resulting summary and CSVs.

The PowerShell session-transcript helper was also added to this continuity branch:
00_Project_Management/Start_Research_Session_Transcript.ps1

It creates timestamped, no-overwrite PowerShell transcripts under:
00_Project_Management/PowerShell_Transcripts

A PowerShell transcript captures commands and console output from the time it starts; it does not capture or export the ChatGPT conversation. The structured conversation checkpoint is preserved separately at:
chat_backups/2026-11-27_LEGEHAR_ROUTE_DOWNSTREAM_AUDIT_v01.md

No changes were made to master. No network, route, TLS or controller files were modified.

### P. v02 execution attempt and Git fetch failure — 27 November 2026

The user supplied a PyCharm screenshot and Windows PowerShell output after the v02 downstream audit script was prepared.

#### P.1 Git retrieval

The local git fetch failed with: fatal: unable to access ... Recv failure: Connection was reset.
This is evidence of a connection reset during this fetch attempt. It does not establish an authentication failure or repository corruption.
The subsequent retrieval loop found three target continuity files already present and skipped them via Test-Path. No local files were overwritten, but because fetch failed, these files were not refreshed or verified against the latest remote branch.

#### P.2 Transcript status

The PowerShell helper successfully created 00_Project_Management/PowerShell_Transcripts/TrafficSignalResearch_20261127_192147.txt.
However, Stop-Transcript was run before the v02 execution attempt. Therefore, this transcript did not capture the later missing-script error or compression error. Future transcripts must remain active through the entire execution and verification sequence.

#### P.3 v02 execution status

The user attempted to run audit_legehar_routes_downstream_v02.py from the Silence5 visual-editor folder. Python returned [Errno 2] No such file or directory.
The PyCharm screenshot shows v01 and its output folder, but not v02. The assistant had supplied v02 as a separate downloadable file but omitted it from the Git retrieval block. This was an installation-instruction omission.
The script did not execute. The v02 output directory was not created. The subsequent Compress-Archive failure is a direct consequence of the missing output directory, not a separate audit failure.
No evidence indicates that network, route, configuration or v01 audit files were modified. v01 remains the latest available Legehar route/downstream audit evidence. No v02 results have been produced.

#### P.4 Next action

Download audit_legehar_routes_downstream_v02.py and place it alongside the exact Silence5 network and route files in Silence5_OSM_Rebuild/03_Traffic_Signals/Silence5_FT90_Visual_Editor_v01.
Verify the script exists and recheck both input SHA-256 hashes before execution. Run v02, inspect all outputs, and compress the output folder only after successful creation. Preserve v01.
The v02 script passed syntax compilation in the assistant environment but remains NOT RUN on the user's Windows model.

The next research sequence remains: Legehar downstream audit v02 → St.Joseph TLS link 9–11 validation → dynamic movement queue and vehicle-ID reconciliation → Max Pressure observer acceptance. DQN and LLM remain blocked.
### Q. Legehar downstream audit v02 Windows execution — 27 November 2026

The user successfully installed and executed `audit_legehar_routes_downstream_v02.py` in Windows PowerShell. Windows py_compile passed. Both input SHA-256 hashes matched the checkpoint.

Execution summary: 172 network edge elements; 60 external edges; 393 connection records; 185 external-to-external lane connections; 4 Legehar incoming and 4 outgoing edges; 23 lane-level Legehar movement connections; 15 movement groups; 8,506 vehicle route elements; 0 flow elements; 0 unresolved routes; 4,174 Legehar transition occurrences; 4,174 unique vehicle IDs; 0 vehicles with multiple Legehar transitions; all 15 movement groups have route demand; 0 unmapped Legehar movement pairs; 0 unmapped downstream route pairs; 29 downstream lane-path records; 23 route downstream outcome groups.

The script reports no input network, route or signal files were modified. Output directory exists at `03_Traffic_Signals/Silence5_FT90_Visual_Editor_v01/01_Audit_Outputs/Legehar_RouteDownstream_v02` and contains seven files: summary TXT; lane path trace CSV; movement route coverage CSV; route downstream outcomes CSV; unmapped downstream pairs CSV; unmapped movement pairs CSV; vehicle traversal audit CSV.

The 4,174 unique vehicle IDs agree with 4,174 Legehar route transition occurrences in this route file; zero vehicles have multiple Legehar transitions. This is route-file evidence, not observed traffic or dynamic SUMO queue evidence.

ZIP status: NOT YET CREATED. The latest user transcript stops after `Get-ChildItem $Output`; no successful Compress-Archive command appears. The previous ZIP attempt occurred before the v02 output folder existed. Now run Compress-Archive to create `01_Audit_Outputs/Legehar_RouteDownstream_v02.zip`, verify with Test-Path/Get-Item, then stop the active PowerShell transcript.

The seven v02 output files have not yet been uploaded for independent content inspection. Next: receive ZIP, inspect all CSV/TXT contents, validate route-conditioned downstream paths and St.Joseph TLS links 9–11, examine lane ambiguity/branch handling, then reconcile dynamic SUMO vehicle states and develop the passive movement-level Max Pressure observer. No controller, DQN or LLM has been implemented.
### R. ZIP creation attempt: null PowerShell variables — 27 November 2026

The user attempted to create the ZIP in a PowerShell session where `$Model` had not been initialized. `$Output` and `$Zip` therefore became null. Split-Path, Test-Path, Compress-Archive, ZipFile.OpenRead and Get-Item all failed due to null/empty paths. The subsequent unconditional Write-Host success message is not evidence of archive creation. No ZIP path, size, timestamp or entry listing was verified.

Stop-Transcript reported that the host was not currently transcribing, so the latest ZIP attempt was not captured in an active transcript. The earlier audit transcript is separate.

The previously successful v02 audit execution and seven generated files remain the current audit evidence. Do not rerun v02. Use a self-contained PowerShell block that initializes absolute paths, checks all seven source files, creates the archive only if absent, verifies the archive's seven names and lengths, and starts/stops a transcript around the complete operation.

Expected ZIP: `Silence5_OSM_Rebuild/03_Traffic_Signals/Silence5_FT90_Visual_Editor_v01/01_Audit_Outputs/Legehar_RouteDownstream_v02.zip`.

After ZIP verification, inspect all seven outputs, particularly downstream lane path and route outcome CSVs, then validate St.Joseph TLS links 9–11. Dynamic SUMO queue reconciliation and the passive movement-level Max Pressure observer remain pending. No DQN/LLM implementation.
### S. Independent review of Legehar downstream audit v02 ZIP — 27 November 2026

The uploaded `Legehar_RouteDownstream_v02.zip` was inspected directly. ZIP CRC passed; exactly seven unique files were present. Network and route SHA-256 values match the expected hashes.

Counts: 172 edges (60 external), 393 connection records, 185 external-to-external lane connections, 4 incoming and 4 outgoing Legehar edges, 23 lane-level movement connections, 15 movement groups, 8,506 vehicle route elements, 0 unresolved routes, 4,174 Legehar transition occurrences, 4,174 unique vehicle IDs, 0 multiple Legehar transitions, 0 unmapped Legehar movement pairs, 0 unmapped downstream route pairs, 29 lane path records, 23 downstream outcome groups. CSV arithmetic checks pass: movement and downstream totals each equal 4,174; vehicle audit has 4,174 rows; within-approach proportions sum to 1.0.

There are 8 controlled movement groups (16 lane connections) and 7 uncontrolled groups (7 lane connections). Route-derived proportions (not field observations) are: Bherawi→Stadium 55.4%, Cherkos 25.3%, Mexico 17.4%, Bherawi 1.8%; Cherkos→Bherawi 71.0%, Mexico 22.2%, Stadium 4.3%, Cherkos 2.5%; Mexico→Stadium 75.6%, Bherawi 16.2%, Cherkos 5.5%, Mexico 2.7%; Stadium→Mexico 51.3%, Cherkos 42.6%, Stadium 6.1%. Retain SUMO `dir` codes; do not infer `t` means U-turn without geometry and SUMO semantics.

Downstream route outcomes: 723 (17.32%) reach the next signalized junction St.Joseph; 1,709 (40.94%) end on a Legehar outgoing edge; 1,742 (41.73%) end their route beyond Legehar before another TLS is encountered. The 723 next-TLS cases are Bherawi-Incoming→Stadium-Outgoing (61), Cherkos-Incoming→Stadium-Outgoing (21), Mexico-Incoming→Stadium-Outgoing (641). Edge sequence: Stadium-Outgoing→1176305611#0→Legehar-Incoming→St.Joseph-Outgoing. Route-derived intent only, not field counts or runtime trajectories.

Confirmed output defect: all three NEXT_SIGNALIZED_JUNCTION path strings duplicate Legehar-Incoming (`... > Legehar-Incoming > Legehar-Incoming`). In the script's route_downstream_outcome TLS branch, `path_edges` already ends with `from_edge`, but code returns `path_edges + [from_edge]`. Correct by returning `path_edges` (or deduplicating) in a new version. Preserve v02; create v03 only after reviewing exact current script and inputs.

The reported `next_TLS_link_indices` `9|10|11` are candidate indices across lane connections for TLS `St.Joseph`, not per-vehicle lane assignments. Route edge sequences do not identify actual lanes. TLS linkIndex values are local to each TLS ID; Legehar itself also uses 9, 10, 11 on its own signal. Always pair linkIndex with TLS ID.

Zero unmapped edge pairs establish edge-level connection coverage only, not unique lane legality or runtime traversability. Lane-path NETWORK_TERMINAL means no successor for the traced `(edge,lane)` in the script's filtered graph, not necessarily that the entire edge is physically terminal. The 29 lane trace rows include 8 structural paths to St.Joseph, including two from Stadium-Incoming→Stadium-Outgoing; however, the 53 route records for that movement end on Stadium-Outgoing. Structural possibility is not route demand.

Decision: v02 execution and ZIP integrity pass; movement route coverage and basic edge-pair coverage pass as a static audit. v02 downstream route path output has a confirmed duplication bug, and per-vehicle lane/TLS linkIndex assignment is not validated. Do not accept v02 as final downstream-path validation.

Next: preserve v02; obtain the exact current v02 script, network and route files; produce v03 in a new folder with corrected path output and clearer field semantics; then develop a passive TraCI observer for vehicle-to-movement assignment and downstream queue reconciliation. Max Pressure controller, DQN and LLM remain blocked pending observer validation.