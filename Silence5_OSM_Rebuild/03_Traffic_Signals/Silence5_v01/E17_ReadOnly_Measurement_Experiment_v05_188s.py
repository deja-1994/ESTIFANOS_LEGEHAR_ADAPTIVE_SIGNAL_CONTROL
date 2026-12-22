# -*- coding: utf-8 -*-
"""
E17 v05: Read-only measurement experiment for the verified 188-second Estifanos-Legehar network.

Purpose
-------
1. Inspect the current Silence5 SUMO network and route demand.
2. Verify the three TLS junctions and all incoming lanes.
3. Generate E2 lane-area detectors without editing the network or routes.
4. Run the existing fixed-time signal program through TraCI.
5. Record vehicle routes, approach states, movement intentions and passage events.
6. Compare E2 detector vehicle IDs against independent TraCI lane observations.
7. Record downstream edge states and runtime TLS controlled-link mappings.

This script does not call any traffic-light set/control method.
It does not modify the network XML or route XML.

Expected local inputs
--------------------
Silence5.net.xml
Silence5.rou.xml

Default simulation settings follow the documented E16 run:
begin=0, end=7200, step-length=1, seed=42, time-to-teleport=-1.

Run from PyCharm or a terminal:
    python E17_ReadOnly_Measurement_Experiment.py

Optional:
    python E17_ReadOnly_Measurement_Experiment.py --gui
    python E17_ReadOnly_Measurement_Experiment.py --build-only
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import sys
import time
import xml.etree.ElementTree as ET

from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


DEFAULT_BASE_DIR = Path(
    r"C:\Users\Administrator\PyCharmMiscProject"
    r"\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL"
    r"\Silence5_OSM_Rebuild"
    r"\03_Traffic_Signals"
    r"\Silence5_v01"
)

EXPECTED_TLS_LANE_COUNTS = {
    "Legehar": 15,
    "St.Joseph": 13,
    "St.Stephen": 16,
}

EXPECTED_NETWORK_SIGNATURE = {
    "edges": 171,
    "lanes": 376,
    "connections": 389,
    "traffic_light_junctions": 3,
    "incoming_lanes": 44,
}

# SHA-256 of the verified 7 December 2026 188-second network snapshot.
EXPECTED_NETWORK_SHA256 = (
    "1435d4dce638b93da74a6fd42151b11d"
    "ea68c4f573f59c0958566f1b8a44592a"
)

EXPECTED_ROUTE_SHA256 = (
    "aefa3bf08ac48f4f3424be1a0998701b"
    "8f2b9a75c3c9331354bbad55ec03792b"
)

EXPECTED_TLS_PHASE_DURATIONS = {
    "Legehar": [74, 3, 14, 3, 1, 71, 3, 14, 3, 2],
    "St.Joseph": [73, 3, 14, 3, 1, 73, 3, 14, 3, 1],
    "St.Stephen": [74, 3, 14, 3, 1, 71, 3, 14, 3, 2],
}

EXPECTED_TLS_OFFSETS = {
    "Legehar": 0.0,
    "St.Joseph": 0.0,
    "St.Stephen": 0.0,
}

EXPECTED_VEHICLE_COUNT = 8506

SPEED_HALTING_THRESHOLD = 0.1
E2_TIME_THRESHOLD = 1.0
E2_SPEED_THRESHOLD = 0.46
E2_JAM_THRESHOLD = 10.0


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def safe_id(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9_]+", "_", value)
    value = re.sub(r"_+", "_", value).strip("_")
    return value or "unnamed"


def fmt(value: float) -> str:
    # Preserve lane geometry closely enough to avoid a rounded detector
    # end position extending beyond the lane boundary.
    return f"{value:.9f}".rstrip("0").rstrip(".")


def direction_class(direction: str) -> str:
    mapping = {
        "s": "through",
        "l": "left",
        "r": "right",
        "t": "u_turn",
        "L": "partial_left",
        "R": "partial_right",
        "T": "other_turn",
    }
    return mapping.get(direction or "", "unknown")


def via_lane_to_edge(via_lane: str | None) -> str | None:
    if not via_lane:
        return None
    if "_" not in via_lane:
        return via_lane
    return via_lane.rsplit("_", 1)[0]


def write_csv(path: Path, fieldnames: list[str], rows) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def load_network(network_path: Path) -> dict:
    tree = ET.parse(network_path)
    root = tree.getroot()

    edge_map = {}
    lane_map = {}
    edge_lane_ids = defaultdict(dict)

    for edge in root.findall("edge"):
        edge_id = edge.get("id")
        if not edge_id:
            continue

        internal = edge.get("function") == "internal" or edge_id.startswith(":")
        lane_records = []

        for lane in edge.findall("lane"):
            lane_id = lane.get("id")
            if not lane_id:
                continue

            lane_index = int(lane.get("index", "0"))
            lane_length = float(lane.get("length", "0"))
            lane_speed = float(lane.get("speed", "0"))

            record = {
                "lane_id": lane_id,
                "edge_id": edge_id,
                "lane_index": lane_index,
                "length": lane_length,
                "speed": lane_speed,
                "internal": internal,
            }
            lane_map[lane_id] = record
            edge_lane_ids[edge_id][lane_index] = lane_id
            lane_records.append(record)

        edge_map[edge_id] = {
            "edge_id": edge_id,
            "internal": internal,
            "from_node": edge.get("from", ""),
            "to_node": edge.get("to", ""),
            "lanes": lane_records,
        }

    junctions = root.findall("junction")
    tls_junctions = [
        junction for junction in junctions
        if junction.get("type") == "traffic_light"
    ]

    connections = [dict(element.attrib) for element in root.findall("connection")]
    tl_logics = root.findall("tlLogic")

    return {
        "root": root,
        "edge_map": edge_map,
        "lane_map": lane_map,
        "edge_lane_ids": edge_lane_ids,
        "junctions": junctions,
        "tls_junctions": tls_junctions,
        "connections": connections,
        "tl_logics": tl_logics,
    }


def build_incoming_inventory(network: dict) -> tuple[list[dict], list[dict], dict]:
    edge_map = network["edge_map"]
    lane_map = network["lane_map"]
    edge_lane_ids = network["edge_lane_ids"]
    connections = network["connections"]

    incoming_rows = []
    movement_rows = []
    lane_to_tls = {}
    incoming_edges = set()
    incoming_lane_ids = set()
    tls_lane_counts = {}

    for junction in network["tls_junctions"]:
        tls_id = junction.get("id")
        lane_ids = junction.get("incLanes", "").split()
        tls_lane_counts[tls_id] = len(lane_ids)

        for lane_id in lane_ids:
            lane = lane_map.get(lane_id)
            if lane is None:
                raise RuntimeError(
                    f"Incoming lane listed by TLS but absent from lane definitions: {lane_id}"
                )

            edge_id = lane["edge_id"]
            lane_index = lane["lane_index"]
            incoming_edges.add(edge_id)
            incoming_lane_ids.add(lane_id)
            lane_to_tls[lane_id] = tls_id

            lane_connections = [
                connection for connection in connections
                if connection.get("from") == edge_id
                and int(connection.get("fromLane", "-1")) == lane_index
                and connection.get("to")
                and not connection.get("to", "").startswith(":")
            ]

            if not lane_connections:
                raise RuntimeError(
                    f"No external outgoing connection found for incoming lane {lane_id}"
                )

            unique_movements = {}
            controlled_count = 0
            uncontrolled_count = 0

            for connection in lane_connections:
                target_edge = connection.get("to", "")
                via_lane = connection.get("via", "")
                via_edge = via_lane_to_edge(via_lane)
                direction = connection.get("dir", "")
                link_index = connection.get("linkIndex", "")
                controlled = bool(connection.get("tl"))

                if controlled:
                    controlled_count += 1
                if connection.get("uncontrolled") == "1":
                    uncontrolled_count += 1

                movement_key = (target_edge, via_edge, direction)
                unique_movements[movement_key] = connection

                target_lane_index = int(connection.get("toLane", "-1"))
                target_lane_id = edge_lane_ids.get(target_edge, {}).get(
                    target_lane_index, ""
                )

                movement_rows.append({
                    "tls_id": tls_id,
                    "incoming_lane": lane_id,
                    "incoming_edge": edge_id,
                    "incoming_lane_index": lane_index,
                    "outgoing_edge": target_edge,
                    "outgoing_lane": target_lane_id,
                    "outgoing_lane_index": target_lane_index,
                    "via_lane": via_lane,
                    "via_internal_edge": via_edge or "",
                    "sumo_direction": direction,
                    "movement_class": direction_class(direction),
                    "controlled": controlled,
                    "uncontrolled_attribute": connection.get("uncontrolled", ""),
                    "link_index": link_index,
                    "connection_state": connection.get("state", ""),
                })

            movements_text = "; ".join(
                f"{target}|{direction_class(direction)}"
                for target, _, direction in sorted(unique_movements)
            )

            incoming_rows.append({
                "tls_id": tls_id,
                "incoming_lane": lane_id,
                "incoming_edge": edge_id,
                "lane_index": lane_index,
                "lane_length_m": lane["length"],
                "lane_speed_mps": lane["speed"],
                "distinct_movement_options": len(unique_movements),
                "controlled_connection_records": controlled_count,
                "uncontrolled_connection_records": uncontrolled_count,
                "movement_options": movements_text,
            })

    return incoming_rows, movement_rows, {
        "lane_to_tls": lane_to_tls,
        "incoming_edges": incoming_edges,
        "incoming_lane_ids": incoming_lane_ids,
        "tls_lane_counts": tls_lane_counts,
    }


def audit_route_file(
    route_path: Path,
    edge_map: dict,
    connections: list[dict],
    out_dir: Path,
) -> dict:
    tree = ET.parse(route_path)
    root = tree.getroot()

    route_definitions = {}
    for route in root.findall("route"):
        route_id = route.get("id")
        edge_text = route.get("edges", "")
        if route_id and edge_text:
            route_definitions[route_id] = edge_text.split()

    connection_pairs = set()
    for connection in connections:
        from_edge = connection.get("from", "")
        to_edge = connection.get("to", "")
        if (
            from_edge in edge_map
            and to_edge in edge_map
            and not edge_map[from_edge]["internal"]
            and not edge_map[to_edge]["internal"]
        ):
            connection_pairs.add((from_edge, to_edge))

    vehicle_rows = []
    vehicle_ids = []
    missing_edges = []
    invalid_pairs = []
    unresolved_routes = []

    for vehicle in root.findall("vehicle"):
        vehicle_id = vehicle.get("id", "")
        depart = vehicle.get("depart", "")
        route_element = vehicle.find("route")

        if route_element is not None and route_element.get("edges"):
            route_edges = route_element.get("edges", "").split()
        elif vehicle.get("route") in route_definitions:
            route_edges = route_definitions[vehicle.get("route")]
        else:
            route_edges = []

        vehicle_ids.append(vehicle_id)

        if not route_edges:
            unresolved_routes.append(vehicle_id)
        else:
            for edge_id in route_edges:
                if edge_id not in edge_map:
                    missing_edges.append((vehicle_id, edge_id))

            for first, second in zip(route_edges[:-1], route_edges[1:]):
                if (first, second) not in connection_pairs:
                    invalid_pairs.append((vehicle_id, first, second))

        vehicle_rows.append({
            "vehicle_id": vehicle_id,
            "scheduled_departure_s": depart,
            "route_edges": json.dumps(route_edges, ensure_ascii=False),
            "route_edge_count": len(route_edges),
        })

    duplicate_ids = [
        vehicle_id for vehicle_id, count in Counter(vehicle_ids).items()
        if count > 1
    ]

    write_csv(
        out_dir / "E17_scheduled_vehicle_inventory.csv",
        ["vehicle_id", "scheduled_departure_s", "route_edges", "route_edge_count"],
        vehicle_rows,
    )

    result = {
        "vehicle_definitions": len(vehicle_ids),
        "unique_vehicle_ids": len(set(vehicle_ids)),
        "duplicate_vehicle_ids": duplicate_ids,
        "unresolved_routes": len(unresolved_routes),
        "missing_route_edges": len(missing_edges),
        "invalid_route_transitions": len(invalid_pairs),
        "first_invalid_transitions": invalid_pairs[:25],
        "first_missing_edges": missing_edges[:25],
    }

    with (out_dir / "E17_route_audit.json").open(
        "w", encoding="utf-8"
    ) as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)

    if duplicate_ids:
        raise RuntimeError(f"Duplicate vehicle IDs in route file: {duplicate_ids[:10]}")

    if len(vehicle_ids) != EXPECTED_VEHICLE_COUNT:
        raise RuntimeError(
            f"Expected {EXPECTED_VEHICLE_COUNT} vehicles, found {len(vehicle_ids)}. "
            "Check that the correct Silence5.rou.xml is being used."
        )

    if unresolved_routes or missing_edges or invalid_pairs:
        raise RuntimeError(
            "Route audit failed. Inspect E17_route_audit.json and "
            "E17_scheduled_vehicle_inventory.csv before running E17."
        )

    return result


def generate_e2_additional_file(
    out_dir: Path,
    incoming_rows: list[dict],
    movement_rows: list[dict],
    lane_map: dict,
    period: int,
) -> tuple[Path, dict]:
    lane_output = (out_dir / "E17_e2_lane_output.xml").resolve().as_posix()
    movement_output = (out_dir / "E17_e2_movement_output.xml").resolve().as_posix()

    additional = ET.Element("additional")
    registry_rows = []
    detector_specs = {}

    # One full-immediate-lane detector for every incoming lane.
    for row in incoming_rows:
        lane_id = row["incoming_lane"]
        detector_id = "E17_LANE_" + safe_id(row["tls_id"] + "_" + lane_id)
        lane_length = float(row["lane_length_m"])

        if lane_length <= 0:
            raise RuntimeError(f"Invalid lane length for {lane_id}: {lane_length}")

        ET.SubElement(additional, "laneAreaDetector", {
            "id": detector_id,
            "lane": lane_id,
            "pos": "0",
            "length": fmt(lane_length),
            "period": str(period),
            "file": lane_output,
            "timeThreshold": fmt(E2_TIME_THRESHOLD),
            "speedThreshold": fmt(E2_SPEED_THRESHOLD),
            "jamThreshold": fmt(E2_JAM_THRESHOLD),
            "friendlyPos": "false",
        })

        spec = {
            "detector_id": detector_id,
            "detector_type": "lane",
            "tls_id": row["tls_id"],
            "lane_id": lane_id,
            "length_m": lane_length,
            "filter_edge": "",
            "filter_basis": "none",
            "target_edge": "",
        }
        detector_specs[detector_id] = spec
        registry_rows.append(spec)

    # For lanes with more than one movement, create movement-filtered detectors.
    by_lane = defaultdict(list)
    for row in movement_rows:
        by_lane[row["incoming_lane"]].append(row)

    for lane_id, options in by_lane.items():
        unique_options = {}
        for option in options:
            target = option["outgoing_edge"]
            via_edge = option["via_internal_edge"] or ""
            direction = option["sumo_direction"]
            key = (target, via_edge, direction)
            unique_options[key] = option

        if len(unique_options) <= 1:
            continue

        # A single internal edge must not be used as a filter for two different
        # outgoing edges. Such a detector would not uniquely identify a movement.
        via_targets = defaultdict(set)
        for target, via_edge, _ in unique_options:
            if via_edge:
                via_targets[via_edge].add(target)

        for (target, via_edge, direction), option in unique_options.items():
            if via_edge:
                if len(via_targets[via_edge]) > 1:
                    registry_rows.append({
                        "detector_id": "",
                        "detector_type": "movement_skipped",
                        "tls_id": option["tls_id"],
                        "lane_id": lane_id,
                        "length_m": lane_map[lane_id]["length"],
                        "filter_edge": via_edge,
                        "filter_basis": "ambiguous_internal_edge_reused",
                        "target_edge": target,
                    })
                    continue
                filter_edge = via_edge
                filter_basis = "immediate_internal_edge"
            else:
                filter_edge = target
                filter_basis = "external_route_edge_fallback"

            detector_id = (
                "E17_MOV_"
                + safe_id(option["tls_id"] + "_" + lane_id + "_" + filter_edge)
            )

            ET.SubElement(additional, "laneAreaDetector", {
                "id": detector_id,
                "lane": lane_id,
                "pos": "0",
                "length": fmt(float(lane_map[lane_id]["length"])),
                "period": str(period),
                "file": movement_output,
                "nextEdges": filter_edge,
                "timeThreshold": fmt(E2_TIME_THRESHOLD),
                "speedThreshold": fmt(E2_SPEED_THRESHOLD),
                "jamThreshold": fmt(E2_JAM_THRESHOLD),
                "friendlyPos": "false",
            })

            spec = {
                "detector_id": detector_id,
                "detector_type": "movement",
                "tls_id": option["tls_id"],
                "lane_id": lane_id,
                "length_m": float(lane_map[lane_id]["length"]),
                "filter_edge": filter_edge,
                "filter_basis": filter_basis,
                "target_edge": target,
            }
            detector_specs[detector_id] = spec
            registry_rows.append(spec)

    tree = ET.ElementTree(additional)
    ET.indent(tree, space="    ")
    add_path = out_dir / "E17_detectors.add.xml"
    tree.write(add_path, encoding="utf-8", xml_declaration=True)

    write_csv(
        out_dir / "E17_detector_registry.csv",
        [
            "detector_id", "detector_type", "tls_id", "lane_id",
            "length_m", "filter_edge", "filter_basis", "target_edge",
        ],
        registry_rows,
    )

    return add_path, {
        "detector_specs": detector_specs,
        "lane_detector_count": sum(
            1 for spec in detector_specs.values()
            if spec["detector_type"] == "lane"
        ),
        "movement_detector_count": sum(
            1 for spec in detector_specs.values()
            if spec["detector_type"] == "movement"
        ),
        "skipped_ambiguous_movement_detectors": sum(
            1 for row in registry_rows
            if row["detector_type"] == "movement_skipped"
        ),
    }


def write_static_inventories(
    out_dir: Path,
    network_path: Path,
    route_path: Path,
    network: dict,
    incoming_rows: list[dict],
    movement_rows: list[dict],
    route_audit: dict,
    detector_info: dict,
    args,
) -> dict:
    edge_map = network["edge_map"]
    lane_map = network["lane_map"]
    connections = network["connections"]
    tls_lane_counts = Counter(row["tls_id"] for row in incoming_rows)

    write_csv(
        out_dir / "E17_incoming_lane_inventory.csv",
        [
            "tls_id", "incoming_lane", "incoming_edge", "lane_index",
            "lane_length_m", "lane_speed_mps", "distinct_movement_options",
            "controlled_connection_records", "uncontrolled_connection_records",
            "movement_options",
        ],
        incoming_rows,
    )

    write_csv(
        out_dir / "E17_movement_connection_inventory.csv",
        [
            "tls_id", "incoming_lane", "incoming_edge", "incoming_lane_index",
            "outgoing_edge", "outgoing_lane", "outgoing_lane_index",
            "via_lane", "via_internal_edge", "sumo_direction", "movement_class",
            "controlled", "uncontrolled_attribute", "link_index", "connection_state",
        ],
        movement_rows,
    )

    program_rows = []
    for logic in network["tl_logics"]:
        phases = logic.findall("phase")
        durations = [float(phase.get("duration", "0")) for phase in phases]
        program_rows.append({
            "tls_id": logic.get("id", ""),
            "type": logic.get("type", ""),
            "program_id": logic.get("programID", ""),
            "offset_s": logic.get("offset", ""),
            "phase_count": len(phases),
            "cycle_length_s": sum(durations),
            "phase_durations_s": json.dumps(durations),
            "phase_states": json.dumps(
                [phase.get("state", "") for phase in phases]
            ),
        })

    write_csv(
        out_dir / "E17_tls_program_inventory.csv",
        [
            "tls_id", "type", "program_id", "offset_s",
            "phase_count", "cycle_length_s", "phase_durations_s", "phase_states",
        ],
        program_rows,
    )

    lane_with_multiple_movements = sum(
        1 for row in incoming_rows if row["distinct_movement_options"] > 1
    )
    lanes_with_controlled = sum(
        1 for row in incoming_rows if row["controlled_connection_records"] > 0
    )
    lanes_with_uncontrolled = sum(
        1 for row in incoming_rows if row["uncontrolled_connection_records"] > 0
    )
    lanes_with_both = sum(
        1 for row in incoming_rows
        if row["controlled_connection_records"] > 0
        and row["uncontrolled_connection_records"] > 0
    )

    signature = {
        "experiment": "E17_ReadOnly_Measurement",
        "created_local": datetime.now().isoformat(timespec="seconds"),
        "network_file": str(network_path),
        "network_sha256": sha256_file(network_path),
        "route_file": str(route_path),
        "route_sha256": sha256_file(route_path),
        "network_counts": {
            "edges": len(edge_map),
            "lanes": len(lane_map),
            "junctions": len(network["junctions"]),
            "connections": len(connections),
            "traffic_light_junctions": len(network["tls_junctions"]),
            "incoming_lanes": len(incoming_rows),
        },
        "incoming_lane_counts_by_tls": dict(tls_lane_counts),
        "movement_findings": {
            "lanes_with_multiple_movement_options": lane_with_multiple_movements,
            "lanes_with_controlled_movements": lanes_with_controlled,
            "lanes_with_uncontrolled_movements": lanes_with_uncontrolled,
            "lanes_with_both_controlled_and_uncontrolled": lanes_with_both,
        },
        "route_audit": route_audit,
        "detectors": detector_info,
        "simulation_settings": {
            "begin_s": 0,
            "end_s": args.end,
            "step_length_s": args.step_length,
            "seed": args.seed,
            "time_to_teleport_s": -1,
            "e2_output_period_s": args.e2_period,
            "e2_thresholds": {
                "time_threshold_s": E2_TIME_THRESHOLD,
                "speed_threshold_mps": E2_SPEED_THRESHOLD,
                "jam_threshold_m": E2_JAM_THRESHOLD,
            },
            "traci_halting_speed_threshold_mps": SPEED_HALTING_THRESHOLD,
            "signal_control": "read_only",
        },
        "interpretation_note": (
            "E2 detectors cover the immediate incoming lane only. "
            "They do not automatically represent the complete upstream queue-storage area."
        ),
    }

    with (out_dir / "E17_network_signature.json").open(
        "w", encoding="utf-8"
    ) as stream:
        json.dump(signature, stream, indent=2, ensure_ascii=False)

    return signature


def resolve_movement(
    road_id: str,
    lane_id: str,
    lane_index: int,
    route: tuple[str, ...],
    route_index: int,
    next_links,
    next_tls,
    lane_to_tls: dict,
    connection_index: dict,
    lane_map: dict,
) -> dict:
    tls_id = lane_to_tls.get(lane_id, "")
    if not tls_id:
        return {}

    if route_index < 0 or route_index + 1 >= len(route):
        return {
            "tls_id": tls_id,
            "incoming_edge": road_id,
            "incoming_lane": lane_id,
            "outgoing_edge": "",
            "sumo_direction": "",
            "movement_class": "unknown",
            "link_index": "",
            "link_index_candidates": "[]",
            "via_lane": "",
            "via_edge_candidates": [],
            "filter_edges": [],
            "movement_match_status": "next_route_edge_unavailable",
        }

    next_edge = route[route_index + 1]
    candidates = connection_index.get((road_id, lane_index, next_edge), [])

    if not candidates:
        return {
            "tls_id": tls_id,
            "incoming_edge": road_id,
            "incoming_lane": lane_id,
            "outgoing_edge": next_edge,
            "sumo_direction": "",
            "movement_class": "unknown",
            "link_index": "",
            "link_index_candidates": "[]",
            "via_lane": "",
            "via_edge_candidates": [],
            "filter_edges": [next_edge],
            "movement_match_status": "no_matching_network_connection",
        }

    next_link_vias = set()
    next_link_lanes = set()
    for link in next_links or ():
        if len(link) > 0 and link[0]:
            next_link_lanes.add(str(link[0]))
        if len(link) > 1 and link[1]:
            next_link_vias.add(str(link[1]))

    filtered = list(candidates)

    if next_link_vias:
        by_via = [c for c in filtered if c.get("via", "") in next_link_vias]
        if by_via:
            filtered = by_via

    if next_link_lanes:
        by_to_lane = [c for c in filtered if c.get("to_lane_id", "") in next_link_lanes]
        if by_to_lane:
            filtered = by_to_lane

    tls_indices = set()
    for item in next_tls or ():
        try:
            if str(item[0]) == tls_id:
                tls_indices.add(int(item[1]))
        except (IndexError, TypeError, ValueError):
            pass

    if tls_indices:
        by_index = [
            c for c in filtered
            if c.get("link_index") is not None
            and int(c["link_index"]) in tls_indices
        ]
        if by_index:
            filtered = by_index

    directions = sorted({
        c.get("dir", "") for c in filtered if c.get("dir", "")
    })
    link_indices = sorted({
        int(c["link_index"]) for c in filtered
        if c.get("link_index") is not None
    })
    via_lanes = sorted({
        c.get("via", "") for c in filtered if c.get("via", "")
    })
    via_edges = sorted({
        via_lane_to_edge(via) for via in via_lanes if via_lane_to_edge(via)
    })

    selected_direction = directions[0] if len(directions) == 1 else ""
    selected_link_index = link_indices[0] if len(link_indices) == 1 else ""

    if len(filtered) == 1:
        status = "unique_connection"
    elif len(via_lanes) == 1:
        status = "via_lane_resolved"
    elif len(link_indices) == 1:
        status = "link_index_resolved"
    else:
        status = "ambiguous_connection"

    return {
        "tls_id": tls_id,
        "incoming_edge": road_id,
        "incoming_lane": lane_id,
        "outgoing_edge": next_edge,
        "sumo_direction": selected_direction,
        "movement_class": direction_class(selected_direction),
        "link_index": selected_link_index,
        "link_index_candidates": json.dumps(link_indices),
        "via_lane": via_lanes[0] if len(via_lanes) == 1 else "",
        "via_edge_candidates": via_edges,
        "filter_edges": via_edges if via_edges else [next_edge],
        "movement_match_status": status,
    }


def load_sumo_tools(gui: bool):
    sumo_home = os.environ.get("SUMO_HOME")
    if sumo_home:
        tools_dir = Path(sumo_home) / "tools"
        if tools_dir.exists():
            sys.path.insert(0, str(tools_dir))

    try:
        import traci  # type: ignore
    except ImportError as error:
        raise RuntimeError(
            "TraCI could not be imported. Set SUMO_HOME to your SUMO 1.27.1 "
            "installation or install the SUMO Python tools in this environment."
        ) from error

    binary_name = "sumo-gui" if gui else "sumo"
    binary = shutil.which(binary_name)

    if not binary and sumo_home:
        candidate = Path(sumo_home) / "bin" / f"{binary_name}.exe"
        if candidate.exists():
            binary = str(candidate)

    if not binary:
        raise RuntimeError(
            f"Could not locate {binary_name}.exe. Check SUMO_HOME or the Windows PATH."
        )

    return traci, binary


def run_traci_experiment(
    args,
    network_path: Path,
    route_path: Path,
    additional_path: Path,
    network: dict,
    incoming_rows: list[dict],
    movement_rows: list[dict],
    inventory_maps: dict,
    detector_info: dict,
    out_dir: Path,
) -> dict:
    traci, sumo_binary = load_sumo_tools(args.gui)

    edge_map = network["edge_map"]
    lane_map = network["lane_map"]
    edge_lane_ids = network["edge_lane_ids"]
    connections = network["connections"]

    lane_to_tls = inventory_maps["lane_to_tls"]
    incoming_edges = inventory_maps["incoming_edges"]
    incoming_lane_ids = inventory_maps["incoming_lane_ids"]

    incoming_edge_to_tls = {}
    for lane_id, tls_id in lane_to_tls.items():
        incoming_edge_to_tls[lane_map[lane_id]["edge_id"]] = tls_id

    downstream_edges = sorted({
        row["outgoing_edge"] for row in movement_rows
        if row["outgoing_edge"] in edge_map
    })

    external_successors = defaultdict(set)
    for connection in connections:
        first = connection.get("from", "")
        second = connection.get("to", "")
        if (
            first in edge_map and second in edge_map
            and not edge_map[first]["internal"]
            and not edge_map[second]["internal"]
        ):
            external_successors[first].add(second)

    terminal_downstream = {
        edge_id: len(external_successors.get(edge_id, set())) == 0
        for edge_id in downstream_edges
    }

    # Index incoming-lane connections by edge, lane index and next route edge.
    connection_index = defaultdict(list)
    for connection in connections:
        from_edge = connection.get("from", "")
        to_edge = connection.get("to", "")
        if from_edge not in incoming_edges or to_edge not in edge_map:
            continue
        if edge_map[to_edge]["internal"]:
            continue

        try:
            from_lane_index = int(connection.get("fromLane", "-1"))
            to_lane_index = int(connection.get("toLane", "-1"))
        except ValueError:
            continue

        to_lane_id = edge_lane_ids.get(to_edge, {}).get(to_lane_index, "")
        record = dict(connection)
        record["link_index"] = (
            int(connection["linkIndex"]) if connection.get("linkIndex") else None
        )
        record["to_lane_id"] = to_lane_id
        connection_index[(from_edge, from_lane_index, to_edge)].append(record)

    # Output paths.
    vehicle_file = out_dir / "E17_inserted_vehicle_metadata.csv"
    reconciliation_file = out_dir / "E17_vehicle_reconciliation.csv"
    trajectory_file = out_dir / "E17_incoming_vehicle_trajectory.csv"
    passage_file = out_dir / "E17_intersection_passage_events.csv"
    lane_state_file = out_dir / "E17_incoming_lane_state.csv"
    downstream_file = out_dir / "E17_downstream_edge_state.csv"
    movement_state_file = out_dir / "E17_movement_state.csv"
    e2_state_file = out_dir / "E17_e2_detector_state.csv"
    e2_compare_file = out_dir / "E17_e2_traci_comparison.csv"
    tls_state_file = out_dir / "E17_tls_state.csv"
    controlled_links_file = out_dir / "E17_controlled_links_runtime.csv"

    summary_file = out_dir / "E17_summary.xml"
    tripinfo_file = out_dir / "E17_tripinfo.xml"
    vehroute_file = out_dir / "E17_vehroute.xml"

    command = [
        sumo_binary,
        "--net-file", str(network_path),
        "--route-files", str(route_path),
        "--additional-files", str(additional_path),
        "--begin", "0",
        "--end", str(args.end),
        "--step-length", str(args.step_length),
        "--seed", str(args.seed),
        "--time-to-teleport", "-1",
        "--summary-output", str(summary_file),
        "--summary-output.period", "1",
        "--tripinfo-output", str(tripinfo_file),
        "--tripinfo-output.write-unfinished", "true",
        "--tripinfo-output.write-undeparted", "true",
        "--vehroute-output", str(vehroute_file),
        "--vehroute-output.exit-times", "true",
        "--vehroute-output.sorted", "true",
        "--vehroute-output.route-length", "true",
        "--vehroute-output.write-unfinished", "true",
        "--vehroute-output.internal", "true",
        "--no-step-log", "true",
        "--duration-log.disable", "true",
    ]

    if args.gui:
        command.extend(["--start", "--quit-on-end", "true"])

    print("\nStarting read-only E17 SUMO/TraCI experiment...")
    print("SUMO binary:", sumo_binary)
    print("Network:", network_path)
    print("Routes:", route_path)
    print("Additional file:", additional_path)
    print("Output directory:", out_dir)

    # Scheduled IDs are read independently from the route file for reconciliation.
    route_root = ET.parse(route_path).getroot()
    scheduled_ids = {
        vehicle.get("id", "")
        for vehicle in route_root.findall("vehicle")
        if vehicle.get("id")
    }

    # CSV writers are opened before starting SUMO so failures leave useful headers.
    opened_streams = []
    connection = None
    try:
        def open_writer(path, fields):
            stream = path.open("w", newline="", encoding="utf-8-sig")
            opened_streams.append(stream)
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            return writer

        vehicle_writer = open_writer(vehicle_file, [
            "vehicle_id", "actual_departure_s", "departure_delay_s",
            "route_id", "vehicle_type", "route_edges",
        ])

        trajectory_writer = open_writer(trajectory_file, [
            "time_s", "vehicle_id", "road_id", "lane_id", "lane_index",
            "lane_position_m", "speed_mps", "route_index", "next_route_edge",
            "tls_id", "outgoing_edge", "sumo_direction", "movement_class",
            "link_index", "link_index_candidates", "via_lane",
            "movement_match_status",
        ])

        passage_writer = open_writer(passage_file, [
            "vehicle_id", "tls_id", "incoming_edge", "incoming_lane",
            "outgoing_edge", "sumo_direction", "movement_class",
            "link_index", "link_index_candidates", "via_lane",
            "passage_time_s", "passage_time_lower_s", "passage_time_upper_s",
            "route_index", "movement_match_status", "crossed_into_road_id",
        ])

        lane_state_writer = open_writer(lane_state_file, [
            "time_s", "tls_id", "lane_id", "edge_id",
            "vehicle_count", "halting_vehicle_count",
            "mean_speed_mps", "occupancy_percent",
        ])

        downstream_writer = open_writer(downstream_file, [
            "time_s", "edge_id", "vehicle_count", "halting_vehicle_count",
            "mean_speed_mps", "occupancy_percent", "network_terminal_edge",
        ])

        movement_state_writer = open_writer(movement_state_file, [
            "time_s", "tls_id", "incoming_lane", "incoming_edge",
            "outgoing_edge", "sumo_direction", "movement_class",
            "link_index", "link_index_candidates",
            "upstream_vehicle_count", "upstream_halting_vehicle_count",
            "downstream_vehicle_count", "downstream_halting_vehicle_count",
            "downstream_mean_speed_mps", "downstream_occupancy_percent",
            "downstream_network_terminal",
        ])

        e2_state_writer = open_writer(e2_state_file, [
            "time_s", "detector_id", "detector_type", "tls_id",
            "lane_id", "filter_edge", "vehicle_count", "vehicle_ids",
            "mean_speed_mps", "occupancy_percent", "halting_vehicle_count",
            "jam_length_m", "jam_length_vehicles",
        ])

        e2_compare_writer = open_writer(e2_compare_file, [
            "time_s", "detector_id", "detector_type", "lane_id",
            "filter_edge", "filter_basis", "e2_vehicle_count",
            "traci_expected_vehicle_count", "matched_vehicle_count",
            "e2_only_count", "traci_only_count", "match_rate",
            "e2_mean_speed_mps", "traci_expected_mean_speed_mps",
            "mean_speed_abs_difference_mps",
            "e2_occupancy_percent", "traci_expected_occupancy_percent",
            "occupancy_abs_difference_percent",
            "e2_halting_vehicle_count", "traci_expected_halting_vehicle_count",
            "e2_only_ids", "traci_only_ids",
        ])

        tls_state_writer = open_writer(tls_state_file, [
            "time_s", "tls_id", "program_id", "phase_index",
            "phase_duration_s", "next_switch_s", "signal_state",
        ])

        controlled_writer = open_writer(controlled_links_file, [
            "tls_id", "link_index", "from_lane", "to_lane",
            "via_lane", "runtime_controlled_link",
        ])

        label = "E17_READ_ONLY"
        traci.start(command, label=label)
        connection = traci.getConnection(label)

        runtime_tls_ids = set(connection.trafficlight.getIDList())
        expected_tls_ids = set(inventory_maps["tls_lane_counts"])
        if runtime_tls_ids != expected_tls_ids:
            raise RuntimeError(
                f"Runtime TLS IDs differ from network XML. "
                f"XML={sorted(expected_tls_ids)}, runtime={sorted(runtime_tls_ids)}"
            )

        # Runtime controlled-link mapping from TraCI.
        runtime_link_map = defaultdict(list)
        for tls_id in sorted(runtime_tls_ids):
            groups = connection.trafficlight.getControlledLinks(tls_id)
            for link_index, group in enumerate(groups):
                for link in group:
                    from_lane = str(link[0]) if len(link) > 0 else ""
                    to_lane = str(link[1]) if len(link) > 1 else ""
                    via_lane = str(link[2]) if len(link) > 2 else ""
                    runtime_link_map[
                        (tls_id, from_lane, to_lane, via_lane)
                    ].append(link_index)
                    controlled_writer.writerow({
                        "tls_id": tls_id,
                        "link_index": link_index,
                        "from_lane": from_lane,
                        "to_lane": to_lane,
                        "via_lane": via_lane,
                        "runtime_controlled_link": True,
                    })

        # Validate XML-controlled connections against runtime getControlledLinks().
        controlled_check_rows = []
        for c in connections:
            tls_id = c.get("tl", "")
            if not tls_id:
                continue

            try:
                from_index = int(c.get("fromLane", "-1"))
                to_index = int(c.get("toLane", "-1"))
            except ValueError:
                continue

            from_lane = edge_lane_ids.get(c.get("from", ""), {}).get(from_index, "")
            to_lane = edge_lane_ids.get(c.get("to", ""), {}).get(to_index, "")
            via_lane = c.get("via", "")
            key = (tls_id, from_lane, to_lane, via_lane)
            runtime_indices = runtime_link_map.get(key, [])
            xml_index = c.get("linkIndex", "")

            controlled_check_rows.append({
                "tls_id": tls_id,
                "from_lane": from_lane,
                "to_lane": to_lane,
                "via_lane": via_lane,
                "xml_link_index": xml_index,
                "runtime_link_indices": json.dumps(runtime_indices),
                "exact_runtime_match": (
                    bool(runtime_indices)
                    and xml_index != ""
                    and int(xml_index) in runtime_indices
                ),
            })

        write_csv(
            out_dir / "E17_xml_vs_runtime_controlled_link_check.csv",
            [
                "tls_id", "from_lane", "to_lane", "via_lane",
                "xml_link_index", "runtime_link_indices", "exact_runtime_match",
            ],
            controlled_check_rows,
        )

        route_cache = {}
        previous_states = {}
        passage_keys = set()
        departed_ids = set()
        arrived_ids = set()
        teleport_start_ids = set()
        teleport_end_ids = set()
        collision_ids = set()
        passage_counts = Counter()
        unmatched_passages = 0
        e2_comparison_matches = 0
        e2_comparison_total = 0
        start_wall = time.time()

        detector_specs = detector_info["detector_specs"]

        # Confirm that SUMO actually loaded every generated E2 detector and
        # retained its intended lane, position and length.
        runtime_e2_ids = set(connection.lanearea.getIDList())
        e2_runtime_rows = []
        missing_e2_ids = []

        for detector_id, spec in detector_specs.items():
            if detector_id not in runtime_e2_ids:
                missing_e2_ids.append(detector_id)
                e2_runtime_rows.append({
                    "detector_id": detector_id,
                    "loaded": False,
                    "expected_lane_id": spec["lane_id"],
                    "runtime_lane_id": "",
                    "expected_length_m": spec["length_m"],
                    "runtime_length_m": "",
                    "runtime_position_m": "",
                    "geometry_match": False,
                })
                continue

            runtime_lane_id = connection.lanearea.getLaneID(detector_id)
            runtime_length = float(connection.lanearea.getLength(detector_id))
            runtime_position = float(connection.lanearea.getPosition(detector_id))
            geometry_match = (
                runtime_lane_id == spec["lane_id"]
                and abs(runtime_length - float(spec["length_m"])) <= 0.001
                and abs(runtime_position) <= 0.001
            )

            e2_runtime_rows.append({
                "detector_id": detector_id,
                "loaded": True,
                "expected_lane_id": spec["lane_id"],
                "runtime_lane_id": runtime_lane_id,
                "expected_length_m": spec["length_m"],
                "runtime_length_m": runtime_length,
                "runtime_position_m": runtime_position,
                "geometry_match": geometry_match,
            })

        write_csv(
            out_dir / "E17_e2_detector_runtime_check.csv",
            [
                "detector_id", "loaded", "expected_lane_id", "runtime_lane_id",
                "expected_length_m", "runtime_length_m", "runtime_position_m",
                "geometry_match",
            ],
            e2_runtime_rows,
        )

        geometry_mismatches = [
            row["detector_id"]
            for row in e2_runtime_rows
            if row["loaded"] and not row["geometry_match"]
        ]

        if missing_e2_ids or geometry_mismatches:
            raise RuntimeError(
                "E2 detector runtime validation failed. "
                f"Missing IDs={missing_e2_ids[:20]}; "
                f"geometry mismatches={geometry_mismatches[:20]}. "
                "Inspect E17_e2_detector_runtime_check.csv."
            )

        incoming_lane_by_id = {
            row["incoming_lane"]: row for row in incoming_rows
        }

        while connection.simulation.getTime() < args.end:
            connection.simulationStep()
            sim_time = float(connection.simulation.getTime())

            departed_ids.update(connection.simulation.getDepartedIDList())
            arrived_ids.update(connection.simulation.getArrivedIDList())
            teleport_start_ids.update(
                connection.simulation.getStartingTeleportIDList()
            )
            teleport_end_ids.update(
                connection.simulation.getEndingTeleportIDList()
            )
            collision_ids.update(
                connection.simulation.getCollidingVehiclesIDList()
            )

            # One active-vehicle ID query per step. Detailed TraCI calls are
            # restricted to vehicles currently on the 44 incoming lanes.
            current_ids = set(connection.vehicle.getIDList())
            vehicle_info = {}
            lane_vehicle_ids = {}
            current_approach_states = {}

            # Capture route and type metadata once, when each vehicle departs.
            for vehicle_id in connection.simulation.getDepartedIDList():
                if vehicle_id not in route_cache:
                    try:
                        route = tuple(connection.vehicle.getRoute(vehicle_id))
                        route_cache[vehicle_id] = route
                        vehicle_writer.writerow({
                            "vehicle_id": vehicle_id,
                            "actual_departure_s": connection.vehicle.getDeparture(vehicle_id),
                            "departure_delay_s": connection.vehicle.getDepartDelay(vehicle_id),
                            "route_id": connection.vehicle.getRouteID(vehicle_id),
                            "vehicle_type": connection.vehicle.getTypeID(vehicle_id),
                            "route_edges": json.dumps(route, ensure_ascii=False),
                        })
                    except Exception:
                        pass

            # Collect vehicle IDs from each incoming lane and observe each
            # vehicle only once, even if a detector or lane is referenced twice.
            for lane_id in sorted(incoming_lane_ids):
                ids = set(connection.lane.getLastStepVehicleIDs(lane_id))
                lane_vehicle_ids[lane_id] = ids

                for vehicle_id in ids:
                    if vehicle_id in vehicle_info:
                        continue

                    try:
                        lane_record = lane_map[lane_id]
                        road_id = lane_record["edge_id"]
                        lane_index = int(lane_record["lane_index"])
                        lane_position = float(
                            connection.vehicle.getLanePosition(vehicle_id)
                        )
                        speed = float(connection.vehicle.getSpeed(vehicle_id))
                        vehicle_length = float(
                            connection.vehicle.getLength(vehicle_id)
                        )
                        route_index = int(
                            connection.vehicle.getRouteIndex(vehicle_id)
                        )

                        if vehicle_id not in route_cache:
                            route = tuple(connection.vehicle.getRoute(vehicle_id))
                            route_cache[vehicle_id] = route
                            vehicle_writer.writerow({
                                "vehicle_id": vehicle_id,
                                "actual_departure_s": connection.vehicle.getDeparture(vehicle_id),
                                "departure_delay_s": connection.vehicle.getDepartDelay(vehicle_id),
                                "route_id": connection.vehicle.getRouteID(vehicle_id),
                                "vehicle_type": connection.vehicle.getTypeID(vehicle_id),
                                "route_edges": json.dumps(route, ensure_ascii=False),
                            })

                        route = route_cache[vehicle_id]
                        next_route_edge = ""
                        if 0 <= route_index < len(route) - 1:
                            next_route_edge = route[route_index + 1]

                        try:
                            next_links = connection.vehicle.getNextLinks(vehicle_id)
                        except Exception:
                            next_links = ()

                        try:
                            next_tls = connection.vehicle.getNextTLS(vehicle_id)
                        except Exception:
                            next_tls = ()

                        movement = resolve_movement(
                            road_id=road_id,
                            lane_id=lane_id,
                            lane_index=lane_index,
                            route=route,
                            route_index=route_index,
                            next_links=next_links,
                            next_tls=next_tls,
                            lane_to_tls=lane_to_tls,
                            connection_index=connection_index,
                            lane_map=lane_map,
                        )

                        trajectory_writer.writerow({
                            "time_s": sim_time,
                            "vehicle_id": vehicle_id,
                            "road_id": road_id,
                            "lane_id": lane_id,
                            "lane_index": lane_index,
                            "lane_position_m": lane_position,
                            "speed_mps": speed,
                            "route_index": route_index,
                            "next_route_edge": next_route_edge,
                            "tls_id": movement.get("tls_id", ""),
                            "outgoing_edge": movement.get("outgoing_edge", ""),
                            "sumo_direction": movement.get("sumo_direction", ""),
                            "movement_class": movement.get("movement_class", ""),
                            "link_index": movement.get("link_index", ""),
                            "link_index_candidates": movement.get(
                                "link_index_candidates", "[]"
                            ),
                            "via_lane": movement.get("via_lane", ""),
                            "movement_match_status": movement.get(
                                "movement_match_status", ""
                            ),
                        })

                        vehicle_info[vehicle_id] = {
                            "road_id": road_id,
                            "lane_id": lane_id,
                            "lane_index": lane_index,
                            "lane_position": lane_position,
                            "speed": speed,
                            "length": vehicle_length,
                            "route_index": route_index,
                            "route": route,
                            "next_route_edge": next_route_edge,
                            "movement": movement,
                        }

                        current_approach_states[vehicle_id] = {
                            "road_id": road_id,
                            "lane_id": lane_id,
                            "lane_index": lane_index,
                            "route_index": route_index,
                            "time_s": sim_time,
                            "movement": movement,
                        }

                    except Exception:
                        # A vehicle can leave a lane between TraCI queries.
                        continue

            # A passage is recorded when a vehicle leaves its previous
            # incoming edge. The vehicle may already be on another monitored
            # incoming edge at the next intersection in the current time step.
            # Therefore, compare road IDs even when it is present in
            # current_approach_states; do not skip it merely because it is
            # currently observed at another approach.
            for vehicle_id, previous in list(previous_states.items()):
                if vehicle_id in current_approach_states:
                    crossed_road_id = current_approach_states[vehicle_id]["road_id"]
                elif vehicle_id in current_ids:
                    try:
                        crossed_road_id = connection.vehicle.getRoadID(vehicle_id)
                    except Exception:
                        continue
                else:
                    continue

                if crossed_road_id == previous["road_id"]:
                    continue

                if not (
                    crossed_road_id.startswith(":")
                    or crossed_road_id in edge_map
                ):
                    continue

                tls_id = incoming_edge_to_tls.get(previous["road_id"], "")
                if not tls_id:
                    continue

                previous_movement = previous.get("movement", {})
                previous_route_index = previous.get("route_index", -1)
                event_key = (
                    vehicle_id, tls_id, previous["road_id"], previous_route_index
                )

                if event_key in passage_keys:
                    continue

                passage_keys.add(event_key)
                passage_counts[tls_id] += 1

                if not previous_movement.get("outgoing_edge"):
                    unmatched_passages += 1

                passage_writer.writerow({
                    "vehicle_id": vehicle_id,
                    "tls_id": tls_id,
                    "incoming_edge": previous["road_id"],
                    "incoming_lane": previous["lane_id"],
                    "outgoing_edge": previous_movement.get("outgoing_edge", ""),
                    "sumo_direction": previous_movement.get("sumo_direction", ""),
                    "movement_class": previous_movement.get(
                        "movement_class", "unknown"
                    ),
                    "link_index": previous_movement.get("link_index", ""),
                    "link_index_candidates": previous_movement.get(
                        "link_index_candidates", "[]"
                    ),
                    "via_lane": previous_movement.get("via_lane", ""),
                    "passage_time_s": sim_time,
                    "passage_time_lower_s": previous["time_s"],
                    "passage_time_upper_s": sim_time,
                    "route_index": previous_route_index,
                    "movement_match_status": previous_movement.get(
                        "movement_match_status", "unresolved"
                    ),
                    "crossed_into_road_id": crossed_road_id,
                })

            previous_states = current_approach_states

            # Incoming lane states from TraCI.
            incoming_lane_ids_by_tls = defaultdict(list)
            for lane_id, tls_id in lane_to_tls.items():
                incoming_lane_ids_by_tls[tls_id].append(lane_id)

            for lane_id, tls_id in lane_to_tls.items():
                try:
                    ids = lane_vehicle_ids.get(lane_id, set())
                    lane_state_writer.writerow({
                        "time_s": sim_time,
                        "tls_id": tls_id,
                        "lane_id": lane_id,
                        "edge_id": lane_map[lane_id]["edge_id"],
                        "vehicle_count": len(ids),
                        "halting_vehicle_count": connection.lane.getLastStepHaltingNumber(lane_id),
                        "mean_speed_mps": connection.lane.getLastStepMeanSpeed(lane_id),
                        "occupancy_percent": connection.lane.getLastStepOccupancy(lane_id),
                    })
                except Exception:
                    pass

            # Downstream states on all outgoing edges connected to the approaches.
            downstream_state = {}
            for edge_id in downstream_edges:
                try:
                    ids = set(connection.edge.getLastStepVehicleIDs(edge_id))
                    state = {
                        "vehicle_count": len(ids),
                        "halting_vehicle_count": connection.edge.getLastStepHaltingNumber(edge_id),
                        "mean_speed_mps": connection.edge.getLastStepMeanSpeed(edge_id),
                        "occupancy_percent": connection.edge.getLastStepOccupancy(edge_id),
                        "network_terminal": terminal_downstream.get(edge_id, False),
                    }
                    downstream_state[edge_id] = state

                    downstream_writer.writerow({
                        "time_s": sim_time,
                        "edge_id": edge_id,
                        **state,
                    })
                except Exception:
                    downstream_state[edge_id] = {
                        "vehicle_count": "",
                        "halting_vehicle_count": "",
                        "mean_speed_mps": "",
                        "occupancy_percent": "",
                        "network_terminal": terminal_downstream.get(edge_id, False),
                    }

            # Movement-level upstream and downstream states.
            movement_groups = defaultdict(list)
            for vehicle_id, info in vehicle_info.items():
                if info["lane_id"] not in incoming_lane_ids:
                    continue

                movement = info.get("movement", {})
                outgoing_edge = movement.get("outgoing_edge", "")
                tls_id = movement.get("tls_id", "")
                if not tls_id or not outgoing_edge:
                    continue

                key = (
                    tls_id,
                    info["lane_id"],
                    info["road_id"],
                    outgoing_edge,
                    movement.get("sumo_direction", ""),
                    movement.get("movement_class", "unknown"),
                    movement.get("link_index", ""),
                    movement.get("link_index_candidates", "[]"),
                )
                movement_groups[key].append((vehicle_id, info["speed"]))

            for key, members in movement_groups.items():
                (
                    tls_id, lane_id, incoming_edge, outgoing_edge,
                    direction, movement_class, link_index, link_candidates,
                ) = key

                downstream = downstream_state.get(outgoing_edge, {})
                movement_state_writer.writerow({
                    "time_s": sim_time,
                    "tls_id": tls_id,
                    "incoming_lane": lane_id,
                    "incoming_edge": incoming_edge,
                    "outgoing_edge": outgoing_edge,
                    "sumo_direction": direction,
                    "movement_class": movement_class,
                    "link_index": link_index,
                    "link_index_candidates": link_candidates,
                    "upstream_vehicle_count": len(members),
                    "upstream_halting_vehicle_count": sum(
                        1 for _, speed in members if speed < SPEED_HALTING_THRESHOLD
                    ),
                    "downstream_vehicle_count": downstream.get("vehicle_count", ""),
                    "downstream_halting_vehicle_count": downstream.get(
                        "halting_vehicle_count", ""
                    ),
                    "downstream_mean_speed_mps": downstream.get("mean_speed_mps", ""),
                    "downstream_occupancy_percent": downstream.get(
                        "occupancy_percent", ""
                    ),
                    "downstream_network_terminal": downstream.get(
                        "network_terminal", ""
                    ),
                })

            # E2 detector measurements and independent TraCI ID comparison.
            for detector_id, spec in detector_specs.items():
                lane_id = spec["lane_id"]
                try:
                    e2_ids = set(
                        connection.lanearea.getLastStepVehicleIDs(detector_id)
                    )
                    e2_count = connection.lanearea.getLastStepVehicleNumber(detector_id)
                    e2_speed = connection.lanearea.getLastStepMeanSpeed(detector_id)
                    e2_occupancy = connection.lanearea.getLastStepOccupancy(detector_id)
                    e2_halting = connection.lanearea.getLastStepHaltingNumber(detector_id)
                    e2_jam_m = connection.lanearea.getJamLengthMeters(detector_id)
                    e2_jam_v = connection.lanearea.getJamLengthVehicle(detector_id)

                    e2_state_writer.writerow({
                        "time_s": sim_time,
                        "detector_id": detector_id,
                        "detector_type": spec["detector_type"],
                        "tls_id": spec["tls_id"],
                        "lane_id": lane_id,
                        "filter_edge": spec["filter_edge"],
                        "vehicle_count": e2_count,
                        "vehicle_ids": json.dumps(sorted(e2_ids)),
                        "mean_speed_mps": e2_speed,
                        "occupancy_percent": e2_occupancy,
                        "halting_vehicle_count": e2_halting,
                        "jam_length_m": e2_jam_m,
                        "jam_length_vehicles": e2_jam_v,
                    })

                    traci_lane_ids = set(lane_vehicle_ids.get(lane_id, set()))

                    if spec["detector_type"] == "lane":
                        expected_ids = traci_lane_ids
                    elif spec["filter_basis"] == "immediate_internal_edge":
                        expected_ids = set()
                        for vehicle_id in traci_lane_ids:
                            movement = vehicle_info.get(vehicle_id, {}).get(
                                "movement", {}
                            )
                            if spec["filter_edge"] in movement.get(
                                "via_edge_candidates", []
                            ):
                                expected_ids.add(vehicle_id)
                    else:
                        expected_ids = set()
                        for vehicle_id in traci_lane_ids:
                            movement = vehicle_info.get(vehicle_id, {}).get(
                                "movement", {}
                            )
                            if movement.get("outgoing_edge") == spec["target_edge"]:
                                expected_ids.add(vehicle_id)

                    matched = e2_ids.intersection(expected_ids)
                    e2_only = e2_ids.difference(expected_ids)
                    traci_only = expected_ids.difference(e2_ids)
                    union = e2_ids.union(expected_ids)
                    match_rate = (
                        len(matched) / len(union) if union else 1.0
                    )

                    expected_vehicle_states = [
                        vehicle_info[vehicle_id]
                        for vehicle_id in expected_ids
                        if vehicle_id in vehicle_info
                    ]
                    if expected_vehicle_states:
                        traci_expected_speed = sum(
                            item["speed"] for item in expected_vehicle_states
                        ) / len(expected_vehicle_states)
                        traci_expected_occupancy = (
                            sum(item["length"] for item in expected_vehicle_states)
                            / float(spec["length_m"])
                            * 100.0
                        )
                        traci_expected_halting = sum(
                            1 for item in expected_vehicle_states
                            if item["speed"] < SPEED_HALTING_THRESHOLD
                        )
                    else:
                        traci_expected_speed = ""
                        traci_expected_occupancy = 0.0
                        traci_expected_halting = 0

                    speed_difference = (
                        abs(float(e2_speed) - traci_expected_speed)
                        if expected_vehicle_states and float(e2_speed) >= 0
                        else ""
                    )
                    occupancy_difference = (
                        abs(float(e2_occupancy) - traci_expected_occupancy)
                        if e2_occupancy is not None
                        else ""
                    )

                    e2_comparison_total += 1
                    if not e2_only and not traci_only:
                        e2_comparison_matches += 1

                    e2_compare_writer.writerow({
                        "time_s": sim_time,
                        "detector_id": detector_id,
                        "detector_type": spec["detector_type"],
                        "lane_id": lane_id,
                        "filter_edge": spec["filter_edge"],
                        "filter_basis": spec["filter_basis"],
                        "e2_vehicle_count": len(e2_ids),
                        "traci_expected_vehicle_count": len(expected_ids),
                        "matched_vehicle_count": len(matched),
                        "e2_only_count": len(e2_only),
                        "traci_only_count": len(traci_only),
                        "match_rate": match_rate,
                        "e2_mean_speed_mps": e2_speed,
                        "traci_expected_mean_speed_mps": traci_expected_speed,
                        "mean_speed_abs_difference_mps": speed_difference,
                        "e2_occupancy_percent": e2_occupancy,
                        "traci_expected_occupancy_percent": traci_expected_occupancy,
                        "occupancy_abs_difference_percent": occupancy_difference,
                        "e2_halting_vehicle_count": e2_halting,
                        "traci_expected_halting_vehicle_count": traci_expected_halting,
                        "e2_only_ids": json.dumps(sorted(e2_only)),
                        "traci_only_ids": json.dumps(sorted(traci_only)),
                    })

                except Exception as error:
                    e2_state_writer.writerow({
                        "time_s": sim_time,
                        "detector_id": detector_id,
                        "detector_type": spec["detector_type"],
                        "tls_id": spec["tls_id"],
                        "lane_id": lane_id,
                        "filter_edge": spec["filter_edge"],
                        "vehicle_count": "",
                        "vehicle_ids": "[]",
                        "mean_speed_mps": "",
                        "occupancy_percent": "",
                        "halting_vehicle_count": "",
                        "jam_length_m": "",
                        "jam_length_vehicles": "",
                    })

            # Read-only TLS state record. No signal setters are called.
            for tls_id in sorted(runtime_tls_ids):
                tls_state_writer.writerow({
                    "time_s": sim_time,
                    "tls_id": tls_id,
                    "program_id": connection.trafficlight.getProgram(tls_id),
                    "phase_index": connection.trafficlight.getPhase(tls_id),
                    "phase_duration_s": connection.trafficlight.getPhaseDuration(tls_id),
                    "next_switch_s": connection.trafficlight.getNextSwitch(tls_id),
                    "signal_state": connection.trafficlight.getRedYellowGreenState(tls_id),
                })

            if int(sim_time) % 300 == 0:
                elapsed = time.time() - start_wall
                print(
                    f"  t={sim_time:.0f}/{args.end:.0f}s | "
                    f"active={len(current_ids)} | departed={len(departed_ids)} | "
                    f"arrived={len(arrived_ids)} | passages={len(passage_keys)} | "
                    f"wall={elapsed:.1f}s"
                )

        # Close the TraCI connection after the full configured horizon.
        connection.close()
        connection = None

    finally:
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass

        for stream in opened_streams:
            try:
                stream.flush()
                stream.close()
            except Exception:
                pass

    reconciliation_rows = []
    for vehicle_id in sorted(scheduled_ids):
        was_departed = vehicle_id in departed_ids
        was_arrived = vehicle_id in arrived_ids
        if was_arrived:
            status = "arrived"
        elif was_departed:
            status = "departed_not_arrived"
        else:
            status = "not_departed"
        reconciliation_rows.append({
            "vehicle_id": vehicle_id,
            "scheduled_in_route_file": True,
            "departed": was_departed,
            "arrived": was_arrived,
            "status": status,
        })

    write_csv(
        reconciliation_file,
        ["vehicle_id", "scheduled_in_route_file", "departed", "arrived", "status"],
        reconciliation_rows,
    )

    run_summary = {
        "experiment": "E17_ReadOnly_Measurement",
        "end_time_s": args.end,
        "step_length_s": args.step_length,
        "seed": args.seed,
        "time_to_teleport_s": -1,
        "scheduled_vehicle_definitions": len(scheduled_ids),
        "vehicles_departed": len(departed_ids),
        "vehicles_arrived": len(arrived_ids),
        "vehicles_not_departed_by_end": len(scheduled_ids - departed_ids),
        "vehicles_not_arrived_by_end": len(scheduled_ids - arrived_ids),
        "departed_ids_not_in_route_file": len(departed_ids - scheduled_ids),
        "active_vehicles_at_end": len(current_ids),
        "teleport_start_vehicle_count": len(teleport_start_ids),
        "teleport_end_vehicle_count": len(teleport_end_ids),
        "collision_vehicle_count": len(collision_ids),
        "unique_vehicle_metadata_records": len(route_cache),
        "intersection_passage_events": len(passage_keys),
        "passage_events_by_tls": dict(passage_counts),
        "passage_events_without_resolved_outgoing_edge": unmatched_passages,
        "e2_traci_comparison_rows": e2_comparison_total,
        "e2_traci_exact_match_rows": e2_comparison_matches,
        "e2_traci_exact_match_fraction": (
            e2_comparison_matches / e2_comparison_total
            if e2_comparison_total else None
        ),
        "read_only_signal_control": True,
        "network_sha256": sha256_file(network_path),
        "route_sha256": sha256_file(route_path),
        "outputs": {
            "vehicle_metadata": str(vehicle_file),
            "vehicle_reconciliation": str(reconciliation_file),
            "incoming_trajectory": str(trajectory_file),
            "passage_events": str(passage_file),
            "incoming_lane_state": str(lane_state_file),
            "downstream_edge_state": str(downstream_file),
            "movement_state": str(movement_state_file),
            "e2_detector_state": str(e2_state_file),
            "e2_detector_runtime_check": str(
                out_dir / "E17_e2_detector_runtime_check.csv"
            ),
            "e2_traci_comparison": str(e2_compare_file),
            "tls_state": str(tls_state_file),
            "runtime_controlled_links": str(controlled_links_file),
            "summary_xml": str(summary_file),
            "tripinfo_xml": str(tripinfo_file),
            "vehroute_xml": str(vehroute_file),
        },
        "interpretation_limits": [
            "Passage time is detected at the first 1-second TraCI observation after leaving the incoming edge.",
            "E2 lane detectors cover the immediate incoming lane only.",
            "Downstream edge measurements may be shared by multiple upstream movements.",
            "Movement records with ambiguous link indices must not be used for Max Pressure until resolved.",
            "Zero teleports with time-to-teleport disabled does not prove absence of gridlock.",
        ],
    }

    with (out_dir / "E17_run_summary.json").open(
        "w", encoding="utf-8"
    ) as stream:
        json.dump(run_summary, stream, indent=2, ensure_ascii=False)

    return run_summary


def parse_args():
    parser = argparse.ArgumentParser(
        description="E17 read-only SUMO/TraCI measurement experiment"
    )
    parser.add_argument("--base-dir", type=Path, default=DEFAULT_BASE_DIR)
    parser.add_argument("--network", type=Path, default=None)
    parser.add_argument("--routes", type=Path, default=None)
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--e2-period", type=int, default=30)
    parser.add_argument("--gui", action="store_true")
    parser.add_argument("--build-only", action="store_true")
    # These match the documented E16 experiment settings.
    parser.set_defaults(end=7200.0, step_length=1.0, seed=42)
    return parser.parse_args()


def choose_output_directory(base_dir: Path, requested: Path | None) -> Path:
    if requested is not None:
        candidate = requested.resolve()
        if candidate.exists() and any(candidate.iterdir()):
            raise RuntimeError(
                f"Output directory is not empty: {candidate}. "
                "Choose a new directory to preserve previous results."
            )
        return candidate

    base_name = "E17_ReadOnly_Measurement_188s_20261207"
    candidate = base_dir / base_name
    run_number = 2

    while candidate.exists() and any(candidate.iterdir()):
        candidate = base_dir / f"{base_name}_run{run_number:02d}"
        run_number += 1

    return candidate.resolve()

def main():
    args = parse_args()

    base_dir = args.base_dir.resolve()
    network_path = (args.network or (base_dir / "Silence5.net.xml")).resolve()
    route_path = (args.routes or (base_dir / "Silence5.rou.xml")).resolve()
    out_dir = choose_output_directory(base_dir, args.out_dir)

    if not network_path.is_file():
        raise FileNotFoundError(f"Network file not found: {network_path}")
    if not route_path.is_file():
        raise FileNotFoundError(f"Route file not found: {route_path}")

    out_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 78)
    print("E17 v05: READ-ONLY 188s NETWORK, E2 AND TRACI MEASUREMENT EXPERIMENT")
    print("=" * 78)
    print("Network:", network_path)
    print("Routes:", route_path)
    print("Output:", out_dir)

    # Verify the exact network file, not only its structural counts.
    actual_network_sha256 = sha256_file(network_path)
    print("Network SHA-256:", actual_network_sha256)

    if actual_network_sha256.lower() != EXPECTED_NETWORK_SHA256.lower():
        raise RuntimeError(
            "The selected network is not byte-identical to the verified "
            "7 December 188-second network.\n"
            f"Expected SHA-256: {EXPECTED_NETWORK_SHA256}\n"
            f"Actual SHA-256:   {actual_network_sha256}\n"
            "Do not update the expected hash automatically. Check the selected "
            "network snapshot before continuing."
        )

    actual_route_sha256 = sha256_file(route_path)
    print("Route SHA-256:", actual_route_sha256)
    if actual_route_sha256.lower() != EXPECTED_ROUTE_SHA256.lower():
        raise RuntimeError(
            "The selected route file is not byte-identical to the verified "
            "7 December demand file.\n"
            f"Expected SHA-256: {EXPECTED_ROUTE_SHA256}\n"
            f"Actual SHA-256:   {actual_route_sha256}\n"
            "Do not update the expected hash automatically. Check the selected "
            "route snapshot before continuing."
        )

    network = load_network(network_path)

    # Confirm that this is the intended fixed-time 188-second programme.
    found_tls_programs = {}
    for logic in network["tl_logics"]:
        tls_id = logic.get("id", "")
        if tls_id not in EXPECTED_TLS_PHASE_DURATIONS:
            continue
        durations = [int(round(float(p.get("duration", "0")))) for p in logic.findall("phase")]
        offset = float(logic.get("offset", "0"))
        found_tls_programs[tls_id] = (durations, offset)

    if set(found_tls_programs) != set(EXPECTED_TLS_PHASE_DURATIONS):
        raise RuntimeError(
            "The selected network does not contain the three expected TLS programmes. "
            f"Found: {sorted(found_tls_programs)}"
        )

    for tls_id, expected_durations in EXPECTED_TLS_PHASE_DURATIONS.items():
        actual_durations, actual_offset = found_tls_programs[tls_id]
        if actual_durations != expected_durations:
            raise RuntimeError(
                f"Unexpected phase durations for {tls_id}: {actual_durations}; "
                f"expected {expected_durations}."
            )
        if abs(actual_offset - EXPECTED_TLS_OFFSETS[tls_id]) > 1e-9:
            raise RuntimeError(
                f"Unexpected offset for {tls_id}: {actual_offset}; "
                f"expected {EXPECTED_TLS_OFFSETS[tls_id]}."
            )

    incoming_rows, movement_rows, inventory_maps = build_incoming_inventory(network)

    signature_counts = {
        "edges": len(network["edge_map"]),
        "lanes": len(network["lane_map"]),
        "connections": len(network["connections"]),
        "traffic_light_junctions": len(network["tls_junctions"]),
        "incoming_lanes": len(incoming_rows),
    }

    print("\n--- NETWORK SIGNATURE ---")
    for key, value in signature_counts.items():
        print(f"{key:28s}: {value}")

    print("\n--- INCOMING LANES BY TLS ---")
    for tls_id, expected_count in EXPECTED_TLS_LANE_COUNTS.items():
        actual_count = inventory_maps["tls_lane_counts"].get(tls_id, 0)
        print(f"{tls_id:16s}: {actual_count} lanes (expected {expected_count})")

    if signature_counts != EXPECTED_NETWORK_SIGNATURE:
        raise RuntimeError(
            "The local network does not match the verified 7 December 188-second network signature.\n"
            f"Expected: {EXPECTED_NETWORK_SIGNATURE}\n"
            f"Found:    {signature_counts}\n"
            "Do not continue until the exact local 188-second Silence5 network has been checked."
        )

    if inventory_maps["tls_lane_counts"] != EXPECTED_TLS_LANE_COUNTS:
        raise RuntimeError(
            "Incoming lane counts do not match the verified network inventory."
        )

    route_audit = audit_route_file(
        route_path,
        network["edge_map"],
        network["connections"],
        out_dir,
    )

    print("\n--- ROUTE AUDIT ---")
    print(json.dumps(route_audit, indent=2))

    lane_map = network["lane_map"]
    additional_path, detector_info = generate_e2_additional_file(
        out_dir=out_dir,
        incoming_rows=incoming_rows,
        movement_rows=movement_rows,
        lane_map=lane_map,
        period=args.e2_period,
    )

    signature = write_static_inventories(
        out_dir=out_dir,
        network_path=network_path,
        route_path=route_path,
        network=network,
        incoming_rows=incoming_rows,
        movement_rows=movement_rows,
        route_audit=route_audit,
        detector_info=detector_info,
        args=args,
    )

    print("\n--- E2 DETECTOR DESIGN ---")
    print("Incoming-lane detectors:", detector_info["lane_detector_count"])
    print("Movement-filtered detectors:", detector_info["movement_detector_count"])
    print(
        "Skipped ambiguous movement detectors:",
        detector_info["skipped_ambiguous_movement_detectors"],
    )
    print("Additional file:", additional_path)

    if args.build_only:
        print("\nBUILD-ONLY COMPLETE. No SUMO simulation was started.")
        print("Inspect E17_incoming_lane_inventory.csv and E17_detector_registry.csv.")
        return

    run_summary = run_traci_experiment(
        args=args,
        network_path=network_path,
        route_path=route_path,
        additional_path=additional_path,
        network=network,
        incoming_rows=incoming_rows,
        movement_rows=movement_rows,
        inventory_maps=inventory_maps,
        detector_info=detector_info,
        out_dir=out_dir,
    )

    print("\n--- E17 RUN SUMMARY ---")
    print(json.dumps(run_summary, indent=2, ensure_ascii=False))
    print("\nE17 finished. Original network and route files were not modified.")
    print("Review E17_run_summary.json before treating the observer as validated.")


if __name__ == "__main__":
    main()
