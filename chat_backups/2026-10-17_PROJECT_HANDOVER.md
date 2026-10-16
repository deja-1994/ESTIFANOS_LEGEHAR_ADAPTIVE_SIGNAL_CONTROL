# Project handover — 2026-10-17

This is a concise project checkpoint, not a verbatim transcript and not a claim that the newest Windows working tree has been synchronized.

## Project and repository connection

- Project: Estifanos–Legehar Adaptive Traffic Signal Control, Addis Ababa, Ethiopia.
- Authoritative repository: https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
- The connected GitHub account was verified as `deja-1994`; repository access includes push permission.
- Remote branch: `master`.
- Remote HEAD immediately before this checkpoint: `f91356b12ef8eb16bb89941a67d543da189c9234` — “validate Estifanos junction geometry and lane connections”.
- Do not infer the Windows working-tree status from this connector check.

## Network snapshot reviewed

The detailed checks below were run against the user-uploaded snapshot `corridor_legehar_3lane.net.xml(20261016-091259).gz` in the conversation. This is a specific uploaded snapshot, not direct access to the current Windows working directory.

- Decompressed XML size: 691,085 bytes.
- 193 non-internal/non-connector road edges; 197 junctions; 1,265 connection records; 0 `tlLogic` traffic-light programs.
- No connections were found referencing nonexistent edges or out-of-range lane indices.
- 32 lane records had no outgoing connection in this snapshot. Many appear to be terminal/dead-end edges; these must be classified by route and road context, not automatically “fixed” as errors.
- The uploaded compressed file is 90,682 bytes, while the tracked GitHub file is 88,853 bytes. The compressed Git blob hashes differ. Gzip metadata/recompression can cause byte differences, so this alone does not prove XML-level differences. **Do not overwrite the tracked network until the local Git status and intended XML changes are checked.**

## Bole-outgoing intermediate junction 6952119961

In the uploaded snapshot:

- Junction type: `priority`.
- Incoming edge: `224859351#0`, four lanes.
- Outgoing edge: `E3`, four lanes.
- All four direct through connections exist:
  - `224859351#0_0 -> E3_0`
  - `224859351#0_1 -> E3_1`
  - `224859351#0_2 -> E3_2`
  - `224859351#0_3 -> E3_3`
- No evidence currently requires deleting this intermediate junction.

## Google Earth distance and lane-length issue

The user supplied a Google Earth ruler measurement of **220.54 m** along the Bole-outgoing road section.

For the uploaded SUMO snapshot:

- Edge `224859351#0`: each lane has configured length `220.00 m`; its visible lane-shape polyline is approximately `80.15 m`.
- Edge `E3`: each lane has configured length `139.33 m`; its visible lane-shape polyline is approximately `140.02 m`.
- The two visible lane-shape lengths sum to approximately `220.17 m`, 0.37 m from the Google Earth ruler measurement.

This supports the interpretation that the **220 m length may have been assigned to the first segment even though the ruler measures the combined road section**. It does not justify blindly applying a precise length without checking the exact ruler endpoints and SUMO junction-boundary treatment. Before editing, confirm that the ruler spans the beginning of the visible lane on `224859351#0` to the end of the visible lane on `E3`. If confirmed, revise the first segment's assigned length to its own approximately 80–81 m length, keep `E3` near its own approximately 140 m length, then recompute and re-inspect the network. Do not assign 220 m to both segments.

## Other items to inspect, not automatically change

- Main junction `cluster_1642556745_2304667126_2304667130_2304667132` has `type="priority"` and `roundabout="1"`. Verify this marker against the actual intersection form before changing it.
- Two connections at that junction are classified as U-turns:
  - `283562278#4.226_4 -> 224859351#0_3`
  - `757834002_1 -> 224859359#0_2`
  Verify permitted movements from field evidence/signs/markings before retaining or removing them.
- The current uploaded snapshot has zero traffic-light programs. The network is not yet a validated signalized model or fixed-time baseline.
- The repository script `02_sumo_model/network/working/inspect_sumo_junction.py` references edge `1096253618`, which is absent from the uploaded snapshot. Guard the lookup or confirm the intended edge ID before relying on that script with this snapshot.

## Immediate next actions

1. On Windows, run `git status` and preserve any uncommitted network edits before syncing.
2. Compare the current local `corridor_legehar_3lane.net.xml.gz` with the tracked version; do not replace it solely on the basis of differing compressed hashes.
3. In NetEdit, confirm the exact Google Earth measurement endpoints and correct the assigned length of `224859351#0` only after confirming the split: approximately 80–81 m for the first segment and approximately 140 m for `E3`, subject to geometry and SUMO recomputation.
4. Recheck the four lane connections at `6952119961`, the two U-turns, permissions, dead ends, junction shape, and the roundabout marker.
5. Validate the network and traffic-light program before routes/demand and a reproducible fixed-time baseline.
6. Continue in the required research order: fixed-time baseline → simple adaptive benchmark → movement-level Max Pressure observer → corridor coordination → DQN/RL only after validation.

## Evidence discipline

- Google Earth: image-based distance estimate/measurement, not a surveyed road-design plan.
- Lane counts, IDs, connection records and lengths above: SUMO-configured or derived from the uploaded XML snapshot.
- Traffic demand: not validated by this geometry audit.
- The previously discussed Legehar-to-St Joseph flow of 117 veh/h remains an estimate, not observed traffic.
- Engineering validity takes priority over controller complexity. Do not jump directly to DQN or an LLM.


## Configuration cross-check added after commit

- The currently tracked GitHub `corridor.sumocfg` (last remote copy checked) points to `corridor_legehar_3lane.net.xml.gz`.
- The currently tracked GitHub `corridor.netecfg` also points to `corridor_legehar_3lane.net.xml.gz`.
- The `corridor.sumocfg` and `corridor.netecfg` copies attached in this conversation are older snapshots dated 2026-10-05 and point to `corridor_legehar_manual_v1.net.xml.gz`. They are not evidence of the current Windows configuration. Verify the files on Windows before running SUMO; do not replace the current remote configuration with the stale attached copies.


## Windows Git status confirmed by researcher on 2026-10-17

The researcher ran `git status` and `git log -1 --oneline` from:
`C:\\Users\\Administrator\\PyCharmMiscProject\\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`

Reported output confirms:
- Branch `master` is up to date with `origin/master`.
- Local HEAD and origin/master both point to `7d18e66` (`clarify current and stale SUMO configuration snapshots`).
- Three unstaged local modifications are present:
  - `02_sumo_model/network/working/corridor.netecfg`
  - `02_sumo_model/network/working/corridor.sumocfg`
  - `02_sumo_model/network/working/corridor_legehar_3lane.net.xml.gz`
- Nothing is staged. These local modifications have not yet been committed or pushed according to this status output.
- Safe next step: make an external backup of these three files, inspect both configuration diffs and compare decompressed local network XML with the tracked HEAD version. Do not restore/reset or commit/push until the changes are reviewed.


## Network structure comparison result supplied by researcher on 2026-10-17

The read-only script `compare_network_structure.py` compared the current Windows local XML with `origin/master`.

Reported top-level counts:
- Local: 692 edges, 196 junctions, 1,262 connections.
- GitHub: 690 edges, 190 junctions, 1,238 connections.
- Both parsed successfully with XML root `net`.

Important local-vs-remote difference at Bole-Outgoing:
- Local `224859351#0` connects from `cluster_1642556745_2304667126_2304667130_2304667132` to `6952119961`, has four lanes, assigned length `220.00`, and lane shapes of approximately 80 m.
- GitHub `224859351#0` has four lanes, assigned length `79.68`, and similar approximately 80 m lane shapes.
- Local `6952119961` is `type="priority"`, has four internal lanes, and four through connections from `224859351#0` to `E3`.
- GitHub `6952119961` is `type="dead_end"`, has no internal lanes in its junction record, and the four connections to `E3` are absent.
- The local network therefore contains a connectivity correction not present in GitHub, but it also appears to have assigned 220 m to an approximately 80 m edge. Do not discard the local network; inspect and correct the length before approving/pushing.
- The user-supplied Google Earth ruler measurement is 220.54 m for the combined Bole-outgoing road section. The GitHub assigned lengths `79.68 + 139.33 = 219.01 m` are broadly consistent with the combined section. Do not assign 220 m to the first edge and then also retain the continuation length without checking the segment endpoints.
- Comparison reports many other changed edges, junctions and connections (117 added / 93 removed / 2 modified connections; 19 added / 17 removed / 40 modified edges; 12 added / 6 removed / 8 modified junctions). These may reflect NetEdit regeneration and other local geometry edits; each change must not be assumed correct solely because it exists locally.

Next read-only checks:
1. Inspect local `E3` assigned length, lane shapes, and downstream junction/connection.
2. Confirm that `224859351#0` is assigned its own geometry-based length (approximately 80 m) and `E3` retains its own approximately 140 m length, after checking exact Google Earth endpoints and SUMO junction boundaries.
3. Inspect changed connections and dead-end lanes around the affected junctions.
4. Only after review, validate the network and decide what to commit/push. Preserve the local correction.


## Focused Bole-outgoing inspection results from local Windows network (2026-10-17)

The researcher ran `inspect_bole_outgoing_section.py` on the local network. Results:

### Edge `224859351#0`
- From `cluster_1642556745_2304667126_2304667130_2304667132` to `6952119961`.
- Four lanes, all assigned `220.00 m`.
- Lane-shape lengths reported: 80.15 m, 79.42 m, 79.12 m, 78.82 m (mean approximately 79.38 m).
- The edge-level shape polyline length was 104.59 m. This differs from lane-shape lengths because edge shape includes geometry around junction boundaries; do not treat edge-shape polyline length as the lane's driving distance without checking the network representation.
- Four through connections exist, each with a matching lane index, using internal lanes `:6952119961_0_0` through `:6952119961_0_3`.

### Edge `E3`
- From `6952119961` to `cluster_13974765003_270491580_6349457948`.
- Four lanes, each assigned `139.33 m`.
- Lane-shape lengths reported: 140.02 m, 139.56 m, 139.10 m, 138.65 m (mean approximately 139.33 m).
- The edge-level shape polyline length was 153.20 m; it should not be confused with assigned driving length.
- The sum of mean lane-shape lengths for both edges is approximately 218.71 m. Google Earth ruler measurement for the combined road section is 220.54 m, a difference of approximately 1.83 m (0.83%). Confirm exact ruler endpoints before treating this as a geometry error.

### Recommended safe correction
- Backups of all three locally modified files were confirmed in `..ESTIFANOS_LEGEHAR_backup_2026-10-17_before_sync`.
- Do not replace the local network with the GitHub version: GitHub has `6952119961` as `dead_end` and lacks the four through connections, while local has a priority junction and four connections.
- In NetEdit, use the documented **Reset edge length** action on edge `224859351#0` (official docs: https://sumo.dlr.de/docs/Netedit/neteditPopupFunctions.html) to replace the manual `220.00 m` length with its geometry-computed value. Save the network, then re-run the inspection script to verify the edge/lane length values and that the four connections remain.
- SUMO documentation notes that lane lengths can differ from geometric shape lengths and that assigned lane length is shared across an edge's lanes; compare the edge's lane geometry rather than using the full edge-level shape polyline blindly (https://sumo.dlr.de/docs/Simulation/Distances.html and https://sumo.dlr.de/docs/Networks/SUMO_Road_Networks.html).
- The Google Earth 220.54 m measurement is for the combined section, not the first edge alone. Do not set 220.54 m on `224859351#0` while retaining the approximately 139.33 m continuation `E3`.
- After correcting this one length, recheck the downstream movements from `E3`. The reported connections include multiple movements from `E3_0` and `E3_2`, and the exact legal movement permissions must be verified against the real junction before approving them.
