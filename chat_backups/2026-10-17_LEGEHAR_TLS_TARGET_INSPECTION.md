# Legehar TLS target inspection checkpoint — 2026-10-17

This is a concise checkpoint summary, not a verbatim transcript. It records the read-only inspection output supplied by the researcher. It does not claim that the local Windows network file was uploaded or changed.

## Project and file examined

- Project: Estifanos–Legehar Adaptive Traffic Signal Control, Addis Ababa, Ethiopia.
- Authoritative repository: https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
- Local file reported by the researcher: `02_sumo_model/network/working/corridor_legehar_3lane.net.xml.gz`.
- Read-only script: `02_sumo_model/network/working/inspect_legehar_tls_target.py`.
- Separate read-only TLS audit on this same named local network reported 187 junctions, 0 traffic-light junctions, 0 `tlLogic` definitions, and 0 TLS-controlled connections.
- No network files were modified by the inspection script.

## Target junction

Target: `cluster_1110769756_1110777059_1811020944_1811020991`

- Present in the loaded network.
- SUMO type: `priority`.
- Coordinates: `(345.03, 673.99)`.
- It is not currently represented as a signal-controlled junction in the audit output.

## Incoming edges reported by sumolib

| Edge ID | Lanes | Assigned length | Direct lane-to-lane destinations shown |
|---|---:|---:|---|
| `758179884` | 3 | 3.75 m | `758179885#0_0`, `758179887_1`, `758179889#0_0` |
| `758179886#0` | 4 | 15.58 m | `758179887_0`, `758179887_1`, `758179889#0_0`, `758179889#0_1`, `758179889#0_2`, `758179882_2` |
| `758179894#0-AddedOffRampEdge` | 3 | 110.90 m | `758179889#0_0`, `758179882_0`, `758179882_1`, `758179885#0_1`, `758179885#0_0`, `758179887_2` |
| `E0` | 4 | 50.00 m | `758179882_0`, `758179885#0_1`, `758179887_1`, `758179887_2` |

## Outgoing edges reported

| Edge ID | Lanes | Assigned length |
|---|---:|---:|
| `758179882` | 3 | 111.37 m |
| `758179885#0` | 2 | 6.93 m |
| `758179887` | 3 | 102.54 m |
| `758179889#0` | 3 | 19.29 m |

## Findings requiring verification — not yet conclusions

1. The previously documented incoming-edge set was `758179881#0`, `758179884`, `758179886#0`, and `758179888`. In this inspection, only `758179884` and `758179886#0` appear among the target's incoming edges. `758179894#0-AddedOffRampEdge` and `E0` appear instead. This output alone does not establish whether the expected IDs were removed, renamed, split, or now end at another junction.
2. Compared with the project's previously documented movement map, no direct lane connection from `758179884` to outgoing edge `758179882` appears in this output; no direct lane connection from `758179886#0` to `758179885#0` appears either. These should be checked against actual routes, geometry, and permitted field movements before any signal phases are assigned.
3. `758179894#0-AddedOffRampEdge` has direct connections to all four listed outgoing edge groups in this output; `E0` has connections to `758179882`, `758179885#0`, and `758179887`, but not `758179889#0`. Do not infer road names or turning directions from these IDs alone.
4. Several assigned edge lengths are short (including 3.75 m, 6.93 m, and 15.58 m). These values may reflect short segments created by the current network topology; they are a verification flag, not proof of an error. Confirm their geometry and role before editing.

## Next safe actions

1. Run a read-only inventory for expected incoming IDs `758179881#0` and `758179888`, plus the four incoming IDs observed here. For each, report whether it exists in the network, its from/to junctions, lane count, assigned length, and whether its downstream node is the target junction.
2. Compare the actual lane-to-lane connections with route-defined movements and field evidence. Do not use lane indices or edge IDs alone to infer right/through/left/U-turn.
3. Preserve backups and inspect the current local Git status before any network edits or synchronization.
4. Only after the intended approaches and movements are resolved should the target junction's TLS program be created in NetEdit and re-audited.
5. Continue in the research sequence: fixed-time baseline → simple adaptive benchmark → movement-level Max Pressure observer → corridor coordination → DQN/RL only after validation.

The provisional 3.0 m stop-line setback remains a modeling assumption; this inspection neither measures nor validates it.

**Research rule:** Engineering validity > complexity. No signal phases or network attributes were changed as part of this checkpoint.
