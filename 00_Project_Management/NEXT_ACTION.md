# Next Action — 27 November 2026

## Immediate task

The 26 November migration record places Silence5 FT90 under `EL_Research\\03_Fixed_Time_Baseline` and archives the older Silence4 material. Treat the migrated Silence5 pair as the current working candidate, subject to a fresh local SHA-256 check. Do not reuse Silence4 mappings or use the separate reorganized Silence5 copy whose hashes differ.

## Latest Silence5 observer evidence

The uploaded Silence5 movement-level Max-Pressure observer v0.1 was syntax-compiled and independently executed in `--static-only` mode against the exact Silence5 input pair:

- Network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.
- 8,506 vehicles; 81 distinct route sequences.
- 35,819 route-transition occurrences; 35,819 mapped; zero unmatched.
- 60 external edges and 95 external edge-to-edge movement groups across the network.
- Study movement groups: Legehar 15, St.Joseph 11, St.Stephen 11.
- Study queue groups: Legehar 15, St.Joseph 11, St.Stephen 15.
- One unresolved protected-green conflict at St.Joseph phase 7.
- Route-turn proportions plus terminal shares sum to 1.0 for all source edges with route departures.

The user's 26 November runtime TLS listing was independently compared with the network XML: all 49 controlled-link groups (16/16/17) matched their incoming lane, outgoing lane and `via` lane tuples; zero identity mismatches.

This is a **static mapping partial pass**, not a validated dynamic observer. The full TraCI run and queue reconciliation have not been executed. The v0.1 script does not pass an explicit random seed and its internal runtime pre-check does not compare exact lane tuples. The conflict review is limited to protected `G` indications and does not complete permissive-`g` or intergreen safety review.

## Sequence

1. Verify the migrated Silence5 model at `C:\\Users\\Administrator\\PyCharmMiscProject\\EL_Research\\03_Fixed_Time_Baseline\\Silence5_FT90_Visual_Editor_v01`. Confirm full network and route hashes match the expected values below. Do not use `EL_Research\\Silence5_OSM_Rebuild\\03_Traffic_Signals\\Silence5_FT90_Visual_Editor_v01`, whose recorded hashes differ.
2. Compute SHA-256 for the selected network, route and config before using any mappings.
3. Use the prepared v0.2 observer (preserve v0.1) with explicit seed support and an internal runtime comparison of every TLS linkIndex's incoming/outgoing/via lane tuple against `traci.trafficlight.getControlledLinks`. The v0.2 static-only run passed; live TraCI checks remain unexecuted. Verify that the v0.2 script is actually present in the active checkout; the migration rules shown in the supplied terminal record did not explicitly copy the Silence5 observer folder.
4. Set the model, SUMO and output paths explicitly, then run the full read-only TraCI observer on Windows 11 with SUMO 1.27.1:

   ```powershell
   $env:EL_MODEL_DIR = "C:\Users\Administrator\PyCharmMiscProject\EL_Research\03_Fixed_Time_Baseline\Silence5_FT90_Visual_Editor_v01"
   $env:SUMO_HOME = "C:\Program Files (x86)\Eclipse\Sumo"
   $env:EL_OBSERVER_OUTPUT_ROOT = "C:\Users\Administrator\PyCharmMiscProject\EL_Research\05_Max_Pressure_Observer\Silence5_MovementLevel_Observer_v02\outputs"

   $script = Join-Path $PWD "Silence5_OSM_Rebuild\05_MaxPressure_Observer\Silence5_MovementLevel_Observer_v02\Silence5_MovementLevel_MP_Observer_v02.py"
   if (!(Test-Path -LiteralPath $script)) { throw "v0.2 observer script is not present in this checkout. Stop and fetch/copy the versioned file first." }
   $python = "C:\Users\Administrator\PyCharmMiscProject\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL\.venv\Scripts\python.exe"
   if (!(Test-Path -LiteralPath $python)) { throw "Project Python environment not found. Stop and verify the active venv." }
   & $python $script --seed 42
   ```

   The script uses 1-second simulation steps, 5-second observation sampling and a 7,200-second ceiling. Preserve all output files and the console log.
5. Review edge queue reconciliation, route-assigned/unassigned vehicles, lane compatibility, duplicate assignment errors, terminal-link events, unmatched transitions, teleports, departures, arrivals and remaining vehicles. Specifically inspect `lane_incompatible_halting_vehicles`: v0.2 currently includes these vehicles in upstream and downstream halting queues and therefore in the movement weight. Treat weights as provisional until route-intent and lane-serviceable queues are distinguished and justified. Do not accept the observer until all discrepancies are explained.
6. Recheck St.Joseph phase 7 against the loaded TLS mapping, junction foe matrix and clearance sequence. Do not edit signal logic during the audit.
7. If Silence4 is selected instead, inspect its current network, route and config files and rerun the Legehar connection/movement audit against that exact snapshot. Do not apply Silence5 mappings to Silence4.
8. Only after observer acceptance, proceed to corridor-level coordinated Max Pressure.

## Separate fixed-time workbook

The uploaded workbook `Fixed_Time_Signal_Timings_and_GEH_Validation.xlsx` contains 188-second and 140-second timing plans plus 48 GEH rows (maximum reported GEH 0.90). Its timing plans do not match the Silence5 FT90 network's 90-second cycle, and the workbook does not identify a network/route SHA-256 or the provenance of the simulated volumes. Treat it as a separate timing/validation candidate until its model snapshot and count provenance are established. Do not use it to claim Silence5 FT90 validation.

## Repository handling

- Continue documentation and candidate code work on `research-continuity/2026-11-26`.
- Do not merge or rebase automatically against master. The latest GitHub comparison reports the continuity branch as diverged from master and was one commit behind at the last comparison; re-check the current comparison before any reconciliation `f188507`. The master-side `f2f769e` update includes a 91-path cleanup. Review before reconciliation. The local `research/reorganized-2026-11-26` branch shown in the supplied terminal record was not found in remote branch search.
- Do not force-push or overwrite user working files.
- Preserve original network, route, config and result files.

## Stop conditions

- Do not silently switch between Silence4 and Silence5.
- Do not silently switch between the Silence5 visual-editor route file and InitV2 reconciled demand.
- Do not claim a full simulation passed from the startup-time TLS audit or static-only observer run.
- Do not change St.Joseph phase 7 based only on a static conflict flag.
- Do not implement DQN or LLM before the movement-level Max Pressure observer and corridor coordination gates pass.


## v0.2 technical review

Read `00_Project_Management/OBSERVER_V02_TECHNICAL_REVIEW_2026-11-27.md` before interpreting the v0.2 output. It records the lane-compatibility issue, model-path mismatch, output-root mismatch and runtime-precheck limitations. Current decision: **static mapping PASS; dynamic observer NOT RUN; movement queue semantics OPEN.**


## Additional source-level review — 27 November 2026

A further review of the v0.2 code against Varaiya (2013) identified four acceptance issues:

1. **Queue definition:** v0.2 calculates its movement weight from halting vehicles (<0.1 m/s), whereas Varaiya's (x(l,m)) is a movement-specific point-queue state. Treat the current field as a halting-queue proxy, not validated canonical pressure. Keep total route-intent and halting counts separate.
2. **Lane serviceability:** route-intent vehicles on lanes with no legal connection to the intended outgoing edge remain in the current movement weight. Keep route-intent, lane-compatible and lane-incompatible counts distinct.
3. **Reconciliation:** current reconciliation is aggregated by incoming edge counts, not exact lane vehicle-ID sets. It does not independently prove every vehicle is assigned to exactly one correct movement.
4. **Acceptance gate:** the final console success condition omits sampled unmatched study/network vehicle events and terminal-study vehicle events. Inspect these counters in `run_summary.json`; do not rely on the final console RESULT line.

The runtime TLS check also verifies program presence and phase-state width, but not full loaded-program equality or the current phase/state at each sample.

**Decision:** preserve v0.1/v0.2 unchanged. v0.2 may only be used as a diagnostic candidate after path/hash checks; do not accept its movement weights as canonical Varaiya pressure. A future v0.3 should expose parallel queue definitions, implement lane/vehicle-ID reconciliation, tighten the acceptance gate and compare the loaded TLS program exactly with the XML program.

The source basis and detailed reasoning are recorded in `00_Project_Management/OBSERVER_V02_TECHNICAL_REVIEW_2026-11-27.md`.


## New immediate gate from the 27 November PowerShell output

Do not run the observer yet. The preflight failed:
- Network hash matched the registered Silence5 candidate.
- Route hash matched the registered visual-editor route candidate.
- Local config hash was `d991f62bec8049493593d83b18c54168ac6acce6e7498f8105fbe6036a06aad9`, not the registered `333c952bb697b558e9e5bb50cf5888d2f03c938cab70c00af4d65b3d78263fb`.
- The v0.2 script was absent from the specified local path; Python reported that it could not open the file. No static-only observer run occurred.
- Python 3.14.0 and SUMO 1.27.1 were detected, but TraCI compatibility in this environment is not yet demonstrated.

The terminal's later text "Preflight checks passed" was printed after the preflight had already thrown an error; it must not be treated as a pass.

### Fixed-time baseline acceptance before adaptive work

E1 remains PARTIAL, not validated. The current FT90 network contains all three study TLSs, each with ten static phases, a 90-second cycle and offset 0. This is a three-intersection corridor network, but it is not evidence of coordinated fixed-time progression. St.Joseph phase 7 remains an unresolved protected-green foe conflict. The local config mismatch and lack of an accepted full-horizon baseline run are also open.

Next sequence:
1. Inspect the exact local `Silence5_FT90_Visual.sumocfg` content and compare it with the registered version. Do not overwrite it.
2. Confirm the selected route file and its provenance (visual-editor 8,506-vehicle route file versus the distinct InitV2 reconciled route file).
3. Define and explicitly record begin/end time, step length, seed, warm-up/measurement/clearance periods and outputs for E1. Do not infer the horizon from launcher text.
4. Recheck the St.Joseph phase-7 conflict and the full signal clearance/foe compatibility before accepting the signal plan.
5. Run the full fixed-time baseline under reproducible conditions; review departures, arrivals, unfinished vehicles, teleports, collisions, travel time, waiting time, time loss, queues and throughput.
6. Establish whether zero offsets are retained as the uncoordinated fixed-time reference or whether a defensible progression/offset plan is needed. Do not call it a coordinated plan without progression evidence.
7. Only after E1 is accepted, proceed with the next benchmark and the read-only movement-level observer sequence. DQN and LLM remain blocked.

The current PowerShell output did not execute v0.2 in either static-only or dynamic mode.
