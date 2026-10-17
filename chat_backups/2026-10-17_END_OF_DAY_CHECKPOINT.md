# End-of-day checkpoint — 2026-10-17 (Asia/Shanghai)

This is a dated project summary, **not a verbatim transcript**. It records today's stopping point and the exact task to resume tomorrow.

## Project and repository

- Project: Estifanos–Legehar Adaptive Traffic Signal Control.
- Repository: https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
- Branch updated for documentation: `master`.
- Local PyCharm project path (from project instructions): `C:\Users\Administrator\PyCharmMiscProject\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`.

## What was completed today

1. Reviewed the latest user-uploaded NetEdit candidate `corridor_legehar_3lane.net.xml(20261017-114301).gz`.
2. Decompressed and parsed the XML; performed structural edge/junction/lane/connection reference checks.
3. Documented the latest candidate audit in `chat_backups/2026-10-17_UPLOADED_NETWORK_AUDIT_1940.md`.
4. Added the 19:43 project handover in `chat_backups/2026-10-17_PROJECT_HANDOVER_1943.md`.
5. Updated `chat_backups/README.md` to index the audit and handover.
6. Confirmed these changes exist on GitHub.
7. The user asked to pause movement debugging until tomorrow.

## Candidate identity and decision

- Uploaded candidate compressed SHA-256: `12c67080a31d7ad0f6dde5911374ae3c794c26fdccf06d03f8e019ce2042b9d3`.
- Decompressed XML SHA-256: `df029ef26c1acab415c0b364e2a8bc5df197ea5768b32d4d006db6185c45dee6`.
- The candidate was **not** promoted over the authoritative working network and its binary was **not** committed by this audit.
- XML structural checks do not substitute for a full SUMO runtime test.

## Resume tomorrow: unresolved Legehar movements

Start from these findings; do not repeat the completed audit unless new evidence requires it.

Target junction: `cluster_1110769756_1110777059_1811020944_1811020991`.

1. The project's expected incoming list includes `758179881#0`, `758179884`, `758179886#0`, and `758179888`.
2. In the latest candidate, actual incoming edges are `758179884`, `758179886#0`, `758179894#0-AddedOffRampEdge`, and `E0`. The IDs do not match the expected list. Reconcile them against the source map and physical geometry; do not guess, rename, or invent edges.
3. The documented movement map says `758179884` should connect to `758179885#0` (right), `758179887` (through), `758179889#0` (left), and `758179882` (U-turn).
4. In the latest candidate, `758179884_0` has no outgoing connection. The documented right-turn and U-turn connections are absent. Inspect the lane and physical geometry in NetEdit before deciding what connection should exist.
5. Outgoing lane records `758179882_0`, `758179887_0`, and `758179887_1` have no onward connections. Decide from network context whether each is terminal, a lane drop, or a continuity defect.
6. Review the candidate's 21 direct lane-to-lane connection records and use NetEdit's **Select Conflicts** and **Select Dead Ends** as diagnostics. A selection or crossing-looking line is not automatically an error.
7. The candidate has zero `tlLogic` definitions, zero traffic-light junctions, and zero TLS-controlled connections. The NetEdit log says `0 traffic light(s) computed`.
8. The tracked `02_sumo_model/network/working/corridor.sumocfg` was previously found to contain only a `net-file` entry, with no `route-files` or `additional-files`. Confirm the current local file before changing it.
9. The 3.0 m `endOffset` on `-E3.199` remains a provisional modelling assumption, not a measured or verified Ethiopian standard.

## GitHub and PyCharm synchronization note

Today's documentation commits were made directly to GitHub. The local PyCharm checkout may therefore be behind `origin/master`. Before pushing local work, check `git status --short`, `git branch --show-current`, and `git remote -v`; fetch/pull the remote documentation changes before pushing. Do not stage or push the unvalidated network candidate as the authoritative network. Inspect staged files and diffs before committing.

## Research sequence and blockers

Continue in order:
1. Resolve and verify network geometry and movements.
2. Build and audit the TLS program and controlled links.
3. Add compatible route/demand files and validate them.
4. Establish a reproducible fixed-time baseline and metrics.
5. Validate the movement-level Max Pressure observer.
6. Only later consider corridor coordination and DQN/RL.

Do not start DQN or LLM control before the earlier engineering checks pass.

## Last known GitHub checkpoint

The README was last updated at commit `664a43ad610e7927ec1c3a2c998b33bf488de287`. The end-of-day checkpoint should be indexed in `chat_backups/README.md` after this file is created.
