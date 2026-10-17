
import gzip
import math
import xml.etree.ElementTree as ET
from pathlib import Path

path = Path(
    "02_sumo_model/network/working/"
    "corridor_legehar_3lane.net.xml.gz"
)

root = ET.fromstring(gzip.decompress(path.read_bytes()))

edges = {
    edge.get("id"): edge
    for edge in root.findall("edge")
}

junctions = {
    node.get("id"): node
    for node in root.findall("junction")
}

connections = root.findall("connection")


def shape_length(shape):
    if not shape:
        return None

    points = [
        tuple(map(float, point.split(",")[:2]))
        for point in shape.split()
    ]

    return sum(
        math.hypot(
            points[i][0] - points[i - 1][0],
            points[i][1] - points[i - 1][1]
        )
        for i in range(1, len(points))
    )


print("BOLE-OUTGOING SECTION AUDIT")
print("=" * 60)

for edge_id in ("224859351#0", "E3"):
    edge = edges.get(edge_id)

    print(f"\nEDGE: {edge_id}")

    if edge is None:
        print("ERROR: Edge does not exist in the local network.")
        continue

    print("From junction:", edge.get("from"))
    print("To junction:", edge.get("to"))
    print("Assigned edge length:", edge.get("length"))
    print("Edge shape length:", shape_length(edge.get("shape")))
    print("Number of lanes:", len(edge.findall("lane")))

    for lane in edge.findall("lane"):
        print(
            "  Lane:", lane.get("id"),
            "| assigned length:", lane.get("length"),
            "| geometry length:", round(
                shape_length(lane.get("shape")) or 0, 2
            ),
            "| width:", lane.get("width"),
            "| speed m/s:", lane.get("speed"),
            "| allow:", lane.get("allow", "default"),
            "| disallow:", lane.get("disallow", "default")
        )

    print("Connections leaving this edge:")
    outgoing = [
        c for c in connections
        if c.get("from") == edge_id
    ]

    if not outgoing:
        print("  NONE")

    for c in outgoing:
        print(
            f"  {c.get('from')}[{c.get('fromLane')}]"
            f" -> {c.get('to')}[{c.get('toLane')}]"
            f" | via={c.get('via', '-')}"
            f" | dir={c.get('dir', '-')}"
            f" | state={c.get('state', '-')}"
        )

    downstream_id = edge.get("to")
    print("Downstream junction:", downstream_id)

    if downstream_id in junctions:
        node = junctions[downstream_id]
        print("Junction type:", node.get("type"))
        print("Internal lanes:", node.get("intLanes", ""))

        next_edges = [
            e.get("id") for e in edges.values()
            if e.get("from") == downstream_id
        ]

        print("Edges leaving downstream junction:", next_edges)

print("\nInspection complete. No files were modified.")
