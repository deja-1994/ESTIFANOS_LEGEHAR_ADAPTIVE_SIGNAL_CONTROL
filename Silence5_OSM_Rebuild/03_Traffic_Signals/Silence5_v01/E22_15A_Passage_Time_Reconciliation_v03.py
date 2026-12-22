#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
E22.15A v03 - Single-scenario passage-time reconciliation for E22.11.

Purpose
-------
Audit the E22.11 redistributed-demand SUMO run against the E22.10 field-count
basis using the authoritative Silence5 network and original route file.

Critical methodological safeguards
-----------------------------------
1. E22.13 is intentionally excluded.
2. The E22.10 observed counts are not modified.
3. The 8,506 original external vehicle definitions are not modified.
4. The 7,760 internal observations are passage targets, not new trips.
5. The E22.10 workbook edge and the candidate TLS incoming edge are both
   audited. Neither is silently declared to be the physical field count line.
6. SUMO connection direction codes are retained. Their equivalence to the
   field observer's left/right labels is provisional until counter locations
   and field coding conventions are verified.
7. No vehicle redistribution is performed. The 253 figure is not imposed.
8. No network, route or signal file is modified.

Dependencies: pandas, openpyxl (standard library handles XML).

Run from the Silence5_v01 folder:
    python E22_15A_Passage_Time_Reconciliation_v03.py

Optional explicit paths:
    python E22_15A_Passage_Time_Reconciliation_v03.py `
      --e22-11-dir "./E22_11_Redistribution_Package_20261211/E22_11_Route_Redistribution_20261211"

The script stops if the authoritative network or original route hashes do not
match the E22.10 evidence ledger.
"""

from __future__ import annotations

import argparse
import hashlib
import logging
import math
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
import numpy as np


EXPECTED_NETWORK_SHA256 = (
    "ca417cb3d8191b7bd568231b133d21e34d3321c60142d97c13847caf46b19e3f"
)
EXPECTED_ORIGINAL_ROUTE_SHA256 = (
    "aefa3bf08ac48f4f3424be1a0998701b8f2b9a75c3c9331354bbad55ec03792b"
)

INTERVALS = [
    (0, 900, "08:00-08:15"),
    (900, 1800, "08:15-08:30"),
    (1800, 2700, "08:30-08:45"),
    (2700, 3600, "08:45-09:00"),
]
MOVEMENTS = ["U-turn", "Right", "Through", "Left"]
DIR_TO_SUMO_MOVEMENT = {
    "r": "Right", "R": "Right",
    "s": "Through", "S": "Through",
    "l": "Left", "L": "Left",
    "t": "U-turn", "T": "U-turn",
}

# These are candidate TLS incoming edges based on network topology.
# They are NOT asserted to be the field counter-line edges.
TLS_INCOMING_CANDIDATES = {
    ("Saint Estifanos", "STADIUM West"): "St.Joseph-Incoming",
    ("Saint Joseph", "STADIUM From West"): "Legehar-Incoming",
    ("Saint Joseph", "ESTIFANOS From East"): "St.Stephen-incoming",
    ("Legehar", "stadium East"): "Stadium-Incoming",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def configure_logging(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(output_dir / "E22_15A_v03_run.log", mode="w", encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
        force=True,
    )


def resolve_exact_file(explicit: Optional[str], candidates: List[Path],
                       root: Path, filename: str, label: str,
                       expected_hash: Optional[str] = None) -> Path:
    if explicit:
        p = Path(explicit).expanduser().resolve()
        if not p.is_file():
            raise FileNotFoundError(f"{label} not found: {p}")
        if expected_hash:
            actual = sha256(p)
            if actual != expected_hash:
                raise ValueError(
                    f"{label} hash mismatch.\nExpected: {expected_hash}\n"
                    f"Actual:   {actual}\nFile: {p}"
                )
        return p

    found = []
    for p in candidates:
        if p.is_file():
            actual = sha256(p) if expected_hash else None
            if expected_hash is None or actual == expected_hash:
                found.append(p.resolve())

    # Search recursively as a fallback, but never choose a mismatching file.
    if not found and root.exists():
        for p in root.rglob(filename):
            if p.is_file():
                if expected_hash is None or sha256(p) == expected_hash:
                    found.append(p.resolve())

    # Deduplicate identical paths.
    found = list(dict.fromkeys(found))
    if len(found) == 1:
        return found[0]
    if len(found) > 1:
        # Identical-hash copies are safe; prefer the direct project-root copy.
        direct = [p for p in found if p.parent == root]
        if len(direct) == 1:
            return direct[0]
        # If all candidate files have identical hashes, use the shortest path
        # and log the alternatives. This is safe for immutable verified inputs.
        hashes = {sha256(p) for p in found}
        if len(hashes) == 1:
            selected = sorted(found, key=lambda p: (len(str(p)), str(p)))[0]
            logging.warning(
                "Multiple identical copies of %s found; using %s; alternatives=%s",
                label, selected, [str(p) for p in found if p != selected]
            )
            return selected
        raise RuntimeError(
            f"Multiple different candidates found for {label}: "
            + "; ".join(str(p) for p in found)
        )

    checked = "\n".join(str(p) for p in candidates)
    raise FileNotFoundError(
        f"Cannot locate verified {label} ({filename}). Candidate paths:\n{checked}"
    )


def resolve_e22_11_dir(explicit: Optional[str], root: Path) -> Path:
    required = [
        "E22_11_vehroute.xml",
        "E22_11_tripinfo.xml",
        "E22_11_summary.xml",
    ]
    if explicit:
        d = Path(explicit).expanduser().resolve()
        missing = [n for n in required if not (d / n).is_file()]
        if missing:
            raise FileNotFoundError(f"E22.11 directory {d} is missing: {missing}")
        return d

    candidates = [
        root / "E22_11_Redistribution_Package_20261211"
             / "E22_11_Route_Redistribution_20261211",
        root / "E22_11_Work" / "E22_11_Route_Redistribution_20261211",
        root / "E22_11_Route_Redistribution_20261211",
        root / "E22_11_Work",
        root / "E22_11_Redistribution_Package_20261211",
    ]
    complete = []
    for d in candidates:
        if all((d / n).is_file() for n in required):
            complete.append(d.resolve())

    if not complete:
        discovered = []
        if root.exists():
            for p in root.rglob("E22_11_vehroute.xml"):
                d = p.parent
                if all((d / n).is_file() for n in required):
                    discovered.append(d.resolve())
        complete = list(dict.fromkeys(discovered))

    if len(complete) == 1:
        return complete[0]
    if len(complete) > 1:
        raise RuntimeError(
            "Multiple complete E22.11 output directories found. Supply "
            "--e22-11-dir explicitly:\n" + "\n".join(str(p) for p in complete)
        )
    raise FileNotFoundError(
        "Could not locate one complete E22.11 output directory containing "
        + ", ".join(required)
    )


def resolve_inputs(args):
    root = Path(args.project_dir).expanduser().resolve()
    workbook = resolve_exact_file(
        args.workbook,
        [root / "E22_10_Demand_Calibration_Basis.xlsx",
         root / "E22_11_Work" / "E22_10_Demand_Calibration_Basis.xlsx"],
        root, "E22_10_Demand_Calibration_Basis.xlsx", "E22.10 workbook"
    )
    network = resolve_exact_file(
        args.network,
        [root / "Silence5.net.xml",
         root / "E22_11_Redistribution_Package_20261211" / "Silence5.net.xml",
         root / "E22_11_Redistribution_Package_20261211"
              / "E22_11_Route_Redistribution_20261211" / "Silence5.net.xml",
         root / "E22_11_Work" / "Silence5.net.xml"],
        root, "Silence5.net.xml", "authoritative network",
        EXPECTED_NETWORK_SHA256
    )
    original_routes = resolve_exact_file(
        args.original_routes,
        [root / "Silence5.rou.xml",
         root / "E22_11_Redistribution_Package_20261211" / "Silence5.rou.xml",
         root / "E22_11_Redistribution_Package_20261211"
              / "E22_11_Route_Redistribution_20261211" / "Silence5.rou.xml",
         root / "E22_11_Work" / "Silence5.rou.xml"],
        root, "Silence5.rou.xml", "original route file",
        EXPECTED_ORIGINAL_ROUTE_SHA256
    )
    e22_dir = resolve_e22_11_dir(args.e22_11_dir, root)
    return {
        "root": root,
        "workbook": workbook,
        "network": network,
        "original_routes": original_routes,
        "e22_11_dir": e22_dir,
        "vehroute": e22_dir / "E22_11_vehroute.xml",
        "tripinfo": e22_dir / "E22_11_tripinfo.xml",
        "summary": e22_dir / "E22_11_summary.xml",
    }


def clean_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    for col in ["Intersection", "Approach", "Approach class", "SUMO count edge",
                "SUMO first edge", "Interval", "Movement"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    return df


def load_workbook_inputs(path: Path):
    approach = clean_columns(pd.read_excel(path, sheet_name="Approach_Summary"))
    external = clean_columns(pd.read_excel(path, sheet_name="External_Entry_Demand"))
    movement = clean_columns(pd.read_excel(path, sheet_name="Movement_Targets_15min"))
    internal_fullrun = clean_columns(
        pd.read_excel(path, sheet_name="Internal_Passage_Targets")
    )

    internal_approach = approach[
        approach["Approach class"].str.lower().eq("internal passage")
    ].copy()
    external_targets = external.copy()
    internal_targets = movement[
        movement["Approach class"].str.lower().eq("internal passage")
    ].copy()

    if len(internal_approach) != 4:
        raise ValueError(f"Expected 4 internal approaches; found {len(internal_approach)}.")
    if len(internal_targets) != 64:
        raise ValueError(f"Expected 64 internal movement/interval rows; found {len(internal_targets)}.")
    if len(external_targets) != 32:
        raise ValueError(f"Expected 32 external approach/interval rows; found {len(external_targets)}.")

    return internal_approach, internal_targets, external_targets, internal_fullrun


def load_network(network_path: Path):
    root = ET.parse(network_path).getroot()
    junctions = {
        j.get("id"): {"type": j.get("type"), "x": j.get("x"), "y": j.get("y")}
        for j in root.findall("junction")
    }
    edges = {}
    for e in root.findall("edge"):
        if e.get("function") == "internal":
            continue
        edges[e.get("id")] = {
            "from_node": e.get("from"),
            "to_node": e.get("to"),
            "name": e.get("name"),
            "lane_count": len(e.findall("lane")),
            "length": e.get("length"),
        }

    connection_dirs = defaultdict(set)
    connection_rows = []
    tls_controlled = defaultdict(set)
    for c in root.findall("connection"):
        fr, to = c.get("from"), c.get("to")
        if not fr or not to:
            continue
        direction = c.get("dir", "")
        if direction:
            connection_dirs[(fr, to)].add(direction)
        if c.get("tl"):
            tls_controlled[fr].add(c.get("tl"))
        connection_rows.append({
            "from_edge": fr, "to_edge": to,
            "from_lane": c.get("fromLane"), "to_lane": c.get("toLane"),
            "direction_code": direction, "tls": c.get("tl"),
            "link_index": c.get("linkIndex"), "via": c.get("via"),
        })
    return junctions, edges, connection_dirs, pd.DataFrame(connection_rows), tls_controlled


def get_candidate_map(internal_approach: pd.DataFrame):
    result = {}
    for _, r in internal_approach.iterrows():
        key = (str(r["Intersection"]).strip(), str(r["Approach"]).strip())
        if key not in TLS_INCOMING_CANDIDATES:
            raise KeyError(f"No candidate TLS edge mapping defined for {key}")
        result[key] = TLS_INCOMING_CANDIDATES[key]
    return result


def build_edge_mapping_audit(internal_approach, candidate_map, edges, junctions,
                             tls_controlled, connection_table):
    rows = []
    for _, r in internal_approach.iterrows():
        key = (str(r["Intersection"]).strip(), str(r["Approach"]).strip())
        workbook_edge = str(r["SUMO count edge"]).strip()
        candidate_edge = candidate_map[key]
        for role, edge in [
            ("E22.10 workbook edge", workbook_edge),
            ("Candidate TLS incoming edge", candidate_edge),
        ]:
            info = edges.get(edge, {})
            to_node = info.get("to_node")
            conns = connection_table[connection_table["from_edge"] == edge]
            rows.append({
                "Intersection": key[0],
                "Approach": key[1],
                "Edge role": role,
                "Edge ID": edge,
                "Same as other mapping": workbook_edge == candidate_edge,
                "Edge exists in authoritative network": edge in edges,
                "From junction": info.get("from_node"),
                "To junction": to_node,
                "To junction type": junctions.get(to_node, {}).get("type"),
                "Lane count": info.get("lane_count"),
                "TLS controller(s) on outgoing connections":
                    ";".join(sorted(tls_controlled.get(edge, set()))),
                "All connection direction codes":
                    ";".join(sorted(set(conns["direction_code"].dropna().astype(str)))),
                "TLS-controlled connection count":
                    int(conns["tls"].notna().sum()) if not conns.empty else 0,
                "Physical field counter line verified": "NO",
                "Interpretation":
                    "Network topology candidate only; field counter-line coordinates not supplied",
            })
    return pd.DataFrame(rows)


def next_non_internal_edge(route_edges: List[str], idx: int) -> Optional[str]:
    for e in route_edges[idx + 1:]:
        if not e.startswith(":"):
            return e
    return None


def movement_from_connection(from_edge, to_edge, connection_dirs):
    codes = sorted(connection_dirs.get((from_edge, to_edge), set()))
    if not codes:
        return "", "UNMAPPED"
    labels = sorted({DIR_TO_SUMO_MOVEMENT.get(c, f"OTHER:{c}") for c in codes})
    return "/".join(codes), labels[0] if len(labels) == 1 else "AMBIGUOUS:" + "|".join(labels)


def parse_original_routes(path: Path):
    root = ET.parse(path).getroot()
    rows = []
    ids = []
    duplicates = Counter()
    issues = []
    for veh in root.findall("vehicle"):
        vid = veh.get("id")
        ids.append(vid)
        duplicates[vid] += 1
        route = veh.find("route")
        if route is None:
            issues.append({"Vehicle ID": vid, "Issue": "No route element"})
            continue
        edges = route.get("edges", "").split()
        if not edges:
            issues.append({"Vehicle ID": vid, "Issue": "Empty route"})
            continue
        rows.append({
            "Vehicle ID": vid,
            "Scheduled depart (s)": safe_float(veh.get("depart")),
            "Origin edge": edges[0],
            "Original destination edge": edges[-1],
            "Original route edge count": len(edges),
        })
    return pd.DataFrame(rows), ids, duplicates, pd.DataFrame(issues)


def safe_float(v, default=float("nan")):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def parse_vehroute(path: Path, edge_roles: Dict[str, List[dict]], connection_dirs):
    root = ET.parse(path).getroot()
    events = []
    vehicle_ids = []
    duplicate_ids = Counter()
    issues = []

    for veh in root.findall("vehicle"):
        vid = veh.get("id")
        vehicle_ids.append(vid)
        duplicate_ids[vid] += 1
        actual_depart = safe_float(veh.get("depart"))
        routes = veh.findall("route")
        if not routes:
            issues.append({"Vehicle ID": vid, "Issue": "No route element", "Detail": ""})
            continue
        route = routes[-1]
        route_edges = route.get("edges", "").split()
        exit_text = route.get("exitTimes", "").split()
        if len(route_edges) != len(exit_text):
            issues.append({
                "Vehicle ID": vid, "Issue": "Edge/exitTimes length mismatch",
                "Detail": f"{len(route_edges)} edges; {len(exit_text)} exitTimes",
            })
            continue
        exit_times = [safe_float(x) for x in exit_text]

        for idx, edge in enumerate(route_edges):
            if edge not in edge_roles:
                continue
            entry = actual_depart if idx == 0 else exit_times[idx - 1]
            exit_t = exit_times[idx]
            midpoint = (entry + exit_t) / 2.0 if (
                math.isfinite(entry) and math.isfinite(exit_t)
            ) else float("nan")
            next_edge = next_non_internal_edge(route_edges, idx)
            codes, sumo_movement = movement_from_connection(edge, next_edge, connection_dirs)
            for role_info in edge_roles[edge]:
                events.append({
                    "Scenario": "E22_11",
                    "Vehicle ID": vid,
                    "Intersection": role_info["Intersection"],
                    "Approach": role_info["Approach"],
                    "Edge role": role_info["Edge role"],
                    "Count edge": edge,
                    "Route edge index": idx,
                    "Entry time proxy (s)": entry,
                    "Midpoint time proxy (s)": midpoint,
                    "Exit time proxy (s)": exit_t,
                    "Next external edge": next_edge or "",
                    "SUMO direction code(s)": codes,
                    "SUMO movement label (provisional)": sumo_movement,
                    "Actual vehicle departure (s)": actual_depart,
                })
    return pd.DataFrame(events), vehicle_ids, duplicate_ids, pd.DataFrame(issues)


def parse_tripinfo(path: Path):
    root = ET.parse(path).getroot()
    rows = []
    for ti in root.findall("tripinfo"):
        rows.append({
            "Vehicle ID": ti.get("id"),
            "Actual depart (s)": safe_float(ti.get("depart")),
            "Departure delay (s)": safe_float(ti.get("departDelay")),
            "Arrival (s)": safe_float(ti.get("arrival")),
            "Duration (s)": safe_float(ti.get("duration")),
            "Route length (m)": safe_float(ti.get("routeLength")),
            "Waiting time (s)": safe_float(ti.get("waitingTime")),
            "Time loss (s)": safe_float(ti.get("timeLoss")),
            "Vaporized": ti.get("vaporized", ""),
        })
    return pd.DataFrame(rows)


def parse_summary(path: Path):
    root = ET.parse(path).getroot()
    wanted = {0.0, 900.0, 1800.0, 2700.0, 3600.0, 7199.0}
    rows = []
    all_times = []
    for step in root.findall("step"):
        t = safe_float(step.get("time"))
        all_times.append(t)
        if t in wanted:
            row = {"Scenario": "E22_11"}
            for k, v in step.attrib.items():
                row[k] = safe_float(v)
            rows.append(row)
    return pd.DataFrame(rows), len(all_times), min(all_times) if all_times else float("nan"), max(all_times) if all_times else float("nan")


def interval_label(t):
    if not math.isfinite(t) or t < 0 or t >= 3600:
        return None
    return INTERVALS[int(t // 900)][2]


def calculate_geh(sim, obs):
    den = sim + obs
    return 0.0 if den == 0 else math.sqrt(2.0 * (sim - obs) ** 2 / den)


def build_edge_roles(internal_approach, candidate_map):
    roles = defaultdict(list)
    for _, r in internal_approach.iterrows():
        key = (str(r["Intersection"]).strip(), str(r["Approach"]).strip())
        workbook_edge = str(r["SUMO count edge"]).strip()
        candidate_edge = candidate_map[key]
        if workbook_edge == candidate_edge:
            roles[workbook_edge].append({
                "Intersection": key[0], "Approach": key[1],
                "Edge role": "Workbook edge = TLS candidate",
            })
        else:
            roles[workbook_edge].append({
                "Intersection": key[0], "Approach": key[1],
                "Edge role": "E22.10 workbook edge",
            })
            roles[candidate_edge].append({
                "Intersection": key[0], "Approach": key[1],
                "Edge role": "Candidate TLS incoming edge",
            })
    return roles


def build_approach_comparisons(events, internal_targets, time_column,
                               offset_seconds=0):
    ev = events.copy()
    ev["Comparison time (s)"] = pd.to_numeric(ev[time_column], errors="coerce") - offset_seconds
    ev["Interval"] = ev["Comparison time (s)"].map(interval_label)
    ev = ev[ev["Interval"].notna()].copy()

    simulated = (
        ev.groupby(["Intersection", "Approach", "Edge role", "Count edge", "Interval"])
        .size().rename("Simulated passages").reset_index()
    )
    observed = (
        internal_targets.groupby(
            ["Intersection", "Approach", "Interval"], as_index=False
        )["Observed count"].sum()
    )
    map_rows = events[
        ["Intersection", "Approach", "Edge role", "Count edge"]
    ].drop_duplicates()
    intervals = pd.DataFrame({"Interval": [x[2] for x in INTERVALS]})
    map_rows["_k"] = 1
    intervals["_k"] = 1
    base = map_rows.merge(intervals, on="_k").drop(columns="_k")
    base = base.merge(
        observed,
        on=["Intersection", "Approach", "Interval"],
        how="left"
    )
    base = base.merge(
        simulated,
        on=["Intersection", "Approach", "Edge role", "Count edge", "Interval"],
        how="left"
    )
    base["Simulated passages"] = base["Simulated passages"].fillna(0).astype(int)
    base["Observed count"] = base["Observed count"].fillna(0).astype(int)
    base["Difference (sim-observed)"] = base["Simulated passages"] - base["Observed count"]
    base["Absolute difference"] = base["Difference (sim-observed)"].abs()
    base["Percentage error (%)"] = base.apply(
        lambda r: 100.0 * r["Difference (sim-observed)"] / r["Observed count"]
        if r["Observed count"] else float("nan"), axis=1
    )
    base["GEH"] = base.apply(
        lambda r: calculate_geh(r["Simulated passages"], r["Observed count"]), axis=1
    )
    base["Time basis"] = time_column
    base["Simulation-minus-field offset (s)"] = offset_seconds
    base["Evidence status"] = (
        "Diagnostic proxy only; physical counter-line and independent clock offset unverified"
    )
    return base


def build_movement_comparisons(events, internal_targets, time_column,
                               offset_seconds=0):
    ev = events.copy()
    ev["Comparison time (s)"] = pd.to_numeric(ev[time_column], errors="coerce") - offset_seconds
    ev["Interval"] = ev["Comparison time (s)"].map(interval_label)
    ev = ev[ev["Interval"].notna()].copy()

    sim = (
        ev.groupby([
            "Intersection", "Approach", "Edge role", "Count edge",
            "Interval", "SUMO movement label (provisional)"
        ]).size().rename("Simulated movement count").reset_index()
    )
    obs = internal_targets.copy()
    obs["Observed count"] = pd.to_numeric(obs["Observed count"], errors="coerce").fillna(0).astype(int)

    # Preserve all field movement targets and compare them with each available
    # edge representation. The direction-to-field label equivalence is provisional.
    edge_map = events[["Intersection", "Approach", "Edge role", "Count edge"]].drop_duplicates()
    base = obs.merge(edge_map, on=["Intersection", "Approach"], how="left")
    base = base.merge(
        sim,
        left_on=["Intersection", "Approach", "Edge role", "Count edge", "Interval", "Movement"],
        right_on=["Intersection", "Approach", "Edge role", "Count edge", "Interval", "SUMO movement label (provisional)"],
        how="left"
    )
    base["Simulated movement count"] = base["Simulated movement count"].fillna(0).astype(int)
    base["Difference (sim-observed)"] = base["Simulated movement count"] - base["Observed count"]
    base["GEH"] = base.apply(
        lambda r: calculate_geh(r["Simulated movement count"], r["Observed count"]), axis=1
    )
    base["Time basis"] = time_column
    base["Simulation-minus-field offset (s)"] = offset_seconds
    base["Interpretation"] = (
        "PROVISIONAL: SUMO geometric direction label is compared directly with field label; "
        "verify field observer orientation and counter-line location before interpreting"
    )
    return base


def build_external_audit(original_routes, tripinfo, external_targets):
    merged = original_routes.merge(tripinfo, on="Vehicle ID", how="left", indicator=True)
    merged["Scheduled interval"] = merged["Scheduled depart (s)"].map(interval_label)
    merged["Actual interval"] = merged["Actual depart (s)"].map(interval_label)
    rows = []
    for _, t in external_targets.iterrows():
        edge = str(t["SUMO first edge"]).strip()
        interval = str(t["Interval"]).strip()
        cohort = merged[
            (merged["Origin edge"] == edge) &
            (merged["Scheduled interval"] == interval)
        ]
        actual = merged[
            (merged["Origin edge"] == edge) &
            (merged["Actual interval"] == interval)
        ]
        delays = cohort["Departure delay (s)"].dropna()
        rows.append({
            "Intersection": t["Intersection"],
            "Approach": t["Approach"],
            "Origin edge": edge,
            "Interval": interval,
            "Observed external entries": int(t["Observed entry count"]),
            "Scheduled departures": int(len(cohort)),
            "Scheduled minus observed": int(len(cohort) - int(t["Observed entry count"])),
            "Actual insertions in same simulation interval": int(len(actual)),
            "Actual insertion minus observed": int(len(actual) - int(t["Observed entry count"])),
            "Scheduled cohort inserted at/after 3600 s": int((cohort["Actual depart (s)"] >= 3600).sum()),
            "Mean departure delay (s)": float(delays.mean()) if len(delays) else float("nan"),
            "P95 departure delay (s)": float(delays.quantile(.95)) if len(delays) else float("nan"),
            "Maximum departure delay (s)": float(delays.max()) if len(delays) else float("nan"),
            "Missing tripinfo records": int((cohort["_merge"] != "both").sum()),
        })
    return pd.DataFrame(rows), merged


def build_integrity(original_ids, route_ids, tripinfo, route_issues, route_dups):
    orig, route, trip = set(original_ids), set(route_ids), set(tripinfo["Vehicle ID"].dropna().astype(str))
    rows = [
        ("Original route records", len(original_ids)),
        ("Original unique IDs", len(orig)),
        ("Duplicate original IDs", len(original_ids) - len(orig)),
        ("E22.11 vehroute records", len(route_ids)),
        ("E22.11 unique vehroute IDs", len(route)),
        ("Duplicate E22.11 vehroute IDs", len(route_ids) - len(route)),
        ("E22.11 tripinfo records", len(tripinfo)),
        ("E22.11 unique tripinfo IDs", len(trip)),
        ("Original IDs missing from vehroute", len(orig - route)),
        ("Extra IDs in vehroute", len(route - orig)),
        ("Original IDs missing from tripinfo", len(orig - trip)),
        ("Extra IDs in tripinfo", len(trip - orig)),
        ("Vehroute parsing issues", len(route_issues)),
        ("Vehicles with departure >= 3600 s", int((tripinfo["Actual depart (s)"] >= 3600).sum())),
        ("Vehicles with arrival >= 3600 s", int((tripinfo["Arrival (s)"] >= 3600).sum())),
        ("Vaporized tripinfo records", int(tripinfo["Vaporized"].fillna("").astype(str).ne("").sum())),
    ]
    return pd.DataFrame([{"Scenario": "E22_11", "Check": k, "Value": v} for k, v in rows])


def build_original_route_prior(original_records, edge_roles, connection_dirs):
    counts = Counter()
    for _, r in original_records.iterrows():
        # The original route XML is parsed separately below for full route edges.
        pass
    return pd.DataFrame()


def main():
    parser = argparse.ArgumentParser(
        description="E22.15A v03: E22.11-only passage-time reconciliation."
    )
    parser.add_argument("--project-dir", default=str(Path(__file__).resolve().parent))
    parser.add_argument("--workbook", default=None)
    parser.add_argument("--network", default=None)
    parser.add_argument("--original-routes", default=None)
    parser.add_argument("--e22-11-dir", default=None)
    parser.add_argument("--output-dir", default=None)
    parser.add_argument("--offset-min", type=int, default=-900)
    parser.add_argument("--offset-max", type=int, default=900)
    parser.add_argument("--offset-step", type=int, default=60)
    args = parser.parse_args()

    project = Path(args.project_dir).expanduser().resolve()
    output = Path(args.output_dir).expanduser().resolve() if args.output_dir else (
        project / "E22_15A_Passage_Time_Reconciliation_v03_Outputs"
    )
    configure_logging(output)

    logging.info("=" * 78)
    logging.info("E22.15A v03 - SINGLE SCENARIO E22.11 PASSAGE-TIME RECONCILIATION")
    logging.info("E22.13 is excluded. No redistribution is performed.")
    logging.info("=" * 78)

    files = resolve_inputs(args)
    for k, p in files.items():
        if isinstance(p, Path):
            logging.info("%s: %s", k, p)

    net_hash = sha256(files["network"])
    route_hash = sha256(files["original_routes"])
    logging.info("Network SHA-256: %s", net_hash)
    logging.info("Original route SHA-256: %s", route_hash)
    if net_hash != EXPECTED_NETWORK_SHA256:
        raise ValueError("Authoritative network hash mismatch; stop.")
    if route_hash != EXPECTED_ORIGINAL_ROUTE_SHA256:
        raise ValueError("Original route hash mismatch; stop.")

    internal_approach, internal_targets, external_targets, internal_fullrun = (
        load_workbook_inputs(files["workbook"])
    )
    logging.info("Internal approaches=%d; internal movement intervals=%d; external cells=%d",
                 len(internal_approach), len(internal_targets), len(external_targets))

    candidate_map = get_candidate_map(internal_approach)
    junctions, edges, connection_dirs, connection_table, tls_controlled = load_network(files["network"])
    mapping_audit = build_edge_mapping_audit(
        internal_approach, candidate_map, edges, junctions, tls_controlled, connection_table
    )

    # Build a dual mapping event inventory. No mapping is silently promoted to
    # the physical field counter line.
    edge_roles = build_edge_roles(internal_approach, candidate_map)
    logging.info("Distinct workbook/candidate edges to audit: %d", len(edge_roles))

    original_records, original_ids, original_dups, original_issues = parse_original_routes(
        files["original_routes"]
    )
    if len(original_records) != 8506 or len(set(original_ids)) != 8506:
        raise ValueError(
            f"Original route population check failed: records={len(original_records)}, "
            f"unique={len(set(original_ids))}; expected 8506."
        )

    # Route-prior inventory for both edge representations.
    orig_root = ET.parse(files["original_routes"]).getroot()
    prior_counts = Counter()
    for veh in orig_root.findall("vehicle"):
        route = veh.find("route")
        if route is None:
            continue
        route_edges = route.get("edges", "").split()
        for i, edge in enumerate(route_edges):
            if edge not in edge_roles:
                continue
            nxt = next_non_internal_edge(route_edges, i)
            codes, sm = movement_from_connection(edge, nxt, connection_dirs)
            for role in edge_roles[edge]:
                prior_counts[(role["Intersection"], role["Approach"], role["Edge role"],
                              edge, sm)] += 1

    prior_rows = []
    for edge, role_list in edge_roles.items():
        for role in role_list:
            for movement in MOVEMENTS + ["UNMAPPED", "AMBIGUOUS"]:
                val = prior_counts.get((
                    role["Intersection"], role["Approach"], role["Edge role"], edge, movement
                ), 0)
                prior_rows.append({
                    "Intersection": role["Intersection"], "Approach": role["Approach"],
                    "Edge role": role["Edge role"], "Count edge": edge,
                    "SUMO movement label (provisional)": movement,
                    "Original route full-run occurrences": val,
                    "Evidence classification": "Route-derived prior; not observed OD or field passage count",
                })
    prior_audit = pd.DataFrame(prior_rows)

    events, route_ids, route_dups, route_issues = parse_vehroute(
        files["vehroute"], edge_roles, connection_dirs
    )
    tripinfo = parse_tripinfo(files["tripinfo"])
    summary, summary_steps, summary_min, summary_max = parse_summary(files["summary"])

    logging.info("E22.11 vehroute records=%d; unique IDs=%d; extracted edge passage events=%d",
                 len(route_ids), len(set(route_ids)), len(events))
    logging.info("E22.11 tripinfo records=%d; summary steps=%d; time range=%s..%s",
                 len(tripinfo), summary_steps, summary_min, summary_max)

    if events.empty:
        raise ValueError("No passage events extracted from E22.11 vehroute XML.")

    # Comparisons at zero offset for entry, midpoint and exit proxies.
    approach_frames = []
    movement_frames = []
    for tb in [
        "Entry time proxy (s)",
        "Midpoint time proxy (s)",
        "Exit time proxy (s)",
    ]:
        approach_frames.append(build_approach_comparisons(events, internal_targets, tb, 0))
        movement_frames.append(build_movement_comparisons(events, internal_targets, tb, 0))
    approach_comparison = pd.concat(approach_frames, ignore_index=True)
    movement_comparison = pd.concat(movement_frames, ignore_index=True)

    # Clock-offset sensitivity: exit-time proxy only, separately for each edge role.
    offset_rows = []
    offsets = list(range(args.offset_min, args.offset_max + 1, args.offset_step))
    for off in offsets:
        comp = build_approach_comparisons(events, internal_targets, "Exit time proxy (s)", off)
        for (intersection, approach, role, edge), grp in comp.groupby(
            ["Intersection", "Approach", "Edge role", "Count edge"]
        ):
            offset_rows.append({
                "Scenario": "E22_11",
                "Intersection": intersection,
                "Approach": approach,
                "Edge role": role,
                "Count edge": edge,
                "Simulation-minus-field offset (s)": off,
                "Sum absolute error across four intervals": int(grp["Absolute difference"].sum()),
                "RMSE across four intervals": float(np.sqrt(np.mean(
                    (grp["Simulated passages"] - grp["Observed count"]) ** 2
                ))),
                "Interpretation": "Diagnostic sensitivity only; not an accepted clock correction",
            })
    offset_sensitivity = pd.DataFrame(offset_rows)

    external_audit, merged_departures = build_external_audit(
        original_records, tripinfo, external_targets
    )
    integrity = build_integrity(
        original_ids, route_ids, tripinfo, route_issues, route_dups
    )

    # Original scheduled external demand check, independent of actual insertion.
    scheduled_check = []
    for _, t in external_targets.iterrows():
        edge = str(t["SUMO first edge"]).strip()
        interval = str(t["Interval"]).strip()
        scheduled = original_records[
            (original_records["Origin edge"] == edge) &
            (original_records["Scheduled depart (s)"].map(interval_label) == interval)
        ]
        observed = int(t["Observed entry count"])
        scheduled_check.append({
            "Intersection": t["Intersection"], "Approach": t["Approach"],
            "Origin edge": edge, "Interval": interval,
            "Observed external entries": observed,
            "Original scheduled departures": len(scheduled),
            "Difference": len(scheduled) - observed,
            "Match": "MATCH" if len(scheduled) == observed else "MISMATCH",
        })
    scheduled_check = pd.DataFrame(scheduled_check)

    # Network movement coverage: report SUMO direction codes without asserting
    # that field observer labels have the same orientation.
    coverage_rows = []
    for _, r in internal_approach.iterrows():
        key = (str(r["Intersection"]).strip(), str(r["Approach"]).strip())
        workbook_edge = str(r["SUMO count edge"]).strip()
        candidate_edge = candidate_map[key]
        for role, edge in [
            ("E22.10 workbook edge", workbook_edge),
            ("Candidate TLS incoming edge", candidate_edge),
        ]:
            conns = connection_table[connection_table["from_edge"] == edge]
            codes = sorted(set(conns["direction_code"].dropna().astype(str)))
            observed = internal_targets[
                (internal_targets["Intersection"] == key[0]) &
                (internal_targets["Approach"] == key[1])
            ].groupby("Movement")["Observed count"].sum().to_dict()
            for m in MOVEMENTS:
                coverage_rows.append({
                    "Intersection": key[0], "Approach": key[1],
                    "Edge role": role, "Count edge": edge,
                    "Field movement label": m,
                    "Observed movement total": int(observed.get(m, 0)),
                    "SUMO connection direction codes": ";".join(codes),
                    "SUMO direction-to-movement equivalence verified": "NO",
                    "Status": "REQUIRES PHYSICAL COUNT-LINE / MOVEMENT ORIENTATION VERIFICATION",
                })
    movement_coverage = pd.DataFrame(coverage_rows)

    # Observed demand accounting. These are approach observations, not unique trips.
    observed_external_total = int(pd.to_numeric(
        external_targets["Observed entry count"], errors="coerce"
    ).fillna(0).sum())
    observed_internal_total = int(pd.to_numeric(
        internal_targets["Observed count"], errors="coerce"
    ).fillna(0).sum())
    aggregate_observations = observed_external_total + observed_internal_total

    final_summary = summary.sort_values("time").iloc[-1] if not summary.empty else pd.Series(dtype=float)
    final_inserted = safe_float(final_summary.get("inserted"))
    final_arrived = safe_float(final_summary.get("arrived"))
    final_running = safe_float(final_summary.get("running"))
    final_waiting = safe_float(final_summary.get("waiting"))
    final_teleports = safe_float(final_summary.get("teleports"))

    # Data-quality checks.
    data_quality = pd.DataFrame([
        {"Check": "Observed external entry total", "Result": "PASS" if observed_external_total == 8506 else "REVIEW", "Detail": f"{observed_external_total}; expected 8506"},
        {"Check": "Observed internal passage total", "Result": "PASS" if observed_internal_total == 7760 else "REVIEW", "Detail": f"{observed_internal_total}; expected 7760"},
        {"Check": "Aggregate observed approach count", "Result": "PASS" if aggregate_observations == 16266 else "REVIEW", "Detail": f"{aggregate_observations}; 8,506 external + 7,760 internal; not unique trips"},
        {"Check": "E22.10 workbook loaded", "Result": "PASS", "Detail": str(files["workbook"])},
        {"Check": "Authoritative network SHA-256", "Result": "PASS", "Detail": net_hash},
        {"Check": "Original route SHA-256", "Result": "PASS", "Detail": route_hash},
        {"Check": "E22.11 vehroute XML parsed", "Result": "PASS", "Detail": f"{len(route_ids)} records"},
        {"Check": "E22.11 tripinfo XML parsed", "Result": "PASS", "Detail": f"{len(tripinfo)} records"},
        {"Check": "E22.11 summary XML parsed", "Result": "PASS", "Detail": f"{summary_steps} steps; {summary_min} to {summary_max}"},
        {"Check": "E22.11 final summary state", "Result": "PASS" if (
            final_inserted == 8506 and final_arrived == 8506 and
            final_running == 0 and final_waiting == 0 and final_teleports == 0
        ) else "REVIEW", "Detail": (
            f"inserted={final_inserted}; arrived={final_arrived}; running={final_running}; "
            f"waiting={final_waiting}; teleports={final_teleports}"
        )},
        {"Check": "Original vehicle IDs", "Result": "PASS" if len(set(original_ids)) == 8506 else "FAIL", "Detail": f"{len(original_ids)} records; {len(set(original_ids))} unique"},
        {"Check": "E22.10 internal approach targets", "Result": "PASS" if len(internal_approach) == 4 else "FAIL", "Detail": str(len(internal_approach))},
        {"Check": "E22.10 internal movement interval targets", "Result": "PASS" if len(internal_targets) == 64 else "FAIL", "Detail": str(len(internal_targets))},
        {"Check": "E22.10 external entry interval targets", "Result": "PASS" if len(external_targets) == 32 else "FAIL", "Detail": str(len(external_targets))},
        {"Check": "External scheduled demand matches", "Result": "PASS" if scheduled_check["Match"].eq("MATCH").all() else "REVIEW", "Detail": f"{int(scheduled_check['Match'].eq('MATCH').sum())}/{len(scheduled_check)}"},
        {"Check": "Physical counter-line locations", "Result": "UNVERIFIED", "Detail": "No counter-line coordinates or field layout file supplied."},
        {"Check": "Field movement orientation vs SUMO direction", "Result": "UNVERIFIED", "Detail": "SUMO direction codes retained; field orientation not independently established."},
        {"Check": "Field-to-simulation clock offset", "Result": "UNVERIFIED", "Detail": "Offset sensitivity is diagnostic only."},
        {"Check": "Synthetic pre-08:00 warm-up", "Result": "NOT RUN", "Detail": "No observed pre-08:00 demand profile supplied."},
        {"Check": "253-vehicle redistribution", "Result": "NOT PERFORMED", "Detail": "253 remains unvalidated; no route changes made."},
        {"Check": "E22.13", "Result": "EXCLUDED", "Detail": "Not required or processed in E22.15A v03."},
        {"Check": "Network/route/signal modifications", "Result": "NONE", "Detail": "Passive audit only."},
    ])

    # Export all outputs.
    outputs = {
        "Vehicle_Passage_Events": events,
        "Approach_Comparisons": approach_comparison,
        "Movement_Comparisons_Provisional": movement_comparison,
        "Edge_Mapping_Audit": mapping_audit,
        "Network_Movement_Coverage": movement_coverage,
        "Original_Route_Prior": prior_audit,
        "External_Insertion_Audit": external_audit,
        "External_Scheduled_Check": scheduled_check,
        "Vehicle_Integrity": integrity,
        "Simulation_Summary": summary,
        "Clock_Offset_Sensitivity": offset_sensitivity,
        "Data_Quality": data_quality,
        "Vehroute_Issues": route_issues,
        "Original_Route_Issues": original_issues,
    }
    for name, df in outputs.items():
        df.to_csv(output / f"E22_15A_v03_{name}.csv", index=False, encoding="utf-8-sig")

    xlsx_path = output / "E22_15A_v03_Summary.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        for name, df in outputs.items():
            sheet = name[:31]
            df.to_excel(writer, sheet_name=sheet, index=False)
        for ws in writer.book.worksheets:
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions

    report = [
        "E22.15A v03 - SINGLE-SCENARIO PASSAGE-TIME RECONCILIATION",
        "=" * 72,
        "Scenario processed: E22_11 only",
        "E22_13: excluded",
        f"Network: {files['network']}",
        f"Network SHA-256: {net_hash}",
        f"Original routes: {files['original_routes']}",
        f"Original route SHA-256: {route_hash}",
        f"E22.11 output directory: {files['e22_11_dir']}",
        f"Original external vehicle records: {len(original_ids)}",
        f"Observed external entries: {observed_external_total}",
        f"Observed internal passages: {observed_internal_total}",
        f"Aggregate observed approach counts: {aggregate_observations} (not unique trips)",
        f"E22.11 vehroute records: {len(route_ids)}",
        f"E22.11 tripinfo records: {len(tripinfo)}",
        f"E22.11 summary steps: {summary_steps} ({summary_min} to {summary_max})",
        f"Extracted edge passage events: {len(events)}",
        "",
        "IMPORTANT INTERPRETATION LIMITATIONS",
        "- The E22.10 workbook edge and candidate TLS incoming edge are both audited.",
        "- Neither is declared to be the physical field counter line.",
        "- SUMO movement direction labels are provisional relative to field labels.",
        "- Entry, midpoint and exit are edge-time proxies, not detector crossings.",
        "- Field-to-SUMO clock offset is not independently established.",
        "- No warm-up vehicles were generated.",
        "- No 253-vehicle redistribution was performed.",
        "- No route, network or signal files were modified.",
        "",
        "Output workbook: E22_15A_v03_Summary.xlsx",
    ]
    (output / "E22_15A_v03_Report.txt").write_text("\n".join(report), encoding="utf-8")

    logging.info("E22.15A v03 completed.")
    logging.info("Output workbook: %s", xlsx_path)
    logging.info("Vehicle passage events: %d", len(events))
    logging.info("External scheduled cells matching: %d/%d",
                 int(scheduled_check["Match"].eq("MATCH").sum()), len(scheduled_check))
    logging.info("No E22.13 dependency; no redistribution performed.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        logging.exception("E22.15A v03 failed: %s", exc)
        raise
