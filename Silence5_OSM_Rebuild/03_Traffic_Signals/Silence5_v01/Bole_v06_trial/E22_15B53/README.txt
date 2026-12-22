E22_15B53 | Bherawi lane connections | SUMO 1.27.1
Decision: use outer as the leading simulated Bherawi alternative. Retain anchor
as the original computational reference. Field baseline NOT ACCEPTED.
The researcher reported provisional lane mappings. There are no observations of
lane use, intermediate junction flows or same-day corridor OD. None of the
tested layouts establishes the real-world arrangement or safety of a road design.

How to inspect
Open outer/SJ8_Research.sumocfg in SUMO-GUI or outer/Inspect.netecfg in NetEdit.
Use a copy for editing. GUI outputs go in the scenario's outputs directory.
Use Python 3.12 from an extracted folder to run python verify.py for saved results.
Review.ps1 is an optional Windows wrapper. Do not use model as a runnable case.

Cases, with lane 0 on the right of travel
anchor     B52 unchanged. Lane 0 right, 1 through, 2 through/left, 3 left/U-turn.
start      Same network. Only Bherawi through requests start in lane 1.
rebuilt    Original lane map recompiled with the same procedure as the variants.
dedicated  Lane 0 right, 1 through, 2 left, 3 left/U-turn.
outer      Lane 0 right/through, 1 through, 2 left, 3 left/U-turn.
In outer, through 0 to Cherkos 1 and 1 to Cherkos 2 use indices 12 and 13.
Left 2 to Stadium 1 and 3 to Stadium 2 use indices 14 and 15. Original
uncontrolled right and U-turn movements persist. No additional lanes.
The 188 s cycles, original offsets, stage durations, 3 s yellow intervals
and green/yellow assignment by movement were preserved. No new clearance phase.
Dedicated removes one through connection, thus renumbering Legehar left links
to 13 and 14. Its state strings are shortened correspondingly. The obsolete
lane 2 through detector is removed in dedicated and outer. Passage counts use
actual route exit times instead of that detector.

Engineering controls
build.py uses netconvert plain files and replaces only the Legehar local
junction content. The compiler changes internal nodes from eight to two even
when connections are retained. Compare dedicated and outer against rebuilt,
and start against anchor. A direct anchor comparison also includes recompilation.
network.py verifies external lanes and paths, slot IDs, requested times, signal
timings and the generated request matrix for simultaneous protected G conflicts
at Legehar. This check excludes uncontrolled turns. It is not a safety approval.
See connections.csv and network.csv. Do not mix the variant network, signal
indices and additional files across cases.

Main results, five matched seeds
Outer had the smallest Bherawi absolute count error, 31 vehicles summed over
four movements, and the best approach GEH (0.865). The workbook target is 1,299.
The two edited maps both yielded 713.8 left turns against 720. Dedicated lost
through traffic (255.6 against 329). Outer yielded 312.6 through and 217.6 right
against 226. In outer, 7.8 Bherawi requests remained pending at the cutoff,
compared with 175.6 in rebuilt. The lane 2 stopped-through indicator fell from
573.4 to zero seconds. Its disappearance is built into the lane restriction.
The increase in actual discharge is the empirical simulation result.
Outer improved left-turn flow and approach totals in every main matched seed.
Three further seeds compared only outer and rebuilt. Each yielded 713 left turns
in outer versus 547, 537 and 560 respectively in rebuilt. These seeds test
simulation randomness, not field validity. All 31 runs finished without flags.
Bherawi improvements did not resolve corridor calibration. Outer had 15,484.4
in-window passages against 16,266, and 8 of 12 approaches below GEH 5. The mean
hourly movement error rose from 41.248 (rebuilt) to 41.352. St Joseph west
exceeded target by 282.0. East approaches at St Joseph and Legehar remained
435.0 and 415.4 below target. Investigate route and timing consistency before
changing signal durations or introducing adaptive control.

Inputs and measurement
All cases keep 8,555 main routes, 2,115 synthetic warm-up trips, and 16,266
scheduled mapped visits. This is B51 Anchor demand. It is a composite of three
days, using six provisional branch proxies and zero assigned extra side flow.
The window is [940,4540), with a further hour for drainage. All 10,670 IDs
finished in every run. A passage is a mapped incoming-edge exit. Use intervals.csv
for the 192 quarter cells. Movement MAE uses 42 positive movements and cell MAE
all 192 cells. GEH uses five-seed mean approach volumes. performance.csv gives
means. individual.csv and paired.csv give main results and case minus reference.
check_seeds.csv is separate. In results.csv pending_cut is the number waiting
to enter at 09:00. Travel, waiting, departure delay and loss are seconds for
main trips. Teleports were disabled. Flags cover incomplete runs, discards,
collisions, teleports, emergency braking and emergency stops.
lanes.csv counts actual insertions and exits by lane in the hour. heads.csv.gz
inside evidence records the preceding step's front vehicle for each lane and
crossings in the named step. Mixed_s counts lane 2 green seconds with a through
leader and a left-turn vehicle behind. Stopped_s additionally requires leader
speed below 0.1 m/s within the last 10 m. The three extra seeds omit head tables.

Reproduce in a fresh disposable extraction with sumo on PATH
  python network.py
  python run.py
  python audit.py --extract
  python diagnose.py
  python inspect_flow.py --extract
  python check_seeds.py --run
  python audit.py
Run.py uses five concurrent jobs and refuses existing run directories. Extraction
replaces saved evidence and tables. The manifest verifies original files only.
For an optional network rebuild, copy anchor, model, base.csv, mapping.csv,
observations.csv, common.py, audit.py, build.py and network.py into a new folder.
Run python build.py then python network.py with netconvert 1.27.1 on PATH.
Do not run build.py over existing variants. Raw XML is regenerated by run.py.
