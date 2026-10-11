# Legehar geometry: field evidence and existing-conditions correction plan

Status: **work in progress; geometry not validated**. Updated 2026-10-11. This is an evidence record, not an instruction to replace network geometry automatically.

## Site and scope

- MSc study: Estifanos–Legehar corridor, Addis Ababa; St. Joseph is an intermediate intersection in historical corridor references.
- Junction: `cluster_1110769756_1110777059_1811020944_1811020991`.
- Target approach: **Mexico side, eastbound toward Legehar, south of the elevated Addis Ababa Light Rail**.
- **Field observation reported by the researcher:** three vehicle lanes at this approach during an **August 27** site visit (year should be explicitly entered in the original field log). Street photographs/video are supporting field material; exact approach IDs should be checked against geographical orientation.
- Evidence classification: **user-reported field observation**, *not* an independently audited lane survey. Do not claim that the image alone proves all widths, markings, or movement restrictions.

## Network values verified from supplied manual-network XML

File: `02_sumo_model/network/working/corridor_legehar_manual_v1.net.xml.gz`

- The working junction has type `priority`, with zero `tlLogic` programs in this saved network snapshot.
- Incoming edge `758179894#0-AddedOffRampEdge.63` is `J0` → Legehar. It has **four configured lanes**, each with recorded SUMO lane length **44.55 m** and speed **27.78 m/s**.
- Upstream edge `758179894#0-AddedOffRampEdge` feeds `J0` with **three lanes**.
- Lane 0 of the four-lane section has both **right** and **straight** connections in this XML. A dedicated right-turn-only lane is **not** established by that configuration.
- The researcher explained that the fourth lane was designed as a right-turn pocket, but there is **no independently measured present-day pocket length**: a roughly 45 m red line in Google Earth was drawn to fit the model's 44.55 m length. It cannot be used to validate that same model length.
- The OSM-derived source network and its raw-imported backup remain separate and must not be overwritten.

## Other evidence and limitations

1. Aregay Fkadu Kebede (2020), *Evaluation of Adaptive Traffic Signal Control Using Traffic Simulation: A case study in Addis Ababa, Ethiopia*, KTH Royal Institute of Technology. Official PDF: https://kth.diva-portal.org/smash/get/diva2%3A1449662/FULLTEXT01.pdf . Chapter 4 PDF pp. 46–50 describes a ~1.7 km Legehar–St. Joseph–St. Estifanos VISSIM corridor with a scaled AutoCAD layout and links/connectors; appendix pp. 95–96 contains historical Legehar turning counts and corridor traffic/OD. These historical diagrams are **not a 2026 field-validated geometry file**.
2. Temesgen Alemayehu (2015), *Capacity Evaluation of Roundabout and Signalized Junctions in Addis Ababa*, Table 5.31 (PDF p. 93), reports **three entry and three exit lanes on the Mexico approach** in that historic study. Recheck approach equivalence and any later reconstruction; do not silently transplant its lane width or timing data.
3. The user's Google Earth imagery for 2023–2026, street photos and ~87-second field video show the area but railway pillars, shadows and camera angle obstruct some lane boundaries. Source images/video remain in the research evidence archive; do not relabel them as surveyed plans.
4. Some historical model records mention a 90-second Legehar signal and 27 controlled links, but the current manual-network snapshot contains none; no signal program should be copied before connections are finalized.

## Controlled change procedure (geometry first)

1. In NetEdit, **save any unsaved changes** under a new checkpoint name first; preserve `corridor_legehar_manual_v1.net.xml.gz` untouched.
2. Make another clearly named **existing-conditions** version for the three-lane revision (suggested `corridor_legehar_existing_3lane_v2.net.xml.gz`). Keep the provisional four-lane model as a separate scenario; the original is not a validated baseline.
3. Check the exact alignment of the eastbound approach and current railway median; confirm whether three physical lanes are continuous or include any short turn bay. Mark taper/stop-line positions as **unknown** until measured.
4. In the new file only, align edge lane count and J0 widening representation to the documented field condition. **Do not automatically delete J0**: inspect whether it is still needed for geometric transitions or other attached links.
5. Recompute and re-inspect lane connections, gaps, missing exits, vehicle permissions and junction shapes only **after geometry is stable**. Then later: fixed-time TLS, routes and demand, baseline, movement-level Max Pressure observer.

## Outstanding geometry questions

- Exact real lane widths, permitted turning movements, and any auxiliary pocket or taper length at the Mexico eastbound approach.
- Whether railway columns and pedestrian crossings require revised road boundaries or an added conflict area.
- Detailed approach-by-approach lane counts elsewhere along the corridor, including St. Joseph and St. Estifanos.
- Whether local uncommitted NetEdit changes differ from the saved file in GitHub.

**Research rule:** distinguish field-observed, historic, image-estimated, and SUMO-configured quantities. No current controller performance has been demonstrated by this evidence.
