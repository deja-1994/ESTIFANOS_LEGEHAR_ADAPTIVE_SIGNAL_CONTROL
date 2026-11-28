# Technical Decision Log — 26 November 2026

## GitHub connection and repository
- Authenticated account verified: `deja-1994`.
- Private repository verified: `deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`.
- Default branch: `master`; account has push/admin permission.
- Master head at inspection: `f1885072c74560f8eee28ebf953bb03a708b110c` (2026-10-29).
- Existing repository tree had 190 entries and did not contain Silence5_OSM_Rebuild, InitV2, or 00_Project_Management.
- Created branch `research-continuity/2026-11-26` from the inspected master head. Master was not changed.

## Intersection crosswalk
- User confirmed SUMO TLS ID `St.Stephen` is the study intersection St. Estifanos.

## Current network and route identity
- Current network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Visual-editor route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.
- InitV2 reconciled demand SHA-256: `fa8f64a99338b1f136d4a2524029bdbe170bceead7686ceb3297636d8772848f`.
- Prior comparison found 957 changed route sequences out of 8,506 while vehicle IDs and departures matched. Keep the two demand files distinct.

## Connection audit
- Original audit ZIP report targets a different network hash: `eff48259e6cfcff92458abbaf28857a60c952f6d4710767e3b2fecba3ec85376`.
- Its script was rerun against current network: 172 edge elements, 68 junctions, 393 connections, three TLS programs, zero structural mapping-count errors.
- Current Legehar has 23 lane-level connections (16 controlled, 7 uncontrolled); St.Joseph 20 (16/4); St.Stephen 20 (17/3), with one partially controlled group.
- St.Joseph phase index 7 has unresolved protected-green conflict between TLS links 7 and 14. No edit made.

## Configuration and README
- SUMO config has no explicit begin/end, step length, additional files or output settings.
- GUI launcher prints 0–5400 s but config does not set that end time. Resolve before reproducible runs.
- Original README's network hash does not match the uploaded network. Preserve original README and use corrected package README.

## Research sequencing
- Continue runtime and movement validation, then read-only movement-level Max Pressure observer.
- Do not start DQN/LLM before observer validation and corridor coordination.
- Preserve original network and demand files.
