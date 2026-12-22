E22_15B50 | Do Bherawi vehicles need a second left turn at E12?
Fixed-time field baseline: NOT ACCEPTED. Use warm only as a diagnostic reference.

The measured Bherawi left at Legehar is retained. See observations.csv lines 158 to
161, cells I11 to I14, totalling 720 passages. In warm/Critical.net.xml lines
1104 and 1105 the first left uses signal links 14 and 15. Line 1208 defines the
second left from Stadium-Outgoing to E12 at a priority junction. Field legality
and matched demand for that second turn remain unverified. None of these tests
removes a physical connection or changes a traffic light.

All cases preserve B49 warm's 604 scheduled main Bherawi left turns, 8,624 main trips,
2,115 synthetic pre-period trips and 16,266 scheduled main movement visits. Three
surveys on different dates are combined. Counts are calibration targets. The 34 E12
main exits and 12 warm-up exits are estimated. We do not test deleting all E12 traffic.
Warm uses 14 main Bherawi exits, 16 Mexico and four Ghion-origin via a U-turn.
No_bherawi_e12 transfers the 14 to Mexico-origin vehicles. All_bherawi_e12 assigns
all 34 to Bherawi as a sensitivity extreme. The same policy applies to warm-up trips.
Swap complete suffixes after Stadium-Outgoing with a compatible partner closest
in requested time within the same request quarter or pre-period. Changes.csv lists
both sides of each exchange (-1 and lower are warm-up). Each slot keeps its
origin, requested time and first movement. Counts by movement and request quarter
remain identical. Actual passage quarters and destinations can change.

Results for SUMO 1.27.1, five paired seeds. Main measurement [940,4540), with
940 s synthetic warm-up and 3600 s drainage. Mean Bherawi signal discharges
were 527, 520.4 and 511.2 respectively. Zero second turns from Bherawi is feasible
in the assignment. It did not improve the mean fit. The reference deficit is
116 fewer scheduled, 60 pending-related late and 18 running-related late, offset
by one carry-in passage. Prioritize the first-turn allocation and insertion delay.
Only matched counts or video can substantiate the Bherawi share at E12.

One collision in no_bherawi_e12 seed 25127 at 1789 s reproduced in a separate
run. See replay/changes.txt, warnings.log and collisions.xml. main3575 moved
from lane 3 to 4 on St.Joseph-Incoming at 1788 s, then collided with main2801.
This is the approach to St.Stephen, link 14 towards 4Kilo-outgoing. Neither trip
was reassigned. The urgent lane change is a candidate mechanism. No causal
attribution to E12. The repeat is excluded from the 15 comparative runs.
Inspect local lane changes and queue states before any intervention.

In an extracted copy with Python 3.12, run python verify.py to check saved files.
For a new batch use a separate extraction with sumo 1.27.1 on PATH:
  python run.py
  python audit.py --extract
  python diagnose.py
  python cycles.py
  python audit.py
Run.py refuses existing seed folders. Extraction replaces archived evidence and
tables. Manifest applies to original package. Build.py regenerates the two
alternatives from warm in a copy without alternative directories. To inspect in
SUMO-GUI open warm/SJ8_Research.sumocfg. GUI outputs are separate from evidence.
To replay the warning use the no_bherawi_e12 directory and run
  sumo -c SJ8_Research.sumocfg --seed 25127 --vehroute-output.internal --no-step-log

test.csv and paired.csv show mean and per-seed effects relative to warm.
comparison.csv flags end backlog, discards, collisions, teleports and emergency
events. Cell MAE covers all 192 movement quarters. GEH counts use mean hourly
approach volumes. Six branch proxies remain provisional. Turns.csv matches both
turns by ID. Origins.csv reports pending starts. Lanes.csv shows actual departure
lanes by main origin with delay in seconds. Cycles.csv has 19 full cycles and
one 28 s remainder per seed, from 940 s. Opening/closing stocks count vehicles
on the approach intending that movement, not measured queues. Entries use previous
internal-edge exits or departure. Discharge uses incoming-edge exits. Links.csv
matches both movements on the same route. Its entry and exit counts use their own
timestamps. Same-cycle entry and mean transfer seconds use the upstream release
cohort, including later downstream entries for the transfer mean. No transfer
time is reported for an empty cohort. Green offsets and stage order affect
same-cycle counts. Late-cycle release alone does not demonstrate spillback.
