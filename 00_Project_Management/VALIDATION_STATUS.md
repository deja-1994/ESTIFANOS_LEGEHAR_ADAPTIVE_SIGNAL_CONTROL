# Validation Status — 26 November 2026

Status labels: PASS, PARTIAL, OPEN, NOT RUN.

## Network structure

| Check | Status | Evidence |
|---|---|---|
| XML parse | PASS | Current uploaded network parsed. |
| Network identity | PASS | SHA-256 b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f. |
| Network inventory | PASS | 172 edges (60 external, 112 internal), 68 junctions, 393 connections. |
| TLS inventory | PASS | Legehar, St.Joseph, St.Stephen. |
| Structural request mapping counts | PASS | Static audit rerun reported zero structural mapping-count errors. |
| SUMO startup / TraCI access | PASS (limited) | 26 Nov 2026 startup-time audit loaded the exact Silence5 network/route pair in SUMO 1.27.1 and returned all three TLS objects. |\n| Full multi-step simulation smoke test | NOT RUN | Captured script used `--end 1` and queried TLS objects; it did not establish a multi-step traffic run or experiment horizon. |

## Lane-level mapping

| TLS | Incoming lanes | Connections | Controlled | Uncontrolled | Partial groups | TLS links | Phases | Cycle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Legehar | 15 | 23 | 16 | 7 | 0 | 16 | 10 | 90 s |
| St.Joseph | 13 | 20 | 16 | 4 | 0 | 16 | 10 | 90 s |
| St.Stephen | 16 | 20 | 17 | 3 | 1 | 17 | 10 | 90 s |

The original audit ZIP report targets another network snapshot. The figures above are from rerunning its static audit script against the current uploaded network.

## Runtime TLS startup audit — 26 November 2026

Exact tested input pair:
- Network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.

The user-supplied TraCI output reports:
- TLS IDs: Legehar, St.Joseph, St.Stephen.
- Controlled-link groups: 16, 16 and 17 respectively; all matched expected counts.
- 10 phases and a 90-second cycle for each TLS.
- Every phase-state string length matched the number of controlled-link groups.
- Final output: `PASSED: Runtime TLS mapping matches expected counts.`

**Scope limitation:** this is a startup-time TLS object audit using `--end 1`, not a full multi-step simulation or traffic-performance test. It does not validate route-to-movement intentions, vehicle queues, downstream links, terminal links, phase-conflict compatibility, clearance operation, or the configured experiment horizon. It applies to the Silence5 input pair only.

## Signal compatibility

OPEN: St.Joseph phase index 7, 6 s, state `rrrrrrrGGrrrrrGG`, has an unresolved protected-green conflict between:
- TLS link 7: Gotera-Incoming lane 1 → Legehar-Outgoing lane 2.
- TLS link 14: Ghion-Incoming lane 1 → St.Joseph-Outgoing lane 2.

No correction has been applied. Yellow-green foe overlaps are clearance-review flags, not proof of unsafe runtime behaviour.

## Demand and routes

- Visual-editor route XML parse: PASS.
- Vehicle count: 8,506.
- Distinct route sequences: 81.
- Departure range: 0.03–3,599.84 s.
- Route connectivity: PARTIAL; earlier review reported no missing edges and invalid consecutive transitions, but rerun against the exact selected pair.
- Turning proportions, vehicle-to-movement assignment, downstream and terminal links: OPEN.

InitV2 reconciled demand is a separate candidate; previous comparison reported 957 route-sequence changes among 8,506 while IDs/departures matched.

## Initialization pilot

InitV2 design: warm-up 0/15/30/45 min, seeds 42–45, 60-min measurement and 30-min clearance. Synthetic warm-up traffic is assumed, not observed. Earlier review reported no teleports for W15/W30 across four runs and one teleport-affected run each for W0/W45. Pilot only; not proof of equivalence or final baseline acceptance.

## Controller readiness

| Experiment | Status |
|---|---|
| E1 Fixed-Time | PARTIAL; not accepted as validated |
| E2 Simple Adaptive | NOT READY |
| E3 Independent Max Pressure | NOT READY |
| E4 Coordinated Max Pressure | NOT READY |
| E5 Max Pressure + LLM | BLOCKED |
| E6 Independent DQN | BLOCKED |
| E7 Coordinated DQN | BLOCKED |
| E8 DQN + LLM | BLOCKED |

## Observer acceptance gate

Before controller implementation, demonstrate:
1. Every incoming lane-level connection maps to the correct outgoing movement.
2. Route intention identifies next movement.
3. Each vehicle is assigned to at most one movement queue at each observation instant.
4. Controlled and uncontrolled connections are separated.
5. Downstream queue and terminal-link handling are explicit.
6. Turning proportions are derived from selected demand.
7. TLS link indices match actual signal states.
8. Observer queues reconcile against live SUMO vehicle IDs/lane/route states.
9. Saturation-flow weights are supported by defensible data or explicitly omitted.
