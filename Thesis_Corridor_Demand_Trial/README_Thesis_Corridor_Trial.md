# Kebede Thesis --- Corridor Movement-Demand Trial (20 October 2026)

## What this package is

This is a **three-intersection movement-count trial** using source
counts transcribed in the existing thesis audit workbook. It includes
Legehar, St. Estifanos, and St. Joseph and is intended to test whether
the source movement counts can be instantiated on the current uploaded
SUMO network. It is **not yet a validated corridor origin--destination
(OD) demand model**.

## Thesis source and count windows

Source: Aregay Fkadu Kebede (2020), *Evaluation of Adaptive Traffic
Signal Control Using Traffic Simulation: A case study in Addis Ababa,
Ethiopia*, KTH Royal Institute of Technology. Official PDF:
https://kth.diva-portal.org/smash/get/diva2%3A1449662/FULLTEXT01.pdf

-   **Legehar:** appendix p.95, "Traffic Volume Data for Legehar
    Intersection (self-collected)," labelled "VEHICLES: 1 HOUR DATA."
    The exact date/clock window is not printed in the table. Raw dashes
    are preserved in the source-count CSV and are not automatically
    treated as observed zeros.
-   **St. Estifanos:** source TMC table p.81, 30 Jan 2019, 08:30--09:30.
    Vehicle counts use the thesis "Vehicles" row.
-   **St. Joseph:** source TMC table p.89, 30 Jan 2019, 08:15--09:15.
    Vehicle counts use the thesis "Vehicles" row.

These local counts do not share a verified common observation window.
They are normalized to a one-hour SUMO loading period for this
diagnostic only.

## What is in the route file

-   Routes use actual two-edge transitions from the current
    `Estifanos_Legehar_Corridor.net.xml` file. The validator checks
    every route edge and transition against the network's `<connection>`
    elements.
-   Legehar's vehicle-class counts are retained as class-specific flows
    where mapped. For St. Estifanos and St. Joseph, the thesis
    extraction provides aggregated "Vehicles" movement counts in this
    workbook; this trial assigns them to a passenger-type vehicle solely
    to instantiate the counts. Do not interpret that as a measured
    vehicle-class mix.
-   Each route ends after one intersection movement. Therefore vehicles
    do not continue through multiple junctions in this trial. Do not use
    these runs to claim corridor travel-time or coordination
    performance.
-   The current network contains static traffic-light programs for
    Legehar, St. Estifanos, and St. Joseph. This package does not edit
    them. The cycle summary is provided separately; the current common
    188-second timing is an experimental network configuration, not
    proof of Kebede's exact original signal timing.

## Unmapped source movements retained for follow-up

Four nonzero movement entries do not have a direct matching connection
in the current network snapshot and are excluded from the `.rou.xml`
rather than silently forced onto another route:

1.  Legehar --- Stadium approach --- Right: **114 veh/h**
2.  St. Estifanos --- Megenaga approach --- Right (`R`): **116 veh/h**
3.  St. Estifanos --- Megenaga approach --- U-turn (`U`): **29 veh/h**
4.  St. Joseph --- Megenaga approach --- Bear right (`BR`): **881
    veh/h**

Total source counts retained but not routed: **1,140**. These need an
audited slip-lane/connection path or a corrected network crosswalk. See
`Kebede_Thesis_Unmapped_Nonzero_Movements.csv`.

## Critical distinction: local movement counts vs corridor OD demand

The thesis's separate eight-zone OD matrix is included as
`Kebede_Thesis_8Zone_OD_Matrix_Reference.csv` (grand total 9,116 in the
checked transcription). Its zones have **not** yet been mapped to
current network entry/exit edges. The OD matrix is therefore **not**
used to generate the route file. Do not add its 9,116 to the local
junction counts or treat the sum of local junction counts as unique
corridor trips.

Source local count totals are 4,400 at Legehar, 6,490 at St. Estifanos,
and 5,378 at St. Joseph (sum 16,268 local passage counts). The trial
schedules 15,128 mapped local movement vehicles. These are not unique
corridor trips.

## How to run in Windows PowerShell

Open PowerShell in this folder and run:

``` powershell
sumo -c .\Kebede_Thesis_Corridor_Movement_Trial.sumocfg
```

Or, to override output names and print final statistics:

``` powershell
sumo -c .\Kebede_Thesis_Corridor_Movement_Trial.sumocfg --tripinfo-output tripinfo_kebede_trial.xml --summary-output summary_kebede_trial.xml --duration-log.statistics true
```

Demand is inserted during seconds 0--3600; the simulation runs to 5400
seconds to allow a 30-minute drain period.

Before any research baseline, the next engineering step is to map the
thesis's eight OD zones to verified network boundary edges, resolve the
four omitted movements, confirm the special BL/BR/HL/HR label crosswalks
against the source diagrams, and then generate true multi-intersection
routes that avoid double counting.
