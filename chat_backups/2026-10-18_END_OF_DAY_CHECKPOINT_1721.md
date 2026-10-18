# End-of-day checkpoint — 2026-10-18 17:21 (Asia/Shanghai)

This is an assistant-written project summary, **not a verbatim transcript**. It records the supplied PyCharm outputs and the current research stopping point. No SUMO network, signal, route, or demand file was changed by this checkpoint.

## Project and repository

- Project: Estifanos–Legehar Adaptive Traffic Signal Control, Addis Ababa, Ethiopia.
- Repository: https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
- Branch: `master`.
- Local project path: `C:\Users\Administrator\PyCharmMiscProject\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`.
- Research order remains: fixed-time baseline → simple adaptive benchmark → movement-level Max Pressure observer → corridor coordination → DQN/RL → optional constrained LLM.
- Do not progress to advanced control before network, TLS, demand, and baseline validity are established.

## Work completed today

1. Ran `inspect_sumo_network.py` against the current working network. It parsed the gzip XML successfully and listed the target junction's current incoming/outgoing edges and lane-to-lane connections.
2. Ran `inspect_source_files.py` successfully after correcting the execution method. It found the original OSM source and the old SUMO network-conversion configuration.
3. Ran `compare_tls_networks.py` against the original converted network and current working network.
4. Confirmed that both converted network files currently contain zero `tlLogic` blocks, zero `type="traffic_light"` junctions, and zero connections with a `tl` attribute.
5. Confirmed that the source conversion configuration already has `tls.guess-signals=true`, `tls.default-type=actuated`, `tls.discard-simple=true`, `tls.join=true`, and `junctions.join=true`.
6. Stopped before changing the network. No simulation or corrected TLS import was tested today.

## Source OSM and conversion configuration

Source file:
- `2026-10-03-11-10-22/osm_bbox.osm.xml.gz`
- Reported size: 79,704 bytes.
- The read-only script found 12 OSM nodes tagged `highway=traffic_signals`.

Reported signal nodes:
- `262622201` — 9.0174346, 38.7543747
- `463219697` — 9.0171340, 38.7525413
- `627616228` — 9.0173204, 38.7544893
- `1205721105` — 9.0171476, 38.7526404
- `1642556955` — 9.0115736, 38.7626152
- `1684734336` — 9.0108212, 38.7631503
- `3305993109` — 9.0101959, 38.7699225
- `3305993119` — 9.0106972, 38.7628283
- `3305993120` — 9.0107382, 38.7629947
- `3305993134` — 9.0108758, 38.7624505
- `3305993139` — 9.0109687, 38.7633118
- `3305993155` — 9.0115532, 38.7627330

These are source-map signal tags, **not yet verified as the signal node(s) controlling the target Legehar junction**. Their relationship to the junction must be established from the OSM node/way topology and map location before selecting a fix.

Conversion configuration:
- `2026-10-03-11-10-22/osm.netccfg`
- `osm-files = osm_bbox.osm.xml.gz`
- `output-file = osm.net.xml.gz`
- `tls.guess-signals = true`
- `tls.default-type = actuated`
- `tls.discard-simple = true`
- `tls.join = true`
- `junctions.join = true`

## Network comparison evidence

### Original converted network
- File: `2026-10-03-11-10-22/osm.net.xml.gz`
- Junctions: 200
- Connections: 1,228
- TLS logic blocks: 0
- Traffic-light junctions: 0
- Connections with `tl` attribute: 0
- Target junction `cluster_1110769756_1110777059_1811020944_1811020991` is type `priority`.
- Its `incLanes` list includes lanes from `758179884`, `758179881#0`, `758179888`, and `758179886#0`.

### Current working network
- File: `02_sumo_model/network/working/corridor_legehar_3lane.net.xml.gz`
- Junctions: 190
- Connections: 1,265
- TLS logic blocks: 0
- Traffic-light junctions: 0
- Connections with `tl` attribute: 0
- Target junction is type `priority`, named `legehar`.
- Current incoming edges: `758179884` (3 lanes), `758179886#0` (4 lanes), `758179894#0-AddedOffRampEdge` (3 lanes), and `E0` (4 lanes).
- Expected edges `758179881#0` and `758179888` are absent from the current target incoming list.
- Current outgoing edges: `758179882`, `758179885#0`, `758179887`, and `758179889#0`.

### Current direct lane-to-lane connection summary

The supplied read-only output reports:

- From `758179884`:
  - to `758179887`, `dir=s`, lane pairs (0→0), (0→2), (1→1)
  - to `758179889#0`, `dir=l`, lane pair (2→0)
- From `758179886#0`:
  - to `758179887`, `dir=r`, lane pairs (0→0), (1→1)
  - to `758179889#0`, `dir=s`, lane pairs (1→0), (2→1), (3→2)
  - to `758179882`, `dir=l`, lane pair (3→2)
  - to `758179885#0`, `dir=t`, lane pairs (3→0), (3→1)
- From `758179894#0-AddedOffRampEdge`:
  - to `758179889#0`, `dir=r`, lane pair (0→0)
  - to `758179882`, `dir=s`, lane pairs (0→0), (1→1)
  - to `758179885#0`, `dir=l`, lane pairs (1→1), (2→0)
  - to `758179887`, `dir=t`, lane pair (2→2)
- From `E0`:
  - to `758179882`, `dir=r`, lane pair (0→0)
  - to `758179885#0`, `dir=s`, lane pairs (1→0), (1→1)
  - to `758179887`, `dir=l`, lane pairs (2→1), (3→2)
  - to `758179889#0`, `dir=t`, lane pair (3→2)

These records describe what is in the current XML; they do not by themselves establish that every connection is physically or legally correct. In particular, the documented movement map and the current edge/lane structure do not yet reconcile. Do not add, delete, rename, or infer movements from edge IDs without checking source geometry and OSM topology.

## Traffic-light diagnosis: current conclusion and limits

**Confirmed symptom:** the real-world junction has a traffic signal according to the researcher, but neither inspected SUMO network contains a TLS program or TLS-controlled connection.

**Confirmed source evidence:** the original OSM extract contains 12 nodes tagged `highway=traffic_signals`, and the conversion configuration enables `tls.guess-signals=true`.

**Not yet established:** which OSM signal node(s) correspond to Legehar; whether those nodes are attached to the relevant road ways; whether a node was dropped/treated as a simple junction; whether conversion options or subsequent NetEdit edits removed the signal; or whether the local source/network differs from the checked snapshots.

Do not conclude that the source OSM lacks signal information. Do not conclude that a particular conversion option is the cause until the node/way topology and a controlled conversion test are inspected.

## Next session: exact actions

1. **Map signal nodes to road topology.** Parse the original OSM file and, for each of the 12 signal nodes, list all OSM ways that reference it, way tags (especially `highway`), neighboring node IDs, and coordinates. Focus on the signal nodes around the Legehar area, but do not select one from coordinate proximity alone.
2. **Verify the Legehar node/way structure.** Compare the source OSM node/way connectivity with the target SUMO junction and the current physical map. Establish whether the traffic-signal node is at the central junction, a nearby signal node on a road, or a separate connected node.
3. **Run a controlled import test on a separate output.** Preserve both existing network files. Use the original OSM and config as input; save test output to a new filename, capture the full `netconvert` log, and compare target junction types, `tlLogic` count, TLS-controlled connections, edge IDs, and movements. Test only the options justified by the observed OSM topology; do not overwrite the working network.
4. **Reconcile edge IDs and movements.** Resolve why `758179881#0` and `758179888` are present in the original converted snapshot but absent from the working target, while `E0` and `758179894#0-AddedOffRampEdge` are present instead.
5. **Only after the TLS and movement structure are verified**, construct and audit the fixed-time program. Reconcile the project's earlier 90 s / four-phase note against the visually read timing plan in Kebede (2020), Figure 4.14; do not silently combine incompatible timing plans.
6. Validate demand and route compatibility, then establish a reproducible fixed-time baseline. Only then continue to the movement-level Max Pressure observer.

## Local PyCharm / Git synchronization

This checkpoint is written directly to GitHub. The local PyCharm checkout must be synchronized before pushing additional local work.

At the local project root, first run:
```powershell
git status --short --branch
git branch --show-current
git fetch origin
git log --oneline --decorate -5
```

If local tracked changes exist, preserve and inspect them before pulling. Do not discard the current working network. After a safe fast-forward pull of `origin/master`, inspect local audit scripts (including `inspect_source_files.py`, `inspect_sumo_network.py`, and `compare_tls_networks.py` if present), run `python -m py_compile` on them, and stage only reviewed read-only scripts/checkpoint artifacts. Do not stage the network binary or configuration files just because they changed. Review `git diff --cached --check`, `git diff --cached --stat`, and `git status` before committing and pushing.

## End-of-day decision

Pause work here. **Do not edit the signal program, junction geometry, connections, demand, or current network file today.** The next step is OSM node-to-way topology inspection followed by a controlled import test on a separate network copy. The Max Pressure observer remains a later task after network, TLS, demand, and fixed-time baseline validation.
