E22_15B55 | Continuous journeys and corridor count reconciliation
SUMO 1.27.1 | Python 3.12 | fixed-time baseline NOT ACCEPTED for field validation
Keep outer as the computational reference. New schedules are sensitivity tests.
The five outer results reproduced B54 exactly. No controller or geometry edits.

Review
Run python verify.py in the extracted directory. The verifier checks SHA-256,
route counts, fixed inputs, warm-up, passage accounting, complete trips and
summary tables. It does not rerun the optimizer or SUMO. Optional Windows
Review.ps1 prints the key tables. Open outer/SJ8_Research.sumocfg in SUMO-GUI
or outer/Inspect.netecfg in NetEdit. Keep GUI edits in a separate copy.

Evidence and assumptions
observations.csv and mapping.csv are inherited from E22_15B54. The three sites
were surveyed on 3, 4 and 5 February 2026. The composite hour is synthetic.
No observed vehicle identities, E12 flows, warm-up measurements or lane-use
survey are inferred. Six movements use provisional branch proxies.
All scenarios have 16266 scheduled main passages, the same 2115 synthetic
pre-period journeys, signals, network, lane rules and five matched seeds.
Count each mapped incoming edge exit in [940,4540). Drain until second 8140.
A unique passing ID can come from either cohort. Late passages and waiting
vehicles have different units. Teleportation disabled. Warnings logs empty.
Whole-trip time means refer to main journeys. Movement MAE averages 42 mapped
movements. Cell MAE uses 192 quarter-hour cells including structural zeros.
GEH uses five-seed mean approach flows. Paired intervals use 4 df and reflect
seed variation only. Different route mixes limit causal interpretation.

Static reconstruction
Read static.csv with catalogue.csv and allocation.csv. Each integer variable
counts a complete route. The only fixed aggregate is the passage total.
outer retains the B54 file. closed optimizes frequencies of the original 61
paths. partial and open admit six additional one-passage paths from -E12 to
Legehar or from Legehar to E12. They use actual existing connections, without
adding a Bherawi turn requirement. partial has a researcher-defined combined
cap of 371, approximately half the sum of the absolute western discrepancies.
open and balanced have no binding E12 cap. For closed, partial and open,
minimize total absolute movement error, then worst relative movement error,
then total absolute change in path frequencies from outer. balanced first
minimizes worst relative error, then total error, then extra route volume,
then path changes. All zero targets stay zero. Optima may be non-unique.
Closed drops the Stadium East U-turn from 53 observed to zero scheduled.
Partial schedules one. Neither is an acceptable movement reconstruction.
Old path departure times are resampled by interpolating their empirical
quantiles. New paths use equally spaced synthetic departures. Warm-up has no
new E12 demand. Different timing and unmeasured flows limit interpretation.

Why 604 is a lower bound for the 67 paths
links.csv reports static identities. Movement indices are in allocation.csv.
Every candidate has equal feeder and receiving counts on each of the two
eastern links, verified per path by links.py. Survey receiving counts exceed
their feeder sums by 466 and 137. Adding both equations cancels indices 0
and 24. All remaining coefficients have absolute value at most one. Therefore
the sum of absolute movement adjustments must be at least 603. It must be
even because both totals are 16266. The open schedule attains 604.
This is conditional on the mapping and route set. Survey days, changing
queues, unmodelled access and interval boundaries can all affect these gaps.
They do not measure missing vehicles or prove a particular side-road flow.

Decision
Balanced reduces movement MAE in every pair but loses 337.4 hourly passages
on average vs outer. 256.8 of 360 planned -E12 entries have yet to insert
at the cut. The two large remaining approach gaps are Saint Joseph from
Estifanos and Legehar from Stadium. Check time-dependent storage, proxy
definitions and entry constraints before adjusting demand or signal timings.
Do not adopt optimized frequencies as an observed journey population.

Reproduce in a disposable fresh copy with SUMO on PATH
  python run.py
  python audit.py --extract
  python diagnose.py
  python balance.py
  python links.py
  python audit.py
These regenerate evidence, invalidating original hashes. Raw run XML is
excluded. Run.py refuses existing run folders. To rebuild schedules in a
separate folder copy outer, model, observations.csv, mapping.csv, common.py
and prepare.py. Run python prepare.py with NumPy and SciPy (tested 1.17.0).
The stored schedules suffice for simulation without SciPy.
