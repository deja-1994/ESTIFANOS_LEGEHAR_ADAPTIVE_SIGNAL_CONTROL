import sumolib

NET_FILE = "../../network/working/corridor_osm_v1.net.xml.gz"

net = sumolib.net.readNet(NET_FILE)

junction_id = "cluster_1110769756_1110777059_1811020944_1811020991"

node = net.getNode(junction_id)

print("LEGEHAR CONNECTION MAP")
print("="*70)

for connection in node.getConnections():

    from_lane = connection.getFromLane()
    to_lane = connection.getToLane()

    print(
        from_lane.getID(),
        " ---> ",
        to_lane.getID()
    )