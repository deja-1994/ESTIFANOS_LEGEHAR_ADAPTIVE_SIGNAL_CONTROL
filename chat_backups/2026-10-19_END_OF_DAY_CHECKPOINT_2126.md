# End-of-day research checkpoint — 2026-10-19 21:26 (Asia/Shanghai)

This is an assistant-written project summary, not a verbatim transcript. It records the work and evidence available in this session. The checkpoint does not claim that the proposed signal plans or a traffic simulation are validated.

## Project and decision

- Project: Transition from Fixed-Time to Adaptive Traffic Signal Control: A Coordination Framework for the Estifanos–Legehar Corridor, Addis Ababa, Ethiopia.
- Repository: https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
- Branch: `master`.
- Research order remains: fixed-time baseline → simple adaptive benchmark → movement-level Max Pressure observer → corridor coordination → DQN/RL → optional constrained LLM.
- Research priority remains engineering validity over controller complexity. Do not begin DQN/LLM work before demand, fixed-time baseline, and movement-level Max Pressure observer are validated.

## Work recorded today

1. Reviewed the current project status and the recent SUMO/NetEdit evidence. The existing Legehar-only 188-second candidate and the latest corridor-wide 188-second candidates are separate artifacts and must not be confused.
2. Generated locally two corridor network candidates containing static 10-phase programs for `St.Estifanos`, `St.Joseph`, and `cluster_Legehar`. Basic XML parsing and structural checks were performed on these files.
3. The main local candidate `corridor_legehar_stjoseph_tls_188s.net.xml` has SHA-256 `b622c0004fbcf23c8219982efe4c8f560d1a15da69491817ebe6fe80dee7217d`. Its three TLS programs each sum to 188 seconds. The Estifanos and St. Joseph programs each have 10 phases and 19 indexed controlled links; Legehar has 10 phases and 14 indexed controlled links. XML parsing succeeded and a simple check found no missing external-edge references.
4. A second local candidate, `corridor_legehar_stjoseph_estifanos-tls_188s.net.xml`, has SHA-256 `e04a655f530a97c02308f6e776fef80f470fb0691e95133a7b9bd296a7adb98b`. It differs structurally from the main candidate and has a gap in St. Joseph's indexed controlled links (index 14 absent while phase state strings are length 19). Do not treat the two candidates as interchangeable.
5. Reviewed the SUMO-GUI screenshot. It reports simulation start at 0.00 and end at 0.00 with “All vehicles have left the simulation.” The tracked file `02_sumo_model/network/working/corridor.sumocfg` references the network only and has no route/flow input. The exact local configuration used for the screenshot was not captured here, so the screenshot alone does not establish the precise cause; a no-demand run is consistent with the tracked configuration.
6. Recorded the next session's first priority as loading the researcher's actual demand file, verifying route compatibility with the chosen network, and running a reproducible fixed-time baseline.

## Truthful status of the 188-second candidates

**Status: experimental candidates; not validated fixed-time baselines.**

- The 188-second duration sums are verified from XML phase durations, not from an executed SUMO simulation.
- The local candidates include 188-second programs at Legehar as well as St. Estifanos and St. Joseph. This is broader than the immediate request for St. Estifanos and St. Joseph and must be treated as a common-cycle experiment, not silently accepted as the final timing decision.
- XML parsing and phase-state-length checks do not validate phase conflict safety, movement-to-phase assignment, signal-group correspondence, yellow/all-red adequacy, legal right-turn/U-turn operation, pedestrian yielding, or runtime behavior.
- SUMO and netconvert executables were unavailable in the current execution environment. No command-line runtime test was performed here.
- The candidates were not copied over the repository's authoritative working network and are not committed as production network inputs in this checkpoint.
- The candidate's SHA-256 values identify local files only; they do not mean the candidate files have been uploaded to GitHub.

## Current research readiness

| Component | Status at end of session |
|---|---|
| Research question and staged methodology | Established |
| Network / movement inspection | In progress; topology and phase mapping still need reconciliation |
| 188-second signal timing | Proposed candidate; phase durations sum correctly |
| Actual demand loaded into current corridor configuration | Not yet verified |
| Reproducible fixed-time baseline | Not validated |
| Simple adaptive benchmark | Not validated |
| Movement-level Max Pressure observer | Not yet validated |
| Corridor coordination / DQN / LLM | Not started; correctly deferred |

No delay, travel-time, queue, throughput, safety, or controller-performance conclusions are supported by today's screenshot.

## Next session — exact priority

1. Identify and load the actual demand file supplied for this study. Do not substitute estimated or generated demand without clearly labelling it.
2. Check every route/trip/flow edge against the selected network; keep route errors visible and do not hide them with `ignore-route-errors`.
3. Confirm which network candidate is authoritative. Resolve the difference between the two local 188-second files before selecting one.
4. Confirm whether the experiment is intended to use a common 188-second cycle at all three intersections or whether only St. Estifanos and St. Joseph should be changed. Keep the thesis-faithful timing reference separate from a newly designed common-cycle experiment.
5. Verify TLS IDs, indexed connections, phase-state lengths, shared-lane indications, conflicting movements, and right-turn/U-turn treatment in the actual selected network.
6. Run for at least 376 seconds for a two-cycle smoke test if the 188-second plan is selected. Confirm vehicle insertion, departures/arrivals, remaining vehicles, route errors, teleports, warnings, and phase changes. A smoke test is not yet a calibrated baseline.
7. Establish and save a reproducible fixed-time baseline with the demand source, time horizon, warm-up, random seed, and metrics documented. Report delay, waiting-time increments, travel time, queue length, throughput, arrivals/departures, and remaining vehicles.
8. Only after those checks, implement and validate the movement-level Max Pressure observer using actual SUMO connections and route-defined turning proportions. Avoid copying a full lane queue into every movement pressure term.

## GitHub scope of this checkpoint

This dated research checkpoint is being saved to preserve the end-of-day decision and unresolved items. The large local network candidates are deliberately not promoted or overwritten into the working-network path because they have not passed SUMO runtime and movement/phase validation and the two versions differ structurally. Keep both local candidates and the original network until a selected candidate passes the checks above.

**End-of-day decision:** stop without claiming a successful traffic experiment. Tomorrow begins with actual demand and fixed-time runtime validation, not adaptive or reinforcement-learning development.
