# Next Action — 27 November 2026

## Immediate task

Confirm the active study network (Silence4 or Silence5), then complete the remaining runtime and movement-level validation for that exact network/route/configuration set. Do not reuse mappings across versions.

## Latest verified evidence

The 26 November startup-time TraCI audit used the Silence5 visual-editor pair:
- Network SHA-256: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Route SHA-256: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.
- Runtime TLS IDs: Legehar, St.Joseph, St.Stephen.
- Controlled-link groups: 16, 16 and 17, matching the expected counts.
- Each TLS returned 10 phases and a 90-second cycle; phase-state lengths matched controlled-link counts.
- Script result: `PASSED: Runtime TLS mapping matches expected counts.`

This is a limited startup-time audit using `--end 1`; it is not a full traffic simulation. The project-level working-model instruction still identifies Silence4, so the active model must be confirmed before applying Silence5 findings.

## Sequence

1. Confirm active model: Silence4 or Silence5. Identify its exact local network, route and SUMO config paths.
2. Compute SHA-256 for the selected network, route file and config. Record the exact hashes before using any mapping.
3. If Silence5 is selected, resolve the missing explicit simulation horizon in `Silence5_FT90_Visual.sumocfg`. Do not infer 5,400 s from launcher text. Preserve the original config and create a separately named, versioned run config.
4. Verify SUMO 1.27.1 executable and Python/TraCI environment.
5. Run a multi-step runtime smoke test with explicit begin/end/step length/seed and output files. Record warnings, teleports, collisions, departures, arrivals and unfinished vehicles.
6. Verify St.Joseph phase index 7 and its TLS link indices against the loaded network and junction conflict matrix. Do not edit signal logic during the audit.
7. Rerun route connectivity and route-intention mapping against the exact selected network/route pair.
8. Validate lane-level movement groups, controlled/uncontrolled connections, turning proportions, downstream links and terminal-link handling.
9. Reconcile each observer queue against live SUMO vehicle IDs, lanes and routes; demonstrate that each vehicle is assigned to at most one movement queue at an observation instant.
10. Continue the read-only movement-level Max Pressure observer only after these input and mapping checks pass.

## Repository handling

- Continue documentation work on `research-continuity/2026-11-26`.
- Do not merge or rebase automatically against master. The branches have diverged from `f188507`; the master-side `f2f769e` update includes a 91-path cleanup. Review before reconciliation.
- Do not push, force-push or overwrite user working files.
- Preserve original network, route, config and result files.

## Stop conditions

- Do not silently switch between Silence4 and Silence5.
- Do not silently switch between the Silence5 visual-editor route file and InitV2 reconciled demand.
- Do not claim a full simulation passed from the startup-time TLS audit.
- Do not change St.Joseph phase 7 based only on a static conflict flag.
- Do not implement DQN or LLM before the movement-level Max Pressure observer and corridor coordination gates pass.
