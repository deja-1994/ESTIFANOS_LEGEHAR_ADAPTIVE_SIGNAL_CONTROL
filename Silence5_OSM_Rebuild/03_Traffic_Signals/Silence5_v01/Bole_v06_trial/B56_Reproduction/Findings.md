# Decision record

**Fixed-time baseline status: Not Accepted for field validation.** Keep B55 Outer for reproducible experimental comparisons and retain Right60 as a demand sensitivity case. Preserve the current network unchanged while diagnosing the failures.

## Directional test

The 8,291 shared main journeys provide the fairest comparison in the deletion tests. With the reverse entry present, adding 422 Legehar left-turn requests reduced the shared cohort's mean in-hour crossings by 321.6, increased mean departure delay by 24.68 s and added 96.6 uninserted requests at the cut. These changes occurred in the same direction in all five seeds. With the left turn present, adding 360 reverse requests increased mean westbound segment time by 9.42 s. The paired 95% interval ranged from −3.32 to 22.16 s. Of these new requests, 256.8 still awaited insertion at the cut. The reverse arm cannot be assumed to carry unrestricted demand. See effects.csv and junctions.csv.

## Distributed access

Right60 is a test of three available exit connections and two local entry paths. It schedules 8,751 main journeys, 60 more than Cap100. Of 60 planned additional exits, 47.6 occurred in the hour. Right60 achieved 15,419.6 passages against 16,266. Saint Joseph from Estifanos remained 432.2 below target and Legehar Stadium East remained 341.2 below target. Right60 reduces movement MAE compared with Outer, but the additional benefit over Cap100 is small. The side-road flows remain unmeasured.

## Network transfer

All 15 full-demand transfer runs were flagged. On the supplied network, Outer generated 38 collision events, primarily side collisions. The permissions test reduced the event total to 24 but still failed to clear four runs. Transferred Right60 recorded 82 events, of which 55 occurred in seed 24121 at junction 5663044105. The two connections from Ghion-R and Legehar-Outgoing into 717920971#1 accounted for 29 and 26 events. In the permissions test this same junction had 18 events in seed 25127. Concentration in one seed limits generalization. Inspect priority, geometry, queue storage and vehicle trajectories at that merge before attributing these events to E12 or changing more demand. Review the 4 Kilo, Megenagna and Stadium branch connectors as well.

For a controlled follow-up, hold the current E1 path, signals, demand, warm-up and seeds fixed. Trace the first conflict and upstream queue before modifying connector rules. Check all seeds including failures and repeat with unseen seeds before selection. The control logic remains fixed-time.
