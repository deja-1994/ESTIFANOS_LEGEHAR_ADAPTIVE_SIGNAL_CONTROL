# ChatGPT Research Continuity Backup
## Legehar downstream audit v02: Windows execution passed; ZIP pending
**Date:** 27 November 2026
**Repository:** https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL
**Branch:** research-continuity/2026-11-26

### 1. User-supplied evidence

The user uploaded a PowerShell transcript excerpt and a PyCharm screenshot. The transcript excerpt is available in the current conversation as an uploaded markdown file. It records the actual Windows commands and outputs.

### 2. v02 script installation and Windows compilation

The user confirmed the v02 script exists in the model folder. The PowerShell command `if (Test-Path $Destination)` returned true and raised `v02 already exists. Do not overwrite it.` The user then continued and copied the script from Downloads over the destination using Copy-Item. This means the existing file was in place, but it was subsequently overwritten by that copy command. The user should preserve the current successfully executed script and not overwrite it again.

Windows SHA-256 checks matched the expected inputs:
- Network `Silence5_FT90_working.net.xml`: `b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f`.
- Routes `Silence5_8506_working.rou.xml`: `45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba`.

`python -m py_compile audit_legehar_routes_downstream_v02.py` completed successfully in the user's Windows environment.

### 3. v02 audit execution: PASSED as a static script execution

The user executed `audit_legehar_routes_downstream_v02.py`. Console output:
- Network edge elements: 172.
- External edges: 60.
- All connection records: 393.
- External-to-external lane connections: 185.
- Legehar incoming edges: 4.
- Legehar outgoing edges: 4.
- Legehar lane-level movement connections: 23.
- Legehar movement groups: 15.
- Vehicle route elements: 8,506.
- Flow elements (not expanded): 0.
- Unresolved vehicle routes: 0.
- Legehar transition occurrences: 4,174.
- Unique vehicle IDs with at least one Legehar transition: 4,174.
- Vehicles with multiple Legehar transitions: 0.
- Movement groups with route demand: 15.
- Unmapped Legehar movement pairs: 0.
- Unmapped downstream route pairs: 0.
- Downstream lane-path records: 29.
- Route downstream outcome groups: 23.

The script reported no signal, network or route input file was modified.

Output directory created:
`Silence5_OSM_Rebuild/03_Traffic_Signals/Silence5_FT90_Visual_Editor_v01/01_Audit_Outputs/Legehar_RouteDownstream_v02`.

Seven output files listed by PowerShell:
1. `Audit_Summary_v02.txt`.
2. `Legehar_Downstream_Lane_Path_Trace_v02.csv`.
3. `Legehar_Movement_Route_Coverage_v02.csv`.
4. `Legehar_Route_Downstream_Outcomes_v02.csv`.
5. `Legehar_Unmapped_Downstream_Pairs_v02.csv`.
6. `Legehar_Unmapped_Movement_Pairs_v02.csv`.
7. `Legehar_Vehicle_Traversal_Audit_v02.csv`.

Interpretation: 4,174 route transition occurrences and 4,174 distinct vehicle IDs agree in this route dataset; no vehicle in the route definitions has more than one Legehar transition. This is route-file evidence, not observed traffic or dynamic SUMO queue evidence. Route-derived movement assignments remain simulated/defined route intentions.

### 4. ZIP status

The ZIP archive has NOT yet been created. The latest transcript ends after `Get-ChildItem $Output`, which lists the seven files inside the output directory. It contains no successful `Compress-Archive` command. The earlier compression attempt failed before the v02 output directory existed. Now that the directory exists, compression can be run.

Recommended next command, while the current PowerShell transcript is still active:

```powershell
$Zip = Join-Path (Split-Path $Output -Parent) 'Legehar_RouteDownstream_v02.zip'
if (Test-Path $Zip) { throw "ZIP already exists; preserve it: $Zip" }
Compress-Archive -Path (Join-Path $Output '*') -DestinationPath $Zip -CompressionLevel Optimal
if (!(Test-Path $Zip)) { throw 'ZIP creation could not be verified.' }
Get-Item $Zip | Select-Object FullName, Length, LastWriteTime
```

Then stop the transcript only after ZIP verification:
`Stop-Transcript`.

### 5. Research integrity and next steps

The script execution and output-directory creation are verified by the user's console output. The actual seven CSV/TXT output contents have not yet been uploaded for independent inspection. Do not claim the downstream path assignments or TLS links 9–11 have been fully validated solely from summary counts.

Next:
1. Create and verify the ZIP.
2. Upload the ZIP for inspection of all seven outputs.
3. Check lane path records and route-conditioned downstream outcomes, especially St.Joseph and TLS link indices 9–11.
4. Check whether route-edge sequences can be assigned unambiguously to lane-level connections and whether the current path-tracing logic handles branching and lane ambiguity appropriately.
5. Only then proceed to dynamic SUMO vehicle-state queue reconciliation and the passive movement-level Max Pressure observer.

No Max Pressure controller, DQN or LLM controller has been implemented.