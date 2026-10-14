
from pathlib import Path
import sumolib

# Both this script and the network are in the working folder
network_path = Path(__file__).resolve().parent / "corridor_legehar_3lane.net.xml.gz"

print("Network path:", network_path)
print("Network exists:", network_path.is_file())

if not network_path.is_file():
    raise FileNotFoundError(
        f"Network file not found: {network_path}"
    )

net = sumolib.net.readNet(str(network_path))

print("Total junctions:", len(net.getNodes()))
print("Total edges:", len(net.getEdges()))

junction_id = "6952119961"

try:
    node = net.getNode(junction_id)
except KeyError:
    raise SystemExit(
        f"Junction {junction_id} is not present in this saved network."
    )

print("\nJUNCTION:", node.getID())
print("Type:", node.getType())
print("Position:", node.getCoord())

print("\nINCOMING EDGES")
for edge in node.getIncoming():
    print(
        edge.getID(),
        "lanes:", len(edge.getLanes()),
        "length:", round(edge.getLength(), 2)
    )

print("\nOUTGOING EDGES")
for edge in node.getOutgoing():
    print(
        edge.getID(),
        "lanes:", len(edge.getLanes()),
        "length:", round(edge.getLength(), 2)
    )

print("\nLANE CONNECTIONS")
for edge in node.getIncoming():
    for lane in edge.getLanes():
        for connection in lane.getOutgoing():
            print(
                lane.getID(),
                "->",
                connection.getTo().getID()
            )

print("\nInspection completed.")

print("\nDETAILED LANE-TO-LANE CONNECTIONS")

for edge in node.getIncoming():
    for lane in edge.getLanes():
        for connection in lane.getOutgoing():
            print(
                lane.getID(),
                "->",
                connection.getToLane().getID()
            )

print("\nLANE WIDTHS AND SPEEDS")

for edge_id in ("224859351#0", "1096253618"):
    edge = net.getEdge(edge_id)
    print("\nEdge:", edge_id)

    for lane in edge.getLanes():
        print(
            "Lane:", lane.getID(),
            "Width (m):", lane.getWidth(),
            "Speed (km/h):", round(lane.getSpeed() * 3.6, 2)
        )

junction_id = (
    "cluster_1642556745_2304667126_"
    "2304667130_2304667132"
)

junction = net.getNode(junction_id)

print("JUNCTION:", junction.getID())
print("Type:", junction.getType())

print("\nINCOMING EDGES")
for edge in junction.getIncoming():
    print(
        edge.getID(),
        "Lanes:", edge.getLaneNumber(),
        "Length:", round(edge.getLength(), 2),
        "Speed km/h:", round(edge.getSpeed() * 3.6, 2)
    )

print("\nOUTGOING EDGES")
for edge in junction.getOutgoing():
    print(
        edge.getID(),
        "Lanes:", edge.getLaneNumber(),
        "Length:", round(edge.getLength(), 2)
    )
junction = net.getNode(
"cluster_1642556745_2304667126_2304667130_2304667132"
)

print("\nTURN CONNECTIONS")

for edge in junction.getIncoming():
    print("\nFROM EDGE:", edge.getID())

    for lane in edge.getLanes():

        for conn in lane.getOutgoing():

            print(
                lane.getID(),
                "->",
                conn.getToLane().getID()
            )