# E22.15B56 | Demand and junction tests

## Demand inputs

B55 prepare.py fits non-negative integer frequencies to continuous routes in Python using SciPy mixed-integer linear programming. A column of the incidence matrix counts mapped transitions on one route. One route can therefore contribute several recorded movements. The total constraint is 16,266 main passages. Journey count is a result of the allocation. These are simulated identities in a composite hour assembled from 3, 4 and 5 February 2026. They cannot identify individual travellers across surveys.

B56 caps.py applies additional limits to side-road demand. It minimizes the largest relative movement error, then total absolute error, additional route volume and route changes from Outer. It interpolates departure-time quantiles for inherited routes and spaces new requests evenly. The inherited Outer timestamps were preserved. There is no independent measured OD matrix in these inputs. od_time.csv is a sparse OD matrix derived from routes by requested departure quarter 0 to 3 starting at 08:00. od.csv aggregates the quarters. Unlisted pairs have zero model trips. Warm-up trips are excluded. The current network transfer retains the same OD pairs and adds one internal route edge at Bole.

## What the supplied studies contribute

Aregay Fkadu Kebede (2020), Evaluation of Adaptive Traffic Signal Control Using Traffic Simulation, KTH. Printed pages 30 to 33 and 38 to 40, PDF pages 49 to 52 and 57 to 59. For Addis Ababa the study used time-dependent OD estimates covering eight zones, fixed routes, a 1,800-second initialization and repeated VISSIM runs. It describes speed comparisons and visual review of queues and bottlenecks. B56 adopts transparent OD reporting and repeated comparisons. No historical volumes, signal timings or speed parameters were imported. Keep independent observations separate for validation.

John Mponeja (2026), Optimizing Traffic Signal Timing at Urban Intersections to Mitigate Vehicular Emissions and Improve Traffic Efficiency, Beijing Jiaotong University. Printed pages 46 and 54 to 55, PDF pages 66 and 74 to 75. The Dar es Salaam study separates directional demand and vehicle composition from operating-mode records. It uses a 15-minute warm-up before a one-hour SUMO analysis. Its record count cannot establish a journey population here. B56 retains the 940-second synthetic initialization for comparability with B55. Neither thesis validates the simulated E12 volumes.

## Flow reconciliation

The feeder sums from the B55 mapping fall short of the survey totals by 466 at Saint Joseph from Estifanos and 137 in the opposite direction at Estifanos. The two linking equations add to a 603-passage discrepancy after cancelling U-turn terms. For the 67 paths in the B55 formulation a minimum absolute error of at least 604 follows because errors with a fixed total sum to an even absolute count. B55 Open attained 604. These identities concern scheduled movements. Road storage, daily variation, side-road access and the six branch proxies may affect actual counts. The downstream right exits tested here preserve the upstream mapped movements, so they cannot remove these two inconsistencies.

## Statistical scope

Five matched seeds measure simulation variation. The intervals in effects.csv and paired.csv are paired t intervals with four degrees of freedom. They exclude field error and model uncertainty. Scenarios were explored using these same seeds. They provide exploratory calibration evidence only. A separate speed, queue or journey-time sample would be needed to establish independent field validity. An additional random seed alone cannot supply that evidence.
