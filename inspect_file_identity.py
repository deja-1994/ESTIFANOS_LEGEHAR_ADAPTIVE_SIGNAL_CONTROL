
import gzip
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

network_path = Path(
    "02_sumo_model/network/working/corridor_legehar_3lane.net.xml.gz"
)
config_path = Path(
    "02_sumo_model/network/working/corridor.netecfg"
)

# Inspect the local network file
local_bytes = gzip.decompress(network_path.read_bytes())
local_root = ET.fromstring(local_bytes)

print("LOCAL NETWORK ROOT:", local_root.tag)
print("LOCAL NETWORK HEADER:")
print(local_bytes[:300].decode("utf-8", errors="replace"))

# Inspect the network version tracked by GitHub
remote_bytes = subprocess.run(
    [
        "git", "show",
        "origin/master:02_sumo_model/network/working/"
        "corridor_legehar_3lane.net.xml.gz"
    ],
    capture_output=True,
    check=True
).stdout

remote_xml = gzip.decompress(remote_bytes)
remote_root = ET.fromstring(remote_xml)

print("\nGITHUB NETWORK ROOT:", remote_root.tag)

# Inspect the separate NetEdit configuration
config_root = ET.parse(config_path).getroot()
print("NETEDIT CONFIGURATION ROOT:", config_root.tag)

print("\nEXPECTED ROOTS:")
print("Network: net")
print("NetEdit configuration: neteditConfiguration")
