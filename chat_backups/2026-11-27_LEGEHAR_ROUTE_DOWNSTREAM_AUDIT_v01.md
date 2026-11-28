# ChatGPT Research Continuity Backup
## Legehar route coverage and downstream-link audit
**Date:** 27 November 2026  
**Project:** Transition from Fixed-Time to Adaptive Traffic Signal Control: A Coordination Framework for the Estifanos–Legehar Corridor, Addis Ababa, Ethiopia  
**Repository:** https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL  
**Continuity branch:** research-continuity/2026-11-26

### 1. Current model and input identity

The work continued against the Silence5 FT90 visual-editor candidate in:

Silence5_OSM_Rebuild/03_Traffic_Signals/Silence5_FT90_Visual_Editor_v01

Exact inputs checked by the user's Windows PowerShell execution:

- Network: Silence5_FT90_working.net.xml
- Network SHA-256: b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f
- Routes: Silence5_8506_working.rou.xml
- Route SHA-256: 45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba

Both hashes matched the audit script's expected values. The script reported that source files were not modified.

### 2. User's PowerShell execution

The user ran audit_legehar_routes_downstream_v01.py from:

Silence5_OSM_Rebuild/03_Traffic_Signals/Silence5_FT90_Visual_Editor_v01

Output folder:

01_Audit_Outputs/Legehar_RouteDownstream_v01

Console results:

- Incoming edges: 4
- Outgoing edges: 4
- Lane connections: 23
- Controlled connections: 16
- Uncontrolled connections: 7
- Route vehicles: 8,506
- Unresolved vehicle routes: 0
- Movement groups: 15
- Movement groups with route demand: 15
- Unmapped route movement pairs: 0

The user uploaded and the assistant inspected:
- Audit_Summary.txt
- Legehar_Movement_Route_Coverage.csv
- Legehar_Downstream_Links.csv

### 3. Route-derived movement counts

The movement CSV contains 15 movement groups. The sum of the movement-level route_vehicle_count values is 4,174. This is a sum across movement groups and is not yet proven to be a globally unique vehicle count across Legehar. Cross-group vehicle-ID uniqueness and repeated intersection traversals remain to be audited.

Approach movement assignments:

| Incoming approach | Movement assignments | Share of 4,174 assignments |
|---|---:|---:|
| Bherawi | 1,299 | 31.12% |
| Cherkos | 749 | 17.94% |
| Mexico | 1,260 | 30.19% |
| Stadium | 866 | 20.75% |
| Total | 4,174 | 100.00% |

Within-approach route-derived movement proportions:

| Incoming approach | Straight | Left | Right | U-turn |
|---|---:|---:|---:|---:|
| Bherawi | 25.33% | 55.43% | 17.40% | 1.85% |
| Cherkos | 71.03% | 22.16% | 4.27% | 2.54% |
| Mexico | 75.63% | 16.19% | 5.48% | 2.70% |
| Stadium | 51.27% | 42.61% | 0.00% | 6.12% |

These are simulated route-derived movement proportions from the selected route file, not field-observed turning proportions. The direction labels come from SUMO connection dir attributes. They do not prove that a U-turn or uncontrolled right turn is physically/legal at the real intersection.

### 4. Corrected downstream interpretation from the network XML

The v01 downstream CSV was inspected against the exact network XML. Its one-level look-ahead is insufficient for corridor analysis.

Legehar outgoing links:

- Bherawi-Outgoing: three lanes, each 33.37 m; three lane connections to E11. E11 has three lanes, each 142.83 m, and no further external-edge connection in this network.
- Cherkos-Outgoing: three lanes, each 113.62 m; no outgoing external-edge connection is represented.
- Mexico-Outgoing: three lanes, each 273.97 m; no outgoing external-edge connection is represented.
- Stadium-Outgoing: three lanes, each 94.77 m. It connects straight to 1176305611#0 on all three lanes and also has a left branch from lane 2 to E12 lane 1.
- 1176305611#0: three lanes, each 84.89 m. It connects straight to Legehar-Incoming on lanes 0, 1 and 2, and has a left branch to -163598660#1.
- Legehar-Incoming: three lanes, each 400.33 m. Its straight connections to St.Joseph-Outgoing lanes 0, 1 and 2 are controlled by TLS St.Joseph, link indices 9, 10 and 11 respectively.
- E12 has two lanes, each 255.05 m, and no further external-edge connection is represented.

Therefore, the main straight continuation from Legehar's Stadium-Outgoing approach reaches the next controlled junction, St. Joseph, through the sequence:
Stadium-Outgoing → 1176305611#0 → Legehar-Incoming → St.Joseph-Outgoing.

This is direct evidence of a movement-specific Legehar-to-St.Joseph corridor connection in the current Silence5 network.

The v01 CSV's blank downstream_TLS for 1176305611#0 does not mean there is no downstream signal. The v01 script checks only one further connection level and misses the St.Joseph-controlled connection after Legehar-Incoming.

The v01 route_destination_vehicles column counts vehicles by global final route edge. It is not conditioned on the particular Legehar outgoing path. Do not treat those values as Legehar-specific flow counts.

The repeated rows for Bherawi-Outgoing and Stadium-Outgoing are lane-level connection records, not distinct downstream road links.

The terms "terminal" and "no continuation" refer only to the network representation. They do not prove physical road termination in the real world. Downstream queue treatment must not be assumed to be zero solely because a link is terminal in the current SUMO network.

### 5. Research status and interpretation

PASS:
- Input hash checks.
- Static Legehar approach identification.
- 23 lane-level connection extraction.
- 16 controlled and 7 uncontrolled connection classification.
- All 15 movement groups have route demand.
- No unresolved vehicle routes in the v01 audit.
- No unmapped Legehar route movement pairs in the v01 audit.

OPEN:
- Global unique vehicle count across Legehar movement groups.
- Whether any route traverses Legehar more than once.
- Route-conditioned downstream path counts.
- Full downstream graph trace to the next controlled TLS or terminal network boundary.
- St.Joseph TLS phase and legal-stage validation for link indices 9, 10 and 11.
- Dynamic queue observation and vehicle-ID reconciliation.
- Terminal-link queue/storage treatment.
- Physical/legal verification of uncontrolled right turns and U-turns.

No controller was developed or run. The Max Pressure observer remains the priority. Do not start DQN or LLM implementation.

### 6. Next technical task

Create a versioned read-only audit v02 that:
1. Rechecks the exact network and route hashes.
2. Deduplicates movement connection records at edge and lane levels appropriately.
3. Traces every Legehar outgoing lane path through successive external edges until the first downstream TLS, terminal network edge, loop, or configured depth limit.
4. Identifies the St.Joseph TLS connection and link indices on the Stadium-to-St.Joseph path.
5. Calculates route-conditioned counts for each movement and downstream path.
6. Reports globally unique vehicle IDs that pass Legehar, multiple Legehar traversals per vehicle, and movement-transition occurrences separately.
7. Does not treat global route destination counts as Legehar-specific.
8. Preserves v01 and writes outputs into a new v02 folder.

After v02, validate St.Joseph links 9–11 against its loaded phase program and then plan the read-only movement-level queue observer. No signal logic or source network edits are authorised by this audit.

### 7. Saving future Windows PowerShell sessions

The PowerShell transcript captures terminal commands and output from the moment Start-Transcript is invoked. It does not capture the ChatGPT conversation or recover commands entered before it was started.

Recommended session start:

$ProjectRoot = "C:\Users\Administrator\PyCharmMiscProject\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL"
$TranscriptDir = Join-Path $ProjectRoot "00_Project_Management\PowerShell_Transcripts"
New-Item -ItemType Directory -Force -Path $TranscriptDir | Out-Null
$TranscriptPath = Join-Path $TranscriptDir ("TrafficSignalResearch_{0}.txt" -f (Get-Date -Format "yyyyMMdd_HHmmss"))
Start-Transcript -Path $TranscriptPath -NoClobber

At the end of the session:

Stop-Transcript

Keep the ChatGPT continuity record, PowerShell transcript, input files, audit CSVs, and scripts as separate evidence artifacts. Do not overwrite prior versions.


### 8. Follow-up script prepared after this checkpoint

A versioned read-only script, audit_legehar_routes_downstream_v02.py, was generated in the ChatGPT session and Python syntax compilation passed. It has NOT yet been run against the user's Windows files.

The script:
- Verifies the same exact network and route SHA-256 values before processing.
- Traces lane-level downstream paths through successive external edges until the first downstream TLS, network-terminal lane, loop, or depth limit.
- Distinguishes route transition occurrences from unique vehicle IDs.
- Reports vehicles with multiple Legehar transitions.
- Calculates route-derived within-approach proportions using transition occurrences.
- Computes route-conditioned downstream outcomes instead of using global final-edge destination counts.
- Exports separate movement coverage, downstream lane paths, route downstream outcomes, vehicle traversal audit, and unmapped-pair reports.
- Preserves the v01 output folder and refuses to overwrite a pre-existing v02 output folder.
- Does not modify the network or route input files.

Expected local placement: alongside Silence5_FT90_working.net.xml and Silence5_8506_working.rou.xml in the active visual-editor folder.

Expected output: 01_Audit_Outputs/Legehar_RouteDownstream_v02.

Only syntax compilation has been verified. Windows execution and all resulting counts remain NOT RUN pending the user's execution and uploaded outputs.
