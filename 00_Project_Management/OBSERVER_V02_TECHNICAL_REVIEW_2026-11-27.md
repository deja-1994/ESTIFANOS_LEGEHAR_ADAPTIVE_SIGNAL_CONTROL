# Technical Review — Silence5 Movement-Level Observer v0.2

**Review date:** 27 November 2026  
**Scope:** static code review of `Silence5_MovementLevel_MP_Observer_v02.py`, its README and static audit report.  
**Review status:** static mapping PASS; dynamic observer NOT RUN. This review does not claim a controller or canonical Max-Pressure implementation has been validated.

## 1. Exact model identity and local-copy selection

The v0.2 README fixes the expected inputs:

- Network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.

A user-supplied PowerShell hash comparison on 26 November identified three local package copies:

| Copy | Network hash (prefix) | Route hash (prefix) | Assessment |
|---|---|---|---|
| Original source: `ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL\Silence5_OSM_Rebuild\03_Traffic_Signals\Silence5_FT90_Visual_Editor_v01` | `B8DFDA8432B1...` | `45CA1486F15E...` | Matches v0.2 expected pair |
| Reorganized branch copy: `EL_Research\Silence5_OSM_Rebuild\03_Traffic_Signals\Silence5_FT90_Visual_Editor_v01` | `9D671F1CF6B5...` | `9A9EC27DFCA7...` | Does not match v0.2 expected pair; do not use with this observer |
| Migrated fixed-time copy: `EL_Research\03_Fixed_Time_Baseline\Silence5_FT90_Visual_Editor_v01` | `B8DFDA8432B1...` | `45CA1486F15E...` | Matches v0.2 expected pair |

**Use the migrated fixed-time copy** only after recomputing the full hashes on the user's machine. Do not use the reorganized branch copy with the v0.2 script; the script should stop on its hash guard.

The v0.2 script's default `MODEL_DIR` still points to the original source tree. For the migrated workspace, set `EL_MODEL_DIR` explicitly to:

`C:\Users\Administrator\PyCharmMiscProject\EL_Research\03_Fixed_Time_Baseline\Silence5_FT90_Visual_Editor_v01`

The script's default `OUTPUT_ROOT` points to the v0.1 output folder. Set `EL_OBSERVER_OUTPUT_ROOT` to a v0.2-specific output directory, or correct the default in a future version. The migration instructions shown in the supplied terminal record did not include an explicit rule for copying `Silence5_OSM_Rebuild\05_MaxPressure_Observer`; verify that the v0.2 script is present in the active local workspace before running it.

## 2. v0.2 static verification evidence

The committed static report records:

- 8,506 route vehicles and 81 distinct route sequences.
- Study movement groups: Legehar 15, St.Joseph 11, St.Stephen 11.
- Study queue groups: Legehar 15, St.Joseph 11, St.Stephen 15.
- 35,819 route-transition occurrences; 35,819 mapped; zero unmatched.
- One protected-green conflict record.
- Python syntax compilation, CLI help and static-only execution: PASS.
- The expected XML lane-tuple mapping was compared against the user's recorded SUMO/TraCI output: 49/49 groups matched, zero mismatches.

The 49/49 comparison is based on the user's recorded runtime output. The v0.2 script's own live TraCI pre-check has not yet been executed on Windows SUMO 1.27.1.

## 3. Queue-definition issue: route intention versus lane serviceability

The current script builds movement groups from actual external-edge connections and uses the vehicle's current external edge plus next route edge to infer movement intention. It also records lane compatibility.

However, the current queue implementation requires careful interpretation:

- `build_queue_specs()` splits a movement into per-lane queues when the same edge-to-edge movement has both controlled and uncontrolled connection records.
- It does not split a fully controlled movement merely because only some incoming lanes have a connection to that outgoing edge.
- For each movement queue, the dynamic code sets `upstream_queue = current["halting"]`.
- The movement weight therefore includes all halting vehicles with that route intention, including vehicles whose current lane has no legal connection to the intended outgoing edge.
- The downstream term similarly uses `counts[downstream_key]["halting"]`, not a lane-compatible halting count.
- The script reports `lane_incompatible_halting_vehicles`, but does not exclude these vehicles from the weight.
- `eligible_for_signal_pressure` is true for a movement with controlled connections even when its current queue may contain lane-incompatible vehicles.

An independent parse of the exact network XML identified the following lane-coverage pattern:

| Study TLS | Movement groups | Fully controlled | Uncontrolled | Partially controlled | Controlled-containing groups with at least one incoming lane not represented in that movement's connection set |
|---|---:|---:|---:|---:|---:|
| Legehar | 15 | 8 | 7 | 0 | 8 of 8 |
| St.Joseph | 11 | 7 | 4 | 0 | 6 of 7 |
| St.Stephen | 11 | 8 | 2 | 1 | 9 of 9 |

The unconnected lanes are not, by themselves, evidence of a defective network. They may be lanes assigned to other turning movements. The methodological issue is that route-intent vehicles from those lanes are included in the same halting queue and movement weight as vehicles currently on a lane that can execute the movement.

### Required treatment before accepting pressure weights

Keep two separately reported quantities:

1. **Route-intent queue:** all vehicles on the current external edge whose next route edge identifies the movement.
2. **Lane-serviceable queue:** vehicles with that route intention whose current lane has a legal connection to the intended outgoing edge.

Also report lane-incompatible route-intent vehicles separately. Apply the same queue definition consistently to both the upstream and downstream terms of the movement weight. Do not silently substitute one queue definition for the other.

The v0.2 dynamic run can be used diagnostically to quantify lane-incompatible halting vehicles. Its movement weights should remain provisional until the queue definition is explicitly selected and justified. A future version should make the distinction visible in the output schema and should not label a movement queue signal-serviceable solely because at least one controlled connection exists.

## 4. Runtime pre-check coverage

The v0.2 runtime pre-check is an improvement over v0.1:

- Compares every runtime controlled-link group with the exact XML incoming lane, outgoing lane and `via` lane tuple for its linkIndex.
- Checks contiguous XML linkIndex sets and phase-state widths.
- Checks that the active program ID exists among loaded runtime program logics.

Remaining limitation: the active program check establishes program presence, not that the loaded phase sequence and phase states match the intended XML program. The dynamic audit should record the active program ID, current phase index, current red-yellow-green state and simulation time for each TLS, and compare the loaded program's phase states/durations with the selected network program.

The phase conflict routine checks protected `G` indications only. It is not a complete permissive-`g`, yellow-clearance or intergreen safety audit. The St.Joseph phase-7 flag remains unresolved; no signal change is authorised by this observer.

## 5. Other interpretation limits

- Turning proportions are derived from the assigned route file. They are simulated-demand route proportions, not field-observed turning proportions.
- Saturation flows are deliberately blank and marked `NOT_CALIBRATED`. The script does not calculate saturation-flow-weighted phase pressure or select signal stages.
- The script is read-only and is an observer, not a controller.
- The dynamic run is capped at 7,200 seconds and samples every 5 seconds using a 1-second SUMO step. Record whether all expected vehicles depart and arrive before the cap.
- Static route-transition coverage does not prove dynamic queue reconciliation or correct vehicle-to-movement assignment at runtime.

## 6. Controlled next execution

Only run this against the migrated fixed-time copy after checking the script exists and the full input hashes match:

```powershell
$env:EL_MODEL_DIR = "C:\Users\Administrator\PyCharmMiscProject\EL_Research\03_Fixed_Time_Baseline\Silence5_FT90_Visual_Editor_v01"
$env:SUMO_HOME = "C:\Program Files (x86)\Eclipse\Sumo"
$env:EL_OBSERVER_OUTPUT_ROOT = "C:\Users\Administrator\PyCharmMiscProject\EL_Research\05_Max_Pressure_Observer\Silence5_MovementLevel_Observer_v02\outputs"

# First confirm the observer script exists in the active checkout.
$script = Join-Path $PWD "Silence5_OSM_Rebuild\05_MaxPressure_Observer\Silence5_MovementLevel_Observer_v02\Silence5_MovementLevel_MP_Observer_v02.py"
Test-Path -LiteralPath $script

# Confirm model identities before execution.
Get-FileHash (Join-Path $env:EL_MODEL_DIR "Silence5_FT90_working.net.xml") -Algorithm SHA256
Get-FileHash (Join-Path $env:EL_MODEL_DIR "Silence5_8506_working.rou.xml") -Algorithm SHA256

# Run only after the script path and hashes are confirmed.
$python = "C:\Users\Administrator\PyCharmMiscProject\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL\.venv\Scripts\python.exe"
if (!(Test-Path -LiteralPath $python)) { throw "Project Python environment not found. Stop and verify the active venv." }
& $python $script --seed 42
```

If the script or virtual environment is not present in the migrated workspace, stop and resolve the file location first. Do not run against the `9D671F...` / `9A9EC2...` reorganized branch copy.

Required outputs for review: `run_summary.json`, `movement_queue_timeseries.csv`, `edge_queue_reconciliation_timeseries.csv`, the console log and the exact input hashes.

## 7. Acceptance decision

Current decision: **STATIC MAPPING PASS; DYNAMIC OBSERVER NOT RUN; MOVEMENT QUEUE SEMANTICS OPEN.**

Do not use v0.2 weights as validated canonical Max-Pressure evidence yet. First execute the read-only dynamic observer against the hash-matched input pair, inspect reconciliation and lane-incompatible halting counts, resolve the queue definition, and rerun the observer after any versioned correction. Preserve v0.1 and v0.2 unchanged.


## 8. Independent methodological and acceptance-gate review — 27 November 2026

A further source-level inspection of the committed v0.2 script was completed against Varaiya (2013) and the SUMO TraCI lane-count definitions.

### 8.1 Halting count is not automatically the Varaiya movement queue

The script currently sets:

- upstream queue: `current["halting"]`;
- downstream movement queue: `downstream_count["halting"]`;
- halting threshold: speed < 0.1 m/s.

SUMO defines `getLastStepHaltingNumber` as the number of vehicles with speed below 0.1 m/s. This is a stopped-vehicle measure. Varaiya (2013), by contrast, models a separate point queue for each turn movement and defines the movement weight as:

`w(l,m) = x(l,m) - sum_p r(m,p) * x(m,p)`

The paper's queue state is the number of vehicles waiting for each turn movement in its store-and-forward model; it does not define (x(l,m)) as SUMO's halting-vehicle count. Therefore, v0.2 currently computes a **halting-queue proxy weight**, not an automatically canonical Varaiya movement weight. The script already reports total route-intent vehicles separately, but does not use that quantity in the weight.

Required treatment in a future version:
1. Retain total route-intent vehicles and halting vehicles as separate observations.
2. Retain lane-compatible and lane-incompatible counts as separate observations.
3. Calculate any candidate upstream/downstream weight variants using the same queue definition on both sides.
4. Label the halting-only result as a sensitivity/operational proxy unless a defensible equivalence to the point-queue state is established.
5. Do not label a saturation-flow-weighted stage score as computed: v0.2 correctly leaves saturation flows uncalibrated and does not calculate Varaiya's phase pressure (gamma(S)).

The total route-intent count is a candidate approximation to (x(l,m)), but it is not automatically accepted either: lane serviceability, physical link storage and the treatment of lane-incompatible vehicles still require justification.

### 8.2 Current reconciliation is edge-count-level, not vehicle-ID/lane-level

The dynamic code compares, for each incoming edge, the sum of SUMO lane vehicle counts and halting counts with route-assigned movement totals. It does not compare the actual vehicle-ID sets from each lane with the IDs assigned to each movement queue, nor does it produce a sampled per-vehicle assignment audit.

Consequently, equal edge totals alone do not prove that every vehicle has been assigned to the correct movement queue exactly once. A future version should add lane-level ID-set reconciliation (or an equivalently auditable sampled vehicle-assignment record), with explicit categories for:
- assigned to exactly one movement;
- route transition unmatched to a network connection;
- route-intent movement present but no matching queue specification;
- terminal-route vehicle;
- vehicle on an internal connector lane, outside the external-link queue state.

### 8.3 Final console acceptance message omits unmatched runtime events

The v0.2 final success condition checks edge reconciliation failures, runtime pre-check errors, remaining expected vehicles, teleports and static unmatched route transitions. It does **not** check:
- `sampled_unmatched_study_vehicle_events`;
- `sampled_unmatched_network_vehicle_events`;
- `sampled_terminal_study_vehicle_events`.

The run can therefore print its completion message even if one of these sampled runtime event counters is non-zero, provided the other conditions pass. This does not invalidate the raw counters, but it makes the final console label too permissive.

Until corrected, do not use the final `RESULT` line as the acceptance decision. Inspect all three counters in `run_summary.json` and require an explicit explanation for any non-zero value. A future version must include the relevant unmatched-event counters in its acceptance gate.

### 8.4 Runtime phase check is not a full loaded-program identity check

v0.2 confirms that the active program ID is present among the loaded program logics and that loaded phase-state strings have the expected width. It does not compare the complete loaded phase sequence and durations against the selected network XML program, or record the current phase index, current state string and simulation time during the observer run.

A future version should record these runtime values and compare the loaded program's phase sequence, state strings and durations with the exact selected XML program before accepting the run.

### 8.5 Current decision and versioning

**Decision: v0.2 remains a diagnostic candidate only.** Preserve v0.1 and v0.2 unchanged. Do not use its `varaiya_movement_weight_veh` field as validated canonical Max-Pressure evidence.

A future v0.3 should address the queue-definition alternatives, lane-serviceability split, lane/vehicle-ID reconciliation, runtime unmatched-event acceptance gate and exact loaded TLS program comparison. Run syntax compilation and static tests before any SUMO execution. The dynamic run should then be checked against the same exact network/route hashes.

### References

Varaiya, P. (2013). Max pressure control of a network of signalized intersections. *Transportation Research Part C: Emerging Technologies, 36*, 177–195. https://doi.org/10.1016/j.trc.2013.08.014

Eclipse SUMO. (n.d.). *Lane value retrieval*. SUMO documentation. https://sumo.dlr.de/docs/TraCI/Lane_Value_Retrieval.html
