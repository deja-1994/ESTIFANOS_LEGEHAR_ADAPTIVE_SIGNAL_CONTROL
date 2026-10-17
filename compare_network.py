
import gzip
import hashlib
import difflib
import subprocess
from pathlib import Path

path = Path("02_sumo_model/network/working/corridor_legehar_3lane.net.xml.gz")

local_xml = gzip.decompress(path.read_bytes()).decode("utf-8")

remote_gzip = subprocess.run(
    ["git", "show", f"origin/master:{path.as_posix()}"],
    capture_output=True,
    check=True
).stdout

remote_xml = gzip.decompress(remote_gzip).decode("utf-8")

print("Local XML SHA256:", hashlib.sha256(local_xml.encode()).hexdigest())
print("GitHub XML SHA256:", hashlib.sha256(remote_xml.encode()).hexdigest())
print("XML identical:", local_xml == remote_xml)

if local_xml != remote_xml:
    diff = list(difflib.unified_diff(
        remote_xml.splitlines(),
        local_xml.splitlines(),
        fromfile="origin/master",
        tofile="local",
        lineterm=""
    ))

    print("Changed diff lines:", len(diff))

    for line in diff[:100]:
        print(line[:350])
