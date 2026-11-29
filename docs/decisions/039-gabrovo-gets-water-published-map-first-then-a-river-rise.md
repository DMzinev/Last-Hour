# 039. Gabrovo gets water: the published Copernicus flood hazard map first, the river-rise ladder second

- Date and time: 29 Nov 2026, morning (EET); the exact time of Ivan's answer is (to be completed). The search
  report was saved at 09:15 and the byte ranges at 09:35-09:37 (`local-work/data/cems-efas-hazard/`).
- Status: taken by Ivan. He asked, then chose from a search. Quoted: "Gabrovo needs to have real numbers";
  "WE NEED THE DEPTH OF WATER IMMEDIATELY SO THAT IF IT FLOODS, WE CAN ESTIMATE THE INDIRECT COST - AS A
  WHAT-IF"; "Why can't we make one? Like real verifiable one?". After the search he approved fetching the
  tiles as byte ranges and chose, for Gabrovo, "Both, published map first". **The Gabrovo folder is being
  assembled and is not installed in `dimitar/scenarios/` yet.** Dimitar has not seen this record.
- Context: decision 030 (28 Nov) kept Gabrovo a what-if of closed bridges with no flood rows. A search of
  29 Nov (a subagent; `docs/` has no copy of its report, it is in the session's task output
  `wa8v17vgf.output`) tested 16 candidate sources and found that the current Copernicus Emergency Management
  Service flood hazard map has water in Gabrovo: "River flood hazard maps for Europe and the Mediterranean
  Basin region", version 3.1.1 (README dated 05.03.2026), Joint Research Centre for CEMS (EFAS), DOI
  10.2905/1D128B6C-A4EE-4858-9E34-6210707F3C81, at the 10-, 100- and 500-year return periods. The search read
  the tile that covers the city itself, at 20 points (the centre, eight bridge sections, eleven points on the
  Yantra line).
- **What in decision 030 no longer holds** (030 itself is left as it was; it is history):
  - The premise "the European 100-year flood hazard map has no water on any road of the city; its nearest
    flooded road is about 20 km away, near Sevlievo" is true of the older version only (the maps under
    `FLOODS/EuropeanMaps/`, "v2"; the search found them dry within about 17 km). It is false of version 3.1.1.
  - Option 3 of 030 ("a map of another return period. Against: whether one is published was not checked") is
    now answered: the current map has water at 10 to 500 years.
  - The reason "for a 100-year event the city stays dry" and the consequence "the pitch says that depth is
    used for Evros and not for Gabrovo" no longer stand. Requirement D5 and the change log of `docs/SPEC.md`
    (28 Nov, "the 100-year map has no water on any road of the city") are to be changed when the folder is
    installed: (to be completed).
  - What still holds: the closures of the bridges remain a stated what-if date; the finding that the old maps
    were dry was true of the old maps.
- Options:
  1. Keep decision 030 and say nothing new. Against: the premise is false for the current map.
  2. The published map only. For: published, not ours. Against: the map is a 10-, 100- or 500-year modelled
     flood, so the what-if is a return period, not "what if the river rises 2 m"; and it has the river-channel
     problem below.
  3. The elevation ladder only (+1, +2, +3 m, decision 037). Against: ours, not published, not validated.
  4. **Both, the published map first** (Ivan's choice), then the ladder.
- Decision: option 4. The Gabrovo folder gets dates for the 10-, 100- and 500-year floods of the published
  map, then the dates of the +1, +2 and +3 m rise of decision 037, labelled as an illustration that is not
  validated. Tools: `dimitar/data/hazard_map.py` (reads the map by byte range, laid over the road pieces,
  commit 42dfdc7). Byte ranges only: header, tile index and the nine tiles around the city, saved with their
  manifest outside the repository (`local-work/data/cems-efas-hazard/`). The manifest records 189,723 bytes in
  all (four files: the three return periods and the permanent water bodies).
- Reason: Ivan wants real numbers; a published map is the nearest thing to that, and the ladder answers
  "what if" for a premise a person can state.
- Consequences (what a presenter must say out loud):
  - The map is Modelled. A return period is a flood of that yearly probability, not a forecast, and not a
    flood that happened. There was no satellite-observed flood in the city (the search: the Global Flood
    Monitoring showed 0 flooded pixels on 9 valid passes; no rapid-mapping activation).
  - In the centre every wet cell at a bridge or along the Yantra is a cell of the permanent-water layer: the
    water is modelled in the river channel, at 0.2 to 0.6 m at the centre bridges, not on a deck or a street.
    The tool keeps that water apart (`river_cell_m`) and never counts it as flooded road. Wet cells outside the
    channel lie mainly north, between about 42.89 and 42.92 N, at 1 to 8 m in a repeating pattern that may be
    a sink in the elevation model (the search's inference, not checked).
  - The cells are 3 arc-seconds (about 68 m by 93 m). Tributaries with small catchments (rivers under about
    150 km2) are not in the map; there is no water south of about 42.86 N on the Yantra.
  - Licence: two statements in the same folder. `copyright.txt`: (c) European Union, CC BY 4.0. `README.txt`:
    Open Data Commons Open Database License v1.0 (ODbL). Both allow reuse with attribution; ODbL adds
    share-alike on a derived database. The repository already carries ODbL OpenStreetMap data. The team must
    confirm which to cite: (to be completed). Row in `docs/stack.md`.
  - The official Bulgarian flood maps for the area (APSFR BG1_APSFR_YN_031, 20, 100 and 1000 years) exist but
    could not be queried; the search says the national map is the better source after the hackathon.
  - Figures of the Gabrovo dates are (to be completed) once the folder is installed and the results file is
    written again; no figure is quoted here.
  - Fallback if the folder cannot be installed: Gabrovo stays the stated what-if of decision 030, with the
    premise corrected in the pitch.
- Related files: `dimitar/data/hazard_map.py`, `dimitar/tests/test_hazard_map.py` (commit 42dfdc7),
  `local-work/data/cems-efas-hazard/manifest.json` (not in the repository), `docs/stack.md`, decisions 024,
  030, 037, 040.
