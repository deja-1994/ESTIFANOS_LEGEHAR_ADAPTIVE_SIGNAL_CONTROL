# Estifanos–Legehar project handover — 2026-10-06

**Record type:** Assistant-written project checkpoint, not a verbatim chat transcript.
**Date basis:** Asia/Shanghai.
**Coverage:** The project master instructions supplied in this conversation and the repository inspection performed on 2026-10-06. No unrelated account history, earlier full conversations, or attachments are included.
**Authoritative instructions:** Read PROJECT_MASTER_INSTRUCTIONS.md first. Later explicit user corrections take precedence.

## Project and priority

The current project is ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL:

- User's authoritative local directory: C:\Users\Administrator\PyCharmMiscProject\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
- Repository: https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
- MSc Traffic and Transportation Engineering, Beijing Jiaotong University; supervisor Prof. Yue Rui.
- Proposal: 2026-10-26. Validation milestone: 2026-12-31. Target final submission: 2027-04-15.
- Immediate priority: establish a correct movement-level Max Pressure observer before advanced controllers.
- Sequence: fixed-time baseline → simple adaptive benchmark → movement-level Max Pressure → corridor coordination → DQN/RL → optional constrained LLM.
- Historical SUMO_LEARNING_FROM_SCRATCH is not the active project.

The four incoming edges, verified movement descriptions, phase labels, and expected 27 controlled links in the master instructions are **user-provided project facts**. They were not confirmed against the current GitHub network, because that snapshot differs as described below. Preserve that distinction.

## Repository inspection: evidence and limits

Inspected master at commit 9f6c0c8a5e3a8c2c95b5894bdea199a716e83d2a (commit timestamp 2026-10-05T12:55:39Z). The repository was private, with master as its default and only listed branch at the check. The backup setup adds documentation after this commit; the findings below describe the inspected simulation files.

The assistant read files through the authorized GitHub connection and parsed the downloaded compressed XML. It could not directly read the user's Windows directory. It did not run SUMO, modify a network or controller, measure traffic, or validate simulation outcomes.

| Exact repository path / item | Verified finding |
| --- | --- |
| 02_sumo_model/network/working/corridor.sumocfg | References corridor_legehar_manual_v1.net.xml.gz; its input section has no route-files or additional-files entry. |
| 02_sumo_model/network/working/corridor.netecfg | References corridor.sumocfg and corridor_legehar_manual_v1.net.xml.gz. |
| 02_sumo_model/network/working/corridor_legehar_manual_v1.net.xml.gz | Legehar junction cluster_1110769756_1110777059_1811020944_1811020991 has type="priority"; the network contains no tlLogic elements. |
| Same network | Incoming edge 758179888 is absent. Junction incoming lanes include edge 758179894#0-AddedOffRampEdge.63, alongside the other three specified incoming edges. No directional meaning was inferred from the edge name. |
| 02_sumo_model/03_analysis/legehare_topology/extract_legehar_connections.py | NET_FILE is "../../network/working/corridor_osm_v1.net.xml.gz". |
| 02_sumo_model/03_analysis/legehare_topology/extract_legehar_topology.py | NET_FILE is "../../network/working/corridor_osm_v1.net.xml.gz". |

A dated folder, 2026-10-03-11-10-22, contains an earlier simulation configuration, trips, and outputs. Its demand has not been accepted as the current manually authored corridor demand. No movement-pressure prototype was identified in the inspected tree.

## Debugging status

1. **Symptom:** The available GitHub model does not show the signalized Legehar configuration described by the user.
2. **Evidence:** The configured network has a priority junction, no tlLogic, a different fourth incoming edge, and no demand file referenced by corridor.sumocfg. The topology scripts target a different network file.
3. **Possible causes:** Unsaved or unpushed Windows changes, or a different active local configuration. Neither cause has been established.
4. **Test completed:** Read the current GitHub configurations and parse their named network; inspect the branch and repository tree.
5. **Result:** The discrepancy is confirmed for this GitHub snapshot. The user's local files remain uninspected.
6. **Conclusion:** This snapshot cannot verify the described four-phase / 27-controlled-link TLS or route-defined turning proportions. No observer validation or controller conclusion is justified from it.
7. **Next action:** Obtain the current saved Windows model and reconcile it with the configured GitHub files before proceeding.

## Next engineering actions

1. Ask the user to upload or push the current saved network, .sumocfg, .netecfg, route/flow files, any separate TLS/additional files, and existing pressure prototype. Confirm actual file references and which configuration the user runs.
2. Check the four incoming edges, outgoing links, actual connections, TLS controlled-link indices, and phase states in those files.
3. Derive turning proportions from route-defined demand, not connectivity or flow names. Keep observed, derived, estimated, assumed, simulated, and theoretical quantities distinct. The previously mentioned 117 veh/h Legehar→St Joseph value remains an estimate.
4. Build the movement observer with conservation checks so incoming counts are not duplicated across movements. Identify downstream links and terminating routes explicitly.
5. Document simplifications relative to Varaiya (2013), including absent saturation-flow weights and simplified downstream treatment. Start with vehicle counts as instructed; do not invent saturation flows.
6. Establish a reproducible fixed-time baseline and resolve warnings by controlled tests. Do not sum cumulative waiting-time values every timestep. Do not advance to RL/LLM on unvalidated inputs.

## Backup status and remaining work

This initial setup preserves the master instructions and this handover. It does not contain every chat or a full ChatGPT export. For lossless message preservation, the user must provide selected original transcripts or an eligible account export. Exported data from a shared account must be filtered to the user's project conversations before committing.

The assistant can create checkpoints during active authorized work; no continuous account-wide chat backup has been enabled. A future chat must read the master instructions and latest checkpoint or receive them as uploaded files.
