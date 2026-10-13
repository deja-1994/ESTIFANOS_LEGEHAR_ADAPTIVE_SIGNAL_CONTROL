import sumolib
import math

net = sumolib.net.readNet(
    "02_sumo_model/network/working/corridor_legehar_3lane.net.xml.gz"
)

junction_id = "cluster_1642556874_1691661679_2123944796_2123944799_#2more"

junction = net.getNode(junction_id)


def calculate_angle(connection):

    from_lane = connection.getFrom()

    to_lane = connection.getTo()

    from_shape = from_lane.getShape()
    to_shape = to_lane.getShape()

    # last two points of incoming lane
    x1, y1 = from_shape[-2]
    x2, y2 = from_shape[-1]

    # first two points of outgoing lane
    x3, y3 = to_shape[0]
    x4, y4 = to_shape[1]


    incoming_angle = math.atan2(
        y2-y1,
        x2-x1
    )

    outgoing_angle = math.atan2(
        y4-y3,
        x4-x3
    )


    angle = math.degrees(
        outgoing_angle - incoming_angle
    )


    # normalize
    while angle > 180:
        angle -= 360

    while angle < -180:
        angle += 360

    return round(angle,2)



print("TURNING MOVEMENTS")
print("=================")


for edge in junction.getIncoming():

    for lane in edge.getLanes():

        for connection in lane.getOutgoing():

            print(
                "FROM:",
                lane.getID(),
                "TO:",
                connection.getToLane().getID(),
                "ANGLE:",
                calculate_angle(connection)
            )