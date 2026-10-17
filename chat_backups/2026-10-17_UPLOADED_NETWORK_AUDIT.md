# Uploaded SUMO network audit — 2026-10-17

## Scope and evidence status

This report audits the user-uploaded candidate file `corridor_legehar_3lane.net.xml(20261017-100413).gz`. It does **not** claim that this candidate file has been synchronized to or validated as the repository's current network.

- Candidate compressed size: **90,938 bytes**.
- Candidate SHA-256 (compressed file): `362ad6582f836b9a331fda1cb85f87d9549f0b8f7719e09c09d4b94cfcb3c02f`.
- Decompressed XML size: **674,200 bytes**.
- Decompressed XML SHA-256: `da3e919c11e53bc371b54066a8202f3e00aa5a73dcf2f79e7f05937d7720470c`.
- XML root: `net`, SUMO network version attribute `1.20`.
- The XML was successfully decompressed and parsed. This is an XML/topology audit, **not** a full SUMO runtime validation.

The repository's tracked `02_sumo_model/network/working/corridor_legehar_3lane.net.xml.gz` is a different artifact: GitHub reports compressed size **88,853 bytes** and blob SHA `5c5cd170fc9c4b6404ca833de09137aa9f6d54c5`; its gzip trailer reports an uncompressed size of 673,741 bytes. The candidate and tracked files therefore differ and must not be treated as synchronized.

The tracked historical `back up.net.xml` was generated on 2026-10-12. It has a different overall topology, but it reports the same four actual incoming edge IDs at the Legehar target as the uploaded candidate. It is historical evidence only, not a replacement candidate.

## 1. Structural audit

| Check | Result |
|---|---:|
| Total edge elements, including internal edges | 693 |
| Non-internal road edges | 193 |
| Internal edge elements | 500 |
| Junctions | 187 |
| Connection records | 1,252 |
| Type definitions | 7 |
| `tlLogic` definitions | **0** |
| Junctions with `type="traffic_light"` | **0** |
| Connections carrying a TLS `tl` attribute | **0** |
| Non-internal edges with missing endpoint junctions | 0 |
| Connections referencing missing edges | 0 |
| Connections with invalid lane indices | 0 |
| Duplicate connection records detected | 0 |
| Non-internal connection endpoint mismatches | 0 |

The XML/topology checks found no broken edge references or invalid lane indices. However, this does **not** establish that all road geometry, lane continuity, route demand, or traffic-control logic is correct.

## 2. Legehar target junction

Target: `cluster_1110769756_1110777059_1811020944_1811020991`

- Exists in the candidate.
- SUMO junction type: `priority`.
- Coordinates: `(345.03, 673.99)`.
- Name: `legehar`.
- It is **not currently signal controlled** in this file.

### Actual incoming edges in the uploaded candidate

| Incoming edge | Lanes | Configured lane length | From junction |
|---|---:|---:|---|
| `758179884` | 3 | 3.75 m | `clusterJ2_clusterJ3_J4` |
| `758179886#0` | 4 | 15.58 m | `clusterJ2_J3` |
| `758179894#0-AddedOffRampEdge` | 3 | 110.90 m | `758179894#0-AddedOffRampNode` |
| `E0` | 4 | 50.00 m | `cluster533590897_5584858602` |

The previously documented expected incoming IDs `758179881#0` and `758179888` are **absent** from this candidate. The other two expected IDs, `758179884` and `758179886#0`, are present. The two additional actual incoming IDs are `758179894#0-AddedOffRampEdge` and `E0`.

The historical repository backup from 2026-10-12 shows the same actual incoming-edge set at this junction. This indicates that the expected four-edge list in the project notes is stale relative to at least these network snapshots. **Do not recreate or rename the missing IDs blindly.** Reconcile the intended approaches against the current geometry, original map/source data, and route paths first.

### Actual direct lane connections at the target

The following are the connection records in the candidate. The `dir` field is SUMO's connection-direction code; this table does not independently establish the intended road movement or field legality.

| From lane | To lane | SUMO `dir` |
|---|---|---|
| `758179884_0` | `758179885#0_0` | `r` |
| `758179884_1` | `758179887_1` | `s` |
| `758179884_2` | `758179889#0_0` | `l` |
| `758179886#0_0` | `758179887_0` | `r` |
| `758179886#0_1` | `758179887_1` | `r` |
| `758179886#0_1` | `758179889#0_0` | `s` |
| `758179886#0_2` | `758179889#0_1` | `s` |
| `758179886#0_3` | `758179889#0_2` | `s` |
| `758179886#0_3` | `758179882_2` | `l` |
| `758179894#0-AddedOffRampEdge_0` | `758179889#0_0` | `r` |
| `758179894#0-AddedOffRampEdge_0` | `758179882_0` | `s` |
| `758179894#0-AddedOffRampEdge_1` | `758179882_1` | `s` |
| `758179894#0-AddedOffRampEdge_1` | `758179885#0_1` | `l` |
| `758179894#0-AddedOffRampEdge_2` | `758179885#0_0` | `l` |
| `758179894#0-AddedOffRampEdge_2` | `758179887_2` | `t` |
| `E0_0` | `758179882_0` | `r` |
| `E0_1` | `758179885#0_1` | `s` |
| `E0_2` | `758179887_1` | `l` |
| `E0_3` | `758179887_2` | `l` |

There are 19 direct lane-connection records across the four incoming edges. These connections must be checked against route-defined turning proportions and actual permitted movements before constructing a movement-level observer or signal phases.

### Actual outgoing edges

| Outgoing edge | Lanes | Configured lane length |
|---|---:|---:|
| `758179882` | 3 | 111.37 m |
| `758179885#0` | 2 | 6.93 m |
| `758179887` | 3 | 102.54 m |
| `758179889#0` | 3 | 19.29 m |

A lane-continuity flag needs investigation: at the next junction, `758179882_0` has no onward connection, and `758179887_0` and `758179887_1` have no onward connection. Some lanes may intentionally terminate or drop, but this must be verified rather than assumed. This matters for downstream-link identification and terminal-link handling in Max Pressure.

## 3. Geometry and lane-length screening flags

The candidate has **33 non-internal lane records with no outgoing connection**. Many may be terminal edges, lane drops, or connector-related cases; route and junction context is required before classifying them as errors.

**Nineteen lane records across eight non-internal edges** have configured lengths below 5 m. Examples include `758179884` at 3.75 m and several 0.20 m connector/split edges. These are review flags, not automatic errors: SUMO lane geometry can be clipped by junction boundaries, and a short edge can be intentional. Confirm each against the actual network geometry before changing lengths.

A simple screen found **63 lane records** where the configured lane length differs from the polyline length calculated from the lane's `shape` attribute by more than 1 m. The largest differences include lanes on `757834002`, `757843852`, `593666642`, `-E3`, and `E0`. This screen is not a formal SUMO validity test: lane-shape offsets, junction geometry, and edited attributes can affect the comparison. Do not mass-correct these values. Inspect the flagged lanes in NetEdit against their source geometry and measured road segments.

## 4. Three-metre stop-line assumption

The uploaded candidate contains `-E3.199`, from `J3` to the Estifanos junction `cluster_1642556745_2304667126_2304667130_2304667132`. All five lanes on this edge have `endOffset="3.00"`; no `stopOffset` is set on these lanes.

This confirms that the requested **provisional 3.0 m setback assumption** persisted in the candidate. It is a modelling assumption, not a verified Ethiopian design standard or a field-survey measurement. Do not substitute `stopOffset` for `endOffset`.

## 5. Traffic-light and demand readiness

- The candidate has zero `tlLogic` definitions, zero traffic-light junctions, and zero TLS-controlled connections. NetEdit's reported “0 traffic light(s) computed” is consistent with the XML.
- The tracked `corridor.sumocfg` points to `corridor_legehar_3lane.net.xml.gz` but includes only a `net-file`; it has no `route-files` or `additional-files` entry. Therefore, this working configuration does not currently load traffic demand.
- The historical `2026-10-03-11-10-22/osm.sumocfg` uses a different `osm.net.xml.gz` and `osm.passenger.trips.xml`. That older trip file must not be assumed compatible with the current corridor network. Its route endpoints need to be checked against the exact network intended for the experiment.

## 6. Validation limits

The review environment did not have the SUMO `sumo`, `netconvert`, or Python `sumolib` executables/packages available. Consequently, no full SUMO runtime load, route validation, or simulation was performed here. The successful XML parse and structural checks must not be described as full network validation.

## 7. Required next actions

1. Preserve the uploaded candidate and the current Windows working files as separate backups.
2. Reconcile the documented Legehar incoming-edge list with the actual network geometry and source map. Do not manually add the missing expected IDs without evidence.
3. Inspect the 19 Legehar lane connections, especially the two lanes/links with no onward connection, and classify intended terminal lanes versus broken continuity.
4. Review the flagged lane-length/shape discrepancies in NetEdit and compare against source geometry; change only confirmed errors.
5. Build the TLS program only after movements and lane connections are verified. Then audit phases and controlled links.
6. Add or generate demand specifically for the current corridor network; validate route endpoints and remove permissive route-error settings from the baseline workflow.
7. Run a SUMO runtime load check, then establish a reproducible fixed-time baseline before adaptive benchmarking.
8. Only after those checks should the candidate network replace the tracked model file.

## Conclusion

The uploaded candidate is well-formed XML and passes the listed reference/lane-index consistency checks. It is **not yet a validated experimental network**: signal control and demand are absent from the current working configuration, the project movement notes conflict with the actual edge IDs, and lane-continuity/geometry flags remain unresolved. The candidate network binary has therefore not been promoted over the tracked GitHub network by this audit.
