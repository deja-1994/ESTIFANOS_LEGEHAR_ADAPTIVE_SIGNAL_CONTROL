
import gzip
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

RELATIVE_PATH = (
    "02_sumo_model/network/working/"
    "corridor_legehar_3lane.net.xml.gz"
)

LOCAL_PATH = Path(RELATIVE_PATH)


def load_xml(data):
    xml_bytes = gzip.decompress(data)
    root = ET.fromstring(xml_bytes)

    if root.tag != "net":
        raise ValueError(
            f"Expected network root 'net', got {root.tag!r}"
        )

    return root


def normalized(element):
    return (
        element.tag,
        tuple(sorted(element.attrib.items())),
        (element.text or "").strip(),
        tuple(normalized(child) for child in element),
    )


def identity(element):
    tag = element.tag
    attrs = element.attrib

    if tag == "connection":
        fields = (
            "from", "to", "fromLane", "toLane",
            "tl", "linkIndex", "via"
        )
        return (tag,) + tuple(attrs.get(k, "") for k in fields)

    if "id" in attrs:
        return (tag, attrs["id"])

    if tag == "roundabout":
        return (tag, attrs.get("nodes", ""))

    if tag == "location":
        return (tag,)

    return (tag, tuple(sorted(attrs.items())))


def make_index(root):
    index = {}
    counts = Counter()

    for element in root:
        base = identity(element)
        counts[base] += 1
        key = base + (counts[base],)
        index[key] = element

    return index


def describe(element):
    if element.tag == "connection":
        return (
            f"{element.get('from')}[{element.get('fromLane', '?')}]"
            f" -> {element.get('to')}[{element.get('toLane', '?')}]"
            f" tls={element.get('tl', '-')}"
            f" link={element.get('linkIndex', '-')}"
            f" dir={element.get('dir', '-')}"
        )

    return f"{element.tag} id={element.get('id', '(no id)')}"


local_root = load_xml(LOCAL_PATH.read_bytes())

remote_bytes = subprocess.run(
    ["git", "show", f"origin/master:{RELATIVE_PATH}"],
    check=True,
    capture_output=True
).stdout

remote_root = load_xml(remote_bytes)

local_index = make_index(local_root)
remote_index = make_index(remote_root)

local_keys = set(local_index)
remote_keys = set(remote_index)

added = local_keys - remote_keys
removed = remote_keys - local_keys
common = local_keys & remote_keys

modified = {
    key for key in common
    if normalized(local_index[key]) != normalized(remote_index[key])
}

print("LOCAL ROOT:", local_root.tag)
print("GITHUB ROOT:", remote_root.tag)
print("\nTOP-LEVEL ELEMENT COUNTS")
print("Local :", dict(Counter(e.tag for e in local_root)))
print("GitHub:", dict(Counter(e.tag for e in remote_root)))

groups = defaultdict(lambda: {"added": [], "removed": [], "modified": []})

for key in added:
    groups[key[0]]["added"].append(key)

for key in removed:
    groups[key[0]]["removed"].append(key)

for key in modified:
    groups[key[0]]["modified"].append(key)

print("\nSTRUCTURAL DIFFERENCES")

for tag in sorted(groups):
    changes = groups[tag]
    totals = tuple(len(changes[k]) for k in ("added", "removed", "modified"))

    print(
        f"\n{tag}: added={totals[0]}, "
        f"removed={totals[1]}, modified={totals[2]}"
    )

    for category in ("added", "removed", "modified"):
        for key in sorted(changes[category], key=str)[:15]:
            element = (
                local_index[key]
                if category != "removed"
                else remote_index[key]
            )
            print(f"  {category}: {describe(element)}")

        remaining = len(changes[category]) - 15
        if remaining > 0:
            print(f"  ... {remaining} more")

print("\nFOCUSED NETWORK ELEMENTS")

for target_id in ("224859351#0", "6952119961"):
    for label, index in (
        ("LOCAL", local_index),
        ("GITHUB", remote_index),
    ):
        matches = [
            element for element in index.values()
            if element.get("id") == target_id
        ]

        for element in matches:
            print(f"\n{label}: {describe(element)}")
            print("Attributes:", dict(element.attrib))

            if element.tag == "edge":
                for lane in element.findall("lane"):
                    print(
                        "  lane:",
                        lane.get("id"),
                        "length=", lane.get("length"),
                        "shape=", lane.get("shape")
                    )

print("\nRead-only comparison complete.")
print("No network files were modified by this script.")
