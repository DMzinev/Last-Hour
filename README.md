# The Next Hour

A flood closes roads. People and goods then drive longer routes, or cannot travel at all, and that costs money
every day, also in places that stay dry. The Next Hour takes a satellite flood map, finds the road sections it
closes, and says what the closures cost per day: a range in euros, split into lost time and extra kilometres,
plus the people cut off. It compares two or three actions (wait, keep a bypass open, reopen a road) and names
the one uncertain crossing to check first in the field.

Built for CASSINI Hackathon 12, Challenge 2 (space-enabled crisis response and civil resilience), Gabrovo,
27–29 Nov 2026. **It is a proof of concept**: every number says how it is known, and none is made up.

## Try it

Nothing to install for the calculation or the page. You need Python 3 (built with 3.14) and a web browser.

```sh
# 1. Compute the results of the Evros 2026 flood (about 40 seconds)
python3 -m ivan.engine.run dimitar/scenarios/evros-2026 --settings ivan/settings/greece.settings.json

# 2. Pack the results for the page, then open dimitar/web/index.html in a browser
python3 -X utf8 dimitar/publish.py
```

The first command writes `ivan/results/evros-2026.json`. The same inputs always give the same file.

The business calculator is a page of its own: open `ivan/calc/business.html` and choose a results file. What a
business types is used for the calculation only: it is not stored, saved or sent anywhere.

Tests:

```sh
python3 -m unittest ivan/tests/test_engine_core.py ivan/tests/test_engine_run.py   # the engine
node --test ivan/tests/business.test.js dimitar/web/tests/                          # calculator and page (Node.js)
python3 -m pytest dimitar/tests                                                     # the data work (needs requirements.txt)
```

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
   range. A road with no route is counted (vehicles, people cut off), never given a price.
3. **The page** (`dimitar/web/`, plain JavaScript and Leaflet) only shows the results file: the map, the cost per
   day, the options and "check first". It computes nothing, and is built to open from disk with the network off.

The two folders `contracts/worked-example*` hold a tiny example worked out by hand; the tests check the engine
against it. The full requirements are in [`docs/SPEC.md`](docs/SPEC.md), the decisions in
[`docs/decisions/`](docs/decisions/).

## Space data

| Programme | What we use | For | How it is known |
|---|---|---|---|
| Copernicus | Emergency Management Service, Rapid Mapping activation EMSR868 (Evros, Greece): the flood outlines of 19, 24, 26 and 27 Feb 2026 | Which road sections are under water, per date | Water: Observed by the satellites. Depth: Modelled by the service |
| EU, Joint Research Centre | Global Human Settlement Layer, GHS-POP R2023A | The people of places that have no population figure in OpenStreetMap | Modelled (a population grid) |
| Galileo | One field report from a bridge over the Yantra in Gabrovo, measured with a phone: 5 Galileo satellites in the fix, 3.6 m position error ([record](docs/experiments/2026-11-28-galileo-report-yantra-bridge.md)) | Where the person who checked a crossing stood | Observed. Galileo gives no road or damage data, and we do not check whether a signal is genuine |

## Instruments

| Kind | What | Used for |
|---|---|---|
| Other data | OpenStreetMap (Overpass API) | Roads, bridges, places |
| Other data | Egnatia Odos SA traffic counts, road 51 (2015–2016) | Vehicles per day on a counted road |
| Other data | EU handbook on the external costs of transport; Gabrovo – Shipka transport report | Value of time, people per car, cost per km |
| Other data | Eurostat regional accounts (NUTS 3) | Output per person per day, for the output exposed in places cut off |
| Code | Python 3 standard library | The engine |
| Code | OSMnx, geopandas, shapely, pyproj, pyogrio, rasterio, numpy, pandas, scipy, networkx, pytest ([`requirements.txt`](requirements.txt)) | The data work and its tests |
| Code | Leaflet 1.9.4 (stored in the repository) | The map of the page |
| Code | Node.js | The tests of the page and the calculator only |
| AI | Claude Code | Parts of the code and the text were produced with AI and reviewed by the team |

Every source, its licence and its status is in [`docs/stack.md`](docs/stack.md).

## Limits

- **Detour cost is one part of the indirect loss.** Not computed, and said so: businesses that enter no figures
  of their own, and supply-chain effects.
- **Evros prices one road.** Road 51 between Soufli and Didymoteicho uses the count of the next section of the
  same road (a worst case, not a proven ceiling), so its figures read "at most". The counts are ten years older than the flood.
  The flooded local roads have no traffic data: they show their detour but no euros.
- **Unclear means closed, and the other end is shown.** A section whose state is not known is counted as closed, so
  each Evros figure is a worst case. The engine also writes, for every date, the result with every unclear section
  open (`state_all_unclear_open`), and the page says both ends under "What this number rests on". A bridge over
  water is unclear only from 20 m of water or when the whole section is wet; water of unknown depth closes a section
  from 20 m. Where two corridors carry the same traffic, the one with more extra minutes is the one named.
- **Tsarevo 2023** has no traffic count on its road: it shows routes and people cut off, no euros.
- **Gabrovo** is a flood that has not happened: every view says "Hypothetical scenario".
  Six road bridges are closed one at a time as a stated what-if; no flood map is laid over the roads (the JRC river
  flood hazard map is not used) and there is no traffic count, so it shows no euros.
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
