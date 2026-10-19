# Legehar shared-lane signal-group checkpoint — 2026-10-19 03:40 upload

Assistant-authored checkpoint from read-only inspection. No network or signal program was modified in this chat.

## User-confirmed operating rule
- Straight-through and left-turn movements obey the signal indication for their shared physical lane.
- Right-turn and U-turn movements do not wait for the main signal, even when sharing an incoming lane with another movement.
- The three intended right turns are already configured as uncontrolled connections.
- All four U-turn movements are permitted.
- The separate upstream slip bypass is not an additional TLS-controlled right-turn movement.

## File inspected
- Upload: `corridor_legehar_3lane.net.xml(20261019-034032).gz`.
- SHA-256 of decompressed XML: `4b8e605f5df4ecb7e2acd2fed8dab2b841c5633bdf493509c803551d7c5332b5`.
- Its decompressed XML content is identical to the previously uploaded 03:10:52 candidate; this upload does not yet include the U-turn `uncontrolled` edits.

## Current verified TLS
- Target junction is `traffic_light`, with one static 10-phase program totaling 90 s.
- 21 direct connections, of which 3 right turns are `uncontrolled=1` and have no TLS link index.
- Four U-turns remain TLS-controlled and should be changed to `uncontrolled=true` according to user-confirmed operating rule:
  1. `758179884_2 -> 758179882_2` (`dir=t`, current linkIndex 3)
  2. `E0_3 -> 758179889#0_2` (`dir=t`, current linkIndex 7)
  3. `758179894#0-AddedOffRampEdge_2 -> 758179887_2` (`dir=t`, current linkIndex 12)
  4. `758179886#0_3 -> 758179885#0_1` (`dir=t`, current linkIndex 17)

## Signal indication mismatch on two shared physical lanes
- `758179894#0-AddedOffRampEdge_1` has straight movement to `758179882_1` (linkIndex 9) and left movement to `758179885#0_1` (linkIndex 10). These currently have different phase-state sequences but share the same incoming lane and, per user, do not have movement-specific signal heads. They should share one TLS indication/link group.
- `758179886#0_3` has straight movement to `758179889#0_2` (linkIndex 15), left movement to `758179882_2` (linkIndex 16), and U-turn movement to `758179885#0_1` (linkIndex 17). The U-turn should be uncontrolled; the straight and left should share one TLS indication/link group.
- After grouping, phase strings and indices must be recomputed and audited. Do not manually edit phase-state strings based on the current 18-link mapping.

## NetEdit next steps
1. Preserve a backup and inspect each exact connection by fromLane, toLane, and direction (do not infer turns from edge IDs). Set `uncontrolled=true` on the four U-turn connections above.
2. Recompute with F5 and save the development network. Expect seven independent connections total (3 right + 4 U-turn) to be outside the TLS and about 14 TLS-controlled movement connections, subject to NetEdit's connection grouping.
3. In the TLS program editor, group the remaining straight/left connections on each of the two shared lanes so they receive the same indication. Do not change signal durations until grouping is correct.
4. Re-audit phase strings, conflicting movements, and the field timing source; then validate routes and run SUMO before declaring baseline complete.

## Limits
- Static XML audit only; no SUMO run or route validation.
- No explicit pedestrian crossings in network; pedestrian yielding is not simulated yet.
- Existing 90-second 10-phase program is not confirmed as the actual field timing plan.