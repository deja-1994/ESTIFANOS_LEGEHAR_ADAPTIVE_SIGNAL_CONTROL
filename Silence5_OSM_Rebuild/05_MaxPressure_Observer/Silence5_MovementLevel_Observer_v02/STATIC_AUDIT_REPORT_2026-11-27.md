# Silence5 Movement-Level Observer v0.2 — Static Verification

**Date:** 27 November 2026  
**Status:** Static validation PASS; full TraCI run NOT RUN.

## Exact inputs

- Network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.
- SUMO config SHA-256: `333c952bb697b558e9e5bb50cf5888d2f03c938cab70c00af4d65b3d78263fb`.

## Tests performed

1. Python syntax compilation: PASS.
2. CLI help: PASS; `--seed` exposed with default 42.
3. Static-only execution: PASS.
4. Static TLS linkIndex inventory: PASS; each study TLS has a contiguous XML linkIndex set matching expected counts and phase-state widths.
5. Exact link-tuple comparison helper: expected XML tuples were compared with all 49 lane-level tuples in the user's recorded SUMO/TraCI output. Result: 49/49 matched, zero mismatches.

The exact-link comparison used the user's recorded runtime output; the v0.2 script's live TraCI check still needs execution on Windows SUMO 1.27.1.

## Static-only results

- Route vehicles: 8,506.
- Distinct route sequences: 81.
- Study movement groups: Legehar 15, St.Joseph 11, St.Stephen 11.
- Study queue groups: Legehar 15, St.Joseph 11, St.Stephen 15.
- Route transition occurrences: 35,819.
- Mapped transitions: 35,819.
- Unmatched transitions: 0.
- Protected-green conflict records: 1.

## Remaining validation

The full TraCI observer has not been run. Dynamic movement queue counts, lane/edge queue reconciliation, route-assignment discrepancies, teleports, departures, arrivals and remaining vehicles are not yet evidenced. The St.Joseph phase-7 protected-green foe conflict remains unresolved. The conflict review is not a complete permissive-`g` or intergreen safety audit. Saturation-flow values remain uncalibrated; this is not a signal controller.
