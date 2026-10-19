# U-turn permission versus signal control — Legehar checkpoint (2026-10-19)

Assistant-authored research note; no network file was edited in this chat.

## Conceptual finding
- The user's hypothesis is logical as a possible local traffic operation: a U-turn can be permitted by signs/markings while being handled independently of the main TLS. However, legal permission to make a U-turn and permission to proceed during red are separate questions.
- International rules vary. The US MUTCD recognizes U-turn movements under signal indications, including circular-green operation subject to signs, markings, roadway design and other traffic-control devices. It does not create a universal U-turn-on-red rule.
- Ethiopia Regulation No. 557/2024 (Council of Ministers Regulation on Road Transport Traffic Control) says road users must comply with signs/signals, signal indications take precedence over conflicting signs, and red is a stop indication. The reviewed provisions do not establish a general U-turn-on-red exception. Need local confirmation/official interpretation before encoding red-independent U-turns at Legehar.
- Therefore, observations from other Addis Ababa intersections are useful but not sufficient evidence to assume the same rule at Legehar.

## Latest uploaded network audited
- File: `corridor_legehar_3lane.net.xml(20261019-035517).gz`.
- SHA-256 of decompressed XML: `172bfb84ca9c3f9428720b6117806fcb810886495c8afe684d02a7e5ec9a8256`.
- Target junction is `traffic_light`, with one static TLS program, 10 phases, 90 seconds total.
- The four U-turn connections currently have `uncontrolled=1`: `758179884_2 -> 758179882_2`; `E0_3 -> 758179889#0_2`; `758179894#0-AddedOffRampEdge_2 -> 758179887_2`; `758179886#0_3 -> 758179885#0_1`.
- Audit found only TWO of the intended three permitted right-turn connections still `uncontrolled=1`. The right turn `758179894#0-AddedOffRampEdge_0 -> 758179889#0_0` is currently TLS-controlled (linkIndex 6). Check and restore its attribute if that movement is still intended to be signal-independent.
- Six connections in the entire network are currently `uncontrolled=1`: four U-turns and two right turns.
- 21 direct Legehar movements: 8 straight, 6 left, 3 right, 4 U-turn.
- Two shared incoming lanes still assign different signal sequences to straight vs left movements: `758179894#0-AddedOffRampEdge_1` (link indices 8 and 9) and `758179886#0_3` (link indices 13 and 14; U-turn on that lane is uncontrolled). User says the shared lane has one signal indication, so straight/left connections should be grouped to receive identical indications.

## Recommended research decision
- Do not label the current red-independent U-turn assumption as verified Legehar operation yet.
- Keep a separate hypothesis copy for red-independent U-turns; keep the fixed-time baseline aligned to verified local operation.
- Collect exact-junction observation/video or traffic-controller/authority confirmation: do Legehar U-turn vehicles actually proceed while the signal controlling their approach is red, and is that permitted operation or informal noncompliance?
- The network contains no explicit pedestrian crossings; pedestrian yielding is not yet modeled. `uncontrolled=true` removes TLS control but does not itself model pedestrian yielding.
- No SUMO runtime or route-demand validation has been performed.