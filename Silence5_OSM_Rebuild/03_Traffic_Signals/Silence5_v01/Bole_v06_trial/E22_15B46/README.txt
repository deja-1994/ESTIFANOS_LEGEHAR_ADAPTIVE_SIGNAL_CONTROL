E22.15B46 | Composite 08:00 to 09:00 demand, Silence5
Run python verify.py in this extracted folder. Read comparison.csv, approaches.csv, schedule.csv and paired.csv.
Methodology_dates_v03.docx is a limited revision of the supplied proposal (survey dates and evaluation period only).
The researcher confirmed 3, 4 and 5 February 2026, respectively. Both stored D2 versions are preserved in observations.csv.
No original workbook was edited. 192 counts agree across both versions. No original recording logs independently verify dates.
One morning per site confounds site with day. No between-day variance, observed OD matrix or simultaneous flow is inferred.
The 16,266 total is a composite of passages. The 8,506 unique model trips are an assumption retained across cases.

current and proportional are B44 references. The other cases start from current and use the union of four B44 path sets.
reconcile.py uses greedy one-trip exchanges, constrained by origin, first mapped turn and U-turn sequence.
Each retains ID, requested time and at least one scheduled passage per positive movement.
Weights for squared hourly scheduled deviations are 1/max(observed,1) for reconciled and 1 for sensitivity.
These are exploratory choices, not estimated measurement precision. A local solution is not a global optimum.
No initial traffic, extra side demand or date scaling is introduced. Time profiles are evaluated after assignment.
Simultaneous field conditions, queues and travel times remain unvalidated. E1 is not accepted as a field baseline.
Changes to trip lengths and destinations preclude attributing performance differences to signal control.

Reproduce in a fresh disposable extraction with Python 3.10+, SUMO 1.27.1 on PATH.
Optional python reconcile.py (NumPy) rebuilds the two estimates and schedule. Then python run.py and python analyse.py.
run.py creates runs once. analyse.py replaces derived CSVs. Run without -O. Seeds are in run.py.
The original run folders are omitted for size. Evidence contains compact statistics and warning logs.
Research/SJ8_Research.sumocfg alone runs current with its default seed. run.py supplies each route file and seed.
movements.csv is the inherited B44 mapping. Only incoming, outgoing, labels and observed counts are used.
hourly.csv uses exits from mapped incoming edges in [0,3600). Movement MAE covers 42 mapped movements.
bin_MAE covers 48 approach quarters per seed. under5 uses GEH of five-seed mean approach counts.
paired.csv gives exploratory paired t intervals against current. Seeds assess simulation variability only.
The same field observations inform fitting and scoring. No independent field validation.
