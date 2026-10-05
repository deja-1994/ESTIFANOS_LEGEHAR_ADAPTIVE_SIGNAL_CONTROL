import sumolib

NET_FILE = "../../network/working/corridor_osm_v1.net.xml.gz"

net = sumolib.net.readNet(NET_FILE)

target = "cluster_1110769756_1110777059_1811020944_1811020991"

junction = net.getNode(target)

print("Junction ID:")
print(junction.getID())

print("\nIncoming edges:")

for edge in junction.getIncoming():
    print(edge.getID())

print("\nOutgoing edges:")

for edge in junction.getOutgoing():
    print(edge.getID())