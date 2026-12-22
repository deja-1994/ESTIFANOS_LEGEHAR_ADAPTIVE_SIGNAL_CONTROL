from pathlib import Path
import xml.etree.ElementTree as ET
from collections import defaultdict
import argparse, csv, hashlib, itertools, json, re, zipfile

DIR_ORDER = {'r': 0, 'R': 1, 's': 2, 'S': 2, 'L': 3, 'l': 4, 't': 5, 'invalid': 6, None: 6}
GREEN = {'G', 'g'}
YELLOW = {'y', 'Y'}


def write_csv(path, rows, fields=None):
    rows = list(rows)
    if fields is None:
        fields = list(rows[0].keys()) if rows else []
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def bit_at(s, index):
    # SUMO request bit strings are read right-to-left; bit 0 is the rightmost character.
    return len(s) > index and s[::-1][index] == '1'


def main():
    ap = argparse.ArgumentParser(description='Static movement/TLS audit for a SUMO .net.xml file.')
    ap.add_argument('--net', required=True, help='Path to authoritative SUMO .net.xml')
    ap.add_argument('--outdir', default='Silence5_connection_audit_v01', help='Output directory')
    args = ap.parse_args()

    net_path = Path(args.net).resolve()
    outdir = Path(args.outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    raw = net_path.read_bytes()
    root = ET.fromstring(raw)
    edges_all = {e.get('id'): e for e in root.findall('edge')}
    edges_external = {k: v for k, v in edges_all.items() if not k.startswith(':') and v.get('function') != 'internal'}
    connections = root.findall('connection')
    tls_logics = {x.get('id'): x for x in root.findall('tlLogic')}
    junctions = {x.get('id'): x for x in root.findall('junction')}

    lane_rows = []
    group_rows = []
    phase_rows = []
    conflict_rows = []
    summary_rows = []
    audit_errors = []

    for tls_id, tl in tls_logics.items():
        if tls_id not in junctions:
            audit_errors.append(f'TLS {tls_id}: no matching junction element')
            continue
        j = junctions[tls_id]
        inc_lanes = j.get('incLanes', '').split()
        inc_order = {lane_id: i for i, lane_id in enumerate(inc_lanes)}

        # Select external incoming-to-outgoing lane connections at this junction.
        local = []
        for c in connections:
            from_edge, to_edge = c.get('from', ''), c.get('to', '')
            if not from_edge or not to_edge or from_edge.startswith(':') or to_edge.startswith(':'):
                continue
            lane_id = f"{from_edge}_{c.get('fromLane')}"
            if lane_id in inc_order:
                local.append(c)

        # SUMO junction-request index ordering: incoming lanes in incLanes order,
        # then right-to-left movement order (right, partially-right, straight, partially-left, left, turn/U-turn).
        local.sort(key=lambda c: (
            inc_order[f"{c.get('from')}_{c.get('fromLane')}"],
            DIR_ORDER.get(c.get('dir'), 4),
            int(c.get('toLane', '0')),
            c.get('to', ''),
        ))
        reqs = {int(x.get('index')): x.attrib for x in j.findall('request')}
        if len(local) != len(reqs):
            audit_errors.append(f'{tls_id}: {len(local)} reconstructed lane connections but {len(reqs)} request records')
        if set(reqs) != set(range(len(reqs))):
            audit_errors.append(f'{tls_id}: request indices are not contiguous from 0')

        # Map each reconstructed junction-request index to a lane-level connection.
        link_to_reqs = defaultdict(list)
        movement_groups = defaultdict(list)
        for req_idx, c in enumerate(local):
            controlled = c.get('tl') == tls_id and c.get('linkIndex') is not None
            link_idx = int(c.get('linkIndex')) if controlled else None
            rec = {
                'tls_id': tls_id,
                'request_index_reconstructed': req_idx,
                'from_edge': c.get('from'), 'from_lane': c.get('fromLane'),
                'to_edge': c.get('to'), 'to_lane': c.get('toLane'),
                'direction_code': c.get('dir'),
                'movement_type': {'s':'straight','l':'left','r':'right','t':'turn/U-turn','R':'partial right','L':'partial left'}.get(c.get('dir'), 'other'),
                'controlled': 'yes' if controlled else 'no',
                'tls_link_index': link_idx if link_idx is not None else '',
                'via_lane': c.get('via',''),
                'connection_state': c.get('state',''),
                'uncontrolled_attribute': c.get('uncontrolled',''),
            }
            lane_rows.append(rec)
            movement_groups[(tls_id,c.get('from'),c.get('to'),c.get('dir'))].append(rec)
            if controlled:
                link_to_reqs[link_idx].append(req_idx)

        # Edge-to-edge movement groups; retain partial-control cases.
        for (tid, fr, to, direction), recs in movement_groups.items():
            ctrl = [r for r in recs if r['controlled'] == 'yes']
            unctrl = [r for r in recs if r['controlled'] == 'no']
            group_rows.append({
                'tls_id': tid, 'from_edge': fr, 'to_edge': to,
                'direction_code': direction,
                'movement_type': {'s':'straight','l':'left','r':'right','t':'turn/U-turn','R':'partial right','L':'partial left'}.get(direction,'other'),
                'lane_connection_count': len(recs),
                'controlled_lane_connections': len(ctrl),
                'uncontrolled_lane_connections': len(unctrl),
                'control_class': 'partial' if ctrl and unctrl else ('controlled' if ctrl else 'uncontrolled'),
                'tls_link_indices': ';'.join(sorted({str(r['tls_link_index']) for r in ctrl}, key=int)),
                'lane_pairs': ';'.join(f"{r['from_lane']}->{r['to_lane']}" for r in recs),
            })

        phases = tl.findall('phase')
        durations = [float(p.get('duration')) for p in phases]
        cycle = sum(durations)
        max_link = max(link_to_reqs.keys(), default=-1)
        expected_state_len = max_link + 1
        for p_idx, ph in enumerate(phases):
            state = ph.get('state', '')
            green_links = [i for i,ch in enumerate(state) if ch in GREEN]
            yellow_links = [i for i,ch in enumerate(state) if ch in YELLOW]
            phase_conflicts = []
            phase_yellow_overlaps = []
            # Compare every active signal link pair using the reconstructed request indices.
            active_links = sorted(set(green_links))
            for link_a, link_b in itertools.combinations(active_links, 2):
                for req_a in link_to_reqs.get(link_a, []):
                    for req_b in link_to_reqs.get(link_b, []):
                        if req_a not in reqs or req_b not in reqs:
                            continue
                        foes_ab = bit_at(reqs[req_a]['foes'], req_b)
                        foes_ba = bit_at(reqs[req_b]['foes'], req_a)
                        if not (foes_ab or foes_ba):
                            continue
                        resp_a_to_b = bit_at(reqs[req_a]['response'], req_b)
                        resp_b_to_a = bit_at(reqs[req_b]['response'], req_a)
                        state_a, state_b = state[link_a], state[link_b]
                        if state_a == 'G' and state_b == 'G':
                            status = 'UNRESOLVED_PROTECTED_GREEN_CONFLICT'
                        elif state_a == 'G' and state_b == 'g':
                            status = 'PRIORITY_YIELD_OK' if resp_b_to_a else 'REVIEW_MINOR_NOT_YIELDING_TO_MAJOR'
                        elif state_a == 'g' and state_b == 'G':
                            status = 'PRIORITY_YIELD_OK' if resp_a_to_b else 'REVIEW_MINOR_NOT_YIELDING_TO_MAJOR'
                        elif state_a == 'g' and state_b == 'g':
                            if resp_a_to_b ^ resp_b_to_a:
                                status = 'PRIORITY_YIELD_OK'
                            elif resp_a_to_b and resp_b_to_a:
                                status = 'REVIEW_MUTUAL_YIELD'
                            else:
                                status = 'REVIEW_NO_EXPLICIT_YIELD'
                        else:
                            status = 'REVIEW_OTHER_ACTIVE_STATE'
                        item = {
                            'tls_id': tls_id, 'phase_index': p_idx,
                            'duration_s': ph.get('duration'), 'signal_state': state,
                            'tls_link_a': link_a, 'state_a': state_a, 'request_index_a': req_a,
                            'movement_a': f"{local[req_a].get('from')}[{local[req_a].get('fromLane')}] -> {local[req_a].get('to')}[{local[req_a].get('toLane')}] ({local[req_a].get('dir')})",
                            'tls_link_b': link_b, 'state_b': state_b, 'request_index_b': req_b,
                            'movement_b': f"{local[req_b].get('from')}[{local[req_b].get('fromLane')}] -> {local[req_b].get('to')}[{local[req_b].get('toLane')}] ({local[req_b].get('dir')})",
                            'foes_ab': int(foes_ab), 'foes_ba': int(foes_ba),
                            'response_a_yields_to_b': int(resp_a_to_b),
                            'response_b_yields_to_a': int(resp_b_to_a),
                            'compatibility_assessment': status,
                        }
                        phase_conflicts.append(item)
                        conflict_rows.append(item)
            # Yellow-green foe pairs are recorded separately for clearance review.
            for yellow_link in yellow_links:
                for green_link in green_links:
                    if yellow_link == green_link:
                        continue
                    for req_y in link_to_reqs.get(yellow_link, []):
                        for req_g in link_to_reqs.get(green_link, []):
                            if req_y in reqs and req_g in reqs and (bit_at(reqs[req_y]['foes'],req_g) or bit_at(reqs[req_g]['foes'],req_y)):
                                phase_yellow_overlaps.append((yellow_link,green_link,req_y,req_g))
            phase_rows.append({
                'tls_id': tls_id, 'phase_index': p_idx,
                'duration_s': ph.get('duration'), 'signal_state': state,
                'state_length': len(state), 'expected_state_length': expected_state_len,
                'green_tls_links': ';'.join(map(str,green_links)),
                'yellow_tls_links': ';'.join(map(str,yellow_links)),
                'foe_pairs_with_both_green': len(phase_conflicts),
                'unresolved_protected_green_conflicts': sum(x['compatibility_assessment']=='UNRESOLVED_PROTECTED_GREEN_CONFLICT' for x in phase_conflicts),
                'priority_yield_pairs': sum(x['compatibility_assessment']=='PRIORITY_YIELD_OK' for x in phase_conflicts),
                'other_green_conflict_reviews': sum(x['compatibility_assessment'].startswith('REVIEW') for x in phase_conflicts),
                'yellow_green_foe_overlaps': len(phase_yellow_overlaps),
                'cycle_length_s': cycle,
            })

        controlled_lane_count = sum(1 for c in local if c.get('tl') == tls_id and c.get('linkIndex') is not None)
        uncontrolled_lane_count = sum(1 for c in local if c.get('uncontrolled') == '1' or not (c.get('tl') == tls_id and c.get('linkIndex') is not None))
        controlled_groups = sum(1 for (tid,fr,to,d),recs in movement_groups.items() if any(r['controlled']=='yes' for r in recs))
        uncontrolled_groups = sum(1 for (tid,fr,to,d),recs in movement_groups.items() if any(r['controlled']=='no' for r in recs))
        partial_groups = sum(1 for (tid,fr,to,d),recs in movement_groups.items() if any(r['controlled']=='yes' for r in recs) and any(r['controlled']=='no' for r in recs))
        summary_rows.append({
            'tls_id': tls_id,
            'incoming_lanes': len(inc_lanes),
            'lane_level_connections': len(local),
            'request_records': len(reqs),
            'request_mapping_count_match': 'yes' if len(local)==len(reqs) else 'no',
            'controlled_lane_connections': controlled_lane_count,
            'uncontrolled_lane_connections': uncontrolled_lane_count,
            'edge_to_edge_movement_groups': len(movement_groups),
            'controlled_movement_groups': controlled_groups,
            'uncontrolled_movement_groups': uncontrolled_groups,
            'partially_controlled_movement_groups': partial_groups,
            'tls_link_count': len(link_to_reqs),
            'tls_state_length': len(phases[0].get('state','')) if phases else 0,
            'phase_count': len(phases),
            'cycle_length_s': cycle,
        })

    # Network-level structural metrics.
    metrics = {
        'net_file': net_path.name,
        'sha256': hashlib.sha256(raw).hexdigest(),
        'edge_elements_total': len(root.findall('edge')),
        'external_edges': len(edges_external),
        'internal_edges': sum(1 for e in root.findall('edge') if e.get('id','').startswith(':') or e.get('function')=='internal'),
        'junction_elements': len(root.findall('junction')),
        'connection_records': len(connections),
        'tls_programs': len(tls_logics),
        'structural_audit_errors': len(audit_errors),
    }
    (outdir/'network_metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
    write_csv(outdir/'tls_summary.csv',summary_rows)
    write_csv(outdir/'lane_level_connection_audit.csv',lane_rows)
    write_csv(outdir/'edge_to_edge_movement_groups.csv',group_rows)
    write_csv(outdir/'phase_compatibility_audit.csv',phase_rows)
    write_csv(outdir/'signal_conflict_details.csv',conflict_rows)
    (outdir/'audit_errors.txt').write_text('\n'.join(audit_errors) if audit_errors else 'No structural mapping-count errors detected.\n',encoding='utf-8')

    # Human-readable report.
    lines = [
        '# Silence5 OSM Rebuild — Static Connection and TLS Audit v01', '',
        f"**Audited file:** `{net_path.name}`  ",
        f"**SHA-256:** `{metrics['sha256']}`  ",
        '**Method:** XML-only static audit; no SUMO simulation was run and no source network was changed.', '',
        '## Network metrics', '',
        f"- Edge elements: {metrics['edge_elements_total']} ({metrics['external_edges']} external, {metrics['internal_edges']} internal)",
        f"- Junctions: {metrics['junction_elements']}",
        f"- Connection records: {metrics['connection_records']}",
        f"- Traffic-light programs: {metrics['tls_programs']}", '',
        '## Intersection movement summary', '',
        '| TLS / study intersection | Incoming lanes | Lane-level movements | Controlled | Uncontrolled | Edge-to-edge groups | Partial groups | Cycle |',
        '|---|---:|---:|---:|---:|---:|---:|---:|'
    ]
    name_map={'Legehar':'Legehar','St.Joseph':'St. Joseph','St.Stephen':'St. Estifanos (network ID: St.Stephen)'}
    for s in summary_rows:
        lines.append(f"| {name_map.get(s['tls_id'],s['tls_id'])} | {s['incoming_lanes']} | {s['lane_level_connections']} | {s['controlled_lane_connections']} | {s['uncontrolled_lane_connections']} | {s['edge_to_edge_movement_groups']} | {s['partially_controlled_movement_groups']} | {s['cycle_length_s']:.0f} s |")
    lines += ['', '## Signal compatibility findings', '',
              'The junction-request indices are reconstructed using the SUMO documented ordering: incoming lanes in the junction `incLanes` order, with lane connections ordered from right to left. The `foes` and `response` bitstrings are read right-to-left (bit 0 is the rightmost character); TLS phase state strings are read left-to-right (character 0 is TLS link index 0).',
              'This distinction is essential: **junction request indices are not TLS link indices**. The mapping is recorded explicitly in `lane_level_connection_audit.csv`.', '']
    unresolved=[]
    for r in phase_rows:
        if int(r['unresolved_protected_green_conflicts']) or int(r['other_green_conflict_reviews']):
            unresolved.append(r)
    if unresolved:
        lines.append('### Phases requiring review')
        for r in unresolved:
            lines.append(f"- {r['tls_id']} phase {r['phase_index']} ({r['duration_s']} s), state `{r['signal_state']}`: {r['unresolved_protected_green_conflicts']} protected-green conflicts; {r['other_green_conflict_reviews']} other review items.")
    else:
        lines.append('No unresolved green-green conflicts were detected by this static request-matrix check.')
    lines += ['', '### Specific St. Joseph finding', '',
              'The current St. Joseph phase 7 has state `rrrrrrrGGrrrrrGG` (6 seconds). The reconstructed request mapping identifies a conflict between:',
              '- TLS link 7: `Gotera-Incoming` lane 1 → `Legehar-Outgoing` lane 2 (left turn; request index 9).',
              '- TLS link 14: `Ghion-Incoming` lane 1 → `St.Joseph-Outgoing` lane 2 (left turn; request index 17).',
              'The request matrix marks these as foes. Request 17 has priority-response bit 1 against request 9, meaning the Ghion left-turn movement is the one that must yield. In phase 7, both TLS links are currently uppercase `G`, so the priority relationship is not expressed in the signal state.',
              'A **candidate for separate testing only** is phase 7 state `rrrrrrrGGrrrrrgg`, changing Ghion left-turn links 14 and 15 from `G` to `g`. This preserves the 16-character state and 90-second cycle while making that movement permissive. It has not been applied to the source file and still requires SUMO 1.27.1 runtime/GUI verification and operational review.', '',
              '## Limitations and next dependencies', '',
              '1. This audit does not establish route intentions or turning proportions. No route file for this OSM rebuild was included in the audited upload set.',
              '2. Terminal links cannot be confirmed from route destinations until the new route file exists.',
              '3. The `St.Stephen` junction is treated as the study St. Estifanos junction based on the user-approved model crosswalk; the network ID remains `St.Stephen`.',
              '4. A movement group with both controlled and uncontrolled lane connections must be split at lane level for queue observation; do not merge it into a single signal-controlled queue.',
              '5. This is not a SUMO runtime-load test, not a simulation validation, and not approval of yellow/all-red clearance durations.', '',
              '## Official SUMO documentation', '',
              '- https://sumo.dlr.de/docs/Networks/SUMO_Road_Networks.html',
              '- https://sumo.dlr.de/docs/Networks/SUMO_Road_Networks.html#requests', '',
              '## Output files', '',
              '- `tls_summary.csv` — one row per signalized intersection.',
              '- `lane_level_connection_audit.csv` — each lane-level movement with reconstructed request index and TLS link index.',
              '- `edge_to_edge_movement_groups.csv` — edge-to-edge groups and control classification.',
              '- `phase_compatibility_audit.csv` — phase-by-phase signal state checks.',
              '- `signal_conflict_details.csv` — each conflicting green pair and priority assessment.',
              '- `network_metrics.json` and `audit_errors.txt` — source identity and structural checks.',
              '- `audit_silence5_connections.py` — rerunnable static audit script.'
    ]
    (outdir/'README_AUDIT_REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return metrics, summary_rows, phase_rows, conflict_rows, audit_errors

if __name__ == '__main__':
    main()
