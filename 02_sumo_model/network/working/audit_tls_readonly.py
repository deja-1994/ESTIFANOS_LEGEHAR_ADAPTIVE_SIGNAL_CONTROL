
from pathlib import Path
import gzip
import xml.etree.ElementTree as ET

# Read-only audit: this script does not modify the network.
network_path = (
    Path(__file__).resolve().parent
    / "corridor_legehar_3lane.net.xml.gz"
)

print("TRAFFIC LIGHT DEFINITION AUDIT")
print("=" * 60)
print("Network:", network_path)
print("File exists:", network_path.is_file())

if not network_path.is_file():
    raise SystemExit("ERROR: Network file not found.")

with gzip.open(network_path, "rb") as file:
    root = ET.parse(file).getroot()

tl_logics = root.findall("tlLogic")
junctions = root.findall("junction")
connections = root.findall("connection")

traffic_junctions = [
    j for j in junctions
    if (j.get("type") or "").startswith("traffic_light")
]

controlled_connections = [
    c for c in connections if c.get("tl")
]

logic_ids = {tl.get("id") for tl in tl_logics}
controlled_ids = {c.get("tl") for c in controlled_connections}
all_tls_ids = sorted(logic_ids | controlled_ids)

print("\nSUMMARY")
print("Total junctions:", len(junctions))
print("Traffic-light junctions:", len(traffic_junctions))
print("tlLogic definitions:", len(tl_logics))
print("Connections with TLS control:", len(controlled_connections))

print("\nTRAFFIC-LIGHT JUNCTIONS")
for j in traffic_junctions:
    print("ID:", j.get("id"), "| type:", j.get("type"))

print("\nTLS PROGRAMS AND PHASES")
if not tl_logics:
    print("NO tlLogic DEFINITIONS FOUND.")

for tl in tl_logics:
    print(
        "\nTLS ID:", tl.get("id"),
        "| type:", tl.get("type"),
        "| program:", tl.get("programID"),
        "| offset:", tl.get("offset"),
    )

    phases = tl.findall("phase")
    print("Phase count:", len(phases))

    for i, phase in enumerate(phases):
        state = phase.get("state", "")
        print(
            f"  Phase {i}: duration={phase.get('duration')} s, "
            f"state={state}, state_length={len(state)}"
        )

print("\nTLS CONNECTION CROSS-CHECK")
for tls_id in all_tls_ids:
    matching = [
        c for c in controlled_connections
        if c.get("tl") == tls_id
    ]

    link_indices = sorted({
        c.get("linkIndex")
        for c in matching
        if c.get("linkIndex") is not None
    })

    print(
        f"\nTLS {tls_id}: "
        f"definition={'YES' if tls_id in logic_ids else 'NO'}, "
        f"controlled connections={len(matching)}, "
        f"link indices={link_indices}"
    )

    for c in matching[:20]:
        print(
            " ",
            f"{c.get('from')}[{c.get('fromLane')}] -> "
            f"{c.get('to')}[{c.get('toLane')}]",
            f"linkIndex={c.get('linkIndex')}",
            f"dir={c.get('dir')}",
        )

    if len(matching) > 20:
        print("  ... additional connections omitted")

print("\nAUDIT COMPLETE — NO FILES MODIFIED.")
