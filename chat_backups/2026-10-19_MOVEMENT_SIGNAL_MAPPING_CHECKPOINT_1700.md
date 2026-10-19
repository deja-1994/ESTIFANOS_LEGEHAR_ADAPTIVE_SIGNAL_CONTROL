# Movement-signal mapping checkpoint — 2026-10-19 17:00 Asia/Shanghai

Assistant-authored checkpoint/summary, not a verbatim transcript. Read-only audit only: no SUMO network, TLS, route, or demand inputs were edited; no SUMO simulation was run.

## Project and evidence source

- Project: Estifanos–Legehar Adaptive Traffic Signal Control, Addis Ababa, Ethiopia.
- Repository: https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
- Remote `master` HEAD observed before checkpoint creation: `47cb78736b4b652a5f06a1a740636fc35ce463a5`.
- Exact saved network inspected in the active session: `corridor_legehar_3lane.net.xml(20261019-040320).gz`.
- SHA-256 of decompressed XML: `e5f775a2d3e50e10279f5e6ba0fedd988efb6df01092c936954355fcd267e7d1`.
- Later NetEdit screenshot `image(20261019-042938).png` shows the TLS editor set to `NEMA` with unsaved modifications. It is not evidence that those edits were saved to the network file.

## Verified in the 04:03:20 saved snapshot

Target junction: `cluster_1110769756_1110777059_1811020944_1811020991`.

- Junction type: `traffic_light`.
- One TLS logic program, type `static`, program ID `0`.
- Ten phase durations: `32/3/6/3/1/32/3/6/3/1` seconds; total 90 seconds.
- Fourteen TLS-controlled connections with link indices 0–13.
- Twenty-one direct external movements: 8 through, 6 left, 3 right, 4 U-turn.
- Seven direct movements are `uncontrolled=1`: three right turns and four U-turns, consistent with the user's intended operational model for this candidate. This is a modeled assumption/user-reported operation, not independent proof of local legal authorization.
- All ten phase-state vectors have length 14.
- The current tracked `02_sumo_model/network/working/corridor.sumocfg` references the network file only and has no route/trip/flow file configured.

## Confirmed remaining signal-mapping defect

Two physical incoming lanes each have straight and left connections with different signal aspects across phases. The saved program should not be treated as physically valid until this is resolved.

1. Shared lane `758179894#0-AddedOffRampEdge_1`:
   - Straight: link index 7, aspects across phases `rrrrrGyrrr`.
   - Left: link index 8, aspects across phases `rrrrrggGyr`.
   - The straight connection changes to yellow/red while the left connection still receives green aspects. If these movements share one physical signal indication, this is inconsistent.

2. Shared lane `758179886#0_3`:
   - Straight: link index 12, aspects `Gyrrrrrrrr`.
   - Left: link index 13, aspects `ggGyrrrrrr`.
   - The straight and left movements do not share the same visible red/yellow/green sequence. The U-turn from this lane is separately uncontrolled.

An earlier read-only field/TLS audit contains proposed interim state-string alignment edits for the saved 90-second placeholder. Those edits are not confirmed as applied or validated against the real field signal plan. Preserve distinct `G` versus `g` priority semantics when correcting visible aspects; do not indiscriminately merge link indices.

## NEMA status

- NEMA is not impossible, but the screenshot is an unsaved experiment, not a validated controller.
- Do not use that NEMA editor state as the fixed-time baseline or overwrite the saved static snapshot with it.
- Keep NEMA on a separate development copy if it is pursued. First map actual movements and signal groups, then configure and test NEMA timing/ring-barrier constraints. Do not assume the field controller uses NEMA solely because the intersection geometry or broad green groups look similar.

## Timing discrepancy still unresolved

- Older project notes mention approximately `39/6/39/6` (90-second cycle).
- A visual reading of Kebede (2020), Figure 4.14, suggested a tentative cycle of about 205 seconds, but this is an interpretation of a plotted figure, not a confirmed numerical statement.
- The saved `32/3/6/3/1` repeated program is an auto-generated 90-second placeholder, not a verified field timing plan.
- Do not combine these timing sources without mapping their signal groups to the current 14 TLS link indices and documenting the evidence.

## Next actions

1. Preserve the saved `04:03:20` network and the unsaved NEMA experiment separately; do not overwrite the authoritative working file.
2. Correct the two shared-lane signal-aspect mismatches in a separate static development copy, then recompute and re-audit every phase-state length, link index, and conflicting movement. Treat any suggested state-string edits as interim until validated against field timing.
3. Resolve the 90-second versus tentative ~205-second timing discrepancy using the source figure and current movement map.
4. Obtain the actual route/trip/flow file intended for this network, or explicitly approve a documented synthetic demand scenario. Do not infer traffic demand from network connectivity. The previously discussed Legehar→St Joseph 117 veh/h remains estimated, not observed.
5. Check route endpoint compatibility and route completion; then run SUMO with route errors visible and record departures, arrivals, teleports, warnings, remaining vehicles, delay, waiting-time increments, travel time, queue length, and throughput.
6. Only after signal mapping, demand, and the fixed-time baseline are reproducible, implement the movement-level Max Pressure observer. Use actual SUMO connections and route-defined turning proportions; avoid double-counting, map downstream links correctly, and document terminal-link treatment.
7. Keep DQN/RL and LLM approaches deferred until the observer has been validated.

## Evidence labels

- Network counts, phase strings, connection IDs, and controlled/uncontrolled flags: verified from the exact saved XML snapshot named above.
- NEMA editor state: visible in the later screenshot, but unsaved status is visible and its corresponding saved XML is unavailable.
- Field timing: unresolved.
- Demand and route compatibility: not validated.
- Runtime behavior and safety: not tested.
- No controller performance conclusion is supported yet.
