# Project handover — 2026-10-12

This is a summary of the user's current project discussion, not a verbatim transcript and not a backup of local files.

- Project: Estifanos–Legehar adaptive signal control. Research sequence: network and demand validation, fixed-time, simple adaptive, movement-level Max Pressure, corridor coordination, then optional advanced methods.
- User's current decision: finish corridor geometry, including Saint Joseph and St. Estifanos, before progressing to new control experiments.
- NetEdit screenshots: user worked on Legehar-adjacent edge and lane connections, including edge E0 and separate right-turn/slip connection 42656216#0, and saved local network/configuration files. The actual newest Windows files were not transmitted in this chat.
- 50 km/h and 3.25 m lane width remain provisional simulation assumptions, not independently verified 2026 field measurements.
- Later NetEdit screenshots showed zero computed traffic signals, so the new model's traffic-signal configuration and baseline are not verified. Prior disconnected-lane warnings and an intersecting-left-turn warning require validation.
- Earlier uploaded KTH thesis FULLTEXT01.pdf documented a VISSIM corridor model with Saint Joseph, Legehar, and St. Estifanos, and agency turning-movement counts at Saint Joseph dated January 30, 2019. These are historical observations, not current lane counts or traffic demand.
- GitHub master was inspected before this checkpoint. Its latest then-verified commit was 528573ba9da4b269cce6cb90978779107771d3c5, and the working network directory contained corridor_legehar_3lane.net.xml.gz, corridor.netecfg and corridor.sumocfg. This cannot establish that newer local modifications were pushed.

Next: save and push intended updated network/config files from the user's computer; confirm GitHub hashes; record junction, incoming/outgoing edges, lane connections, slip roads and lane counts for Saint Joseph and remaining intersections; validate warnings and signals before demand/controller testing. The old 117 veh/h Legehar-to-Saint-Joseph flow is an estimate, not observed traffic.
