# Validation Status — 27 November 2026

Status labels: PASS, PARTIAL, OPEN, NOT RUN.

## Network structure

| Check | Status | Evidence |
|---|---|---|
| XML parse | PASS | Current uploaded network parsed. |
| Network identity | PASS | SHA-256 b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f. |
| Network inventory | PASS | 172 edges (60 external, 112 internal), 68 junctions, 393 connections. |
| TLS inventory | PASS | Legehar, St.Joseph, St.Stephen. |
| Structural request mapping counts | PASS | Static audit rerun reported zero structural mapping-count errors. |
| SUMO startup / TraCI access | PASS (limited) | 26 Nov 2026 startup-time audit loaded the exact Silence5 network/route pair in SUMO 1.27.1 and returned all three TLS objects. |\n| Full multi-step simulation smoke test | NOT RUN | Captured script used `--end 1` and queried TLS objects; it did not establish a multi-step traffic run or experiment horizon. |

## Lane-level mapping

| TLS | Incoming lanes | Connections | Controlled | Uncontrolled | Partial groups | TLS links | Phases | Cycle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Legehar | 15 | 23 | 16 | 7 | 0 | 16 | 10 | 90 s |
| St.Joseph | 13 | 20 | 16 | 4 | 0 | 16 | 10 | 90 s |
| St.Stephen | 16 | 20 | 17 | 3 | 1 | 17 | 10 | 90 s |

The original audit ZIP report targets another network snapshot. The figures above are from rerunning its static audit script against the current uploaded network.

## Runtime TLS startup audit — 26 November 2026

Exact tested input pair:
- Network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.

The user-supplied TraCI output reports:
- TLS IDs: Legehar, St.Joseph, St.Stephen.
- Controlled-link groups: 16, 16 and 17 respectively; all matched expected counts.
- 10 phases and a 90-second cycle for each TLS.
- Every phase-state string length matched the number of controlled-link groups.
- Final output: `PASSED: Runtime TLS mapping matches expected counts.`

**Scope limitation:** this is a startup-time TLS object audit using `--end 1`, not a full multi-step simulation or traffic-performance test. It does not validate route-to-movement intentions, vehicle queues, downstream links, terminal links, phase-conflict compatibility, clearance operation, or the configured experiment horizon. It applies to the Silence5 input pair only.

## Signal compatibility

OPEN: St.Joseph phase index 7, 6 s, state `rrrrrrrGGrrrrrGG`, has an unresolved protected-green foe conflict between junction request groups 9 and 17:
- Request group 9: TLS links 7 and 8; Gotera-Incoming lanes 1 and 2 → Legehar-Outgoing lanes 2 and 3.
- Request group 17: TLS links 14 and 15; Ghion-Incoming lanes 1 and 2 → St.Joseph-Outgoing lanes 2 and 3.

No correction has been applied. Yellow-green foe overlaps are clearance-review flags, not proof of unsafe runtime behaviour.

## Demand and routes

- Visual-editor route XML parse: PASS.
- Vehicle count: 8,506.
- Distinct route sequences: 81.
- Departure range: 0.03–3,599.84 s.
- Route connectivity: PARTIAL; earlier review reported no missing edges and invalid consecutive transitions, but rerun against the exact selected pair.
- Turning proportions, vehicle-to-movement assignment, downstream and terminal links: OPEN.

InitV2 reconciled demand is a separate candidate; previous comparison reported 957 route-sequence changes among 8,506 while IDs/departures matched.

## Initialization pilot

InitV2 design: warm-up 0/15/30/45 min, seeds 42–45, 60-min measurement and 30-min clearance. Synthetic warm-up traffic is assumed, not observed. Earlier review reported no teleports for W15/W30 across four runs and one teleport-affected run each for W0/W45. Pilot only; not proof of equivalence or final baseline acceptance.

## Movement-level observer static validation — 27 November 2026

**Status: PARTIAL PASS.** The uploaded Silence5 observer v0.1 was independently syntax-compiled and executed in `--static-only` mode against the exact network/route pair below. No SUMO runtime was started by this static-only execution.

- Network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.
- Route vehicles: 8,506; distinct route sequences: 81.
- External network edges: 60; external edge-to-edge movement groups: 95.
- Study movement groups: Legehar 15, St.Joseph 11, St.Stephen 11.
- Study queue groups: Legehar 15, St.Joseph 11, St.Stephen 15.
- Route transition occurrences: 35,819; mapped: 35,819; unmatched: 0.
- Route terminal occurrences: 8,506.
- Protected-green conflict records: 1.

Route turning proportions plus route-terminal shares sum to 1.0 for every source edge with route departures; zero consistency failures were found. No route-final edge terminates at a study TLS approach.

The 26 November user-supplied runtime TLS listing was also cross-checked against the exact network XML: all 49 controlled-link groups (16 Legehar, 16 St.Joseph, 17 St.Stephen) matched their incoming-lane, outgoing-lane and `via` tuples; zero identity mismatches.

**Not yet validated:** full TraCI observer run, dynamic movement queues, lane/edge queue reconciliation, terminal/unmatched runtime events, teleports/arrivals/departures, and repeatability across explicit seeds. The v0.1 code currently has no explicit seed argument and its own runtime pre-check compares link counts and phase-state widths rather than performing the full lane-tuple identity comparison. Its phase conflict report checks protected `G` indications, not the complete permissive-`g` and intergreen safety sequence.

The route-derived turning proportions are from the assigned simulation route file, not field-observed turning proportions. Saturation flows remain NOT CALIBRATED; no saturation-flow-weighted phase pressure is computed. The script is an observer candidate, not a controller.

See `Silence5_OSM_Rebuild/05_MaxPressure_Observer/Silence5_MovementLevel_Observer_v01/STATIC_AUDIT_REPORT_2026-11-27.md`.

### Observer v0.2 code verification — 27 November 2026

A separate v0.2 script was prepared without overwriting v0.1. It adds an explicit seed (default 42), static contiguous-linkIndex checks, phase-state width checks, active-program verification, and exact runtime incoming/outgoing/via lane-tuple comparison for every TLS linkIndex.

- Python syntax compilation: PASS.
- CLI seed argument: PASS.
- Static-only execution against the exact Silence5 hashes: PASS.
- Expected runtime link tuple helper compared against the user's recorded runtime listing: 49/49 groups matched, zero mismatches.

This does not constitute a live v0.2 TraCI run. The runtime comparison code still requires execution on Windows SUMO 1.27.1. Dynamic queues and edge reconciliation remain NOT RUN.

## Controller readiness

| Experiment | Status |
|---|---|
| E1 Fixed-Time | PARTIAL; not accepted as validated |
| E2 Simple Adaptive | NOT READY |
| E3 Independent Max Pressure | NOT READY |
| E4 Coordinated Max Pressure | NOT READY |
| E5 Max Pressure + LLM | BLOCKED |
| E6 Independent DQN | BLOCKED |
| E7 Coordinated DQN | BLOCKED |
| E8 DQN + LLM | BLOCKED |

## Observer acceptance gate

Before controller implementation, demonstrate:
1. Every incoming lane-level connection maps to the correct outgoing movement.
2. Route intention identifies next movement.
3. Each vehicle is assigned to at most one movement queue at each observation instant.
4. Controlled and uncontrolled connections are separated.
5. Downstream queue and terminal-link handling are explicit.
6. Turning proportions are derived from selected demand.
7. TLS link indices match actual signal states.
8. Observer queues reconcile against live SUMO vehicle IDs/lane/route states.
9. Saturation-flow weights are supported by defensible data or explicitly omitted.


## v0.2 technical review and queue semantics — 27 November 2026

| Check | Status | Evidence / limitation |
|---|---|---|
| v0.2 static network/route mapping | PASS | 8,506 vehicles; 81 routes; 35,819/35,819 route transitions mapped; zero unmatched. |
| Static TLS linkIndex inventory and phase-state widths | PASS | Contiguous linkIndex sets and expected phase-state widths checked. |
| Expected lane-tuple mapping | PASS (recorded-output comparison) | 49/49 XML link groups matched the user's recorded SUMO/TraCI tuples. This is not the v0.2 script's live runtime check. |
| v0.2 live TraCI TLS pre-check | NOT RUN | Must execute on Windows SUMO 1.27.1. |
| v0.2 dynamic movement queues | NOT RUN | No full dynamic run output supplied yet. |
| Edge queue reconciliation | NOT RUN | Requires full dynamic observer output. |
| Route-intent versus lane-serviceable queue definition | OPEN | Current v0.2 weights include lane-incompatible halting vehicles. |
| Saturation-flow calibration | NOT CALIBRATED | No saturation-flow values are used or invented. |
| Protected-green conflict review | OPEN | One St.Joseph phase-7 protected-green foe conflict remains. |
| Permissive-g / intergreen safety review | NOT RUN | Current conflict checker is limited to protected `G` indications. |

### Lane-compatibility review finding

An independent parse of the exact Silence5 network XML found that several controlled movement groups do not have a lane-to-lane connection from every lane on their incoming edge:

| TLS | Movement groups | Controlled groups | Uncontrolled groups | Partially controlled groups | Controlled-containing groups with incomplete incoming-lane coverage |
|---|---:|---:|---:|---:|---:|
| Legehar | 15 | 8 | 7 | 0 | 8/8 |
| St.Joseph | 11 | 7 | 4 | 0 | 6/7 |
| St.Stephen | 11 | 8 | 2 | 1 | 9/9 |

This does not, by itself, indicate a network defect; turn-specific lane allocation can produce this pattern. The v0.2 script currently counts all halting vehicles with the relevant route intention in the movement queue, including vehicles currently on lanes without a legal connection to that outgoing movement. The script records lane-incompatible halting counts but does not exclude them from the pressure weight or downstream weighted queue.

Before accepting the weights as canonical movement-level pressure, define and report both:
- Route-intent queue: all vehicles intending the edge-to-edge movement.
- Lane-serviceable queue: vehicles intending the movement and currently occupying a lane with a legal connection for it.

Use a consistent, explicitly justified definition for upstream and downstream queue terms. A dynamic v0.2 run may quantify the discrepancy, but its weights remain provisional until this issue is resolved.

### Local model path and output path

The user's 26 November hash comparison identifies the migrated candidate under:

`EL_Research\03_Fixed_Time_Baseline\Silence5_FT90_Visual_Editor_v01`

with the expected network and route hashes. A separate copy under `EL_Research\Silence5_OSM_Rebuild\03_Traffic_Signals\Silence5_FT90_Visual_Editor_v01` has different hashes and must not be used with v0.2.

The v0.2 script defaults `MODEL_DIR` to the original source project path and defaults `OUTPUT_ROOT` to a v0.1 folder. Set `EL_MODEL_DIR` and `EL_OBSERVER_OUTPUT_ROOT` explicitly for the migrated workspace. Verify the v0.2 script exists in the active checkout before execution.

See `00_Project_Management/OBSERVER_V02_TECHNICAL_REVIEW_2026-11-27.md` for the full review and controlled run instructions.


## Local PowerShell preflight — 27 November 2026

The user supplied the output of the attempted migrated-workspace preflight:

| Item | Observed result | Interpretation |
|---|---|---|
| Silence5 network SHA-256 | `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f` | MATCH to registered network candidate |
| Visual-editor route SHA-256 | `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba` | MATCH to registered route candidate |
| Local SUMO config SHA-256 | `d991f62bec8049493593d83b18c54168ac6acce6e7498f8105fbe6036a06aad9` | MISMATCH to registered config hash `333c952bb697b558e9e5bb50cf5888d2f03c938cab70c00af4d65b3d78263fb`; inspect local config content before use |
| v0.2 observer script at expected repository path | NOT FOUND | Python returned `can't open file`; observer was not executed |
| Python | 3.14.0 detected | Version detected; TraCI compatibility for this environment not yet demonstrated |
| SUMO | 1.27.1 detected | Version detected |

The user continued entering commands after the preflight threw an error. Therefore the later printed text `Preflight checks passed` is not a valid preflight result. The static-only observer did not run. No new dynamic or static observer result was produced by this terminal session.

### Fixed-time baseline status

**E1 remains PARTIAL / NOT ACCEPTED AS VALIDATED.**

The current Silence5 FT90 XML contains three static TLS programs (Legehar, St.Joseph, St.Stephen), each with ten phases, 90-second cycle and offset 0. This establishes the configured program structure only. It does not establish timing calibration, runtime performance, corridor progression, or a safe and legal phase plan.

Open items include:
- local SUMO config differs from the registered configuration and its content/effective settings have not been inspected;
- no full, reproducible multi-step E1 baseline performance run has been accepted;
- the St.Joseph phase-7 protected-green foe conflict remains unresolved;
- corridor offsets/progression have not been calibrated or evaluated;
- route coverage and demand provenance still need to be tied to the selected baseline run.

The separate 188 s / 140 s timing and GEH workbook is not validation of the Silence5 FT90 model: it lacks a verified network/route identity and adequate count/simulation provenance, and its cycles differ from 90 seconds.

### Corridor-level interpretation

The network is a **three-intersection corridor study network** because it contains all three study TLSs in one SUMO model. It is not yet a validated **coordinated fixed-time corridor plan**. All three offsets are zero; equal cycle lengths and common zero offsets alone do not demonstrate progression or bandwidth optimisation. The current candidate should be described as a three-intersection fixed-time network with zero offsets until corridor progression is analysed.

Do not advance to adaptive-controller comparisons or accept E1 until the selected config/demand, effective simulation horizon, phase compatibility, runtime behaviour and baseline performance outputs are verified.
