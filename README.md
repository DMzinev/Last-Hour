# The Next Hour

A flood closes roads. People and goods then drive longer routes, or cannot travel at all, and that costs money
every day, also in places that stay dry. The Next Hour takes a satellite flood map, finds the road sections it
closes, and says what the closures cost per day: a range in euros, split into lost time and extra kilometres,
plus the people cut off. This is the detour cost, **one part of the indirect loss**. It compares the actions of
each scenario (for the Evros flood: wait, keep a bypass open, reopen a road), says for each what it avoids per day
against doing nothing, and orders the uncertain crossings to check first in the field.

Built for CASSINI Hackathon 12, Challenge 2 (space-enabled crisis response and civil resilience), Gabrovo,
27–29 Nov 2026. **It is a proof of concept**: every number says how it is known, and none is made up.

## Try it

**The page.** Open `dimitar/web/index.html` in a web browser (double-click it). It needs no server and no
internet: the page, its map tool (Leaflet) and its data are in the repository, and the data are already packed in
`dimitar/web/data/data.js`. At the top is the menu bar (the name, the scenario buttons, a link to the business
calculator, a button that hides the side panel); the date buttons are under the map. For development
a small local server is there too: `python3 -X utf8 dimitar/serve.py` from the top folder, then open
`http://localhost:8766/dimitar/web/`. It tells the browser to keep no copy, so a reload shows the files as they are.
Non-technical users can read [`docs/help/`](docs/help/README.md); the same text is in the page's Help tab.

**The calculation.** You need Python 3 (built with 3.14.4). The calculation core (`ivan/engine/`, with its
tests) needs **only Python's standard library**: there is nothing to install for it.

```sh
# 1. Compute the results of the Evros 2026 flood (takes about 1–3 minutes).
python3 -m ivan.engine.run dimitar/scenarios/evros-2026 --settings ivan/settings/greece.settings.json

# 2. Pack the results for the page (rewrites dimitar/web/data/data.js), then open dimitar/web/index.html
python3 -X utf8 dimitar/publish.py --first evros-2026
```

The second command's `--first` names the scenario the page opens with. The first command writes
`ivan/results/evros-2026.json` (17.7 MB; Gabrovo 26.8 MB, Tsarevo 0.1 MB). The Gabrovo file and the packed
`dimitar/web/data/data.js` (43.7 MB) are larger than the 20 MB we aimed for, because all seven Gabrovo dates were
kept; [`docs/backlog.md`](docs/backlog.md) names a lossless way to shrink them. Options of the first command:
`--out <file>` writes elsewhere; `--data <folder>` names the folder that holds Copernicus products, which the
engine then reads itself. The dates of Evros and Tsarevo name Global Flood Monitoring passes as evidence
(decision 044); evidence changes no figure. Run without `--data`, the engine still computes every number, and the results say in one sentence that the
evidence was not read. The committed results files were made with `--data` and with the libraries of
`requirements.txt` installed (rasterio, pyproj and others), which the calculation core itself does not need. The
same inputs always give the same file. The results of the other two scenarios are in
`ivan/results/`; their commands are the same with `dimitar/scenarios/tsarevo-2023` or
`dimitar/scenarios/gabrovo-hypothetical` and `ivan/settings/bulgaria.settings.json`.

**The libraries (a virtual environment).** Reading Copernicus products natively (`ivan/sources/`, when a date
names products) and the data build (`dimitar/data/`, `dimitar/tests/`) need libraries. Make a virtual environment
in the top folder:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

`requirements.txt` lists osmnx, geopandas, shapely, pyproj, pyogrio, rasterio, numpy, pandas, scipy, networkx,
pytest, requests and pillow, with the versions of the computers that built the data.

These two install lines have not yet been tested on a clean computer.

**The business calculator** is a page of its own: open `ivan/calc/business.html` and choose a results file. It has
three steps: the flood (which flood, which day, which action), your business (where you are, the road your
vehicles use, trips, gross profit, days of stock) and your own vehicle costs (optional). It reads the floods from
`dimitar/web/data/data.js`, or a results file you choose. A business enters its own figures, and the calculator
lists only the roads the engine counted. A negative or non-number entry reads "not a valid figure (left out)".
Beside the gross profit it shows a level of verification: Declared, Documented or Confirmed. What a business
types is used for the calculation only: it is not stored, saved or sent anywhere.

**Tests.**

```sh
# the engine (standard library)
python3 -m unittest ivan/tests/test_engine_core.py ivan/tests/test_engine_run.py ivan/tests/test_gravity.py \
  ivan/tests/test_engine_repair.py ivan/tests/test_engine_elevation.py
node --test ivan/tests/business.test.js dimitar/web/tests/    # calculator and page (Node.js)
.venv/bin/python -m pytest -q dimitar/tests                   # the data work (needs the virtual environment)
.venv/bin/python -m pytest -q ivan/tests                      # also the readers of ivan/sources/ (needs it)
```

All tests pass. Two tests in `ivan/tests/test_sources_cems.py` (`AgainstTheDataBuild`, 19 and 24 February) are
marked as expected failures: the reader of Copernicus rapid-mapping packages does not yet give the same road
sections as the data build.

## How it works

```mermaid
flowchart LR
  A[Copernicus flood map<br>OpenStreetMap roads<br>population grid<br>traffic counts] --> B[Scenario folder<br>dimitar/scenarios/]
  B --> C[Engine<br>ivan/engine/]
  S[Settings<br>unit values with sources] --> C
  C --> D[Results file<br>ivan/results/]
  D --> E[Page<br>dimitar/web/]
  D --> F[Business calculator<br>ivan/calc/]
```

1. **Data work** (`dimitar/data/`, Python) prepares one folder per flood: road sections from OpenStreetMap, the
   metres of each section under water from the Copernicus map, the people of each place, the traffic counts,
   field reports and the actions to compare. It only prepares the data; the engine makes every decision.
2. **The engine** (`ivan/engine/`, Python standard library for the calculation core; the readers of
   Copernicus products in `ivan/sources/` use the libraries of the virtual environment, and only when a date
   names products) decides the status of each section (closed, slow, open, or unclear when a bridge is over the
   water), finds the fastest detour for each counted road, and prices it:

   `vehicles × people per car × extra hours × value of time + vehicles × extra km × cost per km`

   The arithmetic is repeated 1,000 times (a Monte Carlo simulation) over the published ranges of the inputs,
   so every euro is a range; the main figure is the one from the most likely inputs, which a person can recompute
   by hand. A road with no route is counted (vehicles, people cut off), never given a price. Roads with no count
   get a gravity-model estimate of their traffic, kept as a separate Modelled line (see Limits). Apart from the
   detour cost, and never added to it, the file holds a ceiling ("at most") for the repair cost of the flooded
   roads, from the published tables of van Ginkel et al. (2021); the page does not show it yet. Each option row
   holds what it avoids per day against no action, with one sentence; each cut section holds its importance
   (high, medium or low, by rank).
3. **The page** (`dimitar/web/`, plain JavaScript and Leaflet) only shows the results file: the map (three line
   widths by importance, with a legend), the cost per day, the options and "check first". It computes nothing, and
   is built to open from disk with the network off (not yet tested with the network off). Its stylesheet loads the
   typeface Sofia Sans from `ivan/design/fonts/`.

The folder `contracts/worked-example` and the files `contracts/worked-example.results.json` and
`contracts/worked-example.settings.json` hold a tiny example worked out by hand; the tests check the engine
against it. The decisions are in [`docs/decisions/`](docs/decisions/).

## Space data

| Programme | What we use | For | How it is known | Status |
|---|---|---|---|---|
| Copernicus | Emergency Management Service, Rapid Mapping activation EMSR868 (Evros, Greece): the flood outlines of 19, 24, 26 and 27 Feb 2026 (products made from radar images: Sentinel-1 on 19 and 24 Feb, TerraSAR-X on 26 Feb, ICEYE on 27 Feb) | Which road sections are under water, per date. The committed Evros results use the finished rows of the data build (`dimitar/data/water.py`); a reader of the packages themselves (`ivan/sources/cems_rapid_mapping.py`) is being written and is not yet the source of any committed result | Water: Observed by the satellites. Depth: Modelled by the service | Used |
| Copernicus | Emergency Management Service, European flood hazard map (EFAS), the 10-, 100- and 500-year floods, for Gabrovo | The Gabrovo what-if flood, first part: a published map | Modelled (a hazard map, not an event) | Used (the 10-, 100- and 500-year dates of the Gabrovo folder) |
| Copernicus | Copernicus DEM GLO-30 (elevation model, 30 m) | The Gabrovo what-if flood, second part: the water and its depth from a stated river rise of 1, 2 and 3 m (`ivan/engine/elevation.py`, decision 037). An illustration, **not validated**: on Evros the same method did not reproduce the depth that the Copernicus rapid-mapping product gives (about half the deep road metres), so no depth is filled from it there | Modelled; the rise is Assumed | Used (the +1, +2 and +3 m dates of the Gabrovo folder) |
| Copernicus | Global Flood Monitoring (GFM), Sentinel-1 | Read by `ivan/sources/gfm.py` (tested). An input of the committed Evros and Tsarevo results as evidence only: it changes no figure (decision 044) | Observed by the satellite; shown, not counted | Used as evidence |
| EU, Joint Research Centre | Global Human Settlement Layer, GHS-POP R2023A | The people of places that have no population figure in OpenStreetMap | Modelled (a population grid) | Used |
| EU, Joint Research Centre | European river flood hazard map, 100-year return period (the older version) | Checked for Gabrovo: no water on any road of the city, so **not used** (decision 030). The newer Copernicus EMS map above does show water in Gabrovo | Modelled; our reading of it is Derived | Not used |
| Galileo | One field report: a footbridge over the Yantra in Gabrovo, measured on 28 Nov 2026 with a phone that used Galileo satellites (5 in the fix, 3.6 m position error), typed in from screenshots ([record](docs/experiments/2026-11-28-galileo-report-yantra-bridge.md)). A reader for raw receiver logs exists (`ivan/sources/galileo_fix.py`); it has read no real log yet and is tested on made-up logs only | Where the person who checked a crossing stood | Observed, and the phone's own estimate. Galileo gives no road or damage data, and we do not check whether a signal is genuine | Used (one report) |

## Instruments

| Kind | What | Used for |
|---|---|---|
| Other data | OpenStreetMap (Overpass API, through OSMnx) | Roads, bridges, places |
| Other data | Egnatia Odos SA traffic counts, road 51 (2015–2016) | Vehicles per day on a counted road |
| Other data | Gabrovo – Shipka Highway cost-benefit study (AECOM, 2012) | Traffic on road I-5 at Gabrovo (4,379 vehicles a day; 4,379 to 4,723, table 5.1; modelled by the study), cost per km, inputs of the gravity estimate |
| Other data | EU handbook on the external costs of transport | Value of time and people per car (ranges, assumed for our areas) |
| Other data | Eurostat regional accounts (NUTS 3) and population on 1 January | Output per person per day, for the output exposed in places cut off; the population of Bulgaria for the gravity estimate |
| Other data | News pages of the Tsarevo 2023 flood, each with its address and date | Dates and facts of the closure records of Tsarevo only |
| Code | Python 3 standard library | The engine and its tests |
| Code | OSMnx, geopandas, shapely, pyproj, pyogrio, rasterio, numpy, pandas, scipy, networkx, pytest ([`requirements.txt`](requirements.txt)); requests, pillow | The data work, the readers of Copernicus products and the tests of both (virtual environment `.venv`) |
| Code | Leaflet 1.9.4 (stored in the repository) | The map of the page |
| Code | Node.js | The tests of the page and the calculator only |
| Code | Sofia Sans (variable font, stored in `ivan/design/fonts/`) | The typeface of the page and of the specimen page of `ivan/design/` |
| AI | Claude Code | Parts of the code and the text were produced with AI and reviewed by the team |

Every source, its licence and its status is in [`docs/stack.md`](docs/stack.md).

## Limits

- **Detour cost is one part of the indirect loss.** Not computed, and said so: businesses that enter no figures
  of their own, and supply-chain effects. The business calculator shows the level of its gross-profit figure
  (Declared unless evidence is entered); it does not verify anything itself.
- **Not built:** access to hospitals (left out of the demo by decision 009), NACH (the road-network measure of the
  team's first plan), damage to buildings and bridges, other hazards, a trained traffic model, and planning for
  more than one repair crew.
- **What the ranges cover.** The 1,000 repeats draw three inputs, each between its published low and high (a
  triangle around the most likely value): the value of time, the cost per km and the traffic of each counted
  road. People per car (1.7) and the 20 km/h speed on a flooded section stay fixed. A range shows the spread
  of those three inputs, not all the uncertainty.
- **The gravity estimate is a floor.** It keeps every trip inside the study area and leaves out trips inside one
  zone of the national model, so it counts too few: on road I-5 it gives 993 vehicles a day where the AECOM
  study has 4,379. It is not scaled to the counted road, and it is empty in the "check first" states. It is
  never added to the counted figures and never used for the ranking.
- **The output exposed is an upper bound**, never a loss: what a day of full standstill would be worth in the
  places cut off. It is not added to the detour cost.
- **Evros prices one road.** Road 51 is counted between Didymoteicho and Thourio (4,954 vehicles a day, observed).
  The corridor from Soufli to Didymoteicho, the main corridor of the headline, uses that count as an upper limit,
  so its figures read "at most" (a derived figure). The counts are ten years older than the flood. The flooded
  local roads have no traffic data: the map shows their status, with no detour and no euros. The headline of
  the Evros dates is the extra minutes on that corridor: 2.0 (19 Feb), 28.8 (24 Feb), 21.9 (26 Feb) and
  28.8 (27 Feb).
- **Evros, unknown depth.** Water of unknown depth is never read as shallow: 20 m or more of it closes a section
  (decision 033). On 27 Feb, "Keep the bypass street passable" costs at most 46,634 euros a day (most likely
  value; about 39,458 to 57,167 over the ranges). Under "check first", a crossing found closed stays closed in
  the first step of an option. Each "check first" sentence names the options by name and says "at most" for an
  upper limit.
- **Tsarevo 2023** has no traffic count on its road: it shows routes and people cut off (480 on 5 Sep 2023), no
  euros. The vehicles with no route are "not computed" (unknown), not 0. A separate gravity-model estimate
  (modelled, from Bulgaria's national transport model) is in the file; the ranking never uses it. Closures that
  were reported but could not be placed on the road network are named on the page, and the figures are then a
  lower bound. An option that starts from every road open says in words which closures of its date it leaves
  out (for example the bridge over the Veleka at the entrance of Sinemorets); no count changes because of it.
- **Gabrovo** is a flood that has not happened: every view says "Hypothetical scenario: modelled floods and river
  rises, none of them a flood that happened". Every date is a **what-if**, not a forecast. It has seven dates in
  three groups: a baseline with every bridge open; the 10-, 100- and 500-year floods of the Copernicus EMS flood
  hazard map (CEMS-EFAS, River flood hazard maps for Europe, version 3.1.1); and river rises of +1, +2 and +3 m
  computed from the Copernicus DEM GLO-30. The river rises are an illustration that failed its checks on two real
  floods, so they are **not validated**. People cut off (most likely detour cost per day): baseline 0 (0 euros);
  10-year 26,829 (1,840 euros); 100-year 26,829 (1,840); 500-year 26,829 (2,499); +1 m 128 (817); +2 m 1,384 (817);
  +3 m 1,716 (2,499). Most of the people of the 10-year flood (24,706 of 26,829) are "in doubt": they are cut off
  only if sections that no one has checked are closed. The traffic of road I-5 is 4,379 vehicles a day (4,379 to
  4,723), from the study's table 5.1 (modelled, 2008; decision 032). For bridges with no counted road over them
  the result says "not measured": their cost is unknown, not zero.
- **A bridge over water** is "unclear" (counted as closed until someone checks it) when 20 m or more of water is
  under it, when the whole bridge is wet, or when its length is unknown (decision 045). A short touch of water
  does not make a long bridge unclear.
- **The other end of the range.** Each date also holds its figures with every unclear section found open: the
  other end of the range. The page shows both ends under "What this number rests on". A figure marked "at most" is
  a worst case, not a proven ceiling.
- **Pay-back.** Where a saving is only "at most" (an upper limit), the page says so and gives no pay-back
  figure: a cost below an upper limit is not known to pay for itself.
- The value of time is in 2016 prices; the cost per km comes from a Bulgarian report and is used for Greece.
- The 0.3 m depth limit and the 20 km/h speed on a flooded but passable section are assumptions, named on the page.

## Team

| Person | Role |
|---|---|
| Dimitar Mizinev | Data work, scenario folders, the page (`dimitar/`) |
| Ivan | The engine, the look, the business calculator (`ivan/`) |
| Simeon Andreev | Business Logic |
| Natalia Stefanova | Socioeconomical Analysis, Project Management |

Team coordinator: (to complete).

## Licence and credits

Code: MIT, see [`LICENSE`](LICENSE). The scenario folders and `data.js` hold roads and places taken from
OpenStreetMap, which stay under OpenStreetMap's own licence (ODbL); the MIT licence covers the code. The data
licences ask for the lines below; the full list with its terms is in [`docs/stack.md`](docs/stack.md):

- Roads and places: © OpenStreetMap contributors, ODbL (the wording is in `docs/stack.md`).
- Flood outlines of Evros: Copernicus Emergency Management Service (© 2026 European Union), [EMSR868] Orestiada:
  delineation products of 19, 24, 26 and 27 Feb 2026.
- Flood hazard map of Gabrovo: © European Union, 1995-2026, Copernicus Emergency Management Service (EFAS), JRC,
  River flood hazard maps for Europe and the Mediterranean Basin region v3.1.1,
  doi:10.2905/1D128B6C-A4EE-4858-9E34-6210707F3C81, CC BY 4.0; sampled along OpenStreetMap roads (changed).
- Elevation: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH
  2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in
  charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the
  Copernicus WorldDEM-30.
- Global Flood Monitoring: Contains modified Copernicus Emergency Management Service information 2023 and 2026.
- Population grid: Schiavina, M., Freire, S., Carioli, A., MacManus, K. (2023): GHS-POP R2023A - GHS population
  grid multitemporal (1975-2030). European Commission, Joint Research Centre (JRC),
  doi:10.2905/2FF68A52-5B5B-4A22-8F40-C41DA8332CFE. Reuse is authorised, provided the source is acknowledged.
- Egnatia Odos SA traffic observatory (traffic counts).
- Typeface Sofia Sans: Copyright 2019 The Sofia Sans Project Authors, SIL Open Font License 1.1
  ([`ivan/design/fonts/OFL.txt`](ivan/design/fonts/OFL.txt)).
- Leaflet 1.9.4: BSD-2-Clause ([`dimitar/web/vendor/LICENSE-leaflet.txt`](dimitar/web/vendor/LICENSE-leaflet.txt)).

Parts of the code and the text were produced with AI (Claude Code) and reviewed by the team.
