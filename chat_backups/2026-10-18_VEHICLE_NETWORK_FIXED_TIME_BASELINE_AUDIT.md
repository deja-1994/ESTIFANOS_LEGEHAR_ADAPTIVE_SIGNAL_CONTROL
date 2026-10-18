# Vehicle-network and fixed-time baseline audit — 2026-10-18 (Asia/Shanghai)

This is an assistant-written checkpoint summary, not a verbatim transcript. It records a read-only review of the researcher's supplied `compare_tls_networks.py` output, current tracked SUMO configuration files, and Aregay Fkadu Kebede's 2020 thesis. No network, route, demand, or SUMO configuration file was changed in this review.

## User's requested direction

Use Kebede's document as the source for the existing signal phase/cycle timing because the researcher believes the geometry and signal timing have not changed. Manually validate the vehicle network and fixed-time baseline before progressing to adaptive control.

## Timing evidence from Kebede (2020)

Source: *Evaluation of Adaptive Traffic Signal Control Using Traffic Simulation: A case study in Addis Ababa, Ethiopia*, Section 4.2.1, Figure 4.14, PDF page 59 (printed page 40), captioned “Existing Traffic Signal Timing Plan for the intersections.”

The thesis states that the existing scenario was run without introducing changes and shows the existing signal timing plans for St. Estifanos, St. Joseph, and Legehar. Earlier in the model-development section, the author states that Legehar AM-peak traffic and signal timing data were collected by the author on a normal weekday over approximately 1.5 hours.

### Visual reading of the Legehar panel

The figure shows six signal groups. The following green windows are read visually from the plotted labels; they are not copied from a numerical timing table:

| Signal group | Green start (s) | Green end (s) | Approximate yellow interval shown |
|---|---:|---:|---|
| LG_6 | 0 | 84 | 84–87 |
| LG_7 | 0 | 52 | 52–55 |
| LG_3 | 55 | 132 | 132–135 |
| LG_5 | 90 | 132 | 132–135 |
| LG_8 | 135 | 169 | 169–172 |
| LG_1 | 172 | 202 | 202–205 |

The final yellow interval appears to end at approximately 205 s. If Figure 4.14 depicts one complete cycle, this visually suggests a Legehar cycle of approximately 205 s. The thesis text extraction does not provide a separate explicit numeric cycle-length statement for Legehar, so the 205 s interpretation must be labelled as inferred from the figure and confirmed before encoding.

### Unresolved timing discrepancy

The project's earlier notes describe Legehar as four phases of approximately 39/6/39/6 s (90 s total), with Phase 0 serving Stadium + Mexico and Phase 2 serving Legehar + Bherawi. This does not match the visual Legehar signal-group schedule in Figure 4.14. Do not silently combine these timing plans. Treat Kebede Figure 4.14 as the requested reference, but reconcile the timing interpretation and map LG_1/LG_3/LG_5/LG_6/LG_7/LG_8 to actual current SUMO movements before coding. Signal groups must not be assumed to equal SUMO phases.

## Read-only network comparison supplied by the researcher

### Original network snapshot
- File: `2026-10-03-11-10-22/osm.net.xml.gz`
- Junctions: 200
- Connections: 1,228
- TLS logic blocks: 0
- Traffic-light junctions: 0
- Connections with a TLS `tl` attribute: 0
- Target junction `cluster_1110769756_1110777059_1811020944_1811020991`: type `priority`

Target incoming lane IDs in this snapshot:
- `758179884_0`, `758179884_1`
- `758179881#0_0`
- `758179888_0`, `758179888_1`
- `758179886#0_0`, `758179886#0_1`

### Current working network snapshot
- File: `02_sumo_model/network/working/corridor_legehar_3lane.net.xml.gz`
- Junctions: 190
- Connections: 1,265
- TLS logic blocks: 0
- Traffic-light junctions: 0
- Connections with a TLS `tl` attribute: 0
- Target junction remains type `priority`

Target incoming lane IDs in this snapshot:
- `758179884_0`, `758179884_1`, `758179884_2`
- `E0_0` through `E0_3`
- `758179894#0-AddedOffRampEdge_0` through `_2`
- `758179886#0_0` through `_3`

### Interpretation

The target coordinates appear similar, but the incoming-edge and lane structure differs materially between the two network files. In the current working network, `758179881#0` and `758179888` are absent from the target's incoming list, while `E0` and `758179894#0-AddedOffRampEdge` appear instead. Lane counts also differ. Therefore, unchanged physical geometry/topology has not been established; the current lane-level movements must be reconciled against the source map and physical junction before transferring signal-group assignments.

Both network files currently lack a functioning SUMO traffic-light program. A junction of type `priority` with no `tlLogic` definitions and no TLS-controlled connections is not a functioning fixed-time signal controller.

## Vehicle-demand and configuration status in the tracked repository

- `02_sumo_model/network/working/corridor.sumocfg` references only `corridor_legehar_3lane.net.xml.gz` under `net-file`. It has no `route-files`, `additional-files`, or output definitions.
- `02_sumo_model/network/working/corridor.netecfg` points to that same working network.
- The older `2026-10-03-11-10-22/osm.sumocfg` loads `osm.net.xml.gz` and `osm.passenger.trips.xml`, with outputs under the older dated folder.
- The older trips file was generated for the old OSM network path. It is not currently loaded by `corridor.sumocfg`, and compatibility with the modified corridor network has not been demonstrated. Check trip `from`/`to` edges and SUMO route resolution before reusing it. Do not use `ignore-route-errors=true` to conceal unresolved routes.
- The network XML itself does not contain vehicle demand; demand must be provided by a compatible external route/trip/flow file.

## Fixed-time baseline readiness

**Status: NOT READY / NOT YET REPRODUCIBLE.**

Blockers:
1. No `tlLogic` definition, no traffic-light junction, and no controlled connections.
2. The target incoming edges/lane connections differ from the previously documented approach list.
3. Kebede Figure 4.14's visual Legehar timing schedule conflicts with the project's earlier 90 s / four-phase note.
4. The current `corridor.sumocfg` does not load a vehicle-demand file.
5. Route compatibility and a strict SUMO runtime test have not been demonstrated by this review.

No SUMO simulation was run in this review. The findings are based on the supplied local command output, tracked GitHub text/configuration files, and visual inspection of the thesis figure. This does not establish the current Windows working-tree state beyond the command output supplied by the researcher.

## Required next actions

1. Preserve the local working network and configuration; do not overwrite them with an older GitHub/OSM snapshot.
2. In NetEdit, reconcile the target junction's current incoming approaches and lane-to-lane connections with the actual physical geometry and permitted movements. In particular, resolve the missing expected edges `758179881#0` and `758179888`, and verify the added incoming edges `E0` and `758179894#0-AddedOffRampEdge`.
3. Confirm the meaning and full-cycle interpretation of Kebede Figure 4.14. Resolve the approximately 205 s visual reading against the prior 90 s note. Do not infer movement directions from edge IDs or assign signal groups to links by name alone.
4. In NetEdit, create the traffic-light junction/program and controlled connections only after the movements and phase compatibility are verified. Re-run a read-only TLS audit and require nonzero, internally consistent counts.
5. Add or generate demand compatible with the current network. Verify trip endpoints and route connectivity; explicitly reference the chosen demand file in `corridor.sumocfg`.
6. Run SUMO with route errors visible and inspect insertion, arrivals/departures, teleports, warnings, and remaining vehicles. Do not interpret a run with no vehicles as a traffic baseline.
7. Establish the fixed-time baseline with documented demand, simulation horizon, warm-up, seed, and metric definitions. Record delay, waiting-time increments, travel time, queue length, throughput, completed trips, and remaining vehicles. Repeat runs where feasible.
8. Only after the fixed-time baseline is validated, continue to the simple adaptive benchmark and then the movement-level Max Pressure observer.

## Evidence labels

- Kebede Figure 4.14: literature-reported existing timing plan; individual timing windows above are visually read from the figure.
- Network counts and incoming lane lists: reported by the researcher's read-only comparison script.
- Tracked SUMO configuration contents: verified from the current GitHub files.
- Route compatibility, full runtime validity, and baseline metrics: not yet verified.
- No network or simulation input was modified by this audit.
