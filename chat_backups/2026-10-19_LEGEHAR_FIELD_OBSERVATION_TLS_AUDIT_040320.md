# Legehar field observation and TLS audit — 2026-10-19 04:03 upload

Assistant-authored checkpoint based on the user's field report and read-only XML inspection. No network files were modified in the user's environment.

## User-reported field observation
- The user answered yes to personally observing U-turns at Legehar proceeding while the approach signal was red. Record this as user-reported direct field observation, not independently verified evidence or proof of legal authorization.
- User's intended operational model: all four U-turns and all three confirmed permitted right turns proceed independently of the main TLS. The upstream slip lane for `758179884` is a separate physical bypass and does not need an additional uncontrolled connection invented for it.
- Preserve yielding/right-of-way semantics. Explicit pedestrian crossings are not currently represented, so pedestrian yielding is not modeled yet.

## Latest network inspected
- File: `corridor_legehar_3lane.net.xml(20261019-040320).gz`.
- SHA256 of decompressed XML: `e5f775a2d3e50e10279f5e6ba0fedd988efb6df01092c936954355fcd267e7d1`.
- Target junction is `traffic_light`; one static TLS program, 10 phases totaling 90 seconds.
- All phase state vectors have length 14. Fourteen controlled movement connections use link indices 0–13.
- 1,243 network connections globally; static audit found no invalid from/to edge, lane index, or internal via-lane references.
- 21 direct Legehar movements: 8 straight, 6 left, 3 right, 4 U-turns.
- Exactly seven direct Legehar movements have `uncontrolled=1`, with no `tl` or `linkIndex`: all three intended right turns and all four U-turns.

## Shared physical signal indications: correction to earlier advice
- Do NOT click `Group Sig.` just to make shared-lane movements look like one signal. SUMO's Group Signals operation automatically groups connections whose complete state sequences are identical and whose incoming-edge sets match; it is not a pair-selection tool.
- SUMO `G` means green with priority; `g` means green but yield to higher-priority conflicting streams. They are both green indications but have different traffic-priority behavior.
- To represent a shared physical red/yellow/green indication while preserving movement-specific yielding, align visible aspects across the relevant connections but keep distinct link indices where `G` versus `g` is needed. Do not force one linkIndex if doing so erases priority differences.
- Current connection indices: Group A uses index 7 (straight) and index 8 (left) on `758179894#0-AddedOffRampEdge_1`. Group B uses index 12 (straight) and index 13 (left) on `758179886#0_3`; its U-turn is uncontrolled.

## Proposed interim state-string edits (durations unchanged)
These edits align visible aspects in the two shared lanes while preserving `G/g` during green. This is a structural correction to the generated 90-second program, not a validated field timing plan. Edit the `state` cells for the listed phase rows only:

| Phase row | Duration currently shown | Current state | Proposed state |
|---:|---:|---|---|
| 0 | 32 s | `rrrGggrrrrGGGg` | `rrrGggrrrrGGGg` (unchanged) |
| 1 | 3 s | `rrryggrrrryyyg` | `rrryggrrrryyyy` |
| 2 | 6 s | `rrrrGGrrrrrrrG` | `rrrrGGrrrrrrrr` |
| 3 | 3 s | `rrrryyrrrrrrry` | `rrrryyrrrrrrrr` |
| 4 | 1 s | `rrrrrrrrrrrrrr` | unchanged |
| 5 | 32 s | `GGgrrrGGggrrrr` | unchanged |
| 6 | 3 s | `yygrrryyggrrrr` | `yygrrryyygrrrr` |
| 7 | 6 s | `rrGrrrrrGGrrrr` | `rrGrrrrrrGrrrr` |
| 8 | 3 s | `rryrrrrryyrrrr` | `rryrrrrrryrrrr` |
| 9 | 1 s | `rrrrrrrrrrrrrr` | unchanged |

Interpretation of those edits:
- Group A indices 7 and 8 have the same visual aspect in every phase; during phase 5 they remain `G/g` to preserve the straight stream's priority over the yielding left-turn stream. The left turn no longer receives a separate green-only phase when the shared head would otherwise be red.
- Group B indices 12 and 13 likewise have the same visual aspect in every phase; during phase 0 they remain `G/g`. Its left turn no longer receives a separate green-only phase when the shared head would otherwise be red.
- These are interim consistency edits only. Before claiming field validity, verify the real signal indications/phase order and reconcile the program with the observed timing (reported cycle around 90 s, approximately 39/6/39/6). The current 10-phase 32/3/6/3/1 repeated plan is auto-generated and not field-validated.
- After editing: save the TLS program, Ctrl+S the network, F5 recompute, then re-inspect the two lane-to-lane connections and phase strings. Keep 14 link indices unless a separate audit shows exact grouping is safe and useful.

## Remaining validation
- No SUMO runtime or route-demand validation has yet been completed on this exact file.
- No explicit pedestrian crossings; pedestrian yielding is not represented.
- Need verify movement-level conflict/right-of-way rules after phase changes, and use `netconvert`/SUMO validation before declaring the fixed-time baseline ready.