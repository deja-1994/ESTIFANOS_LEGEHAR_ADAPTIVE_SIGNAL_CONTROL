# ChatGPT Conversation Backup — ESTIFANOS–LEGEHAR

**Backup date:** 2026-10-06  
**Repository:** `deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`  
**Purpose:** Preserve the current ChatGPT project state and decisions in case the archived ChatGPT conversation is deleted or becomes inaccessible.

> This is a structured backup of the conversation state, not a verbatim export of every message.

---

## 1. Authoritative project identity

Current local project:

`C:\Users\Administrator\PyCharmMiscProject\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`

Current GitHub repository:

`https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`

The older `SUMO_LEARNING_FROM_SCRATCH` project is historical only and must not be used unless explicitly requested.

Current thesis working title:

**Transition from Fixed-Time to Adaptive Traffic Signal Control: A Coordination Framework for the Estifanos–Legehar Corridor, Addis Ababa, Ethiopia.**

The current corridor is **ESTIFANOS–LEGEHAR**, not Bole Road.

Supervisor: **Prof. Yue Rui**

Important dates:
- Proposal deadline: 2026-10-26
- Validation milestone: 2026-12-31
- Target final submission: 2027-04-15

Research sequence:
Fixed-time baseline → simple adaptive benchmark → movement-level Max Pressure → corridor coordination → DQN/RL → optional constrained LLM.

Do not jump to DQN/LLM before network, demand, fixed-time baseline and movement-level Max Pressure are validated.

---

## 2. Current priority

The current authoritative priority is:

**Build and validate a correct movement-level Max Pressure observer for Legehar before advanced controllers.**

At the same time, imported OSM/SUMO geometry is known to be unreliable in places, so structural corrections at Legehar must be verified from real-world evidence before controller results are treated as defensible.

Evidence hierarchy for real geometry:
1. field/site observation
2. current Google Earth imagery
3. current photos/video
4. Legehar-specific studies
5. historical studies
6. OSM
7. imported SUMO geometry

Critical rule:

**Do not infer the real road from SUMO.**

---

## 3. Current Legehar TLS information

TLS ID:

`cluster_1110769756_1110777059_1811020944_1811020991`

Incoming edges:
- `758179881#0`
- `758179884`
- `758179886#0`
- `758179888`

Green phases:
- Phase 0: Stadium + Mexico
- Phase 2: Lagahar + Bherawi

Known structure:
- 4 phases
- approximately 39 / 6 / 39 / 6 s
- 90 s cycle
- 27 controlled links

Verified movement mapping in the current SUMO model:

### `758179884`
- → `758179885#0` right
- → `758179887` through
- → `758179889#0` left
- → `758179882` U-turn

### `758179881#0`
- → `758179882` right
- → `758179885#0` through
- → `758179887` left
- → `758179889#0` U-turn

### `758179888`
- → `758179889#0` right
- → `758179882` through
- → `758179885#0` left
- → `758179887` U-turn

### `758179886#0`
- → `758179887` right
- → `758179889#0` through
- → `758179882` left
- → `758179885#0` U-turn

Do not infer movement direction from edge IDs or flow names. Use actual SUMO connections/routes.

---

## 4. Max Pressure rules

Theoretical basis: **Varaiya (2013), Max pressure control of a network of signalized intersections.**

The current simplified prototype uses:

`upstream queue - downstream queue`

It is **not yet canonical Varaiya MP** because it may:
- double-count upstream vehicles across multiple movements;
- lack proper route/turn-ratio weighting;
- lack saturation-flow weights;
- simplify downstream pressure.

Movement-level observer development sequence:
1. Identify incoming→outgoing movements.
2. Use route-defined turning proportions.
3. Distribute incoming queue among movements.
4. Avoid double-counting.
5. Identify downstream links correctly.
6. Treat terminating links appropriately.
7. Document all simplifications.

Do not invent saturation-flow values. Use vehicle counts initially; halting counts may be tested later.

---

## 5. Current project/network structure seen in screenshots

Project root:

`ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`

Current SUMO analysis folder contains:

`02_sumo_model\03_analysis\legehare_topology\`

with:
- `extract_legehar_connections.py`
- `extract_legehar_topology.py`

Current network working folder contains:
- `corridor.netecfg`
- `corridor.sumocfg`
- `corridor_legehar_manual_v1.net.xml.gz`
- `corridor_osm_v1.net.xml.gz`
- `corridor_osm_v1_RAW_IMPORTED_BACKUP.net.xml.gz`
- `legehar_junction_ids.txt`

The manually corrected Legehar network is the current structural direction.

Use NetEdit primarily for:
- junctions
- lanes
- connections
- TLS programs
- routes/flows
- network configuration

Use Python/TraCI primarily for:
- dynamic control
- observation
- metrics
- experiments
- analysis

If exact network build steps are needed, inspect the current `.netecfg`, `.sumocfg`, and network files first. Do not invent the build process.

---

## 6. Real-world Legehar geometry context retained

Current working approach orientation:
- North = Bherawi
- East = Saint Joseph
- West = Mexico
- South = Saint Kirkos / Cherkos / Railway Station side, with exact modern naming still requiring verification

Important measurements previously established:
- South broader widening ≈ 52 m
- South refined pocket ≈ 39 m
- South width ≈ 14.26 m
- Bherawi broader section ≈ 98 m
- Bherawi refined pocket ≈ 49 m
- Bherawi width ≈ 13.38 m
- Saint Joseph → Bherawi slip lane ≈ 28 m

SUMO edge `42656216#0`:
- 1 lane
- length 28.62 m
- strongly matches the physical Saint Joseph → Bherawi slip lane

Do not discard:
- 52 m vs 39 m
- 98 m vs 49 m

They likely represent different extents such as broader taper/widening versus full-width usable storage/pocket.

Imported `AddedOnRampEdge` / `AddedOffRampEdge` structures are suspect until independently verified.

---

## 7. Demand rules

Much of the current demand was manually created in NetEdit.

Critical rule:

**NETWORK CONNECTIVITY ≠ ACTUAL TRAFFIC DEMAND**

Do not claim corridor interaction merely because a network path exists. Verify actual route-defined demand.

A previous Legehar→St Joseph flow of **117 veh/h** is an **estimate**, not observed field data.

Always distinguish:
- observed
- derived
- estimated
- assumed
- simulated
- theoretical

---

## 8. Validation and metrics

Before advanced control:
- valid network
- valid traffic lights
- valid demand
- reproducible fixed-time baseline
- calibrated/defensible simulation inputs
- validated movement-level Max Pressure observer

Metrics may include:
- delay
- waiting time
- travel time
- queue length
- throughput
- arrivals/departures
- remaining vehicles
- safety indicators

Do not sum cumulative SUMO waiting time at every timestep. Use waiting-time increments.

Do not treat preliminary simulation results as thesis conclusions before methodology is defensible.

Previous warnings included unsafe green at St Joseph and emergency braking. Their causes are not established.

Debugging rule:

**Symptom → Evidence → Possible causes → Test → Result → Conclusion → Next action**

Use exact filenames, paths, IDs, commands, and phase numbers. Do not guess.

---

## 9. Proposal preparation completed in ChatGPT

The user uploaded:
- BJTU thesis proposal template
- BJTU proposal defence arrangement
- literature review
- Varaiya (2013)
- Aregay Fkadu Kebede (2020) KTH thesis
- Temesgen Alemayehu (2015) Legehar/AAU thesis
- Ethiopian Roads Authority geometric/route design manuals
- Ethiopia Urban Street Design Manual 2023
- Addis Ababa intersection studies
- traffic-lane geometry paper
- BJTU academic-writing/defence lecture materials
- BJTU thesis example from John Mponeja (2026)

A BJTU-formatted proposal and 12-slide proposal defence deck were generated.

Proposal formatting requested:
- Times New Roman
- normal text 12 pt
- headings 14 pt
- line spacing 1.5
- body alignment justified
- preserve BJTU proposal form structure
- do not manually change the literature review text; insert it into the required format so the user can edit it manually later

Generated files in ChatGPT:
- `Estifanos_Legehar_Thesis_Proposal_BJTU_Format_Justified.docx`
- `Estifanos_Legehar_Proposal_Defense_12_Slides.pptx`

The literature review still contains legacy Bole Road wording in places and should be manually revised later by the user.

---

## 10. Literature-search guidance from current conversation

The user is currently searching Web of Science and publisher platforms for journal papers.

Recommended search workflow for this thesis:

### Web of Science — core topic searches

Use **Topic** search with combinations such as:

```
("traffic signal control" OR "traffic signal optimisation" OR "traffic signal optimization")
AND
(adaptive OR "max pressure" OR "reinforcement learning" OR DQN)
```

For Max Pressure:

```
("max pressure" OR "max-pressure")
AND
("traffic signal" OR intersection OR corridor)
```

For SUMO calibration/validation:

```
SUMO
AND
(calibration OR validation)
AND
("traffic signal" OR intersection OR corridor)
```

For developing-country / African context:

```
("traffic signal" OR intersection)
AND
("developing country" OR Africa OR Ethiopia OR "Addis Ababa")
```

For DQN:

```
("traffic signal control")
AND
("deep Q-network" OR DQN OR "deep reinforcement learning")
```

For corridor coordination:

```
("traffic signal coordination" OR "corridor signal control")
AND
(adaptive OR "max pressure" OR reinforcement)
```

### Search strategy

1. Start broad with 2–3 concept groups.
2. Use quotes for exact phrases.
3. Use OR for synonyms.
4. Use AND to combine concepts.
5. Filter to **Article** and **Review**.
6. Prioritize Web of Science Core Collection / SCI-E / SSCI where relevant.
7. Sort first by **Relevance**, then inspect **Times Cited** and recent publication years.
8. Open a promising record and use:
   - References
   - Cited by
   - Related Records
9. Export good records to EndNote or Excel.
10. Verify the DOI and publisher page before citing.

### Important note from current screenshots

A Web of Science record was visible for:

**“Data-driven traffic signal optimisation with random forest and ESO-based model-free adaptive iterative learning control”**

The WoS page showed a 2026 record in *Transportmetrica B: Transport Dynamics*. The Taylor & Francis title search returned zero results.

When this occurs:
- open the Web of Science record;
- look for the **DOI**;
- search the DOI directly on the publisher website;
- if DOI is absent, search by first author + distinctive title words;
- check whether the WoS record is an Early Access / ahead-of-print record;
- do not assume the article is unavailable merely because the publisher's internal title search returns zero.

---

## 11. Source/evidence rule

Priority:
1. current local project files
2. verified current GitHub contents
3. previous project history
4. general knowledge

Never fabricate:
- traffic data
- routes
- results
- Git status
- repository contents
- SUMO behavior
- literature findings
- experimental conclusions

If unknown, state that explicitly and explain how to verify it.

---

## 12. Backup rule

Use this repository as an external continuity backup.

Recommended directory:

`docs/chat_backups/`

Store dated Markdown summaries after major milestones.

Do not store passwords, tokens, account recovery details, or other secrets in GitHub.
