E22_15B48 | Reconstructing continuous journeys from non-simultaneous counts
Read FINDINGS.txt first. Baseline status: NOT ACCEPTED for field validation.
No adaptive control. Do not copy routes onto another network without rechecking.

Use Python 3.12 and SUMO 1.27.1. In a freshly extracted folder:
  python audit.py
This checks saved evidence and rebuilds the core tables in memory. It needs only the
standard library. Review.ps1 is an optional PowerShell wrapper. To inspect a run,
open coupled/SJ8_Research.sumocfg in SUMO-GUI. Output goes to coupled/outputs.
The model folder contains templates only. Each case folder is self-contained.
To repeat simulations in a disposable extraction, with sumo on PATH:
  python run.py
  python audit.py --extract
  python diagnose.py
  python audit.py
Run.py uses five concurrent jobs and refuses existing seed directories. The extract
option replaces derived evidence and CSVs. To regenerate route files first, run
python build.py with NumPy 2.3.5 and SciPy 1.17.0 in a separate copy. It replaces
scenario inputs. Rounding ties may differ with solver versions. Retain the supplied
XML for exact replication. The five SUMO seeds are in common.py. Routing seed 4801
is fixed within the experiment. Variation across SUMO seeds excludes OD uncertainty.

Inputs and assumptions
The network, Bole.add.xml, signal logic and configuration template come from B46
Silence5. Three zero-offset 188 s cycles each have four 3 s yellow phases and no
separate all-red interval. The eight external starts include E1 for Bole.
departLane=best is a modelling choice. B46 observations.csv preserves survey date
discrepancies. Dates 3, 4 and 5 February 2026 are researcher-confirmed. The three
surveys are combined into a synthetic morning. B43 balance.csv contains gross
directional residuals. Its no-exchange bounds assume simultaneous targets.
mapping.csv follows the B47 movement pairs, including six provisional branch proxies.
Six unmatched rows have zero counts. Network connections alone do not establish demand.

Method
Hourly movement totals x are projected onto four section flow equalities and
sum(x)=16266. See solve() in build.py for the exact row indices (zero-based).
The objective sums (x-y)^2/y for positive observed counts y, plus (entry^2+exit^2)/v.
Zero movements and the three internal U-turn counts are fixed. Weighted projection
is followed by integer linear optimization between each floor and ceiling, preserving
all equalities. No equation specifies a unique vehicle population. These weights
are sensitivity choices, not measured variances. Closed prohibits side traffic.
Partial uses v=200. Open uses v=10000000, a negligible penalty. Only -E12 entries
toward Legehar and E12 exits from Stadium-Outgoing are modelled. The direction and
choice of these connections are hypotheses. Opening/closing stocks are not estimated
by this static calculation. Matching the scheduled total is imposed, not evidence.

Main trips start at the eight external origins or -E12. External first turns inherit
quarter shares from the survey using largest remainders. Side entries use the
Legehar east approach profile. Requests are stratified randomly within each cell.
Complete paths follow verified connections without repeating edges. The three internal
U-turns are reserved from Gotera right, 4 Kilo right and Ghion right respectively.
Other downstream turns are shuffled to satisfy hourly quotas. Their quarter counts
are evaluated against observed passages, not forced. The coupled variants instead
give 4kilo-R first priority for E4, then non-Bole feeders and finally E1. This is an
extreme route pairing sensitivity. 4kilo-R feeds lanes 0 and 1, compatible with E4.
Bole left feeds lanes 2 to 4. No matched OD data substantiate that ordering.
The ordering also changes subsequent destinations. No lane control is imposed.

Timing and outputs
Cold uses partial demand with an empty start. Other cases repeat the first quarter's
routes over 940 s (five cycles), with fresh pre IDs. This preserves signal phase.
No observed warm-up or proof of steady state. The survey window is [940,4540)
or [0,3600) for cold. A further 3600 s drains the network. Use time relative to
the window start. A passage is a mapped incoming-edge exit with the specified next
edge. Branch proxies can precede a physical stop line. Repeated visits count separately.
results.csv contains cumulative inserted and arrived at cutoff including warm-up,
running and pending at cutoff, distinct IDs passing in-window, pre-window passages,
carry from pre trips, main trips' late passages, in-window and post-window counts.
Travel, departure delay, waiting and time loss are separate main-trip means in seconds.
Flags include end backlog, discards, collisions, teleports, emergency braking or stops.
Teleports disabled. Final completion alone cannot establish field validity.

comparison.csv gives seed means. Cell MAE averages absolute errors across 192
movement-quarters including zero rows. Movement MAE uses 42 mapped hourly movements.
approaches.csv uses GEH=sqrt(2*(sim-obs)^2/(sim+obs)) on five-seed means.
GEH below 5 is diagnostic. intervals.csv contains every cell by seed. diagnosis.csv
separates scheduled residual, carry, late passages on vehicles awaiting insertion
and late passages on vehicles already running. origins.csv counts vehicles.
multiplicity.csv counts scheduled visits per main trip. paths.csv lists full main
routes. Evidence folders contain compressed per-ID timing records including ordered
edge exits, checkpoints, statistics, collisions and warnings. Raw detector, lane
change and full XML logs can be regenerated with run.py. The same survey data inform
fitting and evaluation. No independent validation or causal inference is implied.
