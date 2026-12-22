B52 | Passage accounting and Bherawi lane use
Decision: fixed-time field baseline NOT ACCEPTED. Passive diagnostic only.

Does the network represent 16,266?
The workbook pools 16,266 movement counts from three survey dates. No field ID
matching or unsignalized junction counts are available. All 192 cells are retained.
B51 Anchor imposes a total of 16,266 mapped visits on 8,555 complete main routes.
3,586 trips have one visit, 2,288 have two, 2,620 have three and 61 have four,
including revisits. This represents the aggregate only. Of 42 positive movement
totals, 20 are scheduled exactly, 12 exceed targets by 671 in total and 10 are
short by 671. The six remaining rows are zero. See schedule.csv. Six mapped
movements use branch proxies. No assumption of actual zero side flow is justified.

Five new SUMO 1.27.1 runs reproduce the B51 Anchor results and every interval.
Each includes 2,115 synthetic pre-period trips. All 10,670 IDs completed by
8,140 s. The hour [940,4540) contains 19 complete 188 s cycles and 28 s.
Mean 7,875 main and 404.2 pre-period IDs make at least one mapped passage in it.
Main trips contribute 14,387.6 in-window visits. Late visits comprise 872 on
vehicles not yet inserted and 1,006.4 already in the network at cutoff. A trip
can have multiple late visits. Pre-period traffic contributes 693.6 visits.
Net mean = 16,266 - 872 - 1,006.4 + 693.6 = 15,081.2. This is 92.72% of
the survey total, not a validation score. All totals are simulated or calculated.

Bherawi left at Legehar
The 720 main requests produce 574.6 mean in-hour crossings including carry-in.
The signal gives indices 14 and 15 green together for 51 s per complete cycle.
FCD positions at step t-1 describe the lane immediately before transition t.
Signal class comes from the fixed plan at t, offset zero. Crossings use actual
incoming-edge exit times. In lanes.csv, insertion and crossing are separate
events and can occur on different lanes or in different hours. Lane 2 averages
164 left crossings, lane 3 averages 410.6 including 5.4 on yellow. No left
crossings on red. No changing demand, timing or driver parameters in B52.

Of 969 green seconds per lane, lane 2 has a through vehicle in front with
at least one left-turner behind for 603.4 s. In 536 s the through vehicle is
stopped within 10 m of the line. In 503.2 of those seconds a left request is
also pending off-network. These are overlapping indicators, not additive losses.
Green seconds with no crossing include ordinary headways and start-up time.
The front-of-lane pattern supports a shared-lane obstruction hypothesis.
It does not identify how many extra turns could be served.
No stopped vehicle was detected in the first 12 m of either corresponding
Stadium-Outgoing receiving lane during these green samples. This limited proxy
does not exclude intermittent blocking, internal junction conflicts or spillback
elsewhere. The 10 m, 12 m and speed below 0.1 m/s thresholds are analyst choices.
Next isolate through-vehicle lane changes into lane 2 under identical demand
and timing. Do not assume the field lane rules or increase green from this alone.

Reproduction
From the extracted folder using Python 3.12 run python verify.py for the saved
evidence. To regenerate lane tables run python inspect_flow.py. In a disposable
copy with sumo 1.27.1 on PATH, use the following sequence for full reproduction:
  python run.py
  python audit.py --extract
  python inspect_flow.py --extract
  python audit.py
Raw SUMO files are written to runs. Existing seed folders are protected.
Extraction replaces evidence and tables. Original manifest applies before
regeneration. Run.py adds passive FCD output and internal edge timestamps.
For GUI use anchor/SJ8_Research.sumocfg. The model folder contains templates.
account.csv reports ID and passage accounting by seed. steps.csv gives left green,
yellow and red snapshots for lanes 2 and 3. first_index is zero-based in mapping.csv
and -1 means empty. Codes 36, 38, 39 are U-turn, through and left. green.csv
contains mean per-run seconds and crossings. Evidence includes compressed
positions, trip times, warnings and checkpoints. Aggregated fields are in
comparison.csv, results.csv, approaches.csv and intervals.csv. Time units are
seconds and distance units metres. Movement MAE uses 42 mapped movements.
