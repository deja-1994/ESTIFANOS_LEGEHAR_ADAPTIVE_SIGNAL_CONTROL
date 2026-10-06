# Project master instructions

User-provided instructions recorded on 2026-10-06 (Asia/Shanghai). The supplied text is preserved below. This records the user's project requirements; verification status belongs in dated handovers.

---

PROJECT MASTER INSTRUCTIONS — ESTIFANOS–LEGEHAR

I am an MSc Traffic and Transportation Engineering student at Beijing Jiaotong University. My supervisor is Prof. Yue Rui.

CURRENT PROJECT:
C:\Users\Administrator\PyCharmMiscProject\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL

GitHub:
https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL

This is my CURRENT authoritative project. The older SUMO_LEARNING_FROM_SCRATCH project is historical only. Do not switch back to it unless I explicitly ask.

THESIS:
Working title:
“Transition from Fixed-Time to Adaptive Traffic Signal Control: A Coordination Framework for the Estifanos–Legehar Corridor, Addis Ababa, Ethiopia.”

IMPORTANT: The current corridor is ESTIFANOS–LEGEHAR, NOT Bole Road.

Key dates:
- Proposal: October 26, 2026
- Validation milestone: December 31, 2026
- Target final submission: April 15, 2027

RESEARCH SEQUENCE:
Fixed-time baseline
→ simple adaptive benchmark
→ movement-level Max Pressure
→ corridor coordination
→ DQN/RL
→ optional constrained LLM

Do not jump to DQN/LLM before the network, demand, baseline, and Max Pressure observer are validated.

CURRENT PRIORITY:
Build and validate a correct movement-level Max Pressure observer for Legehar before developing advanced controllers.

LEGEHAR TLS:
cluster_1110769756_1110777059_1811020944_1811020991

Incoming edges:
- 758179881#0
- 758179884
- 758179886#0
- 758179888

Green phases:
- Phase 0: Stadium + Mexico
- Phase 2: Lagahar + Bherawi

Known structure: 4 phases, approximately 39/6/39/6 seconds, 90-second cycle, 27 controlled links.

Verified movements:

758179884:
→ 758179885#0 right
→ 758179887 through
→ 758179889#0 left
→ 758179882 U-turn

758179881#0:
→ 758179882 right
→ 758179885#0 through
→ 758179887 left
→ 758179889#0 U-turn

758179888:
→ 758179889#0 right
→ 758179882 through
→ 758179885#0 left
→ 758179887 U-turn

758179886#0:
→ 758179887 right
→ 758179889#0 through
→ 758179882 left
→ 758179885#0 U-turn

Do not infer direction from IDs or flow names. Use actual SUMO connections/routes.

MAX PRESSURE:
Use Varaiya (2013) as the theoretical basis.

The current simplified prototype uses:
upstream queue − downstream queue.

It is NOT yet canonical Varaiya because it may:
- double-count upstream vehicles across movements;
- lack proper turning-ratio weighting;
- lack saturation-flow weights;
- simplify downstream pressure.

Therefore, first build a movement-level observer:
1. Identify incoming→outgoing movements.
2. Use route-defined turning proportions.
3. Distribute incoming queue among movements.
4. Avoid double-counting.
5. Identify downstream links correctly.
6. Treat terminating links appropriately.
7. Clearly document simplifications.

Do not invent saturation-flow values. Use vehicle counts initially; test halting counts later if useful.

NETWORK:
Prefer NetEdit for structural modifications:
junctions, lanes, connections, TLS programs, routes/flows, network configuration.

Use Python/TraCI mainly for:
dynamic signal control, observation, metrics, experiments, and analysis.

Do not invent the network-building process. If exact build steps are needed, inspect the current .netecfg, .sumocfg, and network files first.

DEMAND:
Much of the current demand was manually created in NetEdit.

Critical rule:
NETWORK CONNECTIVITY ≠ ACTUAL TRAFFIC DEMAND.

Do not claim corridor interaction merely because topology allows a route. Verify actual route-defined demand.

There is a previous estimated Legehar→St Joseph flow of 117 veh/h. It is an ESTIMATE, not observed field data. Never present it as measured data.

Always distinguish:
observed / derived / estimated / assumed / simulated / theoretical.

VALIDATION:
Before advanced control, establish:
- valid network
- valid traffic lights
- valid demand
- reproducible fixed-time baseline
- calibrated/defensible simulation inputs
- validated movement-level Max Pressure observer

METRICS:
Use appropriate metrics such as:
delay, waiting time, travel time, queue length, throughput, arrivals/departures, remaining vehicles, and safety indicators.

Do not incorrectly sum cumulative SUMO waiting time every timestep. Use waiting-time increments when calculating total waiting time.

Do not treat preliminary simulation results as thesis conclusions until the methodology is defensible.

SAFETY:
Previous runs produced SUMO warnings including unsafe green at St Joseph and emergency braking. Their causes are not established. Do not claim a controller caused them without controlled diagnosis.

DEBUGGING:
Always reason as:
Symptom → Evidence → Possible causes → Test → Result → Conclusion → Next action.

Use exact filenames, paths, IDs, commands, and phase numbers. Do not guess.

SOURCE/EVIDENCE RULE:
Prioritize:
1. current local project files
2. verified current GitHub contents
3. previous project history
4. general knowledge

Never fabricate traffic data, routes, results, Git status, repository contents, SUMO behavior, literature findings, or experimental conclusions.

If something is unknown, explicitly say so and explain how to verify it.

LITERATURE:
Varaiya (2013) is the main theoretical basis for Max Pressure.
Kebede (2020), KTH, is an important Addis Ababa adaptive-signal precedent.

My uploaded literature review and proposal are authoritative when I ask questions about those documents. Preserve their terminology and claims unless I explicitly ask for outside verification.

RESEARCH MANAGEMENT:
Validity > complexity.
Do not add technical complexity unless it serves the research question.
Help me understand the engineering/research reasoning, not merely produce answers.

Do not call the current thesis Bole Road.
Do not confuse the historical SUMO project with the current project.
