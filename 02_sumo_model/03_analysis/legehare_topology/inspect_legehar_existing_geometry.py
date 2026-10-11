#!/usr/bin/env python3
"""Read-only geometry and movement audit of saved Legehar SUMO network.

Default input is the manually edited network, NOT the OSM original.
Reports modeled geometry and connections; not field-validated lane permissions.
No network modification, simulation, or controller changes are performed.

From repository root:
  python 02_sumo_model/03_analysis/legehare_topology/inspect_legehar_existing_geometry.py

To compare the imported OSM version:
  python 02_sumo_model/03_analysis/legehare_topology/inspect_legehar_existing_geometry.py --network corridor_osm_v1.net.xml.gz
"""
import argparse
import gzip
from pathlib import Path
import xml.etree.ElementTree as ET

TARGET_JUNCTION = "cluster_1110769756_1110777059_1811020944_1811020991"
FOCUS_EDGE = "758179894#0-AddedOffRampEdge.63"
WORKING = Path(__file__).resolve().parents[2] / "network" / "working"


def parse_network(path: Path) -> ET.Element:
    if not path.is_file():
        raise FileNotFoundError(f"Network file not found: {path}")
    if path.name.endswith(".gz"):
        with gzip.open(path, "rb") as source:
            return ET.parse(source).getroot()
    return ET.parse(path).getroot()


def print_edge(edge: ET.Element, connections: list[ET.Element]) -> None:
    edge_id = edge.get("id", "")
    lanes = edge.findall("lane")
    print(f"\nEDGE {edge_id}")
    print(f"  junctions: {edge.get('from')} -> {edge.get('to')}")
    print(f"  name: {edge.get('name', '(unnamed)')}; lanes: {len(lanes)}")
    for lane in lanes:
        print(
            f"  lane {lane.get('index')}: id={lane.get('id')}, "
            f"length_m={lane.get('length')}, speed_mps={lane.get('speed')}"
        )
    relevant = [c for c in connections if c.get("from") == edge_id]
    for c in sorted(relevant, key=lambda c: (
        int(c.get("fromLane", "0")), c.get("to", ""), c.get("toLane", "")
    )):
        print(
            f"    lane {c.get('fromLane')} -> {c.get('to')} "
            f"lane {c.get('toLane')} (SUMO dir={c.get('dir', '?')})"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--network",
        default="corridor_legehar_manual_v1.net.xml.gz",
        help="Filename inside network/working, or an absolute path",
    )
    args = parser.parse_args()
    path = Path(args.network)
    if not path.is_absolute():
        path = WORKING / path
    root = parse_network(path)
    junctions = {j.get("id"): j for j in root.findall("junction")}
    edges = {
        e.get("id"): e for e in root.findall("edge")
        if e.get("function") != "internal"
    }
    connections = root.findall("connection")
    print(f"Source (modeled, NOT field survey): {path.resolve()}")
    print(f"Normal road edges: {len(edges)}")
    print(f"Traffic-light programs: {len(root.findall('tlLogic'))}")
    j = junctions.get(TARGET_JUNCTION)
    print(f"Target Legehar junction present: {j is not None}")
    if j is not None:
        print(f"Target junction type: {j.get('type')}")
    print("\nIncoming Legehar edges:")
    incoming = [e for e in edges.values() if e.get("to") == TARGET_JUNCTION]
    for e in sorted(incoming, key=lambda x: x.get("id", "")):
        print(f"  {e.get('id')} ({len(e.findall('lane'))} lanes)")
    print("\nOutgoing Legehar edges:")
    for e in sorted(
        (e for e in edges.values() if e.get("from") == TARGET_JUNCTION),
        key=lambda x: x.get("id", "")
    ):
        print(f"  {e.get('id')} ({len(e.findall('lane'))} lanes)")
    print("\nJ0 lane transition:")
    for e in sorted(
        (e for e in edges.values() if "J0" in (e.get("from"), e.get("to"))),
        key=lambda x: x.get("id", "")
    ):
        print_edge(e, connections)
    if FOCUS_EDGE not in edges:
        print(f"\nTarget manual edge {FOCUS_EDGE} not present in this version.")
    print("\nWARNING: Do not infer legal turn movements or physical pocket "
          "dimensions solely from these saved network connections.")


if __name__ == "__main__":
    main()
