# Change log — Silence5 Movement-Level Observer

## v0.2 — 27 November 2026

- Added an explicit SUMO seed argument; default is 42 and the selected value is recorded.
- Added static checks for contiguous TLS linkIndex groups and phase-state widths.
- Added exact runtime controlled-link tuple comparison: incoming lane, outgoing lane and via lane for each linkIndex.
- Added a check that the active TLS program exists among loaded runtime program logics.
- Static-only run completed successfully against the fixed Silence5 network/route hashes.
- The full TraCI run on Windows SUMO 1.27.1 remains outstanding.

## v0.1 — 26 November 2026

- Initial read-only movement-level observer candidate.
- Static movement mapping, route-derived turn proportions, terminal-link reporting, phase conflict review and planned live queue reconciliation.
