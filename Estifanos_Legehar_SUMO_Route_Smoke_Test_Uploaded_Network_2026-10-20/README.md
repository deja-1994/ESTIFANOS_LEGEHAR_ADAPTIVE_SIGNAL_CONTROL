# SUMO route smoke test — uploaded three-junction network

Prepared: 2026-10-20

## Network decision

This package uses the uploaded file `Estifanos_Legehar Corridor.net.xml` as the working candidate for this route test, copied without editing to `Estifanos_Legehar_Corridor.net.xml`.

The uploaded network has three traffic-light programs: `Legehar`, `St.Joseph`, and `St.Estifanos`. Each program's phase durations sum to 188 seconds. This is treated as an experimental three-junction timing plan, **not** a verified transcription of the original field signal plan.

The earlier audited snapshot with one 90-second Legehar controller remains a separate reference; do not mix route files and network files across versions.

## Included files

- `Estifanos_Legehar_Corridor.net.xml` — exact uploaded network copied into this package.
- `synthetic_movement_smoke_test.rou.xml` — 11 route definitions and 11 test demand flows.
- `synthetic_movement_demand_schedule.csv` — readable route/demand table with explicit provenance.
- `synthetic_movement_smoke_test.sumocfg` — simulation configuration; 0–1200 s, writes tripinfo and summary outputs.
- `validate_route_topology.py` — validates route edge IDs and all consecutive transitions against the included network.
- `network_manifest.txt` — SHA-256 and network/TLS identity summary.

## Demand design

The file generates **synthetic test demand**, not observed or calibrated traffic. Each of the 11 direct Legehar movements in the uploaded network with direction `s`, `l`, or `r` is assigned 60 veh/h for 900 seconds, with 5-second offsets to stagger departures. Expected nominal count: 15 vehicles per movement, 165 total vehicles before any insertion failures.

The four `dir="t"` U-turn pairs are excluded because their physical/legal permissibility remains unverified. The Stadium/East approach has no direct right-turn movement into the Legehar TLS junction in this network; this test does not invent one. The separate bypass/right-turn route must be mapped independently before it can be used as empirical demand.

Routes are complete boundary-to-boundary paths built from actual external-edge `<connection>` transitions, selected by shortest distance while avoiding an earlier crossing of Legehar and avoiding a loop back through Legehar after the selected movement. They are not measured OD pairs.

## Run locally

```bash
python validate_route_topology.py
sumo -c synthetic_movement_smoke_test.sumocfg
```

Or open the graphical simulator:

```bash
sumo-gui -c synthetic_movement_smoke_test.sumocfg
```

Topology validation does not prove successful SUMO execution. Check SUMO's console for route insertion, TLS program, and junction warnings, and inspect `tripinfo.xml` and `summary.xml` after a successful run.

## Remaining work before a research baseline

1. Confirm the uploaded network version is the version you intend to use for the primary experiment.
2. Validate the signal-group-to-movement mapping and the 188-second plan at all three intersections; do not assume it is the original baseline.
3. Resolve St. Joseph/St. Estifanos office-approach-to-network edge mappings.
4. Confirm the duration represented by office count records before converting counts to vehicles/hour.
5. Map thesis OD zones to network entry/exit edges and transcribe missing Legehar source counts from a legible page.
6. Generate and validate the empirical-demand route file separately from this synthetic smoke test.
