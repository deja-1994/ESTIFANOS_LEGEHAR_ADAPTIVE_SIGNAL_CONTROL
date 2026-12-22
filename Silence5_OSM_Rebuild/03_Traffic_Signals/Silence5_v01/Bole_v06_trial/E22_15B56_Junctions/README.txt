E22.15B56 | Junction sensitivity and current network transfer
SUMO 1.27.1 | No field baseline accepted

Review in a fresh extraction
  python verify.py
The optional Review.ps1 wrapper also prints the main tables. Do not run the
audit with Python optimization enabled. It uses standard-library assertions.
The manifest covers unmodified files. Use a separate copy for edits.
Open right60/SJ8_Research.sumocfg for the experimental B55-based scenario.
Open live/outer/SJ8_Research.sumocfg for the original current network transfer.
The latter is a failed diagnostic. Do not promote it to a controller baseline.

Evidence guide
Read overview.csv first. operations.csv contains every replication, including
failed ones. collisions.csv gives lane, time and both scheduled paths. The
archive includes five seeds per case. Outer and balanced are saved B55 runs.
All other runs were regenerated with the same SUMO version. The archived
current network comes from E22_15B56_RouteCompatibility_Pilot_v01. Its old
8506-trip pilot is distinct from this full-demand experiment. The two studies
and the OD estimation method are discussed in Methods.md.

Each scenario has 2115 synthetic warm-up trips. All full cases schedule
16266 main passages. Evaluate incoming edge exit times from 940 inclusive
to 4540 exclusive. Drain until 8140. Pending is SUMO waiting at the cut.
Departure delay measures actual insertion minus request. Trip duration,
waiting and time loss are distinct full-trip averages on main trips.
Movement MAE averages absolute deviations over 42 mapped hourly movements.
Cell MAE covers all 192 quarter-hour cells. Flagged runs include unfinished
trips, discards, collisions, teleports or emergency events. Teleportation
was disabled. Zero flags do not establish real-world safety.
No undocumented side-road flow is a field count.

Tests on the B55 experimental network
Outer retains the B53 Bherawi treatment. Balanced is the B55 estimated
schedule. Three deletion tests remove 422 Legehar left-turn requests,
360 E12 entry requests or both. They deliberately change the target total.
Use effects.csv for the factorial experiment, not the raw total differences.
The shared cohort has identical IDs, routes and request times in all four
cases. Each pair compares adding the named group to its absence. This
changes traffic load as well as movement presence. It does not isolate a
geometric obstruction or establish that a field turn should be prohibited.
East_s measures entry to Stadium-Outgoing until entry to 1176305611#0 on
continuing trips. West_s measures Legehar-Outgoing entry to 1175387137#1
entry. Both are model segment times for main trips completing the segment.
Junction counts use exits from incoming edges, not downstream arrivals.

Split shifts every other E12 entry to E5 via -E6 and 51001223. Via_e5 and
via_mid shift all entries to E5 or 163598660#0. Exchange splits the entries
and replaces 60 westbound movements with side exits and separate local
journeys. Each of the latter three scenarios failed operational screening
and is excluded as a whole from calibration rankings. Their original inputs,
checkpoints, warnings, collision files and statistics are retained.

Cap0, cap100 and cap200 re-estimate route counts with separate limits per
direction at E12. Right30 and right60 start with cap100 and replace 30 or 60
Megenagna-origin through journeys with two distinct trips per selected
journey. One turns right after Saint Joseph. The other starts independently
and proceeds towards Legehar. The three exits lead to -51001223 then E6,
-163598660#1 or E12 in equal numbers. New entries alternate E5 and -E12,
at uniform times. These additions can exceed the original cap100 limit.
The split preserves mapped movement totals. It changes trip identities,
travel lengths and temporal profiles. Compare right60 with cap100 to
assess the marginal change. Comparing it with Outer also changes the
allocation. No traffic signal was changed within these tests.

Current network transfer
The live directory contains a separate network snapshot. E1 is followed by
Bole-Incoming before Bole-Incoming.57. Transfer preserves mapped movements
and requested times. B55 detectors were omitted. Embedded signal programmes
and network geometry differ from B55. See signals.csv and connections.csv.
Permissions tests the B55 internal lane-change restrictions on a copy of
live/outer after verifying the matching lane attributes. See permissions.csv.
Live events use actual edge exits, excluding unknown exit times. Incomplete
runs cannot support a travel-time comparison. Summary collision events may
include repeated vehicle pairs. Inspect operations.csv alongside the counts.

Reproduction in a disposable extraction
  python run.py outer balanced no_left no_entry neither split cap0 cap100 cap200 right30 right60 via_e5 via_mid exchange live/outer live/right60 live/permissions
  python collect.py --all
  python audit.py --extract
  python diagnose.py
  python balance.py
  python report.py
  python overview.py
Run each command after the previous one succeeds. collect.py waits for
complete XML. run.py refuses existing runs. Allow several GB. Regenerating
outputs invalidates the saved manifest. Raw XML is regenerated by SUMO.
To reconstruct the inputs in a separate directory start from outer, balanced,
model, observations.csv, mapping.csv, the Python files and only the file
live/authoritative.net.xml under live. Run caps.py (SciPy 1.17.0 and NumPy),
build.py, transfer.py and lane_test.py in that order. Alternate solver builds
can yield different tied allocations. Prefer supplied schedules for replication.

Compatibility pilot
pilot42.csv reports the separately saved pilot run.py cases at seed 42.
Only the original pilot42.csv summary is retained. The original pilot has
no warm-up, a 7200 s horizon and 8506 requests. These are compatibility
tests only. Do not pool them with the full-demand runs. Where traffic
failed to clear, final running and waiting counts are taken from the last
summary step. Tripinfo records do not include vehicles never inserted.
The current network tests in live/ instead use the reconstructed composite
hour and include all 2115 warm-up vehicles. The transfer is a combined
network and signal-programme sensitivity test. Only live/permissions
versus live/outer isolates the internal permission change.

For aggregate reports after regeneration also run python breakdown.py.
checkpoints.csv contains six logged snapshots per current-network run.
end_by_origin.csv distinguishes yet-to-insert and active trips by start edge.
collision_locations.csv uses the via lane where available. An empty edge
field means the XML did not directly identify that lane as a via connector.
current_network.csv covers every transferred run, including those with
operational failures. These results are diagnostic only.

incremental.csv compares each right-turn alternative with its direct parent
cap100. It can be regenerated by running python incremental.py after audit.py.
The paired.csv reference is Outer. The live folder name denotes the supplied
network snapshot, not live traffic observations.
