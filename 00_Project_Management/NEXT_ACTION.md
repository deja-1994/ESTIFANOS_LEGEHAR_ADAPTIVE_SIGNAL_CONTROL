# Next Action — 26 November 2026

## Immediate task

Resolve the FT90 visual-editor simulation-horizon discrepancy, then perform a controlled SUMO 1.27.1 runtime smoke test.

### Evidence

- Current network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Visual-editor route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.
- SUMO config references network and route files but has no explicit begin/end, step length, additional files or outputs.
- Open_SumoGUI.ps1 prints “Opening 0-5400s”, which is not established by the configuration.

### Sequence

1. Confirm intended horizon (5,400 s, another explicit horizon, or run-until-clearance). Do not infer it from launcher text.
2. Preserve original config. Create a separate versioned candidate only after horizon is confirmed.
3. Verify SUMO executable path on the Windows machine.
4. Run SUMO 1.27.1 with exact network and selected route file.
5. Record command/config, version, seed, begin/end/step length, warnings, teleports, collisions, departures, arrivals and unfinished vehicles.
6. Verify St.Joseph phase 7 in the loaded model without changing signal states.
7. Rerun route connectivity and lane-level movement mapping against the selected network/route pair.
8. Build the read-only movement-level Max Pressure observer and reconcile its queues against live SUMO vehicle IDs.

### Stop conditions

- Do not overwrite current network or demand.
- Do not silently switch to InitV2 demand.
- A successful GUI load alone does not validate the fixed-time baseline.
- Do not implement DQN or LLM before Max Pressure observer and corridor coordination gates pass.
