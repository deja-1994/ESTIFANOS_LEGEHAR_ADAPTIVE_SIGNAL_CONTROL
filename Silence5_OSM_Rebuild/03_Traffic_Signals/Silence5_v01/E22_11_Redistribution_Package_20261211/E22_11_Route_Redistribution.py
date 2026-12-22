#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
E22.11: Constrained route redistribution for the Estifanos-Legehar corridor.

Purpose
-------
Reassign only those J10/J2 branch-ending trips for which a credible,
non-looping route to an existing signalized-intersection exit is available
while preserving the original route prefix up to the affected priority
junction.

This is a separate, versioned scenario. It does NOT modify the source
network, source route file, or source SUMO configuration.

Inputs (place beside this script)
---------------------------------
Silence5.net.xml
Silence5.rou.xml
E22_10_Demand_Calibration_Basis.xlsx
Silence5_FinalDemand.sumocfg

Outputs
-------
E22_11_Route_Redistribution_20261211/
    Silence5_E22_11_Redistributed.rou.xml
    Silence5_E22_11_Redistributed.sumocfg
    E22_11_Rerouted_Vehicles.csv
    E22_11_Not_Rerouted_Vehicles.csv
    E22_11_Exit_Allocation.csv
    E22_11_External_Entry_Check.csv
    E22_11_Internal_Approach_Route_Counts.csv
    E22_11_Summary.json
    E22_11_README.txt

Important methodological qualification
--------------------------------------
The exit allocation weights are taken from the route-derived OD prior in
E22.10. They are not observed destination counts. This is a proportional
initial assignment scenario, not proof of OD calibration or field validation.

The script preserves unavoidable through-flow at J10/J2. It does not force
zero traffic through either junction.

The script performs XML/connection checks. It does not execute SUMO.
"""

from pathlib import Path
from collections import Counter, defaultdict
import argparse
import csv
import hashlib
import heapq
import json
import math
import os
import random
import statistics
import sys
import xml.etree.ElementTree as ET

try:
    from openpyxl import load_workbook
except ImportError:
    raise SystemExit(
        "Missing dependency: openpyxl. Install it with: python -m pip install openpyxl"
    )

EXPECTED_NET_SHA256 = (
    "ca417cb3d8191b7bd568231b133d21e34d3321c60142d97c13847caf46b19e3f"
)
EXPECTED_ROU_SHA256 = (
    "aefa3bf08ac48f4f3424be1a0998701b8f2b9a75c3c9331354bbad55ec03792b"
)

J10_ID = "clusterJ10_cluster533591126_cluster10922141943_1740751627"
J2_ID = "clustercluster1656605665_5170751740_cluster271723034_5170751741"

# Only these terminal destinations are used as the proportional target set.
# Each is an existing route destination leaving a signalized intersection.
TARGET_EXITS = ("Gotera-Outgoing", "Bole-Outgoing", "Megenagna-Outgoing")

# Exact route patterns identified in the E22.9/E22.10 audit.
ELIGIBLE_PATTERNS = {
    ("E12", "Stadium-Outgoing"): ("J10_LEFT_BRANCH", "Stadium-Outgoing"),
    ("-163598660#1", "1176305611#0"): ("J2_LEFT_BRANCH", "1176305611#0"),
}

EXPECTED_PATTERN_COUNTS = {
    ("E12", "Stadium-Outgoing"): 423,
    ("-163598660#1", "1176305611#0"): 446,
    ("E12", "1176305612#2"): 215,
    ("-163598660#1", "717920971#2"): 235,
    ("Stadium-Outgoing", "Stadium-Incoming"): 53,
}

EXPECTED_VEHICLES = 8506
EXPECTED_ELIGIBLE = 869
SEED = 42
DEPARTURE_BIN_SECONDS = 900


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_network(path):
    root = ET.parse(path).getroot()
    edges = {}
    for edge in root.findall("edge"):
        if edge.get("function") == "internal":
            continue
        lanes = edge.findall("lane")
        length = float(lanes[0].get("length")) if lanes else 0.0
        edges[edge.get("id")] = {
            "from": edge.get("from"),
            "to": edge.get("to"),
            "length": length,
        }

    adjacency = defaultdict(set)
    for conn in root.findall("connection"):
        fr, to = conn.get("from"), conn.get("to")
        if fr in edges and to in edges:
            adjacency[fr].add(to)

    junction_types = {
        j.get("id"): j.get("type") for j in root.findall("junction")
    }
    tls_ids = {tl.get("id") for tl in root.findall("tlLogic")}
    return edges, adjacency, junction_types, tls_ids


def read_route_vehicles(path):
    root = ET.parse(path).getroot()
    vehicles = []
    ids = set()

    for vehicle in root.findall("vehicle"):
        vid = vehicle.get("id")
        if not vid or vid in ids:
            raise ValueError(f"Missing or duplicate vehicle ID: {vid!r}")
        ids.add(vid)

        routes = vehicle.findall("route")
        if len(routes) != 1:
            raise ValueError(
                f"Vehicle {vid} must have exactly one embedded route; found {len(routes)}"
            )

        route_elem = routes[0]
        edge_list = route_elem.get("edges", "").split()
        if len(edge_list) < 2:
            raise ValueError(f"Vehicle {vid} has a route with fewer than two edges")

        vehicles.append({
            "element": vehicle,
            "route_element": route_elem,
            "id": vid,
            "depart": float(vehicle.get("depart")),
            "origin": edge_list[0],
            "destination": edge_list[-1],
            "edges": edge_list,
        })

    return root, vehicles


def verify_workbook(path, vehicles, target_exit_counts):
    wb = load_workbook(path, data_only=True, read_only=True)
    required = {
        "External_Entry_Demand",
        "Internal_Passage_Targets",
        "Route_Derived_OD_Prior",
    }
    missing = required.difference(wb.sheetnames)
    if missing:
        raise ValueError(f"E22.10 workbook is missing sheets: {sorted(missing)}")

    # Verify all 32 external entry count cells in the calibration basis.
    ws = wb["External_Entry_Demand"]
    rows = list(ws.iter_rows(values_only=True))
    header = [str(x).strip() if x is not None else "" for x in rows[0]]
    idx = {name: i for i, name in enumerate(header)}

    needed = [
        "SUMO first edge", "Interval", "Observed entry count",
        "Route departures", "Difference", "Match"
    ]
    for name in needed:
        if name not in idx:
            raise ValueError(f"External_Entry_Demand missing column: {name}")

    interval_to_bin = {
        "08:00-08:15": 0,
        "08:15-08:30": 1,
        "08:30-08:45": 2,
        "08:45-09:00": 3,
    }

    departures = Counter()
    for v in vehicles:
        b = int(v["depart"] // DEPARTURE_BIN_SECONDS)
        if 0 <= b <= 3:
            departures[(v["origin"], b)] += 1

    external_checks = []
    for row in rows[1:]:
        if not row or row[idx["SUMO first edge"]] is None:
            continue
        edge = str(row[idx["SUMO first edge"]]).strip()
        interval = str(row[idx["Interval"]]).strip()
        if interval not in interval_to_bin:
            raise ValueError(f"Unexpected external interval in E22.10: {interval}")
        b = interval_to_bin[interval]
        observed = int(row[idx["Observed entry count"]])
        workbook_route = int(row[idx["Route departures"]])
        difference = int(row[idx["Difference"]])
        match = str(row[idx["Match"]]).strip()
        actual = departures[(edge, b)]

        external_checks.append({
            "SUMO_first_edge": edge,
            "interval": interval,
            "observed_entry_count": observed,
            "E22_10_route_departures": workbook_route,
            "current_route_departures_recalculated": actual,
            "difference_vs_observed": actual - observed,
            "E22_10_difference": difference,
            "E22_10_match": match,
            "recalculated_match": actual == observed,
        })

    if len(external_checks) != 32:
        raise ValueError(
            f"Expected 32 external approach/time cells in E22.10; found {len(external_checks)}"
        )
    bad_external = [x for x in external_checks if not x["recalculated_match"]]
    if bad_external:
        raise ValueError(
            "The current route file no longer reproduces all 32 external entry counts. "
            "Do not run E22.11 until this discrepancy is resolved."
        )

    # Reconstruct destination-exit weights from the route-derived OD prior.
    ws = wb["Route_Derived_OD_Prior"]
    rows = list(ws.iter_rows(values_only=True))
    header = [str(x).strip() if x is not None else "" for x in rows[0]]
    idx = {name: i for i, name in enumerate(header)}
    for name in ("Destination last edge", "Vehicle count"):
        if name not in idx:
            raise ValueError(f"Route_Derived_OD_Prior missing column: {name}")

    prior_counts = Counter()
    for row in rows[1:]:
        if not row or row[idx["Destination last edge"]] is None:
            continue
        dest = str(row[idx["Destination last edge"]]).strip()
        count = int(row[idx["Vehicle count"]])
        if dest in TARGET_EXITS:
            prior_counts[dest] += count

    wb.close()

    for exit_edge in TARGET_EXITS:
        if prior_counts[exit_edge] != target_exit_counts[exit_edge]:
            raise ValueError(
                f"E22.10 OD prior count for {exit_edge} "
                f"({prior_counts[exit_edge]}) does not match route-file count "
                f"({target_exit_counts[exit_edge]})."
            )

    return external_checks, prior_counts


def validate_original_routes(vehicles, edges, adjacency):
    missing_edges = []
    invalid_transitions = []
    for v in vehicles:
        for edge in v["edges"]:
            if edge not in edges:
                missing_edges.append((v["id"], edge))
        for a, b in zip(v["edges"], v["edges"][1:]):
            if b not in adjacency.get(a, set()):
                invalid_transitions.append((v["id"], a, b))

    if missing_edges:
        raise ValueError(f"Original route file contains missing network edges: {missing_edges[:10]}")
    if invalid_transitions:
        raise ValueError(
            f"Original route file contains invalid consecutive transitions: "
            f"{invalid_transitions[:10]}"
        )
    return len(missing_edges), len(invalid_transitions)


def dijkstra_edge_path(start, target, edges, adjacency):
    """Shortest edge-sequence path; weight is the length of each entered edge."""
    if start not in edges or target not in edges:
        return None

    queue = [(0.0, start)]
    dist = {start: 0.0}
    previous = {start: None}

    while queue:
        current_dist, edge = heapq.heappop(queue)
        if current_dist != dist.get(edge):
            continue
        if edge == target:
            break

        for next_edge in adjacency.get(edge, ()):
            weight = edges[next_edge]["length"]
            new_dist = current_dist + weight
            if new_dist < dist.get(next_edge, float("inf")):
                dist[next_edge] = new_dist
                previous[next_edge] = edge
                heapq.heappush(queue, (new_dist, next_edge))

    if target not in dist:
        return None

    path = []
    current = target
    while current is not None:
        path.append(current)
        current = previous[current]
    path.reverse()
    return path


def largest_remainder(total, weights):
    weight_sum = sum(weights.values())
    quotas = {k: total * v / weight_sum for k, v in weights.items()}
    allocation = {k: math.floor(v) for k, v in quotas.items()}
    remaining = total - sum(allocation.values())

    order = sorted(
        weights,
        key=lambda k: (quotas[k] - allocation[k], weights[k], k),
        reverse=True,
    )
    for key in order[:remaining]:
        allocation[key] += 1
    return allocation


def balanced_time_bin_matrix(row_counts, column_targets, weights, columns):
    """Integer allocation with exact departure-bin row totals and global exit totals."""
    weight_sum = sum(weights.values())
    quotas = [
        [row_counts[i] * weights[col] / weight_sum for col in columns]
        for i in range(len(row_counts))
    ]
    matrix = [[math.floor(x) for x in row] for row in quotas]

    row_deficits = [
        row_counts[i] - sum(matrix[i]) for i in range(len(row_counts))
    ]
    col_deficits = [
        column_targets[col] - sum(matrix[i][j] for i in range(len(row_counts)))
        for j, col in enumerate(columns)
    ]

    cells = sorted(
        [
            (quotas[i][j] - matrix[i][j], i, j)
            for i in range(len(row_counts))
            for j in range(len(columns))
        ],
        reverse=True,
    )

    while any(x > 0 for x in row_deficits) or any(x > 0 for x in col_deficits):
        progress = False
        for _, i, j in cells:
            if row_deficits[i] > 0 and col_deficits[j] > 0:
                matrix[i][j] += 1
                row_deficits[i] -= 1
                col_deficits[j] -= 1
                progress = True
        if not progress:
            raise ValueError(
                "Could not balance proportional allocations across departure bins."
            )

    return matrix


def route_distance(edge_list, edges):
    return sum(edges[e]["length"] for e in edge_list)


def write_csv(path, rows, fieldnames):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(
        description="E22.11 constrained J10/J2 route redistribution."
    )
    parser.add_argument("--network", default="Silence5.net.xml")
    parser.add_argument("--routes", default="Silence5.rou.xml")
    parser.add_argument("--workbook", default="E22_10_Demand_Calibration_Basis.xlsx")
    parser.add_argument("--config", default="Silence5_FinalDemand.sumocfg")
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent
    network_path = (base_dir / args.network).resolve()
    route_path = (base_dir / args.routes).resolve()
    workbook_path = (base_dir / args.workbook).resolve()
    config_path = (base_dir / args.config).resolve()

    for p in (network_path, route_path, workbook_path, config_path):
        if not p.exists():
            raise FileNotFoundError(f"Required input file not found: {p}")

    net_hash = sha256_file(network_path)
    route_hash = sha256_file(route_path)

    if net_hash.lower() != EXPECTED_NET_SHA256:
        raise ValueError(
            "Network SHA-256 does not match the audited E22.11 input. "
            "No output was generated. Verify the authoritative network first.\n"
            f"Expected: {EXPECTED_NET_SHA256}\nActual:   {net_hash}"
        )
    if route_hash.lower() != EXPECTED_ROU_SHA256:
        raise ValueError(
            "Route SHA-256 does not match the audited E22.11 input. "
            "No output was generated. Verify the authoritative route file first.\n"
            f"Expected: {EXPECTED_ROU_SHA256}\nActual:   {route_hash}"
        )

    edges, adjacency, junction_types, tls_ids = read_network(network_path)

    if junction_types.get(J10_ID) != "priority":
        raise ValueError("J10 is not identified as the expected priority junction.")
    if junction_types.get(J2_ID) != "priority":
        raise ValueError("J2 is not identified as the expected priority junction.")

    for exit_edge in TARGET_EXITS:
        if exit_edge not in edges:
            raise ValueError(f"Target exit edge missing from network: {exit_edge}")
        if edges[exit_edge]["from"] not in tls_ids:
            raise ValueError(
                f"Target exit {exit_edge} does not originate at a traffic-light controller."
            )

    route_root, vehicles = read_route_vehicles(route_path)
    if len(vehicles) != EXPECTED_VEHICLES:
        raise ValueError(
            f"Expected {EXPECTED_VEHICLES} vehicles; found {len(vehicles)}."
        )

    validate_original_routes(vehicles, edges, adjacency)

    destination_counts_before = Counter(v["destination"] for v in vehicles)
    target_exit_counts = {e: destination_counts_before[e] for e in TARGET_EXITS}

    external_checks, prior_counts = verify_workbook(
        workbook_path, vehicles, target_exit_counts
    )

    pattern_counts = Counter()
    eligible = []
    not_rerouted = []

    for v in vehicles:
        dest = v["destination"]
        pred = v["edges"][-2]
        pattern = (dest, pred)
        pattern_counts[pattern] += 1

        if pattern in ELIGIBLE_PATTERNS:
            group, switch_edge = ELIGIBLE_PATTERNS[pattern]
            eligible.append({
                **v,
                "group": group,
                "switch_edge": switch_edge,
                "pattern": pattern,
            })
        elif dest in {"E12", "-163598660#1", "Stadium-Outgoing"}:
            if pattern == ("E12", "1176305612#2"):
                reason = (
                    "No credible non-loop route to the selected signalized exits "
                    "while preserving the existing route prefix."
                )
            elif pattern == ("-163598660#1", "717920971#2"):
                reason = (
                    "No credible non-loop route to the selected signalized exits "
                    "while preserving the existing route prefix."
                )
            elif pattern == ("Stadium-Outgoing", "Stadium-Incoming"):
                reason = (
                    "The existing route has already traversed the J10/Stadium loop; "
                    "extending it would create a repeated route."
                )
            else:
                reason = (
                    "Unclassified J10/J2-associated route ending; retained for manual review."
                )

            not_rerouted.append({
                "vehicle_id": v["id"],
                "depart_s": v["depart"],
                "origin": v["origin"],
                "old_destination": dest,
                "preceding_edge": pred,
                "reason_not_rerouted": reason,
            })

    for pattern, expected in EXPECTED_PATTERN_COUNTS.items():
        actual = pattern_counts[pattern]
        if actual != expected:
            raise ValueError(
                f"Route-pattern count changed for {pattern}: expected {expected}, found {actual}"
            )

    if len(eligible) != EXPECTED_ELIGIBLE:
        raise ValueError(
            f"Expected {EXPECTED_ELIGIBLE} eligible trips; found {len(eligible)}."
        )

    # Every eligible trip must have a valid, non-looping path to every target exit
    # when the route prefix is preserved up to its affected priority junction.
    path_cache = {}
    for start in sorted({x["switch_edge"] for x in eligible}):
        for exit_edge in TARGET_EXITS:
            path = dijkstra_edge_path(start, exit_edge, edges, adjacency)
            if not path:
                raise ValueError(f"No path from {start} to {exit_edge}")
            path_cache[(start, exit_edge)] = path

    for item in eligible:
        old_edges = item["edges"]
        switch = item["switch_edge"]
        if old_edges[-2] != switch:
            raise ValueError(
                f"Eligible vehicle {item['id']} does not end with expected switch edge."
            )
        prefix = old_edges[:-1]
        for exit_edge in TARGET_EXITS:
            new_edges = prefix + path_cache[(switch, exit_edge)][1:]
            if len(new_edges) != len(set(new_edges)):
                raise ValueError(
                    f"Candidate path creates a repeated edge for vehicle {item['id']} "
                    f"to {exit_edge}."
                )
            for a, b in zip(new_edges, new_edges[1:]):
                if b not in adjacency.get(a, set()):
                    raise ValueError(
                        f"Invalid candidate transition for {item['id']}: {a} -> {b}"
                    )

    # Proportional weights come from the existing route-derived OD prior.
    # They are not observed destination proportions.
    weights = {e: prior_counts[e] for e in TARGET_EXITS}
    global_targets = largest_remainder(len(eligible), weights)

    by_departure_bin = defaultdict(list)
    for item in eligible:
        bin_id = int(item["depart"] // DEPARTURE_BIN_SECONDS)
        if bin_id not in (0, 1, 2, 3):
            raise ValueError(
                f"Eligible vehicle {item['id']} departs outside the four observed "
                "15-minute departure intervals. Manual review is required."
            )
        by_departure_bin[bin_id].append(item)

    departure_bins = sorted(by_departure_bin)
    if departure_bins != [0, 1, 2, 3]:
        raise ValueError(
            f"Expected eligible vehicles in all four 15-minute bins; found {departure_bins}"
        )

    row_counts = [len(by_departure_bin[b]) for b in departure_bins]
    columns = list(TARGET_EXITS)
    matrix = balanced_time_bin_matrix(
        row_counts, global_targets, weights, columns
    )

    # Deterministic assignment within each departure interval.
    assignments = {}
    matrix_rows = []
    for i, bin_id in enumerate(departure_bins):
        records = sorted(by_departure_bin[bin_id], key=lambda x: x["id"])
        rng = random.Random(args.seed + bin_id)
        rng.shuffle(records)

        labels = []
        for j, exit_edge in enumerate(columns):
            labels.extend([exit_edge] * matrix[i][j])
        rng.shuffle(labels)

        if len(labels) != len(records):
            raise ValueError("Internal allocation error: label count does not match vehicles.")

        for item, exit_edge in zip(records, labels):
            assignments[item["id"]] = exit_edge

        matrix_rows.append({
            "departure_interval": [
                "08:00-08:15", "08:15-08:30",
                "08:30-08:45", "08:45-09:00"
            ][bin_id],
            "eligible_vehicles": len(records),
            **{exit_edge: matrix[i][j] for j, exit_edge in enumerate(columns)},
        })

    # Apply route changes only to eligible vehicles.
    rerouted_rows = []
    old_route_distance = 0.0
    new_route_distance = 0.0
    distance_increases = []
    new_routes_by_id = {}

    for v in vehicles:
        old_edges = v["edges"]
        new_edges = list(old_edges)

        if v["id"] in assignments:
            exit_edge = assignments[v["id"]]
            switch = (
                "Stadium-Outgoing"
                if old_edges[-1] == "E12"
                else "1176305611#0"
            )
            prefix = old_edges[:-1]
            path = path_cache[(switch, exit_edge)]
            new_edges = prefix + path[1:]

            if len(new_edges) != len(set(new_edges)):
                raise ValueError(f"Repeated edge found in final route for {v['id']}.")
            for a, b in zip(new_edges, new_edges[1:]):
                if b not in adjacency.get(a, set()):
                    raise ValueError(f"Invalid final route transition {a} -> {b} for {v['id']}.")

            if new_edges[0] != old_edges[0]:
                raise ValueError(f"Origin changed for vehicle {v['id']}.")
            if new_edges[-1] != exit_edge:
                raise ValueError(f"Destination assignment failed for vehicle {v['id']}.")

            old_distance = route_distance(old_edges, edges)
            new_distance = route_distance(new_edges, edges)
            distance_change = new_distance - old_distance
            old_route_distance += old_distance
            new_route_distance += new_distance
            distance_increases.append(distance_change)

            # Only the route edge sequence is changed. Vehicle ID, departure,
            # type, departLane, departPos, departSpeed and other attributes remain.
            v["route_element"].set("edges", " ".join(new_edges))

            rerouted_rows.append({
                "vehicle_id": v["id"],
                "departure_s": f"{v['depart']:.2f}",
                "departure_interval": [
                    "08:00-08:15", "08:15-08:30",
                    "08:30-08:45", "08:45-09:00"
                ][int(v["depart"] // DEPARTURE_BIN_SECONDS)],
                "origin_first_edge": v["origin"],
                "reroute_group": (
                    "J10_LEFT_BRANCH" if old_edges[-1] == "E12"
                    else "J2_LEFT_BRANCH"
                ),
                "switch_edge": switch,
                "old_destination": old_edges[-1],
                "new_signalized_exit": exit_edge,
                "old_route_edges": " ".join(old_edges),
                "new_route_edges": " ".join(new_edges),
                "old_route_distance_m": round(old_distance, 2),
                "new_route_distance_m": round(new_distance, 2),
                "distance_change_m": round(distance_change, 2),
                "route_prefix_preserved": True,
                "vehicle_id_preserved": True,
                "departure_preserved": True,
                "origin_preserved": True,
                "route_connection_check": "PASS",
                "repeated_edge_check": "PASS",
            })

        new_routes_by_id[v["id"]] = new_edges

    if len(rerouted_rows) != EXPECTED_ELIGIBLE:
        raise ValueError("Final rerouted-vehicle count does not equal the eligible count.")

    # Confirm all vehicle IDs, departures, origins and types remain unchanged.
    if len(new_routes_by_id) != EXPECTED_VEHICLES:
        raise ValueError("Vehicle population changed.")
    for v in vehicles:
        if new_routes_by_id[v["id"]][0] != v["origin"]:
            raise ValueError(f"Origin changed for {v['id']}.")
        if float(v["element"].get("depart")) != v["depart"]:
            raise ValueError(f"Departure changed for {v['id']}.")

    # Validate every final route.
    invalid_final = []
    for vid, edge_list in new_routes_by_id.items():
        for a, b in zip(edge_list, edge_list[1:]):
            if b not in adjacency.get(a, set()):
                invalid_final.append((vid, a, b))
    if invalid_final:
        raise ValueError(f"Final route file contains invalid transitions: {invalid_final[:10]}")

    destination_counts_after = Counter(route[-1] for route in new_routes_by_id.values())
    destination_counts_before = Counter(v["destination"] for v in vehicles)

    # Route-derived counts on the four E22.10 internal approach mappings.
    wb = load_workbook(workbook_path, data_only=True, read_only=True)
    ws = wb["Internal_Passage_Targets"]
    rows = list(ws.iter_rows(values_only=True))
    header = [str(x).strip() if x is not None else "" for x in rows[0]]
    idx = {name: i for i, name in enumerate(header)}
    internal_targets = {}
    for row in rows[1:]:
        if not row or row[idx["SUMO count edge"]] is None:
            continue
        edge = str(row[idx["SUMO count edge"]]).strip()
        internal_targets[edge] = {
            "field_total": int(row[idx["Observed approach total"]]),
            "intersection": str(row[idx["Intersection"]]),
            "approach": str(row[idx["Approach"]]),
        }
    wb.close()

    internal_rows = []
    for edge, info in sorted(internal_targets.items()):
        before = sum(v["edges"].count(edge) for v in vehicles)
        after = sum(route.count(edge) for route in new_routes_by_id.values())
        internal_rows.append({
            "intersection": info["intersection"],
            "approach": info["approach"],
            "SUMO_count_edge": edge,
            "field_observed_approach_total": info["field_total"],
            "original_route_occurrences_full_run": before,
            "E22_11_route_occurrences_full_run": after,
            "change_in_route_occurrences": after - before,
            "status": "ROUTE-ONLY DIAGNOSTIC; not field calibration",
        })

    exit_rows = []
    for exit_edge in TARGET_EXITS:
        share = weights[exit_edge] / sum(weights.values())
        exit_rows.append({
            "signalized_exit_edge": exit_edge,
            "origin_TLS": edges[exit_edge]["from"],
            "route_derived_prior_count_before": weights[exit_edge],
            "route_derived_prior_share": round(share, 8),
            "eligible_vehicles_assigned": global_targets[exit_edge],
            "route_destination_count_after": destination_counts_after[exit_edge],
            "weight_classification": "ROUTE-DERIVED PRIOR; NOT OBSERVED DESTINATION SHARE",
        })

    # External entry profile must be unchanged because origin and departure are frozen.
    external_rows = []
    for row in external_checks:
        external_rows.append({
            **row,
            "E22_11_external_entry_preserved": row["recalculated_match"],
        })

    output_dir = base_dir / "E22_11_Route_Redistribution_20261211"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_route = output_dir / "Silence5_E22_11_Redistributed.rou.xml"
    output_config = output_dir / "Silence5_E22_11_Redistributed.sumocfg"

    try:
        ET.indent(route_root, space="    ")
    except AttributeError:
        pass
    ET.ElementTree(route_root).write(output_route, encoding="UTF-8", xml_declaration=True)

    # Create a separate SUMO configuration. The original config is not modified.
    config_root = ET.parse(config_path).getroot()
    route_file_element = config_root.find(".//route-files")
    if route_file_element is None:
        input_element = config_root.find("input")
        if input_element is None:
            input_element = ET.SubElement(config_root, "input")
        route_file_element = ET.SubElement(input_element, "route-files")
    route_file_element.set("value", output_route.name)
    net_file_element = config_root.find(".//net-file")
    if net_file_element is None:
        input_element = config_root.find("input")
        if input_element is None:
            input_element = ET.SubElement(config_root, "input")
        net_file_element = ET.SubElement(input_element, "net-file")
    net_file_element.set("value", os.path.relpath(network_path, output_dir))

    # Reproduce the E17 fixed-time run settings, but write all outputs into
    # the E22.11 folder. No old detector/additional file is attached here,
    # because its output paths have not been reverified for this new run.
    def replace_section(section_name, entries):
        section = config_root.find(section_name)
        if section is None:
            section = ET.SubElement(config_root, section_name)
        for child in list(section):
            section.remove(child)
        for tag, attributes in entries:
            ET.SubElement(section, tag, attributes)

    replace_section("time", [
        ("begin", {"value": "0"}),
        ("end", {"value": "7200.0"}),
        ("step-length", {"value": "1.0"}),
    ])
    replace_section("processing", [
        ("time-to-teleport", {"value": "-1"}),
    ])
    replace_section("random_number", [
        ("seed", {"value": "42"}),
    ])
    replace_section("report", [
        ("duration-log.disable", {"value": "true"}),
        ("no-step-log", {"value": "true"}),
    ])
    replace_section("output", [
        ("summary-output", {"value": "E22_11_summary.xml"}),
        ("summary-output.period", {"value": "1"}),
        ("tripinfo-output", {"value": "E22_11_tripinfo.xml"}),
        ("tripinfo-output.write-unfinished", {"value": "true"}),
        ("tripinfo-output.write-undeparted", {"value": "true"}),
        ("vehroute-output", {"value": "E22_11_vehroute.xml"}),
        ("vehroute-output.exit-times", {"value": "true"}),
        ("vehroute-output.sorted", {"value": "true"}),
        ("vehroute-output.route-length", {"value": "true"}),
        ("vehroute-output.write-unfinished", {"value": "true"}),
        ("vehroute-output.internal", {"value": "true"}),
    ])

    try:
        ET.indent(config_root, space="    ")
    except AttributeError:
        pass
    ET.ElementTree(config_root).write(output_config, encoding="UTF-8", xml_declaration=True)

    write_csv(
        output_dir / "E22_11_Rerouted_Vehicles.csv",
        rerouted_rows,
        list(rerouted_rows[0].keys()),
    )
    write_csv(
        output_dir / "E22_11_Not_Rerouted_Vehicles.csv",
        not_rerouted,
        [
            "vehicle_id", "depart_s", "origin", "old_destination",
            "preceding_edge", "reason_not_rerouted",
        ],
    )
    write_csv(
        output_dir / "E22_11_Exit_Allocation.csv",
        exit_rows,
        list(exit_rows[0].keys()),
    )
    write_csv(
        output_dir / "E22_11_External_Entry_Check.csv",
        external_rows,
        list(external_rows[0].keys()),
    )
    write_csv(
        output_dir / "E22_11_Internal_Approach_Route_Counts.csv",
        internal_rows,
        list(internal_rows[0].keys()),
    )

    changed_by_group = Counter(x["reroute_group"] for x in rerouted_rows)
    old_total_distance = sum(
        route_distance(v["edges"], edges) for v in vehicles
    )
    new_total_distance = sum(
        route_distance(new_routes_by_id[v["id"]], edges) for v in vehicles
    )

    summary = {
        "experiment": "E22.11 constrained route redistribution",
        "date": "2026-12-11",
        "input_files": {
            "network": network_path.name,
            "network_sha256": net_hash,
            "routes": route_path.name,
            "routes_sha256": route_hash,
            "calibration_basis_workbook": workbook_path.name,
            "sumocfg": config_path.name,
        },
        "network": {
            "traffic_light_controllers": sorted(tls_ids),
            "J10_type": junction_types.get(J10_ID),
            "J2_type": junction_types.get(J2_ID),
        },
        "vehicle_integrity": {
            "original_vehicle_records": len(vehicles),
            "final_vehicle_records": len(new_routes_by_id),
            "unique_vehicle_ids": len(set(new_routes_by_id)),
            "vehicles_added": 0,
            "vehicles_deleted": 0,
            "vehicle_ids_preserved": True,
            "departures_preserved": True,
            "origins_preserved": True,
            "vehicle_types_preserved": True,
        },
        "external_entry_validation": {
            "approach_time_cells_checked": len(external_checks),
            "cells_matching_observed_counts": sum(
                1 for x in external_checks if x["recalculated_match"]
            ),
            "all_32_cells_preserved": all(
                x["recalculated_match"] for x in external_checks
            ),
        },
        "J10_J2_route_ending_audit": {
            "total_associated_terminal_route_records": sum(
                EXPECTED_PATTERN_COUNTS.values()
            ),
            "eligible_and_rerouted": len(rerouted_rows),
            "not_rerouted": len(not_rerouted),
            "pattern_counts": {
                f"{a} <- {b}": count
                for (a, b), count in EXPECTED_PATTERN_COUNTS.items()
            },
            "rerouted_by_group": dict(changed_by_group),
            "interpretation": (
                "Only the 423 J10 left-branch and 446 J2 left-branch routes "
                "have a credible non-looping alternative to the selected "
                "signalized exits while preserving their upstream route prefixes. "
                "The other 503 route endings are retained and listed for review."
            ),
        },
        "exit_allocation": {
            "method": (
                "Proportional allocation using existing route-derived OD-prior "
                "shares among the three feasible signalized exits. The weights "
                "are not observed destination proportions."
            ),
            "prior_weights": weights,
            "prior_shares": {
                e: weights[e] / sum(weights.values()) for e in TARGET_EXITS
            },
            "assigned_counts": global_targets,
            "by_departure_interval": matrix_rows,
            "random_seed": args.seed,
        },
        "route_topology_validation": {
            "original_invalid_transitions": 0,
            "final_invalid_transitions": 0,
            "modified_routes_with_repeated_edges": 0,
            "all_new_transitions_verified_against_network_connections": True,
            "all_target_exits_originate_at_TLS_nodes": True,
            "SUMO_simulation_executed": False,
        },
        "route_distance_diagnostic": {
            "original_total_vehicle_route_distance_m": round(old_total_distance, 2),
            "E22_11_total_vehicle_route_distance_m": round(new_total_distance, 2),
            "total_increase_m": round(new_total_distance - old_total_distance, 2),
            "percentage_increase": round(
                100 * (new_total_distance - old_total_distance) / old_total_distance, 4
            ),
            "mean_distance_increase_per_rerouted_vehicle_m": round(
                statistics.mean(distance_increases), 2
            ),
            "minimum_distance_increase_m": round(min(distance_increases), 2),
            "maximum_distance_increase_m": round(max(distance_increases), 2),
            "warning": (
                "Route distance increases materially. Travel time, queueing, "
                "and congestion must be checked in SUMO before accepting this "
                "redistribution as a calibrated demand scenario."
            ),
        },
        "calibration_status": (
            "CANDIDATE ROUTE-ASSIGNMENT SCENARIO ONLY. Not yet demand-calibrated "
            "or field-validated. E22.6 field-to-simulation time alignment remains "
            "provisional, and exact counter-line positions require confirmation."
        ),
        "next_step": (
            "Run the new SUMO configuration with the unchanged authoritative "
            "network and fixed-time signal programs. Then compare actual passage "
            "counts at the 12 observed approaches, with the field time window "
            "and count-line mapping explicitly checked."
        ),
    }

    with open(output_dir / "E22_11_Summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    readme = f"""E22.11: CONSTRAINED ROUTE REDISTRIBUTION

Created: 2026-12-11

INPUTS
- Network: {network_path.name}
- Route file: {route_path.name}
- Calibration basis: {workbook_path.name}
- Original configuration: {config_path.name}

RESULT
- Original unique vehicles: {len(vehicles)}
- Rerouted eligible vehicles: {len(rerouted_rows)}
- Retained associated route endings: {len(not_rerouted)}
- New target exits: {dict(global_targets)}

IMPORTANT
1. The original network, route file and SUMO configuration were not modified.
2. The 869 rerouted trips retain their vehicle IDs, origins, departure times,
   vehicle attributes and upstream route prefixes.
3. The target exit proportions are derived from the route-derived OD prior,
   not from observed destination counts.
4. The other 503 J10/J2-associated route endings were not changed because a
   credible non-looping alternative could not be found while preserving the
   existing upstream route prefix.
5. J10 and J2 are not assigned independent demand-generation flows. Some
   vehicles still pass through them where required by the physical network.
6. The route distance increase is material. Review E22_11_Summary.json.
7. This script validates edge-to-edge connectivity but does NOT execute SUMO.
8. Do not call this scenario calibrated or validated until the new SUMO run
   has been compared with the observed traffic counts and travel-time evidence.

RUN
From inside this output directory (the network file is referenced as ../Silence5.net.xml):
    sumo-gui -c Silence5_E22_11_Redistributed.sumocfg

For command-line execution:
    sumo -c Silence5_E22_11_Redistributed.sumocfg

The original Silence5.rou.xml and Silence5_FinalDemand.sumocfg remain unchanged.\nThe generated SUMO configuration uses E17 settings: 0-7200 s, 1 s step, seed 42, and teleportation disabled. It writes summary, tripinfo and vehroute outputs into this E22.11 folder. It does not attach the old E2 detector file.
"""
    (output_dir / "E22_11_README.txt").write_text(readme, encoding="utf-8")

    print("=" * 64)
    print("E22.11: CONSTRAINED ROUTE REDISTRIBUTION")
    print("=" * 64)
    print(f"Vehicles preserved: {len(vehicles)}")
    print(f"Rerouted eligible vehicles: {len(rerouted_rows)}")
    print(f"Not rerouted / retained for review: {len(not_rerouted)}")
    print("New destination allocation:", dict(global_targets))
    print("Departure-bin allocation:")
    for row in matrix_rows:
        print(row)
    print("External entry cells matching observed counts:",
          summary["external_entry_validation"]["cells_matching_observed_counts"], "/ 32")
    print("Route topology validation: PASS")
    print("SUMO simulation: NOT RUN")
    print("Mean additional route distance per rerouted vehicle:",
          summary["route_distance_diagnostic"]["mean_distance_increase_per_rerouted_vehicle_m"], "m")
    print("Total route distance increase:",
          summary["route_distance_diagnostic"]["total_increase_m"], "m")
    print("Output directory:", output_dir)
    print("=" * 64)


if __name__ == "__main__":
    main()
