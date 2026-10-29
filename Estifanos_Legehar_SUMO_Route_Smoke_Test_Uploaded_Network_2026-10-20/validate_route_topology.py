#!/usr/bin/env python3
"""Topology-only route validation. Does not replace running SUMO."""
from pathlib import Path
import xml.etree.ElementTree as ET, csv
HERE=Path(__file__).resolve().parent
net=ET.parse(HERE/"Estifanos_Legehar_Corridor.net.xml").getroot()
ext_edges={e.get("id") for e in net.findall("edge") if e.get("function")!="internal"}
transitions={(c.get("from"),c.get("to")) for c in net.findall("connection") if c.get("from") in ext_edges and c.get("to") in ext_edges}
rroot=ET.parse(HERE/"synthetic_movement_smoke_test.rou.xml").getroot()
routes={r.get("id"):r.get("edges","").split() for r in rroot.findall("route")}
assert routes, "No routes"
for rid,seq in routes.items():
 missing=[e for e in seq if e not in ext_edges]
 bad=[(a,b) for a,b in zip(seq,seq[1:]) if (a,b) not in transitions]
 if missing or bad: raise SystemExit(f"FAIL {rid}: missing={missing}; invalid transitions={bad}")
for flow in rroot.findall("flow"):
 if flow.get("route") not in routes: raise SystemExit(f"Missing route reference for {flow.get('id')}")
if len(rroot.findall("flow"))!=len(routes): raise SystemExit("Flow/route count mismatch")
print("PASS: network XML and route XML parsed")
print(f"PASS: {len(routes)} routes, {len(rroot.findall('flow'))} flows, every edge and consecutive transition exists in the uploaded network")
print("LIMIT: this is not a SUMO runtime simulation; run sumo/sumo-gui locally")
