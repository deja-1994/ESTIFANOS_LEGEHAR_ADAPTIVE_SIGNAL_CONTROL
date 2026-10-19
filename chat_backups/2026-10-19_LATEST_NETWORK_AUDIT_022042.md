# Legehar October 19 latest-network checkpoint (02:20:42 candidate)

Assistant-authored research summary, not a verbatim transcript. Static XML audit only. No SUMO model inputs or programs were edited or simulation run.

## Source and provenance
- Uploaded file: corridor_legehar_3lane.net.xml(20261019-022042).gz
- SHA256: 365efa9d81c9d7b1feea1e4f8ec7a88f02bf1980b00908c342918acd71b0277a
- Compared with earlier uploaded candidate: corridor_legehar_3lane.net.xml(20261019-005811).gz.
- This snapshot may differ from the currently saved local working file.

## Static audit (verified from uploaded gzip XML)
- 195 junction elements; 192 non-internal edges; 1245 connection elements; target Legehar junction now type=traffic_light.
- Exactly one tlLogic for target; type=static, programID=0; 10 phases: 32/3/6/3/1/32/3/6/3/1s totaling 90s.
- Target has 21 direct connections, all with TLS link indices 0..20, and each 21-character phase state matches link count.
- 21 connections: 8 straight, 6 left, 4 U-turns, 3 right. All geometric turn direction labels consistent with shapes.
- No missing referenced edge/lane/via objects or discontinuities across connecting normal-edge junctions found in static checks.
- Every one of the 14 target incoming lanes has at least one outgoing movement. All 11 target outgoing lanes have at least one onward lane-level connection. The three previously flagged downstream lanes now have successor connections.
- No explicit pedestrian crossings.

## Right-turn and slip-lane findings
- `E0_0 -> 758179882_0`: linkIndex 4, phases `Gyrrrrrrrr`, not red-independent.
- `758179894#0-AddedOffRampEdge_0 -> 758179889#0_0`: linkIndex 9, phases `rrrrrGyrrr`, not red-independent.
- `758179886#0_0 -> 758179887_0`: linkIndex 15, phases `Gyrrrrrrrr`, not red-independent.
- Researcher describes these three movements as locally permitted on red while yielding to pedestrians. Do not assume collision-free or universally legally permitted.
- The previous `758179884_0 -> 758179885#0_0` direct right-turn connection disappeared, but a separate physical bypass exists upstream: `1175387137#1-AddedOffRampEdge.51 -> 42656216#0 -> E2`. This avoids the target Legehar TLS. Treat as candidate correctly represented slip lane; confirm using physical geometry and route usage.
- The earlier second right-turn connection `758179886#0_1 -> 758179887_1` has been removed; right from this approach is lane 0 only. Confirm intended marking.
- New U-turn connections are available on all four approaches; verify their legality and target lanes in field/NetEdit.
- Incoming segments 758179884=3.75m, 758179886#0=15.58m; outgoing segment 758179885#0=6.93m. Very short links require runtime and queue blockage checks, not automatic condemnation.

## Remaining validation gates
1. Confirm lane arrows and all four U-turns in NetEdit against user screenshots and physical observations.
2. Set only the three marked main-junction right-turn connections independent from red, retaining yielding controls; e.g. test per-connection uncontrolled=true on a separate copy using NetEdit/connection files and re-audit. Do not change all right turns and do not use pass=true indiscriminately.
3. Verify pedestrian crossing representation or explicitly report omission as limitation; screenshot/video includes pedestrians.
4. Reconcile historic 90-second note with visually inferred timing from Kebede (2020), Figure 4.14 (~205 sec tentative). The auto-generated 10-phase 90-second plan is not verified as field fixed-time program.
5. Demand/route/flow files were not supplied. Route-defined turning proportions and SUMO runtime tests remain unverified.
6. Preserve network file, create copy for corrected TLS. Re-check states/link indices after editing. Then run reproducible fixed-time baseline before Max Pressure development.

Local read-only outputs generated this turn:
- Legehar_2026-10-19_latest_validation.md
- Legehar_2026-10-19_latest_TLS_lane_audit.csv
- audit_legehar_latest_readonly.py