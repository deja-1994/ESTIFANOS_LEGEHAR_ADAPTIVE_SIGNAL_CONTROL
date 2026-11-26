# Project Handover — 26 November 2026

This is a reconstructed technical checkpoint, not a verbatim transcript. It covers repository inspection, uploaded Silence5 visual-editor files and static connection-audit rerun.

## Repository
- Authenticated GitHub account: `deja-1994`.
- Private repository: `deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`.
- Default branch: `master`.
- Master head at inspection: `f1885072c74560f8eee28ebf953bb03a708b110c` (2026-10-29).
- Repository tree had 190 entries and no Silence5_OSM_Rebuild, InitV2 or 00_Project_Management paths.
- Continuity branch `research-continuity/2026-11-26` created from inspected master head. Master was not changed.

## Uploaded visual-editor files
- Network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Visual-editor route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.
- SUMO config SHA-256: `333c952bb697b558e9095bb50cf5888d2f03c938cab70c00af4d65b3d78263fb`.
- NetEdit config SHA-256: `4ca117efb5988f60441128f43297a61a54e40d4ff36874c8aff849511de8c426`.
- Route inventory: 8,506 vehicles, 81 distinct route sequences, departures 0.03–3,599.84 s.

## Current-network audit
The original audit ZIP targets another network SHA-256 `eff48259e6cfcff92458abbaf28857a60c952f6d4710767e3b2fecba3ec85376`. Its script was rerun against the current network:
- 172 edges, 68 junctions, 393 connections, 3 TLS programs.
- Legehar: 23 lane connections (16 controlled, 7 uncontrolled).
- St.Joseph: 20 (16 controlled, 4 uncontrolled).
- St.Stephen: 20 (17 controlled, 3 uncontrolled), one partially controlled group.
- Zero structural mapping-count errors.

St.Joseph phase index 7 has unresolved protected-green conflict between TLS links 7 and 14. No signal change made. Yellow-green overlaps need clearance review but do not prove runtime safety failure.

## Demand and configuration
InitV2 reconciled demand is separate from visual-editor routes; prior comparison reported 957 changed route sequences while IDs and departures match. Do not conflate.

SUMO config does not explicitly specify begin/end, step length, additional files or outputs. Launcher prints 0–5400 s, but config does not establish this horizon.

## Next task
Resolve the horizon/config discrepancy, run controlled SUMO 1.27.1 runtime smoke test, verify St.Joseph phase 7 in loaded model without editing it, then validate route-based lane-level movements and the read-only movement-level Max Pressure observer.
