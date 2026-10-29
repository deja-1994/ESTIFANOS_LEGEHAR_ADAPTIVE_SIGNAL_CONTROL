# START HERE — SUMO Ghion_T diagnostic route correction

This self-contained folder was created from your **most recently uploaded** files:

- `Estifanos_Legehar_Corridor.net(9).xml`  -> `Estifanos_Legehar_Corridor.net.xml`
- `Thesis_Corridor_Movement_Trial.rou(7).xml` -> `A_ORIGINAL.rou.xml`
- `Thesis_Corridor_Movement_Trial(4).sumocfg` -> `SOURCE_UPLOADED.sumocfg` (archived for reference)
- `Thesis_Corridor_Demand_Trial.netecfg` -> `SOURCE_UPLOADED.netecfg` (archived for reference)

## 1. What was modified

**Only one diagnostic route constraint was changed in the B scenario:**

- Flow: `Ghion_T`, **236.07 veh/hour**
- Old via: `757843852 719482779 151483792#0 -160945735`
- New via: `757843852 719482779 151483792#0`
- No changes to the origin, destination, flow rate, flow interval, other 41 flows, network, lane connections, or TLS phases.
- No changing/deactivating SUMO teleporting, vehicle behaviours or emergency-braking thresholds.

The original `Ghion_T` expanded network path includes:
`151483792#0 -> 160945735 -> -160945735 -> 160945735 -> -43210166#1`.
The candidate excludes the forced reversal and uses:
`151483792#0 -> 160945735 -> -43210166#1`.

**CRITICAL RESEARCH CAUTION:** Whether Ghion_T is a real *through* movement ending at `-43210166#1` is NOT confirmed. Its 236.07 veh/hour rate is from the provisional Figure 4.8 extraction, not a validated 2026 observation. The candidate tests a technical route error, not an authoritative correction of movement classification.

## 2. Quick start on Windows (SUMO 1.27.1)

1. Extract this ZIP to a normal folder, e.g. `Documents\SUMO_GhionT_Test\`. Do not run inside ZIP.
2. Keep all files together and leave the `outputs` folder present.
3. Double-click **`RUN_A_ORIGINAL.bat`**, or in SUMO-GUI choose File > Open Configuration and select `A_ORIGINAL.sumocfg`. Press Play.
4. Double-click **`RUN_B_CANDIDATE.bat`**, or open `B_CANDIDATE.sumocfg` the same way. Press Play.
5. Compare both scenarios' output files under `outputs/`. Logs, statistics, summary and tripinfo are separately named.

Both scenarios use a bounded **0–7200 second** diagnostic horizon and seed **42**. Demand is emitted during **0–3600 s**. Their 7200-second cutoff is intentional: `running` vehicles at cutoff must be reported, not counted as arrived. This differs from your source config, which had no explicit end time.

## 3. Jupyter Notebook option

1. Open `EDIT_AND_TEST_GHION_T.ipynb` in PyCharm Professional or Jupyter (classic/JupyterLab) from this extracted folder.
2. Run cells in order. Step 2 reconstructs B from A using a safe one-flow edit. Step 3 checks static network reachability.
3. To run headless simulations in the notebook change `RUN_TESTS = False` to `True` (requires SUMO installed and discoverable through PATH or SUMO_HOME). Or use the two .bat launchers.
4. Step 5 compares log warning counts and output summaries.
5. Simpler alternative: run `python REBUILD_CANDIDATE_WITH_PYTHON.py` in the same folder.

## 4. Verification performed for this package

- The latest XML network and route file parse as XML.
- There are **42 flows** in both A and B.
- The two route files differ **only in Ghion_T via**.
- Every origin/`via`/destination waypoint pair is reachable on the **directed edge connection graph** in the supplied latest network (A: 42/42; B: 42/42).
- The new network contains lane connection `224859351#0` lane 1 to `1096253618` lane 1; this was already in your uploaded network and was NOT edited.
- `Ghion_T` candidate can connect `151483792#0` -> `160945735` -> `-43210166#1` on the graph.

**NOT verified:** runtime simulations, realistic lane changes/priority, actual turn destinations, TLS field realism, error-free completion, or improvement in teleporting. SUMO executable is absent from the artifact-building environment.

## 5. If warnings persist

- `Ghion_T yield/jam`: inspect `757843852_2`, `719482779`, `151483792#0_0`/`_1`, and `160945735` using NetEdit and SUMO-GUI. The candidate detour removal does not automatically repair yielding.
- `Bole-L`: inspect `283562278#1_3` and `742524930#0_3`; these were NOT changed by the candidate.
- Emergency braking (`Ghion_L` on `534588271#0_1`): inspect insertion gap and preceding vehicles around simulation times 47 and 62 s. No safety blame is established by those warnings alone.
- If a warning disappears, confirm no unexpected movement rerouting or undeclared demand loss before marking it improved.

## 6. Scientific acceptance conditions

For the fixed-time baseline, compare 1-hour origin demand, actual departures/arrivals, queues, delay, waiting time, travel time, throughput, teleports and still-running/still-waiting vehicles. Validate origin-destination semantics before advancing to movement-level Max Pressure. Do not interpret a faster simulation or zero logged warnings as proof of a valid corridor model.
