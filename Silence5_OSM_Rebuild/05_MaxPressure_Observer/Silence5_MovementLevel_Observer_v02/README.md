# Silence5 Movement-Level Max-Pressure Observer v0.2

## Purpose and status

Read-only, route-aware movement-level observer for the Silence5 FT90 diagnostic candidate. It does not change traffic lights, vehicle routes, or network files.

**Status:** static mapping PASS; full Windows SUMO/TraCI observer run NOT YET EXECUTED. Do not call the dynamic observer validated until live queue reconciliation and run-summary checks pass.

## Fixed input identity

| Input | SHA-256 |
|---|---|
| Network `Silence5_FT90_working.net.xml` | `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f` |
| Routes `Silence5_8506_working.rou.xml` | `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba` |

The script stops if the network or route hash differs. It reads the configured paths from `Silence5_FT90_Visual.sumocfg`.

## Windows execution

Run PowerShell from the project root:

```powershell
$script = Join-Path $PWD "Silence5_OSM_Rebuild\05_MaxPressure_Observer\Silence5_MovementLevel_Observer_v02\Silence5_MovementLevel_MP_Observer_v02.py"

# Static network/route mapping only; does not start SUMO
& ".\.venv\Scripts\python.exe" $script --static-only

# Full read-only TraCI observer, with explicit reproducible seed
& ".\.venv\Scripts\python.exe" $script --seed 42
```

Set `SUMO_HOME` to the SUMO 1.27.1 installation. The script starts `sumo.exe`, uses 1-second simulation steps, samples queues every 5 seconds, and stops when SUMO has no expected vehicles or the 7,200-second ceiling is reached.

## v0.2 validation improvements

- Adds `--seed` (default 42) and records the selected seed in the run summary.
- Checks that each TLS XML linkIndex set is contiguous and matches the expected link-group count.
- Checks static phase-state string widths against the expected TLS link count.
- Compares each runtime `getControlledLinks()` group against the exact XML `linkIndex` mapping of incoming lane, outgoing lane, and `via` lane.
- Confirms the active runtime program is present among the loaded program logics.

The expected runtime lane tuples were cross-checked against the user's recorded SUMO/TraCI output for all 49 groups (16 Legehar, 16 St.Joseph, 17 St.Stephen): zero mismatches. The v0.2 runtime check itself still requires execution on the user's Windows SUMO installation.

## Queue and pressure definitions

- Each active vehicle is classified by current external edge and next route edge.
- The route edge pair must match an actual SUMO external-to-external connection.
- Lane compatibility is recorded separately from route intention.
- Partially controlled movement groups are split by incoming lane; lane-unresolved groups are diagnostic and not eligible for signal pressure.
- Halting queue threshold: speed below 0.1 m/s.
- Sampling interval: 5 seconds.

The observer reports the unweighted Varaiya movement weight:

`w(l,m) = x(l,m) - sum_p r(m,p) * x(m,p)`

Turning proportions `r(m,p)` are derived from the assigned route file. They are not field-observed turning proportions.

Saturation flows are not assumed or invented. The script does not compute saturation-flow-weighted phase pressure, select signal stages, or implement a controller.

## Outputs

Each run creates a timestamped folder containing:

- `movement_mapping.csv`
- `movement_queue_mapping.csv`
- `downstream_movement_mapping.csv`
- `route_turning_proportions.csv`
- `route_transition_validation.csv`
- `route_terminal_links.csv`
- `tls_phase_mapping.csv`
- `phase_conflict_review.csv`
- `static_audit_summary.json`
- Full-run only: `movement_queue_timeseries.csv`
- Full-run only: `edge_queue_reconciliation_timeseries.csv`
- Full-run only: `run_summary.json`

## Known limitations

- The conflict report currently checks protected `G` indications; it is not a complete permissive-`g` or intergreen safety review.
- The St.Joseph phase-7 protected-green foe conflict remains unresolved; no signal edits are authorised by this observer.
- Saturation-flow calibration is outstanding.
- Full dynamic queue reconciliation, route/vehicle-state validation, teleports, arrivals, departures, and remaining vehicles must be reviewed before accepting the observer.
