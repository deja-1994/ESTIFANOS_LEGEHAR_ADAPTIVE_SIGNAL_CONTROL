from pathlib import Path
import sumolib

network_path = (
    Path(__file__).resolve().parent
    / "corridor_legehar_3lane.net.xml.gz"
)

target_id = (
    "cluster_1110769756_1110777059_"
    "1811020944_1811020991"
)

print("LEGEHAR JUNCTION INSPECTION")
print("=" * 60)
print("Network:", network_path)

if not network_path.is_file():
    raise SystemExit("ERROR: Network file not found.")

net = sumolib.net.readNet(str(network_path))

try:
    junction = net.getNode(target_id)
except KeyError:
    print("ERROR: Target Legehar junction not found.")
    print("Check whether the intended network was loaded.")
    raise SystemExit(1)

print("\nJUNCTION")
print("ID:", junction.getID())
print("Type:", junction.getType())
print("Coordinates:", junction.getCoord())

print("\nINCOMING EDGES AND ACTUAL LANE CONNECTIONS")

for edge in junction.getIncoming():
    print(
        f"\nEdge: {edge.getID()} | "
        f"Lanes: {len(edge.getLanes())} | "
        f"Length: {edge.getLength():.2f} m"
    )

    for lane in edge.getLanes():
        for connection in lane.getOutgoing():
            print(
                " ",
                lane.getID(),
                "->",
                connection.getToLane().getID()
            )

print("\nOUTGOING EDGES")

for edge in junction.getOutgoing():
    print(
        f"Edge: {edge.getID()} | "
        f"Lanes: {len(edge.getLanes())} | "
        f"Length: {edge.getLength():.2f} m"
    )

print("\nINSPECTION COMPLETE — NO FILES MODIFIED.")