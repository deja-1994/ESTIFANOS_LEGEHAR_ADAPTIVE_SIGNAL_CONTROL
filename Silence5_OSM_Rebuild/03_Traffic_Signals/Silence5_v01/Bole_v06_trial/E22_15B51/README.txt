E22_15B51 | Bherawi demand and Bole entry diagnostics
Decision: fixed-time field baseline NOT ACCEPTED.

Evidence boundary
The researcher has no field visit and no workbook counts at unsignalized junctions.
All intermediate side-road volumes, turn legality in the field and linked OD shares
remain unknown. The workbook records 167, 209, 160 and 184 left turns from Bherawi
at signalized Legehar, not the next turn. See observations.csv I11 to I14. Three
mornings on different dates form a composite. Six model branch proxies are retained
to represent surveyed approaches. No separate field counts are inferred for them.
The network is unchanged. All four tests assume zero additional intermediate
exchange at +/-E12, 163598660#0 and its paired exit, and +/-51001223. Zero is a
sensitivity assumption. It does not imply road closure or measured absence.
The separate incident directory contains the historical B50 scenario only.

Design
The 188 s signal plans, offsets and insertion rules except entry's E1 lane choices
are unchanged. Weighted projection reconciles hourly movement counts under four
section equalities. Weights are 1/observed for positive adjustable movements.
Zeros and three internal U-turn counts stay fixed. Integer rounding uses adjacent
integers with a linear optimization preserving the equalities. No constraint fixes
the vehicle population. The implied trip count follows from the eight origins.
Closed constrains total scheduled passages to 16,266. Anchor adds exact targets
for every Bherawi movement. Entry duplicates anchor routes, IDs and times while
assigning E1 lanes by intended turn (right 0, through 0/1, left 2/3 alternately).
Free keeps Bherawi targets and releases the 16,266 total. No unobserved side traffic
is added to force agreement. See build.py for indices, turn ordering and path choices.
Observed quarter profiles assign requested first-movement departures, an assumption.
Demand uses RNG 4801 and a B48-style lane-compatible pairing. Synthetic initial
traffic samples 2,115 main paths systematically, shuffles them with seed 4901 and
spaces their requests evenly over 940 s. This differs from the B49 warm schedule.
Only anchor versus entry isolates E1 lane choice. Do not attribute between-case
differences to a controller. Changing route allocations alters origin shares and OD.
Fitting and checking use the same surveys. Seeds vary SUMO randomness only.

Findings from 20 SUMO 1.27.1 runs
All cleared by 8140 s with no flagged operational events. Closed has smallest
quarter-cell error among these four but schedules only 596 Bherawi left turns.
Use anchor to study that movement. It matches all 16 Bherawi request cells.
The mean passage identity for its left turns is 720 + 6.8 carry - 133.6 pending
- 18.6 running = 574.6. The largest quarter deficit is 63.6 in 08:15 to 08:30.
By the ends of cycles 5, 10, 15 and 19 the mean pending left-turn requests are
0, 55.8, 83.4 and 135.2. Pending requests are off-network, not field queues.
Entry increases E1 mean insertion delay from 190.36 to 236.22 s and is not recommended.
Anchor shifts error to other movements including Mexico through (716 scheduled
against 953 observed). Free schedules 16,251 passages, 15 below the composite.
The next diagnostic should test the Bherawi approach's lane-specific blocking
and discharge during green against pending demand before any control changes.

B50 replay, excluded from B51 totals
The historical no_bherawi_e12 case, seed 25127, was replayed through 1800 s.
See incident/states.csv, lane_events.txt and record.xml. At 1788 s main3575
changed urgently from lane 3 to 4 approaching St.Stephen. At 1789 s the signal
index 14 was yellow. The leader slowed from 5.1454 to 0.5733 m/s. The recorded
longitudinal clearance was 236.829 - 229.355 - 5 = 2.474 m. The 2.5 m minimum gap
was violated by 0.026 m, consistent with SUMO's rounded -0.03 m warning. Retain
one flagged simulated collision. These positions do not show physical overlap.
No causal attribution to E12 or to the signal is established.

Reproducibility
Use Python 3.12. In the extracted folder run python verify.py to check the original
manifest and saved trip evidence. For a fresh run in a disposable extraction with
sumo 1.27.1 on PATH, run in order:
  python run.py
  python audit.py --extract
  python diagnose.py
  python focus.py
  python audit.py
Run.py refuses existing seed folders. Extraction replaces archived evidence and
derived results. Original hashes apply only before regeneration. Open a case's
SJ8_Research.sumocfg in SUMO-GUI. The model directory contains templates only.
For an optional demand rebuild, copy model, common.py, build.py, observations.csv
and mapping.csv into an empty directory. Use NumPy 2.3.5 and SciPy 1.17.0 and run
python build.py. Use archived XML to avoid solver-dependent rounding differences.
For the historical replay only run python replay.py with SUMO_HOME pointing to
a SUMO distribution with tools/traci. It rewrites incident/states.csv and outputs.

Tables
focus.csv summarizes main demand, mean results and flags. E1.csv compares matched
seeds. quarters.csv separates requested and actual Bherawi counts. Cycles cover
19 full cycles plus 28 s. The measurement window is [940,4540), followed by
3600 s drainage. A crossing is an incoming-edge exit for a mapped movement.
results.csv includes cumulative insertion and arrival at cutoff, separate waiting,
departure delay, duration and loss means in seconds for main trips. Pending and
running are distinct. Cell MAE covers 192 movement quarters including zero rows.
Movement MAE uses 42 mapped hourly movements. Approach GEH uses seed means.
Flags cover end backlog, discards, collisions, teleports and emergency events.
Teleports are disabled. The evidence directory includes ordered edge exit times
and entries, ID-level records, warnings, statistics and summary checkpoints.
