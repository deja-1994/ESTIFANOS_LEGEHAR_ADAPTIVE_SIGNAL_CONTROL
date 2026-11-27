# Master Research State

**Project:** Transition from Fixed-Time to Adaptive Traffic Signal Control: A Coordination Framework for the Estifanos–Legehar Corridor, Addis Ababa, Ethiopia.  
**Last documentation update:** 27 November 2026 (UTC+08:00).    
**Repository:** https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL  
**Default branch:** master  
**Continuity branch:** research-continuity/2026-11-26

## Study intersection crosswalk

| Study intersection | SUMO TLS ID |
|---|---|
| Legehar | Legehar |
| St. Joseph | St.Joseph |
| St. Estifanos | St.Stephen |

The user confirmed that SUMO ID `St.Stephen` represents St. Estifanos. Preserve the exact SUMO ID in code.

## Research sequence

1. Fixed-Time Baseline.
2. Simple Adaptive Benchmark.
3. Movement-Level Max Pressure.
4. Corridor Coordination.
5. DQN / Reinforcement Learning.
6. Constrained LLM-Assisted Coordination.
7. Comparative Evaluation and Thesis Finalisation.

Target completion: 31 January 2027. Do not skip validation or begin DQN/LLM before the Max Pressure observer and corridor coordination are validated.

## Current Silence5 model

Folder: `Silence5_OSM_Rebuild/03_Traffic_Signals/Silence5_FT90_Visual_Editor_v01`

Network: `Silence5_FT90_working.net.xml`  
SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`  
Size: 219,805 bytes.

Visual-editor route candidate: `Silence5_8506_working.rou.xml`  
SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`  
8,506 vehicles, 81 distinct route sequences, departures 0.03–3,599.84 s.

The current network hash matches the InitV2 `network_edited.net.xml` hash in its input manifest. The InitV2 reconciled demand is a different route file: `demand_reconciled.rou.xml`, SHA-256 `fa8f64a99338b1f136d4a2524029bdbe170bceead7686ceb3297636d8772848f`. A previous comparison found 957 route-sequence differences while IDs and departure times matched. Do not conflate the two demand candidates.

## Current static connection audit

The uploaded connection-audit archive's original report targeted another network hash: `eff48259e6cfcff92458abbaf28857a60c952f6d4710767e3b2fecba3ec85376`. Its audit script was rerun against the actual current Silence5 network.

Current rerun:
- 172 edge elements (60 external, 112 internal)
- 68 junctions
- 393 connection records
- 3 TLS programs
- zero structural mapping-count errors

| TLS | Incoming lanes | Lane connections | Controlled | Uncontrolled | Partial groups | TLS links | Phases | Cycle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Legehar | 15 | 23 | 16 | 7 | 0 | 16 | 10 | 90 s |
| St.Joseph | 13 | 20 | 16 | 4 | 0 | 16 | 10 | 90 s |
| St.Stephen | 16 | 20 | 17 | 3 | 1 | 17 | 10 | 90 s |

Unresolved static finding: St.Joseph phase index 7, 6 seconds, state `rrrrrrrGGrrrrrGG`, has a protected-green conflict between TLS links 7 and 14. No signal change has been approved or applied. Yellow-green foe overlaps require clearance review; they are not proof of unsafe runtime behaviour.

## Configuration issue

The uploaded `Silence5_FT90_Visual.sumocfg` references network and route files but does not explicitly set begin/end time, step length, additional files or output files. `Open_SumoGUI.ps1` prints “Opening 0-5400s”, but this horizon is not specified in the config. Resolve and verify the effective runtime horizon before using this setup for reproducible experiments.

## Initialization pilot

InitV2 uses warm-up durations 0, 15, 30 and 45 minutes, seeds 42–45, 60-minute measurement and 30-minute clearance. Synthetic warm-up trips are assumptions, not field observations. Earlier review reported no teleports in W15/W30 across four seeds, and one teleport-affected run each for W0/W45. This is pilot evidence, not proof of equivalence or final baseline acceptance.

## Runtime TLS startup audit — 26 November 2026

A user-supplied Windows PowerShell record documents a SUMO 1.27.1 / TraCI startup-time audit for the Silence5 visual-editor network and route pair (hashes listed above):
- Runtime TLS IDs: Legehar, St.Joseph, St.Stephen.
- Controlled-link groups: 16, 16 and 17 respectively; all matched the expected counts.
- Each TLS returned 10 phases and a 90-second cycle.
- Phase-state string lengths matched controlled-link group counts.
- Script result: `PASSED: Runtime TLS mapping matches expected counts.`

Scope is limited to startup-time TLS object queries with `--end 1`; it is not a full multi-step simulation, performance validation, route-intention audit, queue reconciliation, or safety/conflict validation. This result applies to Silence5 only.

**Current working candidate after local reorganisation:** the 26 November migration record moves legacy Silence4 material under `archive\Silence4` and places the Silence5 FT90 visual-editor model under `03_Fixed_Time_Baseline`. Treat Silence5 as the current working candidate, subject to a fresh local network/route/config hash check. Do not apply Silence5 mappings to archived Silence4.

## Max Pressure observer requirements

Immediate priority: build a read-only movement-level observer grounded in Varaiya (2013). Use actual SUMO connections, route-based movement intentions, one movement queue assignment per vehicle, defensible turning proportions, correct downstream links, explicit terminal-link handling, TLS linkIndex validation, and reconciliation against live SUMO vehicle states. Do not invent saturation-flow values. A simplified upstream-minus-downstream queue expression alone is not proof of canonical Max Pressure.

## Movement-level observer static audit — 27 November 2026

The Silence5 observer v0.1 was syntax-compiled and run in static-only mode against the exact Silence5 network/route pair. It found 35,819/35,819 route transitions mapped, zero unmatched, 8,506 vehicles and 81 distinct route sequences. Study movement groups: Legehar 15, St.Joseph 11, St.Stephen 11; queue groups: 15, 11 and 15. One unresolved St.Joseph phase-7 protected-green foe conflict remains.

The user's 26 November runtime TLS listing was compared against the exact network XML: all 49 controlled-link groups matched incoming/outgoing/via lane tuples. The full TraCI observer run and live queue reconciliation remain NOT RUN. Turning proportions are route-file-derived, not field-observed; saturation flows are NOT CALIBRATED; no controller is implemented.

Detailed evidence: `Silence5_OSM_Rebuild/05_MaxPressure_Observer/Silence5_MovementLevel_Observer_v01/STATIC_AUDIT_REPORT_2026-11-27.md`.

The separate 188 s / 140 s timing and GEH workbook has 48 GEH rows (maximum 0.90), but lacks network/route identity and count/simulation provenance and does not match the Silence5 FT90 90 s cycle. Do not treat it as validation of Silence5 FT90.

## Observer v0.2 update — 27 November 2026

A v0.2 observer candidate is now stored alongside v0.1. It adds explicit seed support (default 42), contiguous TLS linkIndex checks, phase-state width checks, active-program validation and exact runtime lane-tuple comparison for each linkIndex. Python compilation, CLI help, and static-only execution passed. The expected link tuples were cross-checked against the user's recorded runtime listing (49/49 groups, zero mismatches). The full live TraCI run on Windows remains NOT RUN.

Use v0.2 for the next Silence5 dynamic observer run against the migrated fixed-time copy at `EL_Research\03_Fixed_Time_Baseline\Silence5_FT90_Visual_Editor_v01`, after verifying the full network and route hashes. Preserve v0.1 unchanged. The separate reorganized copy under `EL_Research\Silence5_OSM_Rebuild\03_Traffic_Signals` has different hashes and must not be used with v0.2.

## Next action

1. Verify the migrated Silence5 candidate at `EL_Research\03_Fixed_Time_Baseline\Silence5_FT90_Visual_Editor_v01` against the exact network and route SHA-256 values above.
2. Verify that the v0.2 observer script exists in the active checkout. The supplied migration rules did not explicitly include the Silence5 observer folder.
3. Set `EL_MODEL_DIR`, `SUMO_HOME` and `EL_OBSERVER_OUTPUT_ROOT` explicitly, then run the read-only v0.2 TraCI observer with `--seed 42` on Windows SUMO 1.27.1.
4. Review live TLS tuple checks, movement assignment, edge queue reconciliation, lane-incompatible halting counts, teleports, departures, arrivals and remaining vehicles.
5. Resolve the distinction between route-intent and lane-serviceable queues before accepting the movement weights as canonical pressure.
6. Recheck the St.Joseph phase-7 protected-green conflict and permissive-`g` / intergreen sequence. Do not edit signal logic based only on the static conflict flag.
7. Only after observer acceptance, proceed to corridor-level coordinated Max Pressure. DQN and LLM remain blocked.

GitHub branch note: continuity work remains on `research-continuity/2026-11-26`. The default branch has a separate `f2f769e` update; the branches diverged from `f188507` and must not be merged/rebased automatically.

Research principle: **Validated models → Reliable comparisons → Credible results → Practical contribution.**


## v0.2 technical review — 27 November 2026

The source-level review is stored at `00_Project_Management/OBSERVER_V02_TECHNICAL_REVIEW_2026-11-27.md`.

Important open methodological issue: v0.2 currently includes all halting route-intent vehicles in the movement weight, including vehicles on lanes without a legal connection to the intended outgoing movement. Lane-incompatible halting counts are reported but not excluded. Keep route-intent queues and lane-serviceable queues distinct, and do not accept the current weights as canonical movement pressure until the queue definition is justified and applied consistently to upstream and downstream terms.

The v0.2 script defaults to the original source model path and a v0.1 output directory. Set `EL_MODEL_DIR` and `EL_OBSERVER_OUTPUT_ROOT` explicitly for the migrated workspace. Verify the script is present in the active checkout; the migration rules shown in the user's terminal record did not explicitly include the Silence5 observer directory.

Current readiness: static mapping PASS; live v0.2 TraCI pre-check NOT RUN; dynamic queues and edge reconciliation NOT RUN; queue semantics OPEN; saturation flows NOT CALIBRATED; protected-green and permissive-g/intergreen reviews remain OPEN.
