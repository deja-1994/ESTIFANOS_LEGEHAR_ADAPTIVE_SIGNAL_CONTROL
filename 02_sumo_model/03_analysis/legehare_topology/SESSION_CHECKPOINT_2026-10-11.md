# Session checkpoint — Legehar corridor geometry (2026-10-11)

**Research:** Transition from Fixed-Time to Adaptive Traffic Signal Control: A Coordination Framework for the Estifanos–Legehar Corridor, Addis Ababa.

**Status:** Geometry construction in progress; **NOT a validated network or simulation baseline**. This document records screenshots and decisions shared in the current session; it does not establish the content of any unpushed, local Windows file.

## Working model and file protection

- Local NetEdit 1.27.1 file shown and repeatedly saved in screenshots:
  `02_sumo_model/network/working/corridor_legehar_3lane.net.xml.gz`.
- Preserve `corridor_legehar_manual_v1.net.xml.gz` and `corridor_osm_v1_RAW_IMPORTED_BACKUP.net.xml.gz` as historical/reference copies.
- **GitHub status at this checkpoint:** the new 3-lane `.net.xml.gz` is **not in the repository** at the time this documentation was committed (remote path returned 404). The actual network bytes remain on the user's local computer. Do not imply that committing this note uploads the geometry.
- NetEdit screenshot messages show the local SUMO and NetEdit configurations were saved by NetEdit, but their local changes are not verified in the remote repository.

## Mexico-side eastbound approach — changed locally

1. Researcher reported **3 actual eastbound lanes** approaching Legehar south of the elevated light rail from an **August 27** site observation (year needs documenting).
2. Earlier manual network represented a four-lane approach `758179894#0-AddedOffRampEdge.63` from J0 to Legehar, length 44.55 m, with an unverified extra turning pocket.
3. In `corridor_legehar_3lane.net.xml.gz`, researcher removed the provisional extra lane using NetEdit. The resulting selected edge shown in screenshots is `758179894#0-AddedOffRampEdge` from `758179894#0-AddedOffRampNode` directly to `cluster_1110769756_1110777059_1811020944_1811020991`, **3 lanes**, **113.50 m modeled length**.
4. Junction chooser returned zero matches for `J0` after that edit. This is consistent with the junction being eliminated during edge recomputation. These are NetEdit screenshots, not a fresh XML audit.
5. Do not call the modeled 113.50 m length a surveyed length. Do not assume that the lane count establishes turn permissions.

## Bherawi / Gambia Street southbound approach — provisionally retained

Screenshot-verified NetEdit edge structure:

| Model element | From → To | Lanes | SUMO length |
| --- | --- | ---: | ---: |
| `1173008679#1` | `484584209` → `J1` | 3 | 49.93 m |
| `1173008679#1.55` | `J1` → `clusterJ2_J3` | 4 | 32.85 m |
| `758179886#0` | `clusterJ2_J3` → Legehar | 4 | 23.91 m |

- The current model has a 3-to-4 lane transition at `J1`. The modeled four-lane section spans **32.85 + 23.91 = 56.76 m**. The ~52.87 m / ~54.80 m Google Earth / Maps marks are rough and have uncertain endpoints; do **not** force the model to those lengths.
- A right/left turn-pocket assignment remains **unverified** from blurred aerial images, photographs, and vehicle positions. The researcher chose a **temporary building-side pocket assumption** to stop geometry iteration today. The most recent session interpretation was western side (driver's right, lane 0 candidate); earlier imagery discussions raised the opposite (driver's left, lane 3). **Side and permitted movement must be rechecked before configuring lane-specific connections or traffic signal phases**. Do not turn this working assumption into field fact.
- `clusterJ2_J3` was experimentally replaced by a geometry point, creating one four-lane edge from J1 to Legehar of 56.76 m. This changed the main Legehar junction shape. The experiment was **not saved**. User performed Undo; screenshots show `clusterJ2_J3` restored and main Legehar junction shape returned. **Keep both J1 and clusterJ2_J3** for now.
- The green-highlighted line was a selected intermediate junction, not an error or an instruction to delete it.
- The local screenshot reports `No TLS` at Legehar and `0 traffic lights computed`. We have not created or validated signal control for this model. Geometric validity is still pending.

## Evidence categories and outstanding checks

- **Reported field observation:** three eastbound Mexico-side lanes.
- **User's modeling choice:** building-side Gambia turning pocket, unconfirmed turn side and permissions.
- **Simulated/model attributes:** 3/4 lane counts, edge IDs, 113.50 m and 56.76 m lengths.
- **Estimated from satellite screen measurements:** roughly 49–55 m, not measured pocket boundary.
- **Historical research:** Kebede (2020) is a historic corridor/VISSIM reference, not proof of current lane layouts.

Remaining: compare road boundaries, approach lane widths and turn arrows; verify Gambia pocket side; check South/Cherkos (prior 39 m and 52 m extents kept separate), Bherawi (49 m / 98 m extents), slip roads, St. Joseph, St. Estifanos and full corridor paths. Only afterward verify connections, TLS, routes/demand and a repeatable fixed-time baseline. Later develop route-defined movement-level Max Pressure observer; never jump ahead to DQN or LLM.

## Resume safely

1. **Synchronize actual local network file to GitHub in a controlled commit, after checking local Git status.** Do not assume this note contains network XML. Avoid overwriting OSM/legacy files.
2. Inspect `corridor.sumocfg` and `corridor.netecfg` locally and verify both reference the intended 3-lane working network.
3. Reopen the saved 3-lane file and confirm Mexico edge 3 lanes, J0 absent, J1 and clusterJ2_J3 present, Legehar's shape unchanged, and the Gambia 3→4 transition.
4. Continue physical geometry inspection without editing connections or TLS yet.

**Research principle:** field observation ≠ imagery-based estimate ≠ SUMO model value. Keep assumptions explicit.
