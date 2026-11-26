# Current-Network Static Connection Audit — 26 November 2026

## Scope
The uploaded connection-audit script was rerun against the actual current network, not the older network named in the archive's original report.

Current network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.

Original audit archive report target SHA-256: `eff48259e6cfcff92458abbaf28857a60c952f6d4710767e3b2fecba3ec85376`. Do not reuse its original CSV mappings for the current network.

## Current network metrics
- 172 edge elements (60 external, 112 internal)
- 68 junctions
- 393 connection records
- 3 TLS programs
- Zero structural mapping-count errors

| TLS | Incoming lanes | Lane connections | Controlled | Uncontrolled | Partial groups | TLS links | Phases | Cycle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Legehar | 15 | 23 | 16 | 7 | 0 | 16 | 10 | 90 s |
| St.Joseph | 13 | 20 | 16 | 4 | 0 | 16 | 10 | 90 s |
| St.Stephen | 16 | 20 | 17 | 3 | 1 | 17 | 10 | 90 s |

St.Stephen is the SUMO TLS ID for the study St. Estifanos intersection, confirmed by the user.

## Unresolved signal compatibility
St.Joseph phase index 7, 6 s, state `rrrrrrrGGrrrrrGG`:
- TLS link 7: Gotera-Incoming lane 1 → Legehar-Outgoing lane 2.
- TLS link 14: Ghion-Incoming lane 1 → St.Joseph-Outgoing lane 2.
- The reconstructed junction request matrix marks these movements as foes.
- The audit reports an unresolved protected-green conflict.

No signal edit has been applied. Verify the mapping, SUMO GUI display, phase transitions and operational clearance before considering a correction.

Yellow-green foe overlaps in transition phases are clearance-review flags, not proof of unsafe runtime behaviour.

## Limitations
Static XML analysis only. No runtime load, simulation, safety validation, route-intention validation, turning-proportion calculation, terminal-link confirmation, or vehicle queue reconciliation was performed by this audit.

## Next checks
1. Load current network and selected routes in SUMO 1.27.1.
2. Verify TLS link indices and legal stages.
3. Audit route intentions against lane-level connections.
4. Assign each vehicle to no more than one movement queue.
5. Validate downstream/terminal links and reconcile observer queues against live SUMO vehicle states.
