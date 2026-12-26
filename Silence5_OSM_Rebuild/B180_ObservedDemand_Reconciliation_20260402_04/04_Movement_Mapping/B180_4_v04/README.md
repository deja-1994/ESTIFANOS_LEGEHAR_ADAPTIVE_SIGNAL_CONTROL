# Estifanos–Legehar  ·  B180.4 movement counts

**26 December 2026  |  v04  |  Fixed-time baseline under review**

The B179 vehicle-route output now supplies all four comparison intervals. Keep B179 intact. Defer B181 demand changes and B182 baseline acceptance while checking warm-up, run statistics and the most consequential field-to-model differences.

[Engineering report](B180_4_Results_v04.pdf) · [168 comparisons](results/comparison_168.csv) · [Approach balance](results/balance_approaches_hourly.csv) · [Vehicle balance](results/vehicle_balance.csv) · [Run checks](results/verified_run.json)

## What the counts establish

| Site | Survey date in 2026 | Observed passages | Simulated passages | Simulated − observed |
|---|---|---:|---:|---:|
| Estifanos / St.Stephen | 2 April | 5,573 | 5,713 | +140 |
| St. Joseph | 3 April | 5,480 | 5,326 | −154 |
| Legehar | 4 April | 5,213 | 5,098 | −115 |
| Combined | Three dates | 16,266 | 16,137 | −129 |

The three surveys cover 08:00–09:00 on different days. Their sum is an arithmetic comparison across the three sites. It cannot establish simultaneous network demand. The simulated hour contains 9,122 distinct passing IDs. One vehicle can pass more than one intersection or revisit a site. All 11,084 scheduled IDs have a recorded departure and an arrival in the complete output.

At Estifanos, the workbook identifies Stadium from the west. The processed CSV changed the compass label to north. Restoring the workbook header, exact movement and time matches and the St.Joseph-Incoming mapping recovers 2,071 observations. The four observed-to-simulated comparisons are 405 to 484, 516 to 538, 546 to 466 and 604 to 456. The original source counts remain intact.

The largest hourly approach discrepancy occurs at St. Joseph from Estifanos. A count of 2,339 assigned route occurrences plus 104 early-cohort contributions minus 101 late passages gives 2,342, compared with 2,542 observed. The upstream right-turn split from St.Stephen-Incoming to E4 contributes −106. The direct movements use St.Stephen-incoming, with a lowercase i. Check the field count location and assignment before considering a change. The shift across the hour boundaries is a timing decomposition. It cannot isolate the causal effect of the signal plan or establish a demand error.

## Data and definitions

- The archived B93 clock and movement definitions were checked against B179. The field hour uses [940, 4540) seconds. The four intervals start at 940, 1840, 2740 and 3640 s. Count the exit of the first edge of the ordered pair at its recorded route position. A passage at 4540 s falls in clearance. B93 simulation results are excluded.
- The 42 mapped pairs comprise 23 signal-controlled connections at the pair level, 13 uncontrolled pairs and six upstream branch proxies. The comparison includes 14,173 direct counts and 1,964 proxy counts. The six unmapped movement categories have 24 recorded zero observations. Leave their simulated values unverified. The field location of each branch count still needs confirmation.
- Results use the original B179 clean run with SUMO GUI 1.27.1, seed 76002, 0.5 s steps and a configured end of 7200 s. The output header, route sequence of every ID and 40 reported historical counts agree. Agreement with historical counts checks transcription and clock handling. It does not independently authenticate the source model bytes or validate the model.
- The last departure was at 4,663.0 s and the last arrival at 4,890.5 s. At the evaluation cutoff, 448 trips were open and 13 scheduled IDs still had to depart. All subsequently finished. A raw difference from the scheduled timestamp can include clock rounding. It is not a count of insertion failures.
- Before accepting B180.5, inspect the same run's final summary, statistics, warnings and trip records for insertion, teleports and consistency. Evaluate whether the first 940 s represent conditions before the survey. This single run does not demonstrate initialization stability. The earlier collision audit belongs to a different run.

## File guide

| Location | Meaning |
|---|---|
| [B179/sources.json](B179/sources.json) | Original and shareable SHA-256 digests for the network, demand, configuration and recorded routes. Original Windows paths in the configuration and vehroute header became relative paths. The network editor metadata comment was removed. The demand bytes are unchanged. |
| [audit/workbook_192.csv](audit/workbook_192.csv) | All source cells, exact headers, processed directions and approach mapping. The original field workbook remains with the researcher. |
| [audit/movement_map.csv](audit/movement_map.csv) and [targets](audit/targets_168.csv) | Case-sensitive pairs, methods, lane connections, signal indices and observed targets from the preceding source audit. The other audit tables include earlier time bins for checking only. |
| [results/events.csv](results/events.csv) | 20,146 mapped events over the whole run. Select included = 1 for the hour. Route positions start at zero. |
| [Movement breakdown](results/balance_comparison_168.csv) and [hourly movements](results/balance_movements_hourly.csv) | The balance tables show entry into and exit from a time window for both scheduled and actual departures. The assigned count plus carried_in minus carried_out equals simulated. |
| [Site intervals](results/balance_sites_15min.csv) and [approach intervals](results/balance_approaches_15min.csv) | Observed, simulated, signed differences, proxy and direct components, and boundary counts. |
| [Errors](results/error_summary.csv) and [historical comparison](results/legacy_check.csv) | Mean absolute and root mean square errors at each level, and the checks using the handoff's original clock. |
| [Late departures](results/late_departures.csv) | All 13 IDs scheduled before the cutoff that departed at or after 4540 s. |
| local_evidence.json and snapshot.sha256 | Added only when the publication helper prepares the local snapshot. The JSON shows available supplemental digests, selected statistics, last summary row and trip-record checks where supplied. Missing fields indicate missing evidence. Independently check that these local files belong to the same run. |

## Reproduce the calculation

Use Python 3.10 or later, standard library only. In this folder, run the following command in PowerShell for an independent reproduction. The output directory must be new.

```powershell
python -B .\verify_v04.py --out .\recheck_v04
```

The verifier compares the original or shared source hashes, checks B179 pairs and scheduled route sequences, recounts the exits in seconds and integer half-second ticks, verifies the historical comparisons and reconciles every interval. Expect 168 evaluated rows, zero second-count mismatches and 16,137 passages. The CSV results agree for both input sets. The source hash in each output JSON identifies the particular copy used. To reproduce from the originals, supply the preserved B179 folder through the optional --b179 argument.

This is a read-only analysis of existing output. Do not launch the bundled configuration in this folder. It references recorded output paths and may lack local detector files. No SUMO rerun is required.

## Evidence

The researcher supplied ESTIFANOS-LEGEHAR.xls, the processed count tables, B179 files and the handoff. The archived [project methods and targets](https://github.com/deja-1994/ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL/blob/1cc0ca3afedbfa51015c8d3fd6065b98b340364a/Silence5_OSM_Rebuild/03_Traffic_Signals/Silence5_v01/Bole_v06_trial/B93_Stadium65.zip) document the comparison clock and the original calibration targets. The B179 restricted network and recorded vehicle routes govern the calculation in v04. The [SUMO vehicle route output documentation](https://sumo.dlr.de/docs/Simulation/Output/VehRoutes.html) describes the exit-time field.

