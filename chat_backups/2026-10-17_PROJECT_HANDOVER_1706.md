# Project handover — 2026-10-17 17:06 (Asia/Shanghai)

This is a concise checkpoint summary, not a verbatim transcript. It records the current stop-line decision and next safe action. It does not claim that the Windows working tree or network XML has been modified or synchronized.

## Project
- Estifanos–Legehar Adaptive Traffic Signal Control, Addis Ababa, Ethiopia.
- Authoritative repository: https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
- Current local working network shown in NetEdit: `02_sumo_model/network/working/corridor_legehar_3lane.net.xml.gz`.
- Current local working-tree status has not been rechecked in this continuation. A prior handover reported local modifications to `corridor.netecfg`, `corridor.sumocfg`, and `corridor_legehar_3lane.net.xml.gz`; preserve those edits and backups.

## Stop-line decision
- The researcher chose **3.0 m provisionally** and requested no further Google Earth measurement for this check.
- This is a **modeling assumption**, not a verified Ethiopian road-design standard and not a field-survey measurement.
- The screenshot shows selected edge `E3.199`, from `J3` to `cluster_1642556745_2304667126_2304667130_2304667132`, with `endOffset=0.00` and `stopOffset=0.00`. This indicates the selected edge points toward that junction, but the screenshot alone does not prove it is the exact approach corresponding to the painted stop line being modeled.
- SUMO documentation defines `endOffset` as moving the stop line back from the intersection; `stopOffset` is a separate stopping offset for specified vehicle classes, commonly used for bike boxes. Official references:
  - https://sumo.dlr.de/docs/Netedit/attribute_help.html
  - https://sumo.dlr.de/docs/Simulation/Intersections.html
- If the chosen 3.0 m represents the vehicle stop line's setback from the junction, the relevant incoming edge/lane's `endOffset` is the appropriate SUMO attribute to inspect. Do **not** set `stopOffset=3.0` as a substitute.
- If the research intent is specifically a 3.0 m gap between the painted stop line and a pedestrian crossing, that exact gap still depends on the crossing's modeled position; `endOffset` alone does not independently verify it.
- No network attribute has been changed by this checkpoint.

## Next action
1. In NetEdit, verify that `E3.199` is the incoming approach associated with the measured stop line. If confirmed and the assumption is a 3.0 m setback from the junction, set only that appropriate edge/lane `endOffset=3.00`; leave `stopOffset=0.00` unless there is a separately justified vehicle-class stopping offset.
2. Save and re-open the network, then verify the attribute persisted and no unrelated geometry/connections changed. Keep the change reversible and preserve backups.
3. Continue validation before adaptive control. A reviewed network snapshot had zero `tlLogic` programs, and NetEdit displayed `0 traffic light(s) computed`; run a read-only audit on the current local file before creating or changing signal phases.
4. Do not begin Max Pressure, DQN, or LLM work until the network, TLS, demand, and fixed-time baseline are validated.

## Evidence status
- 3.0 m: researcher-selected provisional assumption.
- `E3.199` and its displayed attributes: read from the user-provided NetEdit screenshot.
- Zero TLS programs: verified in a previously reviewed uploaded snapshot; current local file still needs a fresh read-only check.
