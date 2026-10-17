# Project handover — 2026-10-17 19:43 (Asia/Shanghai)

This is a concise project checkpoint summary, **not a verbatim transcript**. It records the latest uploaded NetEdit candidate audit and GitHub documentation updates.

## Project

- Project: Estifanos–Legehar Adaptive Traffic Signal Control, Addis Ababa, Ethiopia.
- Authoritative repository: https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
- Branch: `master`.
- Research sequence remains: fixed-time baseline → simple adaptive benchmark → movement-level Max Pressure observer → corridor coordination → DQN/RL → optional constrained LLM.
- Do not jump to advanced control before the network, TLS, demand, and fixed-time baseline are validated.

## Latest user-uploaded candidate examined

Local uploaded file: `corridor_legehar_3lane.net.xml(20261017-114301).gz`.

- Embedded NetEdit generation timestamp: 2026-10-17 19:40:47 +08:00.
- Compressed size: 91,296 bytes.
- Compressed SHA-256: `12c67080a31d7ad0f6dde5911374ae3c794c26fdccf06d03f8e019ce2042b9d3`.
- Decompressed XML size: 677,980 bytes.
- Decompressed XML SHA-256: `df029ef26c1acab415c0b364e2a8bc5df197ea5768b32d4d006db6185c45dee6`.
- The gzip decompressed and XML parsed.
- Structural inventory: 694 edge elements (193 non-internal, 501 internal), 189 junctions, 1,034 lane records, 1,258 connections.
- Zero `tlLogic` definitions, zero `type="traffic_light"` junctions, and zero TLS-controlled connections.
- No missing non-internal edge endpoints, missing connection edge references, invalid connection lane indices, duplicate edge/junction IDs, duplicate connection records, or non-internal connection endpoint mismatches were found.
- This is a structural XML audit, not a full SUMO runtime validation. SUMO `sumo`, `netconvert`, and Python `sumolib` were unavailable in the review environment.

## Screenshot evidence

The supplied NetEdit screenshot shows **Edit Connections** mode with **“No lane selected.”** The visible linework is the connection-editor display; it does not independently prove conflict or correctness. The save log reports **“0 traffic light(s) computed.”** Use **Select Conflicts** and **Select Dead Ends** diagnostically and inspect any selection in context. Do not Ctrl-click unless intentionally creating a conflicting connection.

## Legehar junction findings

Target: `cluster_1110769756_1110777059_1811020944_1811020991`.

- Junction exists, name `legehar`, type `priority`, coordinates `(345.03, 673.99)`.
- Actual incoming edges are `758179884`, `758179886#0`, `758179894#0-AddedOffRampEdge`, and `E0`.
- Documented expected incoming edges `758179881#0` and `758179888` are absent. The mismatch also appears in the previous uploaded candidate and tracked historical backup; reconcile against source geometry/map instead of guessing or renaming.
- The latest candidate has 21 direct lane-to-lane connection records at Legehar: 2 from `758179884`, 8 from `758179886#0`, 6 from `758179894#0-AddedOffRampEdge`, and 5 from `E0`.
- Critical unresolved movement: `758179884_0` has no outgoing connection. The documented movement map expects `758179884` to have a right turn to `758179885#0` and a U-turn to `758179882`; neither direct connection exists in this candidate. Confirm against actual permitted geometry before editing.
- At outgoing edges, `758179882_0`, `758179887_0`, and `758179887_1` have no onward connections. Determine whether these are intended terminal/lane-drop cases or broken continuity.
- Candidate includes `t)-coded connections from `758179886#0_3` to both lanes of `758179885#0`; verify intent rather than assume correct or incorrect.
- All five lanes of `-E3.199` retain `endOffset="3.00"` and no `stopOffset`. The 3.0 m setback is a provisional modelling assumption, not a verified design standard or field measurement.

## Geometry screening flags

These are review flags, not automatic errors:
- 19 non-internal lane records below 5 m across 8 edges.
- 34 non-internal lane records have no outgoing connection.
- 75 lane records differ by more than 1 m between configured length and a simple polyline-length calculation from `shape`.

Inspect geometry and lane continuity in NetEdit; do not mass-correct values based only on these screens.

## Traffic demand and baseline

The tracked `02_sumo_model/network/working/corridor.sumocfg` has a `net-file` entry only and no `route-files` or `additional-files` entry. The latest local config was not uploaded with this candidate, so it is not verified whether local configuration changes were saved. The network itself has no route/trip/vehicle/flow elements. The old `osm.passenger.trips.xml` references a different `osm.net.xml.gz` and must not be presumed compatible.

## GitHub changes completed and verified

- Added [`chat_backups/2026-10-17_UPLOADED_NETWORK_AUDIT_1940.md`](https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL/blob/master/chat_backups/2026-10-17_UPLOADED_NETWORK_AUDIT_1940.md).
- Updated [`chat_backups/README.md`](https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL/blob/master/chat_backups/README.md) to index the latest audit.
- Latest commit at checkpoint creation: `b73697e96789aa6189db9bd2b562786aaaaa35fd`.
- The uploaded network binary has **not** been committed or promoted over the tracked working network. The audit is documentation only; the candidate remains local to the conversation upload.

## Next actions

1. Preserve the candidate separately and re-check that the local network/config paths are the intended ones.
2. Inspect `758179884_0` in NetEdit; confirm the right turn to `758179885#0` and U-turn to `758179882` from geometry and actual legal movements before creating connections.
3. Reconcile missing expected IDs `758179881#0` and `758179888` with the source map and actual approach topology.
4. Inspect the three outgoing lane continuity flags and use **Select Conflicts** / **Select Dead Ends** without assuming the selections are automatically errors.
5. Once movements are verified, define and audit TLS phases and controlled links; then add compatible demand to the current corridor configuration.
6. Run a full SUMO runtime load/route validation and establish a reproducible fixed-time baseline.
7. Do not start Max Pressure, DQN, or LLM experiments until those prerequisites pass.

## Decision

**Keep the latest candidate unpromoted.** XML/reference checks passed, but the approach-ID mismatch, missing documented movements from `758179884`, downstream continuity flags, zero TLS, and absent demand in the tracked configuration remain unresolved.
