E22.15B45 | Fixed-time inspection copies for SUMO 1.27.1
B43 uses the B43 network and demand (identical to B44 current). B44 uses proportional.
Both use the B44 detector file and 7200 s research configuration at seed 16183.
From this extracted folder in PowerShell, substitute B44 for B43 as needed.
  python .\verify.py
  netedit -c .\B43\Inspect.netecfg
  netedit -c .\B43\Mexico_Gotera.netecfg
  sumo-gui -c .\B43\Run.sumocfg
  sumo-gui -c .\B43\Mexico_Gotera.sumocfg
Use Demand mode in NetEdit. The .netcfg copies have identical contents and require explicit -c.
Use Run.sumocfg directly to retain simulation settings. Run writes into each case's outputs
and replaces those outputs on repeat. Copy the case to a new folder for each retained run.
Keep these inspection copies unchanged. Save edits elsewhere. Mexico_Gotera is an isolated
visual check with original departure times and orange vehicles. It omits other traffic.
Use a delay of 50 to 100 ms in SUMO-GUI and press Play. Do not use the isolated
simulation for performance evaluation. Open routes.html offline for all B44 alternatives.

Evidence
rerun.csv and each trips16183.csv come from new full SUMO command-line runs.
Time units are seconds. Arrivals before 3600 use strict inequality. Final counts cover 7200 s.
All reported full edge sequences matched input paths by ID. paths.csv lists assigned paths.
connections.csv gives XML lane pairs for Mexico to Gotera. No assertion of field permission.
verify.py checks package integrity, IDs, edge pairs and the selected subset, without running SUMO.
balance.csv and storage.csv are B43 diagnostics. B43 audit.py lines 66-68 round up separately
for each lane. Illustrative slots are not measured capacity or a SUMO vehicle parameter.
Other root data tables except checksums are inherited from B44. Observations are workbook
extracts. Hourly and comparison tables use the original five seeds. Use current for B43
and proportional for B44. Scheduled turns and trip arrivals differ from hourly passages.
The 113 Joseph west right turns cover all origins. The 147 and 94 are Mexico-only schedules.
The observed 16,266 passages do not identify unique trips. E1 remains unaccepted.
