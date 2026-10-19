# Legehar right-turn and movement validation checkpoint — 2026-10-19

This is an assistant-written research summary, not a verbatim transcript. No simulation inputs were edited.

## Inputs
- Four user-marked NetEdit screenshots dated 2026-10-19.
- Uploaded candidate corridor_legehar_3lane.net.xml(20261019-005811).gz, SHA256 6a1a6da688452edbb5273ba170810bb80022b9bff36c3e3705fd0316b74ff779.
- Screenshots document a later local save of corridor_legehar_3lane.net.xml.gz: its post-save bytes were NOT available and must be re-audited.
- Target junction: cluster_1110769756_1110777059_1811020944_1811020991.

## User-provided operation
- User described circled connections as right turns allowed during a red main signal, with yielding or stopping for pedestrians.
- 758179884_0 is an existing right-turn slip lane: handle distinctly rather than assuming it needs a right-on-red exception. Its connection still passes through the cluster in current XML; verify it remains independent when TLS is created.
- Prefer preserving physical lane/edge geometry and separately controlling movements. Validate before adding the signal, and extend the method to other corridor intersections later.

## Read-only static findings
- Working candidate still has priority junction type, zero TLS programs, zero TLS-controlled connections.
- Four incoming approaches: 758179884, E0, 758179894#0-AddedOffRampEdge, 758179886#0.
- 19 direct connections: five r, six l, seven s, one t; all 19 XML dir labels match approximate lane geometry angles.
- Slip turn: 758179884_0 -> 758179885#0_0.
- Permitted right candidate: E0_0 -> 758179882_0.
- Permitted right candidate with shared through lane: 758179894#0-AddedOffRampEdge_0 -> 758179889#0_0.
- Permitted right candidate: 758179886#0_0 -> 758179887_0.
- 758179886#0_1 -> 758179887_1 is also right, but shares lane with through; exact permission on that additional lane needs explicit confirmation.
- Used downstream lanes 758179882_0, 758179887_0, 758179887_1 have no explicit onward lane-level connection: inspect for lane drops and test compatibility, not necessarily errors.
- No explicit pedestrian crossings, no validated demand/routes, no runtime or safety conclusions.

## Next steps
1. Obtain latest actual saved network and current route/flow files. Do not assume October 19 earlier uploaded candidate equals latest local save.
2. Re-run read-only connection audit, verify downstream lane changes and all 19 field movements in NetEdit (Connections mode C, Inspect mode I).
3. Separate existing slip from signal-independent permitted turns, preserve pedestrian yielding and correct right-of-way priority.
4. Resolve previous timing discrepancy: 39/6/39/6 = 90s project note vs tentative ~205s Legehar interpretation of Kebede 2020 Figure 4.14. Map signal groups to actual controlled connection links before final plan.
5. Build TLS only on separately saved network (Traffic Light mode T), then run controlled SUMO and demand/baseline validation before observer and adaptive control.

Read-only conversation artifacts: Legehar_2026-10-19_connection_validation_report.md, Legehar_2026-10-19_lane_connections_audit.csv, validate_legehar_connections_readonly.py.