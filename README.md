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

Nothing to install for the calculation or the page. You need Python 3 (built with 3.14) and a web browser.

```sh
# 1. Compute the results of the Evros 2026 flood (about 75 to 90 seconds; 73 s and 88 s measured on 28 Nov 2026)
python3 -m ivan.engine.run dimitar/scenarios/evros-2026 --settings ivan/settings/greece.settings.json

# 2. Pack the results for the page, then open dimitar/web/index.html in a browser
python3 -X utf8 dimitar/publish.py
```

The first command writes `ivan/results/evros-2026.json` (a 17 MB file; add `--out <file>` to write elsewhere).
The same inputs always give the same file. The results of the other two scenarios are already in `ivan/results/`;
their commands are the same with `dimitar/scenarios/tsarevo-2023` or `dimitar/scenarios/gabrovo-hypothetical` and
`ivan/settings/bulgaria.settings.json`. The second command rewrites `dimitar/web/data/data.js`, the one file the
page reads.

The business calculator is a page of its own: open `ivan/calc/business.html` and choose a results file. When the
file has several dates, it asks for one. A business enters its own figures; it lists only the roads the engine
counted; a negative or non-number entry reads "not a valid figure (left out)". Beside the gross profit it shows a
level of verification: Declared, Documented or Confirmed. What a business types is used for the calculation only:
it is not stored, saved or sent anywhere.

Tests:

```sh
python3 -m unittest ivan/tests/test_engine_core.py ivan/tests/test_engine_run.py ivan/tests/test_gravity.py   # the engine
node --test ivan/tests/business.test.js dimitar/web/tests/                          # calculator and page (Node.js)
python3 -m pytest dimitar/tests                                                     # the data work (needs requirements.txt)
```

On 28 Nov 2026 the first command ran 104 tests and the second 94, all passing, in about 2 to 3 seconds each. The third
was **not run** in the last check: `pytest` and the data libraries of `requirements.txt` were not installed on
that computer.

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
   field reports and the actions to compare. It measures; it decides nothing.
2. **The engine** (`ivan/engine/`, Python standard library only) decides the status of each section (closed,
   slow, open, or unclear when a bridge is over the water), finds the fastest detour for each counted road,
   and prices it: vehicles × people per car × extra hours × value of time, plus vehicles × extra km × cost per
   km. The arithmetic is repeated 1,000 times over the published ranges of the inputs, so every euro is a
   range. A road with no route is counted (vehicles, people cut off), never given a price. Apart from the detour cost, and
   never added to it, the file holds a ceiling ("at most") for the repair cost of the flooded roads, from the
   published tables of van Ginkel et al. (2021); the page does not show it yet. Each option row holds
   what it avoids per day against no action, with one sentence; each cut section holds its importance (high,
   medium or low, by rank, with no invented limit).
3. **The page** (`dimitar/web/`, plain JavaScript and Leaflet) only shows the results file: the map (three line
   widths by importance, with a legend), the cost per day, the options and "check first". It computes nothing, and
   is built to open from disk with the network off (not yet verified by a person). It does not yet load the new stylesheet and typeface of
   `ivan/design/`.

The folder `contracts/worked-example` and the files `contracts/worked-example.results.json` and `contracts/worked-example.settings.json` hold a tiny example worked out by hand; the tests check the engine
against it. The full requirements are in [`docs/SPEC.md`](docs/SPEC.md), the decisions in
[`docs/decisions/`](docs/decisions/).

## Space data

| Programme | What we use | For | How it is known |
|---|---|---|---|
| Copernicus | Emergency Management Service, Rapid Mapping activation EMSR868 (Evros, Greece): the flood outlines of 19, 24, 26 and 27 Feb 2026 (products made from radar images: Sentinel-1 on 19 and 24 Feb, TerraSAR-X on 26 Feb, ICEYE on 27 Feb; we do not process the images ourselves) | Which road sections are under water, per date | Water: Observed by the satellites. Depth: Modelled by the service |
| EU, Joint Research Centre | Global Human Settlement Layer, GHS-POP R2023A | The people of places that have no population figure in OpenStreetMap | Modelled (a population grid) |
| EU, Joint Research Centre | European river flood hazard map, 100-year return period | Checked for Gabrovo: it has no water on any road of the city, so it is **not used** as a flood input; the Gabrovo closures are a stated what-if (decision 030) | Modelled; our reading of it is Derived, to be confirmed by a person |
| Galileo | One field report, the only use of Galileo: a footbridge over the Yantra in Gabrovo, measured with a phone that used Galileo satellites (5 in the fix, 3.6 m position error, [record](docs/experiments/2026-11-28-galileo-report-yantra-bridge.md)) | Where the person who checked a crossing stood | Observed, and the phone's own estimate. Galileo gives no road or damage data, and we do not check whether a signal is genuine |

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
| Code | OSMnx, geopandas, shapely, pyproj, pyogrio, rasterio, numpy, pandas, scipy, networkx, pytest ([`requirements.txt`](requirements.txt)); requests | The data work and its tests |
| Code | Leaflet 1.9.4 (stored in the repository) | The map of the page |
| Code | Node.js | The tests of the page and the calculator only |
| Code | Sofia Sans (variable font, stored in `ivan/design/fonts/`) | The typeface of the stylesheet and the specimen page of `ivan/design/`; the main page does not load it yet |
| AI | Claude Code | Parts of the code and the text were produced with AI and reviewed by the team |

Every source, its licence and its status is in [`docs/stack.md`](docs/stack.md).

## Limits

- **Detour cost is one part of the indirect loss.** Not computed, and said so: businesses that enter no figures
  of their own, and supply-chain effects.
- **The output exposed is an upper bound**, never a loss: what a day of full standstill would be worth in the
  places cut off. It is not added to the detour cost.
- **Evros prices one road.** Road 51 is counted between Didymoteicho and Thourio (4,954 vehicles a day, observed).
  The corridor from Soufli to Didymoteicho, the main corridor of the headline, uses that count as an upper limit,
  so its figures read "at most" (a derived figure). The counts are ten years older than the flood. The flooded
  local roads have no traffic data: the map shows their status, with no detour and no euros. The headline of the Evros dates is the
  extra minutes on that corridor: 2.0 (19 Feb), 28.8 (24 Feb), 21.9 (26 Feb) and 34.1 (27 Feb).
- **Evros, unknown depth.** Water of unknown depth is never read as shallow: 20 m or more of it closes a section
  (decision 033). On 27 Feb, "Keep the bypass street passable" costs at most 46,634 euros a day
  (most likely value; about 39,458 to 57,167 over the ranges). Under "check first", a crossing found closed stays closed in the first step of an option.
  Each "check first" sentence names the options by name and says "at most" for an upper limit.
- **Tsarevo 2023** has no traffic count on its road: it shows routes and people cut off (480 on 5 Sep 2023), no
  euros. The vehicles with no route are "not computed" (unknown), not 0. A separate gravity-model estimate
  (modelled, from Bulgaria's national transport model) is in the file; the ranking never uses it.
- **Gabrovo** is a flood that has not happened: every view says "Hypothetical scenario". Its one date reads
  "What-if: every bridge open; each option closes one bridge". The traffic of road I-5 is 4,379 vehicles a day
  (4,379 to 4,723), from the study's table 5.1 (modelled, 2008; decision 032). Closing the Hemus boulevard bridge
  (on I-5) costs about 266 euros a day (226 to 304); the six other bridges of the centre cost 0, because they are
  off the route of I-5. The European flood hazard map was checked and is not used (decision 030).
- **Not computed:** businesses that enter no figures of their own, and supply-chain effects. The business
  calculator shows the level of its gross-profit figure (Declared unless evidence is entered); it does not verify
  anything itself.
- The value of time is in 2016 prices; the cost per km comes from a Bulgarian report and is used for Greece.
- The 0.3 m depth limit and the 20 km/h speed on a flooded but passable section are assumptions, named on the page.

## Team

| Person | Role |
|---|---|
| Dimitar Mizinev | Data work, scenario folders, the page (`dimitar/`) |
| Ivan | The engine, the look, the business calculator (`ivan/`) |

Team coordinator and further members: (to complete).

## Licence and credits

Code: MIT, see [`LICENSE`](LICENSE). Data credits: © Copernicus Emergency Management Service (EMSR868);
© OpenStreetMap contributors, ODbL; GHS-POP and the flood hazard map: © European Commission, Joint Research
Centre (licence terms to verify, [`docs/stack.md`](docs/stack.md)); Egnatia Odos SA traffic observatory.
Typeface: Sofia Sans, Copyright 2019 The Sofia Sans Project Authors, SIL Open Font License 1.1
([`ivan/design/fonts/OFL.txt`](ivan/design/fonts/OFL.txt)). Leaflet 1.9.4: BSD-2-Clause
([`dimitar/web/vendor/LICENSE-leaflet.txt`](dimitar/web/vendor/LICENSE-leaflet.txt)).

Parts of the code and the text were produced with AI (Claude Code) and reviewed by the team.
