# ChatGPT Research Continuity Backup
## Independent review of uploaded Legehar downstream audit v02 ZIP
**Review date:** 27 November 2026
**Repository:** https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
**Branch:** research-continuity/2026-11-26
**Uploaded artifact:** Legehar_RouteDownstream_v02.zip

### 1. Archive integrity and contents

The uploaded ZIP was read directly from the conversation attachment. It is 19,158 bytes, contains exactly seven unique files, and passed ZIP CRC testing (Python ZipFile.testzip returned None). Files:
1. Audit_Summary_v02.txt (1,382 bytes)
2. Legehar_Downstream_Lane_Path_Trace_v02.csv (5,516 bytes)
3. Legehar_Movement_Route_Coverage_v02.csv (1,612 bytes)
4. Legehar_Route_Downstream_Outcomes_v02.csv (2,947 bytes)
5. Legehar_Unmapped_Downstream_Pairs_v02.csv (48 bytes)
6. Legehar_Unmapped_Movement_Pairs_v02.csv (39 bytes)
7. Legehar_Vehicle_Traversal_Audit_v02.csv (225,486 bytes)

### 2. Hash and execution summary

The summary file records network SHA-256 `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f` and route SHA-256 `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`, matching the expected checkpoint hashes.

Counts from the summary:
- 172 network edge elements; 60 external edges.
- 393 connection records; 185 external-to-external lane connections.
- 4 Legehar incoming edges; 4 outgoing edges.
- 23 lane-level Legehar movement connections; 15 movement groups.
- 8,506 vehicle route elements; 0 flow elements; 0 unresolved vehicle routes.
- 4,174 Legehar transition occurrences; 4,174 unique vehicle IDs.
- 0 vehicles with multiple Legehar transitions.
- All 15 movement groups have route demand.
- 0 unmapped Legehar movement pairs; 0 unmapped downstream route pairs.
- 29 downstream lane-path records; 23 route downstream outcome groups.

Independent arithmetic checks from the CSVs:
- Movement route-transition counts sum to 4,174.
- Downstream outcome counts sum to 4,174.
- Vehicle audit has 4,174 rows and each row has one Legehar transition; no multiple-traversal flags.
- Within-approach route proportions sum to 1.0 for each of the four approaches.
- ZIP contains seven unique entries and passes CRC validation.

### 3. Movement coverage and route-derived proportions

The 15 movement groups comprise 8 controlled movement groups with 16 lane connections and 7 uncontrolled movement groups with 7 lane connections. Controlled movement groups carry 3,717 route transitions (89.05%); uncontrolled groups carry 457 (10.95%). `control` is based on the presence/absence of TLS attributes in the SUMO network; this does not by itself establish real-world legal permission or conflict priority.

Route-derived within-approach proportions (not field observations):

| Incoming edge | Outgoing edge | Route count | Proportion | SUMO dir | Control | Legehar linkIndex |
|---|---|---:|---:|---|---|---|
| Bherawi-Incoming | Stadium-Outgoing | 720 | 55.4% | l | controlled | 14;15 |
| Bherawi-Incoming | Cherkos-Outgoing | 329 | 25.3% | s | controlled | 12;13 |
| Bherawi-Incoming | Mexico-Outgoing | 226 | 17.4% | r | uncontrolled | — |
| Bherawi-Incoming | Bherawi-Outgoing | 24 | 1.8% | t | uncontrolled | — |
| Cherkos-Incoming | Bherawi-Outgoing | 532 | 71.0% | s | controlled | 5;6;7 |
| Cherkos-Incoming | Mexico-Outgoing | 166 | 22.2% | l | controlled | 8 |
| Cherkos-Incoming | Stadium-Outgoing | 32 | 4.3% | r | uncontrolled | — |
| Cherkos-Incoming | Cherkos-Outgoing | 19 | 2.5% | t | uncontrolled | — |
| Mexico-Incoming | Stadium-Outgoing | 953 | 75.6% | s | controlled | 9;10 |
| Mexico-Incoming | Bherawi-Outgoing | 204 | 16.2% | l | controlled | 11 |
| Mexico-Incoming | Cherkos-Outgoing | 69 | 5.5% | r | uncontrolled | — |
| Mexico-Incoming | Mexico-Outgoing | 34 | 2.7% | t | uncontrolled | — |
| Stadium-Incoming | Mexico-Outgoing | 444 | 51.3% | s | controlled | 0;1;2 |
| Stadium-Incoming | Cherkos-Outgoing | 369 | 42.6% | l | controlled | 3;4 |
| Stadium-Incoming | Stadium-Outgoing | 53 | 6.1% | t | uncontrolled | — |

SUMO `dir` labels are retained as reported. Do not infer the `t` movements are U-turns without inspecting geometry and SUMO's direction semantics for the actual network.

### 4. Downstream findings

The route downstream outcomes sum to 4,174:
- `NEXT_SIGNALIZED_JUNCTION`: 723 transitions (17.32%). All are from three Legehar movements into `Stadium-Outgoing`: Bherawi-Incoming→Stadium-Outgoing 61; Cherkos-Incoming→Stadium-Outgoing 21; Mexico-Incoming→Stadium-Outgoing 641. The route edge sequence represented is Stadium-Outgoing → 1176305611#0 → Legehar-Incoming → St.Joseph-Outgoing.
- `ROUTE_END_ON_LEGEHAR_OUTGOING_EDGE`: 1,709 (40.94%): 870 ending on Mexico-Outgoing, 786 on Cherkos-Outgoing, 53 on Stadium-Outgoing.
- `ROUTE_TERMINAL`: 1,742 (41.73%): route ends recorded on E11 (760), -163598660#1 (446), E12 (423), and Gotera-Outgoing (113). This means the route sequence ended without encountering a later TLS in this audit; it must not automatically be interpreted as a physically terminal network edge.

The 29 lane-path trace records contain 21 `NETWORK_TERMINAL` statuses and 8 `NEXT_SIGNALIZED_JUNCTION` statuses. The lane-path trace includes two structural lane paths from Stadium-Incoming→Stadium-Outgoing to St.Joseph, but the route-outcome file has all 53 route transitions for that movement ending on Stadium-Outgoing. This is an important distinction: structural network connectivity does not mean route demand actually uses that path.

The 723 route sequences continuing to St.Joseph are route-derived intent, not observed traffic and not runtime trajectories.

### 5. Critical defect found in v02 route path output

All three `NEXT_SIGNALIZED_JUNCTION` rows in `Legehar_Route_Downstream_Outcomes_v02.csv` show a duplicated `Legehar-Incoming` edge:
`Stadium-Outgoing > 1176305611#0 > Legehar-Incoming > Legehar-Incoming`.

The v02 function initializes `path_edges` with the Legehar outgoing edge, appends each non-TLS `to_edge`, then on a TLS transition returns `path_edges + [from_edge]`. At the TLS transition, `from_edge` is already the last element of `path_edges`, so it is appended twice. The route path field is therefore incorrect for the three next-TLS outcome groups. The separate `TLS_transition` field still reports `Legehar-Incoming -> St.Joseph-Outgoing`, and the lane-level trace separately lists the lane connections.

Correction in the script logic: on the TLS branch, return `path_edges` rather than `path_edges + [from_edge]` (or otherwise ensure the current edge is not duplicated). Re-run as a new version, e.g. v03, not over v02, after reviewing the exact current script and input files.

### 6. Critical interpretation limitation: TLS linkIndex candidates are not vehicle assignments

The downstream outcome file reports `next_TLS_link_indices` as `10|11|9` for all 723 vehicles. This is a union of linkIndex values found among lane connections for the edge pair `Legehar-Incoming -> St.Joseph-Outgoing`. The route XML edge sequence does not identify the actual lane traversed by each vehicle. Therefore these are candidate lane-level link indices, not verified individual vehicle assignments. The lane trace maps possible lane paths to candidate St.Joseph link indices 9, 10 and 11.

Also, `linkIndex` is local to a TLS ID. Legehar itself uses link indices 9, 10 and 11 for other movements. Always state the TLS ID alongside a linkIndex; the number alone is ambiguous.

### 7. Other interpretation limitations

- Zero unmapped edge-pair counts prove only that each route edge pair checked has at least one matching external-to-external network connection. They do not prove a unique legal lane assignment or runtime traversability under traffic conditions.
- Lane-path `NETWORK_TERMINAL` is generated when the current `(edge,lane)` node has no successor in the script's filtered external-to-external adjacency map. It should be interpreted as a dead-end for that traced lane in the represented graph, not automatically as proof that the whole edge is terminal.
- Route proportions are derived from the route file. They are not field-observed turning counts.
- The audit does not validate signal stage legality, TLS phase-state strings, actual green service, queue lengths, saturation flows, or vehicle positions.
- The 8,506 route elements are the total parsed vehicle route elements; 4,174 have a Legehar transition. These are distinct counts.

### 8. Decision and next steps

Decision: v02 execution and archive integrity pass; movement route coverage and basic edge-pair coverage pass as a static audit. However, v02 downstream route path text has a confirmed duplication bug, and lane-specific TLS linkIndex assignment is not established. Therefore v02 is not accepted as final downstream-path validation.

Next:
1. Preserve v02 and its ZIP unchanged.
2. Obtain the exact current `audit_legehar_routes_downstream_v02.py`, `Silence5_FT90_working.net.xml`, and `Silence5_8506_working.rou.xml` from the user's working folder to review the actual code and reproduce/fix it.
3. Create `audit_legehar_routes_downstream_v03.py` and a new `Legehar_RouteDownstream_v03` output folder, correcting the duplicated path and clarifying field names/statuses. Preserve v02.
4. Keep TLS linkIndex values scoped to their TLS ID and treat route-derived values as candidate indices unless actual lane/trajectory evidence resolves them.
5. After static mapping is accepted, build a passive TraCI observer that identifies each vehicle's current lane/edge and movement, reconciles vehicle IDs against the movement queues, and records downstream queues at St.Joseph.
6. Only after observer validation, calculate movement-level pressure and assess saturation-flow assumptions. No Max Pressure controller, DQN or LLM is authorized yet.