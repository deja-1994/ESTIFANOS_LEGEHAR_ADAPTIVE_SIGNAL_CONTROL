#!/usr/bin/env python3
"""Topology-only validation for the Kebede thesis local-movement trial.
Does not establish that this is a validated corridor OD demand model.
"""
from pathlib import Path
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
net=ET.parse(HERE/"Estifanos_Legehar_Corridor.net.xml").getroot()
edge_ids={e.get("id") for e in net.findall("edge") if e.get("function")!="internal"}
transitions={(c.get("from"),c.get("to")) for c in net.findall("connection") if c.get("from") in edge_ids and c.get("to") in edge_ids}
root=ET.parse(HERE/"Thesis_Corridor_Movement_Trial.rou.xml").getroot()
routes={r.get("id"):r.get("edges","").split() for r in root.findall("route")}
flows=root.findall("flow")
if not routes: raise SystemExit("FAIL: no routes")
for rid,seq in routes.items():
    missing=[e for e in seq if e not in edge_ids]
    bad=[(a,b) for a,b in zip(seq,seq[1:]) if (a,b) not in transitions]
    if missing or bad: raise SystemExit(f"FAIL {rid}: missing edges={missing}; invalid transitions={bad}")
for f in flows:
    if f.get("route") not in routes: raise SystemExit(f"FAIL {f.get('id')}: route reference missing")
    if int(f.get("number","0")) < 1: raise SystemExit(f"FAIL {f.get('id')}: non-positive flow count")
cycles=[]
for tl in net.findall("tlLogic"):
    cycle=sum(float(p.get("duration","0")) for p in tl.findall("phase"))
    cycles.append((tl.get("id"),cycle))
print("PASS: network XML and route XML parsed")
print(f"PASS: {len(routes)} movement routes and {len(flows)} flows; all edges and transitions exist")
print(f"PASS: scheduled local movement vehicles = {sum(int(f.get('number','0')) for f in flows):,}")
print("TLS cycles:", ", ".join(f"{k}={v:g}s" for k,v in cycles))
print("LIMIT: local one-junction movements only; not a corridor OD route set. See README and unmapped-movement CSV.")

