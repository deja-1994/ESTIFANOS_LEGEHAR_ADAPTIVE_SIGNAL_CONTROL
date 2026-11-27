#!/usr/bin/env python3
"""
Read-only, route-aware movement-level Max-Pressure observer for Silence5 FT90.

This script:
  * verifies exact network and route file identities;
  * reads actual SUMO external lane-to-lane connections;
  * builds edge-to-edge movement groups and TLS link-index mappings;
  * derives turn ratios from the assigned route file (not field observations);
  * uses TraCI vehicle route intentions to assign each vehicle to one movement;
  * records movement-specific halting queues and Varaiya (2013) weights;
  * reconciles movement counts against SUMO lane vehicle/halting counts.

It DOES NOT change traffic lights or control vehicles.
Saturation flows are deliberately left uncalibrated; therefore this is an
observer, not a complete saturation-flow-weighted Max-Pressure controller.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import xml.etree.ElementTree as ET

# ---------------------------------------------------------------------
# FIXED INPUT IDENTITY: stop if either file differs from the runtime-audited
# Silence5 FT90 network/route pair.
# ---------------------------------------------------------------------
MODEL_DIR = Path(os.environ.get(
    "EL_MODEL_DIR",
    r"C:\Users\Administrator\PyCharmMiscProject"
    r"\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL"
    r"\Silence5_OSM_Rebuild\03_Traffic_Signals"
    r"\Silence5_FT90_Visual_Editor_v01"
))
CONFIG_FILE = MODEL_DIR / "Silence5_FT90_Visual.sumocfg"

EXPECTED_NETWORK_SHA256 = (
    "b8dfda8432b11abab81877df2dcf36fe0e37af45ad1588f138efb4314203220f"
)
EXPECTED_ROUTE_SHA256 = (
    "45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba"
)

EXPECTED_TLS_LINKS = {
    "Legehar": 16,
    "St.Joseph": 16,
    "St.Stephen": 17,
}

SAMPLE_INTERVAL_S = 5.0
HALTING_SPEED_MPS = 0.1
MAX_SIMULATION_TIME_S = 7200.0

OUTPUT_ROOT = Path(os.environ.get(
    "EL_OBSERVER_OUTPUT_ROOT",
    str(
        MODEL_DIR.parent.parent
        / "05_MaxPressure_Observer"
        / "Silence5_MovementLevel_Observer_v01"
    ),
))

STUDY_TLS = set(EXPECTED_TLS_LINKS)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def read_config_inputs():
    if not CONFIG_FILE.is_file():
        raise FileNotFoundError(f"SUMO configuration not found: {CONFIG_FILE}")

    config_root = ET.parse(CONFIG_FILE).getroot()
    input_node = config_root.find("input")
    if input_node is None:
        raise RuntimeError("SUMO configuration has no <input> section.")

    net_node = input_node.find("net-file")
    route_node = input_node.find("route-files")
    if net_node is None or route_node is None:
        raise RuntimeError("Configuration must define net-file and route-files.")

    network_path = (MODEL_DIR / net_node.get("value")).resolve()
    route_values = [
        value.strip()
        for value in route_node.get("value", "").split(",")
        if value.strip()
    ]
    route_paths = [(MODEL_DIR / value).resolve() for value in route_values]

    if len(route_paths) != 1:
        raise RuntimeError(
            "This validated observer version expects exactly one route file; "
            f"configuration contains {len(route_paths)}."
        )

    route_path = route_paths[0]
    if not network_path.is_file():
        raise FileNotFoundError(network_path)
    if not route_path.is_file():
        raise FileNotFoundError(route_path)

    return network_path, route_path


def load_network(network_path: Path, route_path: Path):
    root = ET.parse(network_path).getroot()

    edge_info = {}
    lanes_by_edge = defaultdict(list)
    lane_index_by_id = {}
    lane_id_by_edge_index = defaultdict(dict)

    for edge in root.findall("edge"):
        edge_id = edge.get("id")
        if not edge_id or edge.get("function") == "internal":
            continue

        edge_info[edge_id] = {
            "from_node": edge.get("from"),
            "to_node": edge.get("to"),
            "function": edge.get("function", ""),
        }

        for lane in edge.findall("lane"):
            lane_id = lane.get("id")
            if lane_id:
                lane_index = int(lane.get("index", "0"))
                lanes_by_edge[edge_id].append(lane_id)
                lane_index_by_id[lane_id] = lane_index
                lane_id_by_edge_index[edge_id][lane_index] = lane_id

    tls_ids = {logic.get("id") for logic in root.findall("tlLogic")}

    # Actual external-to-external connections at a common junction.
    # Internal edges/connections are deliberately excluded.
    movement_connections = defaultdict(list)
    pair_to_movement = {}
    movements_by_from_edge = defaultdict(list)

    for connection in root.findall("connection"):
        from_edge = connection.get("from")
        to_edge = connection.get("to")

        if from_edge not in edge_info or to_edge not in edge_info:
            continue

        junction_id = edge_info[from_edge]["to_node"]
        next_junction = edge_info[to_edge]["from_node"]

        if not junction_id or junction_id != next_junction:
            continue

        movement_key = (junction_id, from_edge, to_edge)
        movement_connections[movement_key].append(connection.attrib)
        pair_to_movement[(from_edge, to_edge)] = movement_key

    for movement_key in movement_connections:
        movements_by_from_edge[movement_key[1]].append(movement_key)

    # Route demand: count each edge-to-edge route transition and each route end.
    route_root = ET.parse(route_path).getroot()
    route_transition_counts = Counter()
    route_terminal_counts = Counter()
    route_sequences = []

    for vehicle in route_root.findall("vehicle"):
        route_node = vehicle.find("route")
        if route_node is None:
            route_id = vehicle.get("route")
            raise RuntimeError(
                f"Vehicle {vehicle.get('id')} references route {route_id!r} "
                "instead of containing an inline route. This version expects "
                "the validated inline-route file."
            )

        sequence = route_node.get("edges", "").split()
        if not sequence:
            continue

        route_sequences.append(sequence)
        route_transition_counts.update(zip(sequence, sequence[1:]))
        route_terminal_counts[sequence[-1]] += 1

    # Route-departure denominators include both next-link movements and exits.
    route_departures_by_edge = Counter()
    for (from_edge, _to_edge), count in route_transition_counts.items():
        route_departures_by_edge[from_edge] += count
    for edge_id, count in route_terminal_counts.items():
        route_departures_by_edge[edge_id] += count

    # A route transition is considered mapped only if an actual SUMO connection
    # exists between the two external edges.
    unmatched_route_pairs = {
        pair: count
        for pair, count in route_transition_counts.items()
        if pair not in pair_to_movement
    }

    return {
        "root": root,
        "edge_info": edge_info,
        "lanes_by_edge": lanes_by_edge,
        "lane_index_by_id": lane_index_by_id,
        "lane_id_by_edge_index": lane_id_by_edge_index,
        "tls_ids": tls_ids,
        "movement_connections": movement_connections,
        "pair_to_movement": pair_to_movement,
        "movements_by_from_edge": movements_by_from_edge,
        "route_transition_counts": route_transition_counts,
        "route_terminal_counts": route_terminal_counts,
        "route_departures_by_edge": route_departures_by_edge,
        "route_sequences": route_sequences,
        "unmatched_route_pairs": unmatched_route_pairs,
    }

def expected_runtime_link_groups(model, tls_id):
    """Map each network XML linkIndex to its exact incoming/outgoing/via lanes."""
    groups = defaultdict(set)
    for movement_key, connections in model["movement_connections"].items():
        if movement_key[0] != tls_id:
            continue
        for connection in connections:
            if connection.get("tl") != tls_id or connection.get("linkIndex") is None:
                continue
            from_edge = connection["from"]
            to_edge = connection["to"]
            from_index = int(connection["fromLane"])
            to_index = int(connection["toLane"])
            try:
                from_lane = model["lane_id_by_edge_index"][from_edge][from_index]
                to_lane = model["lane_id_by_edge_index"][to_edge][to_index]
            except KeyError as error:
                raise RuntimeError(
                    f"Cannot resolve runtime lane identity for {tls_id} "
                    f"connection {connection}: {error}"
                ) from error
            via_lane = connection.get("via") or ""
            groups[int(connection["linkIndex"])].add(
                (from_lane, to_lane, via_lane)
            )
    return groups


def normalize_runtime_link_group(group):
    """Normalize TraCI link tuples for order-independent comparison."""
    return {
        tuple(str(value or "") for value in connection)
        for connection in group
    }


def movement_properties(model, movement_key):
    junction_id, from_edge, to_edge = movement_key
    connections = model["movement_connections"][movement_key]

    from_lanes = sorted({int(c["fromLane"]) for c in connections})
    to_lanes = sorted({int(c["toLane"]) for c in connections})
    controlled_connections = [c for c in connections if c.get("tl")]
    uncontrolled_connections = [c for c in connections if not c.get("tl")]
    link_indices = sorted({
        int(c["linkIndex"])
        for c in controlled_connections
        if c.get("linkIndex") is not None
    })

    denominator = model["route_departures_by_edge"].get(from_edge, 0)
    route_count = model["route_transition_counts"].get((from_edge, to_edge), 0)
    turn_ratio = route_count / denominator if denominator else None

    return {
        "movement_id": f"{junction_id}|{from_edge}|{to_edge}",
        "junction_id": junction_id,
        "from_edge": from_edge,
        "to_edge": to_edge,
        "study_tls": junction_id in STUDY_TLS,
        "connection_count": len(connections),
        "from_lane_indices": from_lanes,
        "to_lane_indices": to_lanes,
        "controlled_connection_count": len(controlled_connections),
        "uncontrolled_connection_count": len(uncontrolled_connections),
        "controlled": bool(controlled_connections) and not uncontrolled_connections,
        "partially_controlled": bool(controlled_connections) and bool(uncontrolled_connections),
        "tls_link_indices": link_indices,
        "lane_connection_records": [
            f"{c.get('fromLane')}->{c.get('toLane')}|"
            f"{c.get('tl', 'UNCONTROLLED')}|"
            f"{c.get('linkIndex', '')}|{c.get('via', '')}"
            for c in connections
        ],
        "route_transition_count": route_count,
        "route_departure_denominator": denominator,
        "route_turn_ratio": turn_ratio,
    }



def build_queue_specs(model):
    """Build unique observer queues; split partially controlled groups by lane."""
    specs = []
    by_movement = defaultdict(list)

    for movement_key in sorted(model["movement_connections"]):
        if movement_key[0] not in STUDY_TLS:
            continue

        connections = model["movement_connections"][movement_key]
        controlled_lanes = {
            int(c["fromLane"]) for c in connections if c.get("tl")
        }
        uncontrolled_lanes = {
            int(c["fromLane"]) for c in connections if not c.get("tl")
        }
        all_connection_lanes = controlled_lanes | uncontrolled_lanes
        partial = bool(controlled_lanes) and bool(uncontrolled_lanes)
        movement_id = (
            f"{movement_key[0]}|{movement_key[1]}|{movement_key[2]}"
        )

        if partial:
            # Split every lane on the incoming edge. Lanes without a legal
            # connection to this outgoing edge are retained as diagnostics,
            # not treated as signal-serviceable queues.
            edge_lane_indices = sorted(
                model["lane_index_by_id"][lane_id]
                for lane_id in model["lanes_by_edge"].get(movement_key[1], [])
            )
            for lane_index in edge_lane_indices:
                is_controlled = lane_index in controlled_lanes
                is_uncontrolled = lane_index in uncontrolled_lanes

                if is_controlled and is_uncontrolled:
                    control_class = "ambiguous"
                elif is_controlled:
                    control_class = "controlled"
                elif is_uncontrolled:
                    control_class = "uncontrolled"
                else:
                    control_class = "lane_unresolved"

                lane_link_indices = sorted({
                    int(c["linkIndex"])
                    for c in connections
                    if c.get("tl")
                    and int(c["fromLane"]) == lane_index
                    and c.get("linkIndex") is not None
                })

                spec = {
                    "queue_id": (
                        f"{movement_id}|{control_class}|lane{lane_index}"
                    ),
                    "movement_key": movement_key,
                    "base_movement_id": movement_id,
                    "from_lane_filter": lane_index,
                    "control_class": control_class,
                    "tls_link_indices": lane_link_indices,
                    "eligible_for_signal_pressure": control_class == "controlled",
                    "lane_resolved": control_class in ("controlled", "uncontrolled"),
                }
                specs.append(spec)
                by_movement[movement_key].append(spec)
        else:
            control_class = (
                "controlled" if controlled_lanes else "uncontrolled"
            )
            link_indices = sorted({
                int(c["linkIndex"])
                for c in connections
                if c.get("tl") and c.get("linkIndex") is not None
            })
            spec = {
                "queue_id": movement_id,
                "movement_key": movement_key,
                "base_movement_id": movement_id,
                "from_lane_filter": "",
                "control_class": control_class,
                "tls_link_indices": link_indices,
                "eligible_for_signal_pressure": bool(controlled_lanes),
                "lane_resolved": True,
            }
            specs.append(spec)
            by_movement[movement_key].append(spec)

    return specs, by_movement



def build_phase_conflict_rows(model):
    """Check protected-green foe pairs using each connection's via request index."""
    root = model["root"]
    request_maps = {}
    for junction in root.findall("junction"):
        junction_id = junction.get("id")
        request_maps[junction_id] = {
            int(req.get("index")): req.attrib
            for req in junction.findall("request")
        }

    def request_index(tls_id, via):
        prefix = f":{tls_id}_"
        if not via or not via.startswith(prefix):
            return None
        tail = via[len(prefix):]
        try:
            return int(tail.split("_", 1)[0])
        except (ValueError, IndexError):
            return None

    link_request_map = defaultdict(set)
    link_movement_map = defaultdict(list)
    for movement_key, connections in model["movement_connections"].items():
        tls_id = movement_key[0]
        if tls_id not in STUDY_TLS:
            continue
        for connection in connections:
            if connection.get("tl") != tls_id:
                continue
            if connection.get("linkIndex") is None:
                continue
            link_index = int(connection["linkIndex"])
            req_index = request_index(tls_id, connection.get("via"))
            if req_index is None:
                continue
            link_request_map[(tls_id, link_index)].add(req_index)
            link_movement_map[(tls_id, link_index)].append(
                f'{connection.get("from")}[{connection.get("fromLane")}]'
                f'->{connection.get("to")}[{connection.get("toLane")}]'
            )

    rows = []
    for logic in root.findall("tlLogic"):
        tls_id = logic.get("id")
        if tls_id not in STUDY_TLS:
            continue
        reqs = request_maps.get(tls_id, {})

        for phase_index, phase in enumerate(logic.findall("phase")):
            state = phase.get("state", "")
            protected_links = [
                i for i, char in enumerate(state) if char == "G"
            ]
            # Compare unique junction request pairs, not duplicate parallel
            # lane-level TLS link pairs that share the same request index.
            protected_requests = defaultdict(set)
            for link_index in protected_links:
                for req_index in link_request_map.get((tls_id, link_index), set()):
                    protected_requests[req_index].add(link_index)

            request_ids = sorted(protected_requests)
            for pos, req_a in enumerate(request_ids):
                for req_b in request_ids[pos + 1:]:
                    req_a_data = reqs.get(req_a)
                    req_b_data = reqs.get(req_b)
                    if not req_a_data or not req_b_data:
                        continue

                    foes_ab = req_a_data["foes"][-1 - req_b] == "1"
                    foes_ba = req_b_data["foes"][-1 - req_a] == "1"
                    if not (foes_ab or foes_ba):
                        continue

                    links_a = sorted(protected_requests[req_a])
                    links_b = sorted(protected_requests[req_b])
                    rows.append({
                        "tls_id": tls_id,
                        "phase_index": phase_index,
                        "duration_s": phase.get("duration", ""),
                        "signal_state": state,
                        "request_index_a": req_a,
                        "request_index_b": req_b,
                        "tls_link_indices_a": ";".join(map(str, links_a)),
                        "tls_link_indices_b": ";".join(map(str, links_b)),
                        "movement_a": " | ".join(
                            movement
                            for link in links_a
                            for movement in link_movement_map[(tls_id, link)]
                        ),
                        "movement_b": " | ".join(
                            movement
                            for link in links_b
                            for movement in link_movement_map[(tls_id, link)]
                        ),
                        "foes_a_to_b": foes_ab,
                        "foes_b_to_a": foes_ba,
                        "assessment": "UNRESOLVED_PROTECTED_GREEN_CONFLICT",
                    })

    return rows


def build_static_outputs(model, output_dir: Path, network_path: Path, route_path: Path):
    movement_rows = []
    properties = {}
    queue_specs, _queue_specs_by_movement = build_queue_specs(model)

    for movement_key in sorted(model["movement_connections"]):
        props = movement_properties(model, movement_key)
        properties[movement_key] = props
        if props["study_tls"]:
            movement_rows.append({
                **props,
                "from_lane_indices": ";".join(map(str, props["from_lane_indices"])),
                "to_lane_indices": ";".join(map(str, props["to_lane_indices"])),
                "tls_link_indices": ";".join(map(str, props["tls_link_indices"])),
                "lane_connection_records": ";".join(props["lane_connection_records"]),
                "controlled": str(props["controlled"]),
                "partially_controlled": str(props["partially_controlled"]),
            })

    write_csv(
        output_dir / "movement_mapping.csv",
        movement_rows,
        [
            "movement_id", "junction_id", "from_edge", "to_edge",
            "study_tls", "connection_count", "from_lane_indices",
            "to_lane_indices", "controlled_connection_count",
            "uncontrolled_connection_count", "controlled",
            "partially_controlled", "tls_link_indices", "lane_connection_records",
            "route_transition_count", "route_departure_denominator",
            "route_turn_ratio",
        ],
    )

    # Downstream movement map for each movement at the three study TLSs.
    downstream_rows = []
    for movement_key, props in properties.items():
        if not props["study_tls"]:
            continue

        downstream_edge = props["to_edge"]
        downstream_keys = model["movements_by_from_edge"].get(downstream_edge, [])
        denominator = model["route_departures_by_edge"].get(downstream_edge, 0)
        terminal_count = model["route_terminal_counts"].get(downstream_edge, 0)
        unmatched_count = sum(
            count for (from_edge, _to_edge), count
            in model["unmatched_route_pairs"].items()
            if from_edge == downstream_edge
        )

        if not downstream_keys:
            downstream_rows.append({
                "upstream_movement_id": props["movement_id"],
                "downstream_edge": downstream_edge,
                "downstream_junction": "",
                "downstream_to_edge": "",
                "route_turn_count": 0,
                "route_departure_denominator": denominator,
                "turn_ratio": 0.0 if denominator else "",
                "route_terminal_count": terminal_count,
                "route_terminal_share": (
                    terminal_count / denominator if denominator else ""
                ),
                "unmatched_route_transition_count": unmatched_count,
                "network_terminal_link": True,
            })
        else:
            for downstream_key in downstream_keys:
                next_props = properties[downstream_key]
                count = model["route_transition_counts"].get(
                    (downstream_edge, next_props["to_edge"]), 0
                )
                ratio = count / denominator if denominator else None
                downstream_rows.append({
                    "upstream_movement_id": props["movement_id"],
                    "downstream_edge": downstream_edge,
                    "downstream_junction": downstream_key[0],
                    "downstream_to_edge": next_props["to_edge"],
                    "route_turn_count": count,
                    "route_departure_denominator": denominator,
                    "turn_ratio": ratio if ratio is not None else "",
                    "route_terminal_count": terminal_count,
                    "route_terminal_share": (
                        terminal_count / denominator if denominator else ""
                    ),
                    "unmatched_route_transition_count": unmatched_count,
                    "network_terminal_link": False,
                })

    write_csv(
        output_dir / "downstream_movement_mapping.csv",
        downstream_rows,
        [
            "upstream_movement_id", "downstream_edge",
            "downstream_junction", "downstream_to_edge",
            "route_turn_count", "route_departure_denominator",
            "turn_ratio", "route_terminal_count", "route_terminal_share",
            "unmatched_route_transition_count", "network_terminal_link",
        ],
    )

    # Route-derived turning proportions across the entire network.
    turning_rows = []
    all_route_pairs = set(model["route_transition_counts"])
    all_route_pairs.update(model["pair_to_movement"])
    for from_edge, to_edge in sorted(all_route_pairs):
        denominator = model["route_departures_by_edge"].get(from_edge, 0)
        count = model["route_transition_counts"].get((from_edge, to_edge), 0)
        movement_key = model["pair_to_movement"].get((from_edge, to_edge))
        turning_rows.append({
            "from_edge": from_edge,
            "to_edge": to_edge,
            "junction_id": movement_key[0] if movement_key else "",
            "route_transition_count": count,
            "route_departure_denominator": denominator,
            "turn_ratio": count / denominator if denominator else "",
            "connection_mapped": movement_key is not None,
        })

    write_csv(
        output_dir / "route_turning_proportions.csv",
        turning_rows,
        [
            "from_edge", "to_edge", "junction_id",
            "route_transition_count", "route_departure_denominator",
            "turn_ratio", "connection_mapped",
        ],
    )

    route_validation_rows = []
    for (from_edge, to_edge), count in sorted(
        model["route_transition_counts"].items()
    ):
        movement_key = model["pair_to_movement"].get((from_edge, to_edge))
        route_validation_rows.append({
            "from_edge": from_edge,
            "to_edge": to_edge,
            "route_transition_count": count,
            "connection_mapped": movement_key is not None,
            "junction_id": movement_key[0] if movement_key else "",
        })
    write_csv(
        output_dir / "route_transition_validation.csv",
        route_validation_rows,
        [
            "from_edge", "to_edge", "route_transition_count",
            "connection_mapped", "junction_id",
        ],
    )

    # Terminal links are explicitly separated from internal movements.
    terminal_rows = []
    terminal_edge_ids = {
        edge_id for edge_id in model["edge_info"]
        if not model["movements_by_from_edge"].get(edge_id, [])
    } | set(model["route_terminal_counts"])
    for edge_id in sorted(terminal_edge_ids):
        terminal_count = model["route_terminal_counts"].get(edge_id, 0)
        denominator = model["route_departures_by_edge"].get(edge_id, 0)
        outgoing = model["movements_by_from_edge"].get(edge_id, [])
        terminal_rows.append({
            "edge_id": edge_id,
            "route_terminal_count": terminal_count,
            "route_departure_denominator": denominator,
            "route_terminal_share": terminal_count / denominator if denominator else "",
            "has_network_outgoing_movements": bool(outgoing),
            "network_terminal_link": not bool(outgoing),
        })

    write_csv(
        output_dir / "route_terminal_links.csv",
        terminal_rows,
        [
            "edge_id", "route_terminal_count",
            "route_departure_denominator", "route_terminal_share",
            "has_network_outgoing_movements", "network_terminal_link",
        ],
    )

    # Signal program phase states copied directly from the current network.
    phase_rows = []
    for logic in model["root"].findall("tlLogic"):
        tls_id = logic.get("id")
        for phase_index, phase in enumerate(logic.findall("phase")):
            state = phase.get("state", "")
            phase_rows.append({
                "tls_id": tls_id,
                "program_id": logic.get("programID", ""),
                "phase_index": phase_index,
                "duration_s": phase.get("duration", ""),
                "state": state,
                "green_tls_link_indices": ";".join(
                    str(i) for i, ch in enumerate(state) if ch in "Gg"
                ),
                "yellow_tls_link_indices": ";".join(
                    str(i) for i, ch in enumerate(state) if ch in "yY"
                ),
                "red_tls_link_indices": ";".join(
                    str(i) for i, ch in enumerate(state) if ch in "rR"
                ),
                "state_length": len(state),
            })

    write_csv(
        output_dir / "tls_phase_mapping.csv",
        phase_rows,
        [
            "tls_id", "program_id", "phase_index", "duration_s",
            "state", "green_tls_link_indices",
            "yellow_tls_link_indices", "red_tls_link_indices",
            "state_length",
        ],
    )

    queue_mapping_rows = []
    for spec in queue_specs:
        queue_mapping_rows.append({
            "queue_id": spec["queue_id"],
            "base_movement_id": spec["base_movement_id"],
            "tls_id": spec["movement_key"][0],
            "from_edge": spec["movement_key"][1],
            "to_edge": spec["movement_key"][2],
            "from_lane_filter": spec["from_lane_filter"],
            "control_class": spec["control_class"],
            "tls_link_indices": ";".join(map(str, spec["tls_link_indices"])),
            "eligible_for_signal_pressure": spec["eligible_for_signal_pressure"],
            "lane_resolved": spec["lane_resolved"],
        })
    write_csv(
        output_dir / "movement_queue_mapping.csv",
        queue_mapping_rows,
        [
            "queue_id", "base_movement_id", "tls_id", "from_edge",
            "to_edge", "from_lane_filter", "control_class",
            "tls_link_indices", "eligible_for_signal_pressure",
            "lane_resolved",
        ],
    )

    phase_conflict_rows = build_phase_conflict_rows(model)
    write_csv(
        output_dir / "phase_conflict_review.csv",
        phase_conflict_rows,
        [
            "tls_id", "phase_index", "duration_s", "signal_state",
            "request_index_a", "request_index_b",
            "tls_link_indices_a", "tls_link_indices_b",
            "movement_a", "movement_b",
            "foes_a_to_b", "foes_b_to_a", "assessment",
        ],
    )

    route_transition_total = sum(model["route_transition_counts"].values())
    route_terminal_total = sum(model["route_terminal_counts"].values())
    mapped_route_transition_total = sum(
        count for pair, count in model["route_transition_counts"].items()
        if pair in model["pair_to_movement"]
    )
    unmatched_route_transition_total = sum(model["unmatched_route_pairs"].values())

    summary = {
        "network_file": str(network_path),
        "network_sha256": sha256_file(network_path),
        "route_file": str(route_path),
        "route_sha256": sha256_file(route_path),
        "route_vehicle_count": len(model["route_sequences"]),
        "distinct_route_sequences": len({
            tuple(sequence) for sequence in model["route_sequences"]
        }),
        "external_edge_count": len(model["edge_info"]),
        "external_connection_movement_groups": len(model["movement_connections"]),
        "study_tls": sorted(STUDY_TLS),
        "study_tls_movement_groups": {
            tls: sum(1 for key in model["movement_connections"] if key[0] == tls)
            for tls in sorted(STUDY_TLS)
        },
        "study_tls_queue_groups": {
            tls: sum(1 for spec in queue_specs if spec["movement_key"][0] == tls)
            for tls in sorted(STUDY_TLS)
        },
        "study_tls_route_transition_occurrences": {
            tls: sum(
                count for (from_edge, to_edge), count in model["route_transition_counts"].items()
                if model["pair_to_movement"].get((from_edge, to_edge), (None,))[0] == tls
            )
            for tls in sorted(STUDY_TLS)
        },
        "route_transition_occurrences": route_transition_total,
        "mapped_route_transition_occurrences": mapped_route_transition_total,
        "unmatched_route_transition_occurrences": unmatched_route_transition_total,
        "route_terminal_occurrences": route_terminal_total,
        "protected_green_conflict_count": len(phase_conflict_rows),
        "route_turning_proportions_source": (
            "assigned route file; simulated demand specification, not field-observed turns"
        ),
        "queue_definition": (
            f"vehicle speed < {HALTING_SPEED_MPS} m/s on its current external edge, "
            "classified by its next route edge"
        ),
        "varaiya_weight_definition": (
            "w(l,m)=x(l,m)-sum_p r(m,p)*x(m,p); "
            "saturation-flow-weighted phase pressure is not computed"
        ),
        "saturation_flow_status": "NOT_CALIBRATED; no saturation flow values invented",
        "observer_only": True,
    }

    (output_dir / "static_audit_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )

    return properties, summary, queue_specs


def main():
    parser = argparse.ArgumentParser(
        description="Read-only Silence5 movement-level Max-Pressure observer."
    )
    parser.add_argument(
        "--static-only",
        action="store_true",
        help="Generate network/route movement maps without starting SUMO.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Explicit SUMO random seed for the dynamic observer run (default: 42).",
    )
    args = parser.parse_args()

    network_path, route_path = read_config_inputs()
    network_hash = sha256_file(network_path)
    route_hash = sha256_file(route_path)
    if network_hash.lower() != EXPECTED_NETWORK_SHA256:
        raise RuntimeError(
            "NETWORK HASH MISMATCH. Observer stopped without running.\n"
            f"Expected: {EXPECTED_NETWORK_SHA256}\nActual:   {network_hash}"
        )
    if route_hash.lower() != EXPECTED_ROUTE_SHA256:
        raise RuntimeError(
            "ROUTE HASH MISMATCH. Observer stopped without running.\n"
            f"Expected: {EXPECTED_ROUTE_SHA256}\nActual:   {route_hash}"
        )

    model = load_network(network_path, route_path)

    missing_tls = STUDY_TLS - model["tls_ids"]
    if missing_tls:
        raise RuntimeError(f"Expected TLS IDs missing from network: {sorted(missing_tls)}")

    # Static link-index inventory: every expected TLS link must have an XML
    # connection group, and every phase-state string must have matching width.
    for tls_id, expected_count in EXPECTED_TLS_LINKS.items():
        xml_groups = expected_runtime_link_groups(model, tls_id)
        if set(xml_groups) != set(range(expected_count)):
            raise RuntimeError(
                f"{tls_id}: XML linkIndex set {sorted(xml_groups)} does not "
                f"match expected range 0..{expected_count - 1}."
            )
        for logic in model["root"].findall("tlLogic"):
            if logic.get("id") != tls_id:
                continue
            for phase_index, phase in enumerate(logic.findall("phase")):
                if len(phase.get("state", "")) != expected_count:
                    raise RuntimeError(
                        f"{tls_id} phase {phase_index}: static state length "
                        f"{len(phase.get('state', ''))}, expected {expected_count}."
                    )

    run_stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = OUTPUT_ROOT / f"run_{run_stamp}"
    output_dir.mkdir(parents=True, exist_ok=False)

    properties, static_summary, queue_specs = build_static_outputs(
        model, output_dir, network_path, route_path
    )

    if args.static_only:
        print("\n========== STATIC OBSERVER AUDIT ==========")
        print("Output directory:", output_dir)
        print("Network SHA256:", network_hash)
        print("Route SHA256:", route_hash)
        print("Route vehicles:", static_summary["route_vehicle_count"])
        print("Distinct routes:", static_summary["distinct_route_sequences"])
        print("Study movement groups:", static_summary["study_tls_movement_groups"])
        print("Study queue groups:", static_summary["study_tls_queue_groups"])
        print("Mapped route transitions:", static_summary["mapped_route_transition_occurrences"])
        print("Unmatched route transitions:", static_summary["unmatched_route_transition_occurrences"])
        print("Protected-green conflicts:", static_summary["protected_green_conflict_count"])
        print("RESULT: STATIC MAPPING FILES GENERATED.")
        return

    if not os.environ.get("SUMO_HOME"):
        raise EnvironmentError("SUMO_HOME is not set.")

    sumo_home = Path(os.environ["SUMO_HOME"])
    sumo_binary = sumo_home / "bin" / "sumo.exe"
    if not sumo_binary.is_file():
        raise FileNotFoundError(f"SUMO executable not found: {sumo_binary}")

    sys.path.insert(0, str(sumo_home / "tools"))
    import traci

    # Runtime observer rows are keyed by actual network movements.
    study_movement_keys = sorted(
        key for key in model["movement_connections"] if key[0] in STUDY_TLS
    )
    movement_key_to_props = {
        key: properties[key] for key in study_movement_keys
    }
    queue_specs_by_movement = defaultdict(list)
    for spec in queue_specs:
        queue_specs_by_movement[spec["movement_key"]].append(spec)

    # Precompute downstream movements and their route-derived turning ratios.
    downstream_by_study_movement = {}
    for movement_key in study_movement_keys:
        downstream_edge = movement_key[2]
        downstream_keys = model["movements_by_from_edge"].get(downstream_edge, [])
        denominator = model["route_departures_by_edge"].get(downstream_edge, 0)
        downstream_by_study_movement[movement_key] = [
            (
                key,
                (
                    model["route_transition_counts"].get(
                        (downstream_edge, key[2]), 0
                    ) / denominator
                    if denominator else None
                ),
            )
            for key in downstream_keys
        ]

    incoming_edges_by_tls = defaultdict(set)
    for key in study_movement_keys:
        incoming_edges_by_tls[key[0]].add(key[1])

    # All movement groups, including unsignalized downstream nodes, are counted
    # so the downstream queue term is not restricted to the three TLSs.
    all_movement_keys = list(model["movement_connections"])
    pair_to_key = model["pair_to_movement"]

    movement_rows = []
    reconciliation_rows = []
    departed_ids = set()
    arrived_ids = set()
    teleport_started_ids = set()
    tls_runtime = {}
    errors = []
    started = False
    sampled_unmatched_study_vehicle_events = 0
    sampled_unmatched_network_vehicle_events = 0
    sampled_terminal_study_vehicle_events = 0

    os.chdir(MODEL_DIR)

    try:
        traci.start([
            str(sumo_binary),
            "-c", str(CONFIG_FILE),
            "--step-length", "1",
            "--end", str(int(MAX_SIMULATION_TIME_S)),
            "--seed", str(args.seed),
            "--no-step-log",
        ])
        started = True

        runtime_tls_ids = set(traci.trafficlight.getIDList())
        if runtime_tls_ids != STUDY_TLS:
            errors.append(
                f"Runtime TLS IDs differ: {sorted(runtime_tls_ids)}"
            )

        for tls_id, expected_count in EXPECTED_TLS_LINKS.items():
            controlled_links = traci.trafficlight.getControlledLinks(tls_id)
            actual_count = len(controlled_links)
            expected_groups = expected_runtime_link_groups(model, tls_id)
            link_mismatches = []
            if actual_count != expected_count:
                errors.append(
                    f"{tls_id}: runtime controlled-link count "
                    f"{actual_count}, expected {expected_count}"
                )

            if set(expected_groups) != set(range(actual_count)):
                errors.append(
                    f"{tls_id}: XML linkIndex set {sorted(expected_groups)} "
                    f"does not match runtime link positions 0..{actual_count - 1}"
                )

            for link_index, actual_group in enumerate(controlled_links):
                actual_set = normalize_runtime_link_group(actual_group)
                expected_set = expected_groups.get(link_index, set())
                if actual_set != expected_set:
                    detail = {
                        "link_index": link_index,
                        "expected": sorted(expected_set),
                        "actual": sorted(actual_set),
                    }
                    link_mismatches.append(detail)
                    errors.append(
                        f"{tls_id} linkIndex {link_index}: runtime lane tuple "
                        f"mismatch; expected={sorted(expected_set)} "
                        f"actual={sorted(actual_set)}"
                    )

            active_program = traci.trafficlight.getProgram(tls_id)
            runtime_logics = traci.trafficlight.getAllProgramLogics(tls_id)
            runtime_program_ids = {logic.programID for logic in runtime_logics}
            if active_program not in runtime_program_ids:
                errors.append(
                    f"{tls_id}: active program {active_program!r} is not in "
                    f"runtime program list {sorted(runtime_program_ids)}"
                )

            tls_runtime[tls_id] = {
                "controlled_link_groups": actual_count,
                "expected_controlled_link_groups": expected_count,
                "runtime_link_identity_mismatches": len(link_mismatches),
                "active_program": active_program,
            }

            # Check runtime phase-state widths against runtime link groups.
            for logic in runtime_logics:
                for phase_index, phase in enumerate(logic.phases):
                    if len(phase.state) != actual_count:
                        errors.append(
                            f"{tls_id} program {logic.programID} "
                            f"phase {phase_index}: state length mismatch"
                        )

        if errors:
            raise RuntimeError("Runtime TLS pre-check failed: " + "; ".join(errors))

        print("\n========== MOVEMENT-LEVEL OBSERVER ==========")
        print("Network:", network_path)
        print("Network SHA256:", network_hash)
        print("Routes:", route_path)
        print("Route SHA256:", route_hash)
        print("SUMO seed:", args.seed)
        print("Output:", output_dir)
        print("Route vehicles:", static_summary["route_vehicle_count"])
        print("Distinct route sequences:", static_summary["distinct_route_sequences"])
        print("Mapped route transitions:", static_summary["mapped_route_transition_occurrences"])
        print("Unmatched route transitions:", static_summary["unmatched_route_transition_occurrences"])
        print("TLS runtime:", json.dumps(tls_runtime, indent=2))

        if static_summary["unmatched_route_transition_occurrences"] > 0:
            print(
                "WARNING: some route transitions do not match an external "
                "SUMO connection; they will be reported as unassigned."
            )

        while (
            traci.simulation.getMinExpectedNumber() > 0
            and traci.simulation.getTime() < MAX_SIMULATION_TIME_S
        ):
            traci.simulationStep()
            sim_time = float(traci.simulation.getTime())

            departed_ids.update(traci.simulation.getDepartedIDList())
            arrived_ids.update(traci.simulation.getArrivedIDList())
            teleport_started_ids.update(
                traci.simulation.getStartingTeleportIDList()
            )

            sample_number = round(sim_time / SAMPLE_INTERVAL_S)
            if abs(sim_time - sample_number * SAMPLE_INTERVAL_S) > 1e-6:
                continue

            counts = defaultdict(lambda: {
                "total": 0,
                "halting": 0,
                "moving": 0,
                "lane_compatible": 0,
                "lane_incompatible": 0,
                "lane_incompatible_halting": 0,
            })
            queue_counts = defaultdict(lambda: {
                "total": 0,
                "halting": 0,
                "moving": 0,
                "lane_compatible": 0,
                "lane_incompatible": 0,
                "lane_incompatible_halting": 0,
            })
            edge_actual = defaultdict(lambda: {
                "vehicle_count": 0,
                "halting_count": 0,
            })

            # Independent lane-level SUMO counts for all study incoming edges.
            for tls_id, incoming_edges in incoming_edges_by_tls.items():
                for edge_id in incoming_edges:
                    for lane_id in model["lanes_by_edge"].get(edge_id, []):
                        edge_actual[(tls_id, edge_id)]["vehicle_count"] += (
                            traci.lane.getLastStepVehicleNumber(lane_id)
                        )
                        edge_actual[(tls_id, edge_id)]["halting_count"] += (
                            traci.lane.getLastStepHaltingNumber(lane_id)
                        )

            # Route-intent assignment: each active vehicle can enter only one
            # current-edge -> next-edge movement queue at a time.
            assigned_study_vehicle_ids = set()
            duplicate_assignment_count = 0
            unmatched_study_vehicle_count = 0
            terminal_study_vehicle_count = 0
            unmatched_network_vehicle_count = 0

            for vehicle_id in traci.vehicle.getIDList():
                current_edge = traci.vehicle.getRoadID(vehicle_id)
                if not current_edge or current_edge.startswith(":"):
                    continue
                if current_edge not in model["edge_info"]:
                    continue

                route = traci.vehicle.getRoute(vehicle_id)
                route_index = traci.vehicle.getRouteIndex(vehicle_id)
                if route_index < 0 or route_index >= len(route):
                    continue

                if route_index + 1 >= len(route):
                    if model["edge_info"][current_edge]["to_node"] in STUDY_TLS:
                        terminal_study_vehicle_count += 1
                    continue

                next_edge = route[route_index + 1]
                movement_key = pair_to_key.get((current_edge, next_edge))
                if movement_key is None:
                    unmatched_network_vehicle_count += 1
                    if model["edge_info"][current_edge]["to_node"] in STUDY_TLS:
                        unmatched_study_vehicle_count += 1
                    continue

                lane_index = traci.vehicle.getLaneIndex(vehicle_id)
                speed = traci.vehicle.getSpeed(vehicle_id)
                is_halting = speed < HALTING_SPEED_MPS

                movement_connections = model["movement_connections"][movement_key]
                compatible_lanes = {
                    int(connection["fromLane"])
                    for connection in movement_connections
                }
                lane_compatible = lane_index in compatible_lanes

                entry = counts[movement_key]
                entry["total"] += 1
                if is_halting:
                    entry["halting"] += 1
                else:
                    entry["moving"] += 1

                if lane_compatible:
                    entry["lane_compatible"] += 1
                else:
                    entry["lane_incompatible"] += 1
                    if is_halting:
                        entry["lane_incompatible_halting"] += 1

                if movement_key[0] in STUDY_TLS:
                    matched_specs = []
                    for spec in queue_specs_by_movement.get(movement_key, []):
                        lane_filter = spec["from_lane_filter"]
                        if lane_filter == "" or lane_index == lane_filter:
                            matched_specs.append(spec)

                    if len(matched_specs) != 1:
                        unmatched_study_vehicle_count += 1
                    else:
                        spec = matched_specs[0]
                        qentry = queue_counts[spec["queue_id"]]
                        qentry["total"] += 1
                        if is_halting:
                            qentry["halting"] += 1
                        else:
                            qentry["moving"] += 1

                        if spec["control_class"] == "lane_unresolved":
                            qentry["lane_incompatible"] += 1
                            if is_halting:
                                qentry["lane_incompatible_halting"] += 1
                        elif lane_compatible:
                            qentry["lane_compatible"] += 1
                        else:
                            qentry["lane_incompatible"] += 1
                            if is_halting:
                                qentry["lane_incompatible_halting"] += 1

                    if vehicle_id in assigned_study_vehicle_ids:
                        duplicate_assignment_count += 1
                    assigned_study_vehicle_ids.add(vehicle_id)

            # Movement queues and Varaiya movement weights for each study TLS.
            for spec in queue_specs:
                movement_key = spec["movement_key"]
                props = movement_key_to_props[movement_key]
                current = queue_counts[spec["queue_id"]]
                upstream_queue = current["halting"]

                downstream_edge = movement_key[2]
                downstream_keys = downstream_by_study_movement[movement_key]

                downstream_queue_total = 0
                downstream_route_intent_total = 0
                weighted_downstream_queue = 0.0
                ratio_sum = 0.0
                missing_ratio = False

                for downstream_key, ratio in downstream_keys:
                    downstream_count = counts[downstream_key]
                    downstream_queue_total += downstream_count["halting"]
                    downstream_route_intent_total += downstream_count["total"]

                    if ratio is None:
                        missing_ratio = True
                    else:
                        ratio_sum += ratio
                        weighted_downstream_queue += (
                            ratio * downstream_count["halting"]
                        )

                downstream_route_total = model["route_departures_by_edge"].get(
                    downstream_edge, 0
                )
                downstream_terminal_count = model["route_terminal_counts"].get(
                    downstream_edge, 0
                )
                downstream_unmatched_count = sum(
                    count for (from_edge, _to_edge), count
                    in model["unmatched_route_pairs"].items()
                    if from_edge == downstream_edge
                )
                downstream_terminal_share = (
                    downstream_terminal_count / downstream_route_total
                    if downstream_route_total else None
                )
                downstream_unmatched_share = (
                    downstream_unmatched_count / downstream_route_total
                    if downstream_route_total else None
                )

                # A complete weight requires route data for the downstream link
                # and no unmapped route transitions from that link.
                weight_valid = (
                    spec["lane_resolved"]
                    and downstream_route_total > 0
                    and not missing_ratio
                    and (downstream_unmatched_count == 0)
                )
                movement_weight = (
                    upstream_queue - weighted_downstream_queue
                    if weight_valid else ""
                )

                movement_rows.append({
                    "time_s": sim_time,
                    "tls_id": movement_key[0],
                    "movement_id": spec["queue_id"],
                    "base_movement_id": spec["base_movement_id"],
                    "queue_control_class": spec["control_class"],
                    "from_lane_filter": spec["from_lane_filter"],
                    "eligible_for_signal_pressure": spec["eligible_for_signal_pressure"],
                    "from_edge": movement_key[1],
                    "to_edge": movement_key[2],
                    "tls_link_indices": ";".join(
                        map(str, spec["tls_link_indices"])
                    ),
                    "controlled": spec["control_class"] == "controlled",
                    "partially_controlled": props["partially_controlled"],
                    "route_intent_vehicles": current["total"],
                    "halting_movement_queue_vehicles": upstream_queue,
                    "moving_route_intent_vehicles": current["moving"],
                    "lane_compatible_vehicles": current["lane_compatible"],
                    "lane_incompatible_vehicles": current["lane_incompatible"],
                    "lane_incompatible_halting_vehicles": current[
                        "lane_incompatible_halting"
                    ],
                    "downstream_edge": downstream_edge,
                    "downstream_movement_count": len(downstream_keys),
                    "downstream_route_intent_vehicles": downstream_route_intent_total,
                    "downstream_halting_movement_queues": downstream_queue_total,
                    "turn_weighted_downstream_queue": round(
                        weighted_downstream_queue, 6
                    ),
                    "downstream_turn_ratio_sum": round(ratio_sum, 8),
                    "downstream_route_terminal_share": (
                        downstream_terminal_share
                        if downstream_terminal_share is not None else ""
                    ),
                    "downstream_unmatched_route_share": (
                        downstream_unmatched_share
                        if downstream_unmatched_share is not None else ""
                    ),
                    "downstream_network_terminal": len(downstream_keys) == 0,
                    "varaiya_movement_weight_veh": movement_weight,
                    "weight_valid": weight_valid,
                    "saturation_flow_veh_h": "",
                    "saturation_flow_status": "NOT_CALIBRATED",
                    "queue_speed_threshold_mps": HALTING_SPEED_MPS,
                })

            # Reconcile route-intent assignment against actual SUMO lane states.
            for tls_id, incoming_edges in incoming_edges_by_tls.items():
                for edge_id in incoming_edges:
                    movement_keys = [
                        key for key in all_movement_keys if key[1] == edge_id
                    ]
                    assigned_total = sum(counts[key]["total"] for key in movement_keys)
                    assigned_halting = sum(
                        counts[key]["halting"] for key in movement_keys
                    )
                    actual = edge_actual[(tls_id, edge_id)]

                    reconciliation_rows.append({
                        "time_s": sim_time,
                        "tls_id": tls_id,
                        "incoming_edge": edge_id,
                        "sumo_lane_vehicle_count": actual["vehicle_count"],
                        "route_assigned_vehicle_count": assigned_total,
                        "unassigned_vehicle_count": (
                            actual["vehicle_count"] - assigned_total
                        ),
                        "sumo_lane_halting_count": actual["halting_count"],
                        "route_assigned_halting_count": assigned_halting,
                        "unassigned_halting_count": (
                            actual["halting_count"] - assigned_halting
                        ),
                        "reconciliation_pass": (
                            actual["vehicle_count"] == assigned_total
                            and actual["halting_count"] == assigned_halting
                        ),
                    })

            sampled_unmatched_study_vehicle_events += unmatched_study_vehicle_count
            sampled_unmatched_network_vehicle_events += unmatched_network_vehicle_count
            sampled_terminal_study_vehicle_events += terminal_study_vehicle_count

            if duplicate_assignment_count:
                errors.append(
                    f"Duplicate vehicle movement assignments at {sim_time}s: "
                    f"{duplicate_assignment_count}"
                )

            if int(sim_time) % 300 == 0:
                print(
                    f"Observed {sim_time:.0f}s | active={len(traci.vehicle.getIDList())} "
                    f"| arrived={len(arrived_ids)} "
                    f"| route-assigned study vehicles={len(assigned_study_vehicle_ids)}"
                )

        final_time = float(traci.simulation.getTime())
        remaining = int(traci.simulation.getMinExpectedNumber())

    finally:
        if started:
            traci.close()

    write_csv(
        output_dir / "movement_queue_timeseries.csv",
        movement_rows,
        [
            "time_s", "tls_id", "movement_id", "base_movement_id",
            "queue_control_class", "from_lane_filter",
            "eligible_for_signal_pressure", "from_edge", "to_edge",
            "tls_link_indices", "controlled", "partially_controlled",
            "route_intent_vehicles", "halting_movement_queue_vehicles",
            "moving_route_intent_vehicles", "lane_compatible_vehicles",
            "lane_incompatible_vehicles", "lane_incompatible_halting_vehicles",
            "downstream_edge", "downstream_movement_count",
            "downstream_route_intent_vehicles",
            "downstream_halting_movement_queues",
            "turn_weighted_downstream_queue", "downstream_turn_ratio_sum",
            "downstream_route_terminal_share",
            "downstream_unmatched_route_share",
            "downstream_network_terminal", "varaiya_movement_weight_veh",
            "weight_valid", "saturation_flow_veh_h",
            "saturation_flow_status", "queue_speed_threshold_mps",
        ],
    )

    write_csv(
        output_dir / "edge_queue_reconciliation_timeseries.csv",
        reconciliation_rows,
        [
            "time_s", "tls_id", "incoming_edge",
            "sumo_lane_vehicle_count", "route_assigned_vehicle_count",
            "unassigned_vehicle_count", "sumo_lane_halting_count",
            "route_assigned_halting_count", "unassigned_halting_count",
            "reconciliation_pass",
        ],
    )

    reconciliation_failures = sum(
        1 for row in reconciliation_rows
        if not row["reconciliation_pass"]
    )
    weights_invalid = sum(
        1 for row in movement_rows if not row["weight_valid"]
    )

    run_summary = {
        **static_summary,
        "runtime_tls": tls_runtime,
        "sumo_random_seed": args.seed,
        "simulation_end_time_s": final_time,
        "simulation_time_limit_s": MAX_SIMULATION_TIME_S,
        "departed_vehicle_count": len(departed_ids),
        "arrived_vehicle_count": len(arrived_ids),
        "remaining_expected_vehicle_count": remaining,
        "teleport_started_vehicle_count": len(teleport_started_ids),
        "sample_interval_s": SAMPLE_INTERVAL_S,
        "sample_count": len({
            row["time_s"] for row in movement_rows
        }),
        "movement_timeseries_rows": len(movement_rows),
        "edge_reconciliation_rows": len(reconciliation_rows),
        "edge_reconciliation_failures": reconciliation_failures,
        "invalid_varaiya_weight_rows": weights_invalid,
        "duplicate_vehicle_assignment_errors": errors,
        "sampled_unmatched_study_vehicle_events": sampled_unmatched_study_vehicle_events,
        "sampled_unmatched_network_vehicle_events": sampled_unmatched_network_vehicle_events,
        "sampled_terminal_study_vehicle_events": sampled_terminal_study_vehicle_events,
        "observer_only": True,
        "controller_enabled": False,
        "saturation_flow_status": "NOT_CALIBRATED",
        "interpretation": (
            "Movement queues are route-intent vehicles on the current external "
            "edge with speed < 0.1 m/s. Turning proportions are derived from "
            "the assigned route file, not observed field turning counts. "
            "Varaiya movement weights are reported only where downstream "
            "route proportions are complete. Saturation-flow-weighted phase "
            "pressure is intentionally not computed."
        ),
    }

    (output_dir / "run_summary.json").write_text(
        json.dumps(run_summary, indent=2), encoding="utf-8"
    )

    print("\n========== OBSERVER SUMMARY ==========")
    print("Output directory:", output_dir)
    print("Simulation end:", final_time, "s")
    print("Departed:", len(departed_ids))
    print("Arrived:", len(arrived_ids))
    print("Remaining expected:", remaining)
    print("Reconciliation rows:", len(reconciliation_rows))
    print("Reconciliation failures:", reconciliation_failures)
    print("Invalid movement-weight rows:", weights_invalid)

    if (
        reconciliation_failures == 0
        and not errors
        and remaining == 0
        and len(teleport_started_ids) == 0
        and static_summary["unmatched_route_transition_occurrences"] == 0
    ):
        print("RESULT: OBSERVER RUN COMPLETED; EDGE COUNTS RECONCILED; NO TELEPORTS.")
    else:
        print("RESULT: REVIEW REQUIRED. Do not use as validated MP evidence yet.")


if __name__ == "__main__":
    main()