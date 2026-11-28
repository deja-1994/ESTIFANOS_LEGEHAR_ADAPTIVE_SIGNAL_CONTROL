# Silence5 Movement-Level Max-Pressure Observer v0.1

## Purpose

Read-only observer for the current Silence5 FT90 network and its configured route file.
It does not change traffic lights, vehicle routes, or network files.

## Fixed input identity

Network SHA-256:
`b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`

Route SHA-256:
`45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`

The script stops if either configured input differs. Update the expected hash only after a new network/route audit.

## Windows execution

Open PowerShell at the project root:

```powershell
$script = Join-Path $PWD "Silence5_OSM_Rebuild\05_MaxPressure_Observer\Silence5_MovementLevel_Observer_v01\Silence5_MovementLevel_MP_Observer_v01.py"

# Optional: static mapping only, without starting SUMO
& ".\.venv\Scripts\python.exe" $script --static-only

# Full read-only TraCI observer run
& ".\.venv\Scripts\python.exe" $script
```

SUMO_HOME must be set and point to the SUMO 1.27.1 installation. The script uses the existing `Silence5_FT90_Visual.sumocfg`.

## Sampling and queue definition

- Simulation step: 1 second.
- Observer sampling interval: 5 seconds.
- Maximum simulation time: 7,200 seconds, or until SUMO reports no expected vehicles.
- A halting vehicle is defined using speed below 0.1 m/s.
- Each active vehicle is classified by its current external edge and next route edge.
- The edge-to-edge pair must match an actual external SUMO connection.
- Lane compatibility is recorded separately.
- Partially controlled movement groups are split by incoming lane. Lane-unresolved vehicles are retained as diagnostics and are not eligible for signal pressure.

## Outputs

Each run creates a new timestamped folder containing:

- `movement_mapping.csv`
- `movement_queue_mapping.csv`
- `downstream_movement_mapping.csv`
- `route_turning_proportions.csv`
- `route_transition_validation.csv`
- `route_terminal_links.csv`
- `tls_phase_mapping.csv`
- `phase_conflict_review.csv`
- `static_audit_summary.json`
- `movement_queue_timeseries.csv` (full run only)
- `edge_queue_reconciliation_timeseries.csv` (full run only)
- `run_summary.json` (full run only)

## Max-Pressure calculation

The observer calculates the Varaiya movement weight:

`w(l,m) = x(l,m) - sum_p r(m,p) * x(m,p)`

where:

- `x(l,m)` is the halting queue on the upstream movement;
- `r(m,p)` is derived from the configured assigned routes;
- `x(m,p)` is the downstream movement queue.

Turning proportions are therefore **route-assignment-derived**, not field-observed turning proportions.

Saturation flow values are deliberately not invented or assumed. Consequently, the script does not calculate saturation-flow-weighted phase pressure and does not select or implement signal stages. Saturation-flow calibration remains a separate research task.

## Validation status

The static mapping component was executed against the exact network and route files identified above. It found 35,819 mapped route transitions, zero unmatched transitions, and one protected-green conflict in St. Joseph phase 7.

The full TraCI observer run has not yet been executed on the user's Windows machine. Its queue reconciliation and simulation results must be reviewed before calling the observer validated.