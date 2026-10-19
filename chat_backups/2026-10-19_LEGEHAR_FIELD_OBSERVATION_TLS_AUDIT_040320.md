# Legehar field observation and latest TLS audit — 2026-10-19 04:03 upload

Assistant-authored checkpoint based on user report and read-only XML inspection. No files were modified in the user's network.

## User-reported field observation
- The user answered 'yes' to whether they personally observed U-turns at Legehar proceeding while the approach signal was red. Record as a user-reported direct field observation at Legehar.
- This supports modeling red-independent U-turn behavior as an observed-operation hypothesis for this site, but it does not independently establish formal legal authorization. Do not claim that local law explicitly permits U-turn-on-red without authoritative confirmation.
- User's intended model: all four U-turn connections do not wait for main TLS; all three confirmed permitted right turns are independent of the main TLS. Preserve priority/yield rules and acknowledge that explicit pedestrian crossings are absent.

## Latest network inspected
- File: `corridor_legehar_3lane.net.xml(20261019-040320).gz`.
- SHA256 of decompressed XML: `e5f775a2d3e50e10279f5e6ba0fedd988efb6df01092c936954355fcd267e7d1`.
- Target junction type=traffic_light; one static TLS program, 10 phases totaling 90 seconds.
- All phase state vectors have length 14. Fourteen controlled movements use unique, contiguous link indices 0–13.
- 1,243 network connections globally; no invalid from/to edge, lane index, or internal via-lane references found in static audit.
- 21 direct Legehar movements: 8 straight, 6 left, 3 right, 4 U-turns. 14 incoming lanes all have direct movements; all 11 outgoing lanes have onward connections.
- Exactly seven direct Legehar movements have `uncontrolled=1`, with no `tl` or `linkIndex`: all three confirmed right turns and all four U-turns. This matches the user's intended signal-independent behavior.

## Remaining critical TLS issue
- Shared incoming lane `758179894#0-AddedOffRampEdge_1`: straight linkIndex 7 state pattern `rrrrrGyrrr`; left linkIndex 8 pattern `rrrrrggGyr`. User confirms one shared signal indication, so these two movements must be assigned the same linkIndex/signal group.
- Shared incoming lane `758179886#0_3`: straight linkIndex 12 pattern `Gyrrrrrrrr`; left linkIndex 13 pattern `ggGyrrrrrr`. U-turn on that lane is uncontrolled, as requested. Straight and left must share the same TLS linkIndex/signal group.
- Official SUMO docs: a single signal can control multiple lane-to-lane connections; assign the same `linkIndex` to form a signal group. NetEdit supports Group Signals/Ungroup Signals in Traffic Light mode. References: https://sumo.dlr.de/docs/Simulation/Traffic_Lights.html and https://sumo.dlr.de/daily/userdoc/Simulation/Traffic_Lights.html.
- After grouping, use NetEdit's Clean States, save program, recompute F5, and audit phase string lengths and indices. Do not manually assume old indices remain valid.

## Not yet validated
- Signal timings have not been reconciled with observed field timing/Kebede reference; 90s/10-phase program is still generated, not verified field plan.
- No explicit pedestrian crossings, so yielding to pedestrians is not represented.
- No route-demand file has been validated with this modified network; no SUMO run/route completion test has been performed.

## Next step
Use NetEdit Traffic Light mode (`T`) and the Group Signals function to group the straight and left connection links from each of the two shared lanes, while leaving right turns and U-turns uncontrolled. Save a backup first. Then clean states, save, press F5, upload the saved file, and re-audit before changing phase durations.