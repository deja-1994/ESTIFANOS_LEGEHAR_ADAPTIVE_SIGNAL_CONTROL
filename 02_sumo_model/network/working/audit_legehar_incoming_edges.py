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

expected_incoming = [
    "758179881#0",
    "758179884",
    "758179886#0",
    "758179888",
]

print("LEGEHAR INCOMING-EDGE AUDIT")
print("=" * 65)

if not network_path.is_file():
    raise SystemExit(f"Network not found: {network_path}")

net = sumolib.net.readNet(str(network_path))

try:
    junction = net.getNode(target_id)
except KeyError:
    raise SystemExit(f"Target junction not found: {target_id}")

actual_incoming = [
    edge.getID()
    for edge in junction.getIncoming()
]

print("\nTARGET JUNCTION:", target_id)

print("\nEXPECTED INCOMING EDGES")
for edge_id in expected_incoming:
    print(edge_id)

print("\nACTUAL INCOMING EDGES")
for edge_id in actual_incoming:
    print(edge_id)

print("\nEDGE EXISTENCE AND ENDPOINT CHECK")
print("-" * 65)

check_ids = list(dict.fromkeys(
    expected_incoming + actual_incoming
))

for edge_id in check_ids:
    try:
        edge = net.getEdge(edge_id)
    except KeyError:
        print(f"\nNOT FOUND IN NETWORK: {edge_id}")
        continue

    from_id = edge.getFromNode().getID()
    to_id = edge.getToNode().getID()
    lane_count = len(edge.getLanes())
    length = edge.getLength()

    print(f"\nEdge: {edge_id}")
    print(f"  From junction: {from_id}")
    print(f"  To junction:   {to_id}")
    print(f"  Lanes:         {lane_count}")
    print(f"  Length:        {length:.2f} m")
    print(f"  Ends at target: {to_id == target_id}")

print("\nAUDIT COMPLETE — NO FILES MODIFIED.")