# ChatGPT Conversation Backup — ESTIFANOS–LEGEHAR

**Backup date:** 2026-10-06  
**Repository:** `deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`  
**Purpose:** Preserve the current research conversation state, uploaded-material context, and decisions in case the ChatGPT conversation is deleted or becomes inaccessible.

> This is a structured research-state backup, not a verbatim export of every message.

---

## 1. Authoritative project identity

Current local project:

`C:\Users\Administrator\PyCharmMiscProject\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`

Current GitHub repository:

`https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL`

The older `SUMO_LEARNING_FROM_SCRATCH` project is historical only.

Current working thesis title:

**Transition from Fixed-Time to Adaptive Traffic Signal Control: A Coordination Framework for the Estifanos–Legehar Corridor, Addis Ababa, Ethiopia.**

Current corridor:

**ESTIFANOS–LEGEHAR**

Do not call the current thesis Bole Road.

Supervisor:

**Prof. Yue Rui**

Important dates:

- Proposal deadline: 2026-10-26
- Validation milestone: 2026-12-31
- Target final submission: 2027-04-15

---

## 2. Current research sequence

Fixed-time baseline  
→ simple adaptive benchmark  
→ movement-level Max Pressure  
→ corridor coordination  
→ DQN / reinforcement learning  
→ optional constrained LLM

Do not jump to DQN/LLM before the network, demand, baseline and movement-level Max Pressure observer are defensible.

Current priority:

**Build and validate a correct movement-level Max Pressure observer for Legehar, while ensuring the physical network geometry and TLS movements are valid.**

---

## 3. Current Legehar TLS information

TLS:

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

Verified SUMO movement mappings:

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

Do not infer direction from edge IDs or flow names. Use actual SUMO connections/routes.

---

## 4. Max Pressure theory and implementation rules

Main theoretical basis:

**Varaiya (2013), “Max pressure control of a network of signalized intersections.”**

The current simplified prototype uses:

`upstream queue - downstream queue`

It is **not yet canonical Varaiya Max Pressure** because it may:

- double-count upstream vehicles across movements;
- lack proper route/turn-ratio weighting;
- lack saturation-flow weights;
- simplify downstream pressure.

Required movement-level observer logic:

1. Identify incoming→outgoing movements.
2. Use route-defined turning proportions.
3. Distribute incoming queue among movements.
4. Avoid double-counting.
5. Identify downstream links correctly.
6. Treat terminating links appropriately.
7. Clearly document all simplifications.

Do not invent saturation-flow values.

Use vehicle counts initially; halting counts may be tested later.

---

## 5. Current project/network structure

Current visible project structure includes:

`02_sumo_model\03_analysis\legehare_topology\`

with:

- `extract_legehar_connections.py`
- `extract_legehar_topology.py`

Current working network folder includes:

- `corridor.netecfg`
- `corridor.sumocfg`
- `corridor_legehar_manual_v1.net.xml.gz`
- `corridor_osm_v1.net.xml.gz`
- `corridor_osm_v1_RAW_IMPORTED_BACKUP.net.xml.gz`
- `legehar_junction_ids.txt`

A manually corrected Legehar network is the current structural direction.

Prefer NetEdit for structural changes:

- junctions
- lanes
- connections
- TLS programs
- routes/flows
- network configuration

Prefer Python/TraCI for:

- dynamic control
- observation
- metrics
- experiments
- analysis

If exact network-building steps are needed, inspect the current `.netecfg`, `.sumocfg`, and network files first.

---

## 6. Real-world Legehar geometry context retained

Current working orientation:

- North = Bherawi
- East = Saint Joseph
- West = Mexico
- South = Saint Kirkos / Cherkos / Railway Station side, exact modern naming still requiring verification

Important measurements retained:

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
- strongly matches the real Saint Joseph → Bherawi slip lane

Do not discard:

- 52 m vs 39 m
- 98 m vs 49 m

They likely represent different physical extents such as broader taper/widening versus full-width usable storage/pocket.

Imported `AddedOnRampEdge` and `AddedOffRampEdge` structures are suspect until independently verified.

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

## 7. Demand and validation rules

Critical demand rule:

**NETWORK CONNECTIVITY ≠ ACTUAL TRAFFIC DEMAND**

Do not claim corridor interaction merely because topology permits a route.

Verify actual route-defined demand.

Previous Legehar→St Joseph flow:

**117 veh/h**

This is an **estimate**, not observed field data.

Always distinguish:

- observed
- derived
- estimated
- assumed
- simulated
- theoretical

Before advanced control, establish:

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

Do not sum cumulative SUMO waiting time every timestep.

Use waiting-time increments.

---

## 8. Safety/debugging rules

Previous SUMO warnings included:

- unsafe green at St Joseph
- emergency braking

Their causes are not established.

Do not attribute them to a controller without controlled diagnosis.

Debugging logic:

**Symptom → Evidence → Possible causes → Test → Result → Conclusion → Next action**

Use exact filenames, paths, IDs, commands and phase numbers.

Do not guess.

---

## 9. Proposal work completed in ChatGPT

The user asked for a BJTU-format proposal and a 12-slide proposal defence presentation based on uploaded university requirements and research materials.

Formatting requested:

- Times New Roman
- normal body text: 12 pt
- headings: 14 pt
- line spacing: 1.5
- body text alignment: justified
- preserve the BJTU proposal form structure
- do not manually rewrite the existing literature-review text; insert it so the user can revise it manually later

Generated files in ChatGPT:

- `Estifanos_Legehar_Thesis_Proposal_BJTU_Format_Justified.docx`
- `Estifanos_Legehar_Proposal_Defense_12_Slides.pptx`

The existing literature review still contains legacy Bole Road wording in places and needs manual correction later.

---

## 10. Literature-search workflow established

The user is using Web of Science through Beijing Jiaotong University and publisher platforms.

Recommended Web of Science topic searches include:

### Max Pressure

```
("max pressure" OR "max-pressure")
AND
("traffic signal*" OR "signalized intersection*")
```

### Max Pressure movement-level refinement

```
("max pressure" OR "max-pressure")
AND
("traffic signal*" OR "signalized intersection*")
AND
(movement* OR queue* OR turning)
```

### SUMO calibration / validation

```
SUMO
AND
(calibration OR validation)
AND
("traffic signal" OR intersection OR corridor)
```

### DQN / deep reinforcement learning

```
"traffic signal control"
AND
("deep Q-network" OR DQN OR "deep reinforcement learning")
```

### Corridor coordination

```
("traffic signal coordination" OR "corridor signal control")
AND
(adaptive OR "max pressure" OR reinforcement)
```

### Addis Ababa / developing-country context

```
("traffic signal" OR intersection)
AND
(Ethiopia OR "Addis Ababa" OR Africa OR "developing country")
```

In Web of Science **Fielded Search**, if the field is already set to **Topic**, do not type `TS=`.

Use `TS=(...)` only in Query Builder / advanced syntax.

---

## 11. Recent journal-paper access issue

A Web of Science record was found for:

**“Data-driven traffic signal optimisation with random forest and ESO-based model-free adaptive iterative learning control.”**

The article is in *Transportmetrica B: Transport Dynamics* (2026).

DOI:

`10.1080/21680566.2026.2737224`

Taylor & Francis recognized BJTU access but displayed:

**“Content unavailable — This content is not available within Beijing Jiaotong University.”**

Conclusion:

- the article exists;
- the issue is subscription access, not search syntax;
- use Google Scholar / author repository / all versions;
- if unavailable legally, use BJTU interlibrary loan/document delivery (ILL/DDS).

This article is useful as recent adaptive-control literature but is **not** a core Max Pressure theoretical source.

---

## 12. Newly uploaded technical materials

The user uploaded additional technical materials to deepen understanding of the project.

### BJTU Traffic Management and Control lecture materials

Uploaded:

- `Chap1 绪论(1).pdf`
- `Chap2 道路交通管理概论(1).pdf`
- `Chap3 路口与路段交通管理(1).pdf`
- `Chap4 管理与控制基础(1).pdf`
- `Chap5 Signal Timing for Isolated Intersections(1).pdf`
- `Chap6 Signal Coordination(1).pdf`
- `Chap7 Freeway Management(1).pdf`

These are relevant as engineering background and terminology.

Important retained concepts:

- traffic control can be isolated, coordinated, or system-level;
- control types include fixed-time, actuated and adaptive;
- intersection functional area includes upstream/downstream areas, auxiliary lanes and channelization;
- pocket/storage lanes are part of intersection design;
- signal timing concepts include cycle, phase, yellow, all-red, split, ring/barrier, left-turn phasing;
- coordination concepts include common cycle, split, sequence and offset;
- coordination seeks to reduce travel time, stops and delay along an arterial/network.

The lecture notes support engineering reasoning but should not replace primary research literature for major theoretical claims.

---

## 13. FHWA Signal Timing Manual

Uploaded:

`fhwa_hop_08_024.pdf`

This is a major methodology reference.

Relevant content includes:

- operational and safety analysis;
- capacity and critical-movement analysis;
- intersection, arterial and network performance measures;
- signal design concepts;
- basic signal timing parameters;
- coordination;
- data collection;
- model development;
- field implementation and fine tuning;
- evaluation of signal timing;
- adaptive traffic signal control.

Important methodological lesson:

Models must be understood relative to field conditions.

Signal retiming/model-development work should include:

- consistent standards/conventions;
- staged development;
- QA/QC;
- review of traffic volumes;
- lane geometry;
- existing signal timing;
- model limitations;
- saturated vs undersaturated conditions.

This strongly supports the current thesis principle that a running SUMO model is not automatically a validated real-world model.

---

## 14. MUTCD 11th Edition

Uploaded:

`mutcd11theditionhl.pdf`

Relevant as a technical reference for:

- traffic-control devices;
- lane-use control;
- traffic signal indications;
- yellow change interval;
- red clearance interval;
- permissive/protected turns;
- no-turn-on-red signs;
- engineering study/judgment.

Important limitation:

The MUTCD is a U.S. standard.

Do **not** use it as direct evidence of actual Ethiopian or Addis Ababa field operation.

---

## 15. Addis Ababa local methodological precedents

### Optimal Traffic Signal Timing Allocation for Urban Congested Roundabouts

Uploaded:

`Optimal_Traffic_Signal_Timing_Allocation.pdf`

Addis Ababa MSc thesis by Eyob Tesfamariam (2017).

Relevant precedent:

- field traffic/pedestrian counts;
- spot speed;
- geometry survey;
- saturation-flow calculation;
- HCM signal timing;
- VISSIM/VISTRO;
- delay and queue performance measures.

Use as local methodological precedent, not as direct evidence for Legehar geometry or demand.

### Performance Evaluation of Lebu Mebrat-Hayl Signalized Intersection

Uploaded:

`Performance_evaluation_of_Lebu_Mebrat_Hayl_Signalized_Intersection(2).pdf`

Relevant precedent:

- traffic volume and movement data;
- geometric data;
- lane widths and lane counts;
- speed;
- pedestrian volume;
- SIDRA;
- degree of saturation;
- delay;
- queue;
- LOS.

This is useful local context but lower evidentiary weight than MSc-level / Legehar-specific work.

---

## 16. SimTraffic output file

Uploaded:

`deja.pdf`

The file is a SimTraffic simulation performance report.

It contains metrics such as:

- vehicles entered/exited;
- total delay;
- delay per vehicle;
- stops;
- speed;
- fuel;
- emissions;
- maximum/average/95th queue;
- blocking time.

Until provenance is fully verified, these values should **not** be treated as the current Estifanos–Legehar thesis baseline.

Use it only as an example of simulation-output structure unless linked to a verified scenario.

---

## 17. C-MP paper now identified as highly relevant future literature

The user found and opened:

**“C-MP: A decentralized adaptive-coordinated traffic signal control using the Max Pressure framework.”**

Authors visible in the PDF:

- Tanveer Ahmed
- Hao Liu
- Vikash V. Gayah

Journal:

**Transportation Research Part B**

Year shown:

**2025**

This paper is highly relevant to the later **corridor coordination** stage.

Conceptual role in this thesis:

```
Varaiya canonical Max Pressure
        ↓
validated movement-level MP observer
        ↓
local Legehar MP controller
        ↓
corridor coordination
        ↓
C-MP and related coordinated-MP literature
```

Do not use C-MP to replace Varaiya (2013) as the theoretical basis of canonical Max Pressure.

The paper appears to introduce corridor/platoon coordination while retaining decentralized decision making.

This should be studied later, after the local movement-level observer/controller is valid.

---

## 18. Current interpretation of the thesis direction after the new materials

The new materials reinforce the existing engineering sequence:

**physical geometry correctness**  
→ **fixed/pre-timed signal representation**  
→ **baseline performance**  
→ **simple traffic-responsive/adaptive benchmark**  
→ **movement-level Max Pressure**  
→ **corridor coordination**  
→ **DQN/RL comparison**  
→ **optional constrained LLM**

This is not simply a “Max Pressure experiment.”

It is a staged traffic-engineering study of transition from fixed-time to adaptive and coordinated control.

---

## 19. Source/evidence rule

Priority:

1. current local project files
2. verified current GitHub contents
3. previous project history
4. general knowledge

For real-world Legehar geometry, use:

1. field/site observation
2. current Google Earth imagery
3. current photos/video
4. Legehar-specific studies
5. historical studies
6. OSM
7. imported SUMO geometry

Never fabricate:

- traffic data
- routes
- results
- Git status
- repository contents
- SUMO behavior
- literature findings
- experimental conclusions

If something is unknown, state it explicitly and explain how to verify it.

---

## 20. Research-management rule

**Validity > complexity.**

Do not add technical complexity unless it serves the research question.

The thesis should remain:

- technically defensible;
- reproducible;
- explicit about uncertainty;
- grounded in field/network evidence;
- staged from basic validation toward advanced control.

---

## 21. Backup continuity rule

Store important future ChatGPT project summaries under:

`docs/chat_backups/`

Use dated Markdown files after major milestones.

Do not store:

- passwords;
- authentication tokens;
- account recovery information;
- other secrets.

