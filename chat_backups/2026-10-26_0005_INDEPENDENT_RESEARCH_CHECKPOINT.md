# Independent Research Checkpoint — 26 October 2026, 00:05 +08

Project: ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL  
Current user-designated network snapshot: `Silence.net.xml`  
Status mode: truth mode; preserve evidence vs assumptions; engineering validity before complexity.

## 1. Current working files and hashes

- Source network `Silence.net.xml`: SHA-256 `abed23127c3d497dcaa3d88dfb6d3d41edfad9ee80734897fbda92d43e763bf7`.
- Route A (original 42-flow trial, byte-identical to uploaded route): SHA-256 `bf4dced5ed682f9ff4bc1b4d2b538321f15eaa3a1a8aa8502608ffccfeeb724b`.
- Route B (single Ghion_T reverse-waypoint removal): SHA-256 `14ff55f338f1938f897f0b1108fb5d2b19889f9b9f97ebb6ecf1c803292c7bd4`.
- Legehar conflict-correction candidate network: SHA-256 `771b31830cfc52be0b3712fcf0b5720dfd0e735e73be2c5545fa8f6b7c4d3ff3`.
- Speed sensitivity candidate (external lanes <=50 km/h; internal lanes <=30 km/h): SHA-256 `e50340c5e4e743a2550b3db70dacbfffeb738b8fe4279687d2e838ddf0591e76`.
- Combined phase/speed candidate, for later factorial testing only: SHA-256 `fdf4360f3d63e4d9d5ad9296e1d5b68a2804175dbd0d9ca3c10e624b396043d2`.

Candidate files are separate artifacts; the uploaded source network has not been modified. The 26 Oct report, 19-sheet workbook, and research ZIP were created locally in the conversation workspace; they have not been committed to this repository.

## 2. Critical snapshot mismatch

The older project instructions/checkpoints refer to Legehar TLS ID `cluster_1110769756_1110777059_1811020944_1811020991`, a different link structure and a separate 90-second timing candidate. The user has now explicitly designated `Silence.net.xml` as the current working network. In that file, the three TLS IDs are `St.Estifanos`, `St.Joseph`, and `cluster_Legehar`; all three static programs have 10 phases and a 188-second cycle. Do not reuse the old TLS ID in scripts without verifying the actual loaded network.

## 3. Static network findings

- XML parse passes: 696 edges (192 external, 504 internal), 368 external lanes, 201 junction records, 1,255 connection records.
- Three traffic-light programs, 10 phases and 188 seconds per cycle.
- Current Legehar phase states have two unique movement-level uppercase-G/G conflict pairs: phase 2 (E0 left vs Bherawi through) and phase 7 (Stadium left vs Mexico through). Phase 2 has two lane-level conflict pairs; phase 7 has one.
- Candidate phase correction changes only four Legehar phase state strings: phases 2, 3, 7, 8. Static request/foes check falls from 2 unique movement conflict pairs to 0. This is NOT runtime validation or clearance certification.
- St. Joseph state position/link index 14 has no connection using it. Do not force it red/remove it until count-to-network mapping and possible missing movement are checked.
- Longest internal connector lanes: St. Estifanos 83.59 m, St. Joseph 52.90 m, Legehar 42.27 m. These are geometry-screening proxies, not surveyed intersection widths. The current program's 1-second all-red interval is not accepted by assumption; actual stop-line/conflict geometry must be verified.
- Source external speed distribution (rounded): 30 km/h 20 lanes, 50 km/h 218 lanes, 80 km/h 18 lanes, 100 km/h 112 lanes. 72 external edges exceed 50 km/h; 38 are on inferred fastest paths for current flow waypoints.
- Speed candidate caps every external lane at 50 km/h and every internal lane at 30 km/h. It does not yet split external approach segments into 30 km/h near-intersection zones. A 30 m zone is provisional with 20/40 m sensitivity alternatives.

## 4. Route and teleport evidence

- The 42-flow route file has 0 explicit `vType` elements. It uses SUMO's default vehicle type unless another type definition is added. The current configuration has no additional-files input.
- All 42 `from/via/to` waypoint chains have existing waypoint edges and a directed path between successive waypoints. SUMO incomplete-flow `via` entries are mandatory waypoints; they do not have to be directly adjacent, so an adjacency-only audit must not label such routes invalid.
- `Ghion_T` includes mandatory reverse waypoint `-160945735`. The inferred path loops through `160945735 -> -160945735 -> 160945735`. Route B removes only this waypoint; a byte-level diff confirms this is the sole route-file change.
- Historical original log: 262 teleport events, 260 associated with `Ghion_T`, simulation end 34,920 s.
- Historical candidate log: 73 teleport events, 0 associated with `Ghion_T`, simulation end 7,199 s.
- These logs have different horizons/completion conditions. Do not report their raw counts as a causal percentage improvement. A matched A/B runner has been prepared for seeds 42–46, same source network, 7,200-second horizon, 300-second teleport threshold and same output metrics.
- Route waypoint reconstruction finds only one flow traversing two signalized TLS, `Megenagna_U` at 10 veh/h across St. Joseph and St. Estifanos. The current trial demand is inadequate to make a convincing corridor-coordination claim.
- Movement audit flags `Bole-L` and `Bole-T` labels as inconsistent with the movements implied by the mandatory waypoints. Current trial flows are not generated from the newer count workbook.

## 5. Count-data discrepancy

Two non-equivalent count representations must remain separate until reconciled:

1. `ESTIFANOS-LEGEHAR(2).xls`: U-turn / Right / Through / Left; timestamps 08:00, 08:15, 08:30, 08:45. Sum is 16,310 passage counts if these are consecutive 15-minute intervals; interval interpretation remains an assumption.
2. Earlier Authority workbook set `Estifanos.xls`, `legar.xls`, `Saint Joseph.xls`: Right / Thru / Left / Peds, no U-turn column; right-turn zeroes are explicit, not automatically missing.

The current approach crosswalk has 6 candidate matches and 6 unresolved rows out of 12. Do not merge the two datasets or silently infer approach/turn mapping from edge IDs. The prior Legehar-to-St. Joseph flow 117 veh/h remains estimated, not observed.

## 6. Movement-level Max Pressure observer prototype

- `max_pressure_observer.py` is a read-only TraCI observer; it does not change TLS phases.
- It uses actual network connections and route next-edge intent to allocate each queue vehicle to at most one movement, estimates downstream turn proportions from active simulated route intentions, logs sample coverage, and treats terminal links separately.
- Pressure variant: `w(i,j) = Q(i,j) - sum_k r(j,k) Q(j,k)`.
- Saturation-flow weighting is intentionally omitted because local saturation-flow data are unavailable. Do not call this a fully calibrated canonical weighted Max-Pressure controller.
- Seven Python unit tests pass: pressure arithmetic, terminal-link handling, terminal share denominator, ambiguous mapping exclusion, current Legehar conflict detection, candidate conflict removal, and TLS/state widths.
- No new SUMO runtime simulation was executed in this environment because SUMO/TraCI are not installed here. Runtime observer validation remains pending.

## 7. Pedestrians, bus stops and priority

- Current network: 0 explicit crossings, 0 walking areas, 0 busStop elements; current test config has no additional-files input.
- A NetConvert heuristic pedestrian-candidate script and empty bus-stop additional-file template are included in the local research package. They are not validated local infrastructure. Review all guessed crossings in NetEdit against real geometry; add bus stops only after actual lane IDs/positions and bus routes/dwell data are verified.
- The network already has many priority junctions. Do not add priority control to signalized intersections blindly; inspect yield/jam hotspots against actual road right-of-way and downstream storage.

## 8. Schedule/progress

Working schedule: October proposal/defence; November network/demand work; December fixed-time baseline; January Max Pressure; February DQN only if prerequisites pass; March corridor coordination/analysis; April thesis writing with a provisional 15 April 2027 target. The official defence/submission status is not verified here.

Working progress estimate remains 30–35%, not a measured project-management metric. A validated fixed-time baseline is not complete. December 31 remains potentially achievable only if November is reserved for network, count mapping and demand validation rather than advanced controllers.

## 9. Immediate next steps

1. Run `RUN_MATCHED_AB_TESTS_5SEEDS.bat`; review completed and unfinished vehicles, teleports by reason, arrivals, running/waiting counts, waiting time, time loss and emergency braking.
2. Verify the Legehar phase correction candidate in NetEdit; then review clearance geometry before adopting any phase count or timing.
3. Reconcile count-source provenance and resolve all six approach mappings.
4. Build a separate count-derived route scenario and document all estimates.
5. Run a reproducible fixed-time baseline.
6. Run the read-only movement-pressure observer and compare several time steps against manual movement queues.
7. Only after these gates pass, compare fixed-time, simple adaptive and Max Pressure. DQN and optional LLM remain later and optional.

## 10. External references

- Varaiya (2013), “Max pressure control of a network of signalized intersections,” DOI: https://doi.org/10.1016/j.trc.2013.08.014
- SUMO Traffic Lights: https://sumo.dlr.de/docs/Simulation/Traffic_Lights.html
- SUMO route definitions: https://sumo.dlr.de/docs/Definition_of_Vehicles,_Vehicle_Types,_and_Routes.html
- SUMO teleportation: https://sumo.dlr.de/docs/Simulation/Why_Vehicles_are_teleporting.html
- SUMO routeSampler: https://sumo.dlr.de/docs/Tools/routeSampler.html
- SUMO Pedestrians: https://sumo.dlr.de/docs/Simulation/Pedestrians.html
- SUMO Public Transport: https://sumo.dlr.de/docs/Simulation/Public_Transport.html
- FHWA Yellow Change Intervals: https://highways.dot.gov/safety/proven-safety-countermeasures/yellow-change-intervals
