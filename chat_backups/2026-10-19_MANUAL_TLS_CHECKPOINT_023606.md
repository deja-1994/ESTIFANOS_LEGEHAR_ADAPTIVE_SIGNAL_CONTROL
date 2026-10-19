# Legehar manual movement validation and TLS handoff — 2026-10-19

Assistant-authored project checkpoint; not a verbatim transcript. No network files were modified in this chat.

## User confirmations
- All four U-turn movements in the latest target junction are permitted.
- Removal of the second right-turn connection from `758179886#0_1` was intentional.
- Three main-junction right turns should be permitted while the main signal is red, but pedestrian yielding/stopping should be retained in the model where pedestrians are represented.
- The physical slip-lane bypass should not be treated as another permitted-right-on-red TLS movement.

## Latest upload audited
- File: `corridor_legehar_3lane.net.xml(20261019-023606).gz`
- SHA-256 of decompressed XML: `c6ed044cbbfdfac8a952f18979b561da9f70de44e54a9e6d3eab81fe7224071a`
- 190 junctions, 192 non-internal edges, 1240 connection elements.
- Target `cluster_1110769756_1110777059_1811020944_1811020991` is still `type=priority` in this uploaded file, with no `tlLogic` and zero TLS-controlled connections.
- User's subsequent NetEdit screenshot shows `type=traffic_light`, `tlType=static`, and `tl` set. This is a later GUI state not yet represented by the uploaded 02:36:06 XML. Status bar shows F5/recompute pending. Save/recompute and upload the resulting exact file before claiming TLS exists in the saved network.

## Structural lane/connection audit
- 21 direct target-junction movements: 8 straight, 6 left, 3 right, 4 U-turns.
- All 21 direct physical movements match those in the earlier 02:20:42 snapshot that had a generated TLS; only the TLS attributes/logic differ.
- All 14 incoming target lanes have at least one direct outgoing connection; all 11 outgoing lanes have at least one onward connection.
- Basic lane/edge/via references resolve; no dangling references found in static XML checks.
- All four U-turn movements are accepted by user confirmation.
- `758179886#0_1` has no right-turn connection; intentional per user.

## Exact right-turn behavior to implement
- Permitted main-junction turn 1: `E0_0 -> 758179882_0` (dir=r).
- Permitted main-junction turn 2: `758179894#0-AddedOffRampEdge_0 -> 758179889#0_0` (dir=r); this lane also has a straight connection to `758179882_0`, so a straight vehicle can physically queue-block a right-turning vehicle. `uncontrolled` is movement-level permission, not a bypass lane.
- Permitted main-junction turn 3: `758179886#0_0 -> 758179887_0` (dir=r).
- Slip bypass is separate upstream: `1175387137#1-AddedOffRampEdge.51` lanes 0 and 1 -> `42656216#0` lanes 0 and 1 (dir=R), then `42656216#0` -> `E2`. This bypasses the target TLS.
- In this upload, `758179884_0 -> 758179887_0` is a straight connection, not a right turn. Do not mark it uncontrolled as a permitted right-turn connection. The separate bypass is the slip-lane representation.
- The previous generated-TLS snapshot maps the three main right turns to link indices 4, 9, 15 respectively, but do not reuse those indices after modifying connections; recompute/clean states and re-audit indices.

## NetEdit guidance
- Save As a development copy before editing.
- Press F5 to recompute junction/connection logic; then in Traffic Light mode (`T`) click the uncontrolled junction to create/activate a TLS program.
- For per-movement red-independent turns, inspect each connection (Inspect mode `I`, Show Connections/Alt+6) and set `uncontrolled=true`. Official SUMO attribute help defines `uncontrolled` as making a connection not TLS-controlled despite its node being controlled.
- Do NOT Shift-click the connection to implement the turn. In NetEdit connection mode, Shift-click sets `pass=true`, meaning vehicles passing that connection do not wait; this is not equivalent to a movement being uncontrolled by the TLS.
- After connection changes, clean/recompute TLS states and verify every phase-state vector length matches current link indices.
- No explicit pedestrian crossings are present in this network. Pedestrian-yield behavior cannot be tested until crossings and pedestrian demand are represented, or must be documented as out of scope.

## Demand/route status
- Current repository `02_sumo_model/network/working/corridor.sumocfg` references only `corridor_legehar_3lane.net.xml.gz`; it has no route file configured.
- Repository has older `2026-10-03-11-10-22/osm.passenger.trips.xml`, paired with the original `osm.net.xml.gz`. Do not assume it is compatible with the modified corridor network; test edge IDs and routes before reuse.
- Route-defined turning proportions, actual route completion, and simulation runtime remain unvalidated.

## Signal timing status
- Project notes contain a tentative 39/6/39/6 (90-second) structure, while an earlier auto-generated candidate has 10 phases (32/3/6/3/1 repeated twice, also 90 seconds). Neither should be claimed as the verified field plan until signal-group mapping and Kebede (2020) Figure 4.14 are reconciled.
- After topology/TLS validation, map all 21 link indices to the two intended green groups and ensure conflicting movements do not receive simultaneous permissive green; then establish the fixed-time baseline.

## Next step
User should recompute (F5) and save the NetEdit `traffic_light` state to a separate development network file, then upload that exact saved file. Audit TLS link mapping/program and configure only the three confirmed permitted-right-turn connections. Then validate demand/routes and simulate before proceeding to adaptive control.