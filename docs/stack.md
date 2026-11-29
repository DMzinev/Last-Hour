# Platforms and tools register (docs/stack.md)

This file lists everything technical the project uses: data, APIs, services, libraries and AI tools. Every new
platform, API or library is added **in the same commit** that introduces it.

Rules:

- Do not write keys, passwords or tokens here - only where they are kept (for example "environment variable").
- "To verify" means nobody has confirmed the information yet. Do not replace it with a guess.
- Modelled, estimated and mock data are marked as such.

**State of this file (28 Nov 2026):** started with the rows that the design work and the review introduced.
The data sources, libraries and organisational platforms of the plan are **not yet listed**: their owners add
them (see section 4).

**Update (28 Nov 2026, `/hk-stack-add`, approved by a team member):** five rows added: the JRC flood hazard map,
Sentinel-1 through CDSE, CDSE Jupyter, Galileo through a phone app, and Geofabrik extracts. Their owners and the
unconfirmed licences stay "to verify".

**Update (29 Nov 2026, the stack check before submission, approved by Dimitar):** four rows that were "planned" and are used now say "in use"; five rows that nothing in the code uses say "not used"; three rows were added (the traffic counts of Egnatia Odos, the EU handbook, the Gabrovo - Shipka report); the licences of the Python libraries were read from the installed packages. The check and what is still "to verify": `docs/reviews/2026-11-29-stack-check-and-licences.md`.

## 1. Technical platforms, data and services

| Category | Name and link | What we use it for | Owner | Access | License and terms | Status | Measured or modelled | Fallback |
|---|---|---|---|---|---|---|---|---|
| AI | Claude Code | AI-assisted review, research and design sketches | to verify | Personal subscription; nothing stored here | to verify | in use | – | Manual work |
| AI | Design canvas (claude.ai) | Sketches of the screen in `docs/design/canvas/`; not part of the app | to verify | Personal account; the canvas is private | to verify | in use (sketches only) | – | Paper sketches |
| Code | Sofia Sans, via Google Fonts (`https://fonts.google.com/specimen/Sofia+Sans`) | The typeface of the interface: Latin, Greek and Cyrillic | to verify | Open, no key; stored in `ivan/design/` and not loaded from the internet (`docs/SPEC.md`, section 4.5) | SIL Open Font License 1.1 (to verify) | not used (no font file is in the repository; the page uses its fallback typefaces) | – | Fallback stack: DIN Next, Helvetica Neue, Arial |
| Data | OpenStreetMap through the Overpass API (`https://overpass-api.de/api/interpreter`) | Road network, settlements, hospitals | to verify | Open, no key (used in a review test on 28 Nov 2026) | ODbL, attribution "© OpenStreetMap contributors" required | in use | Observed (map), completeness varies | Geofabrik extracts |
| Data | Copernicus EMS Rapid Mapping, public API (`https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/`) | Flood extent and depth for EMSR868; activation facts for EMSR693 | to verify | Open, no key (checked 27-28 Nov 2026) | Free, full and open access under Regulation (EU) 2021/696, for reproduction, distribution, communication to the public, adaptation and combination with other data; the source must be named. Credit for a product: "Copernicus Emergency Management Service (© 2026 European Union), [EMSR868] <area name>: <product type>"; for the activation: the same without the area and product (the service's terms and citation pages, opened 28 Nov 2026). Commercial use is not mentioned on the terms page: to verify | in use | Extent **Observed**; the modelled-extent and depth layers are **Modelled** | Recorded packages in `data/` |
| Data | Copernicus Global Flood Monitoring (GFM), `https://stac.eodc.eu/api/v1`, collection `GFM` | Candidate supplementary layer: early signal and where the satellite cannot judge | to verify | Open, no key (checked 28 Nov 2026) | to verify | not used (checked for Tsarevo on 28 Nov 2026; no code reads it) | Observed (Sentinel-1), incomplete | CEMS Rapid Mapping products |
| Data | GHS-POP, JRC, release R2023A (`https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/`) | People of the places that have no population tag in OpenStreetMap: the cells of the 100 m grid (its estimate for 2025) that lie nearest to each place (requirement D6, task T2c). Tile R5_C21 for Evros and tile R4_C21 for Gabrovo | Dimitar | Open download, no key; two tiles (19.7 MB and 35.1 MB) downloaded on 28 Nov 2026, each with Dimitar's yes, kept in `dimitar/data/raw/ghsl/` and not committed | Free of charge, © European Union, 2023; reuse is authorised, provided the source is acknowledged (Commission Decision 2011/833/EU), read on 28 Nov 2026 in the data package document inside the archive. To cite: Schiavina, Freire, Carioli, MacManus (2023), GHS-POP R2023A, doi:10.2905/2FF68A52-5B5B-4A22-8F40-C41DA8332CFE | in use | **Modelled** | The place keeps an empty number of people (unknown); no default is filled in |
| Data | Eurostat, tables `nama_10r_3gva` and `nama_10r_3empers` | The region's output per person per day, for the output exposed in places cut off (requirements D10, C12); also `nama_10r_3popgdp` for the population | to verify | Open API (checked 28 Nov 2026) | to verify | in use | Observed (statistics) | Assumed values, labelled |
| Data | JRC European river flood hazard map, 100-year (`https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/FLOODS/EuropeanMaps/`) | Flood extent and depth for Gabrovo (hypothetical) | to verify | Open download (163.5 MB, checked 28 Nov 2026) | CC BY 4.0 (its `copyright.txt`) | not used (no product code reads it; the Gabrovo scenario is a stated what-if, decision 028) | **Modelled** | None; Gabrovo stays labelled hypothetical |
| Data | Sentinel-1 GRD through CDSE (`https://dataspace.copernicus.eu`) | Own flood maps. **Not used:** cancelled by decision 011 (`docs/SPEC.md`, section 5) | to verify | Free CDSE account and OAuth client, created by a person; not stored here | to verify | not used | Measured (imagery); a water map from it is Derived | CEMS products |
| Cloud | CDSE Jupyter and compute (hackathon tools) | Processing in the cloud | to verify | Registration | to verify | not used | – | Local processing |
| Data | Galileo, through a phone app (GPSTest or GnssLogger, to verify) | Positioning metadata in a field report (requirement X7) | to verify | Phone app | GPSTest: Apache-2.0, supports Galileo (its repository page, 28 Nov 2026). The phone itself reports, for each satellite, its system and whether it was used in the position fix (Android `GnssStatus`, since Android 7.0: `usedInFix`, `CONSTELLATION_GALILEO`; developer documentation opened 28 Nov 2026). That the app shows this count on its screen is to check on the phone, one minute. GnssLogger: to verify | in use (one measured report of 28 Nov 2026, in the Gabrovo folder; no check that a signal is genuine) | Self-declared by the device; OSNMA not verified | A clearly labelled simulated report |
| Data | Geofabrik extracts (`https://download.geofabrik.de`) | Road network if Overpass is slow | to verify | Open download (Greece 328 MB, Bulgaria 170 MB) | to verify (OSM data, ODbL expected) | not used (a fallback that was never needed) | Observed (map) | Overpass |
| Data | Global series of traffic on extra-urban roads, 2015 (van Strien and Grêt-Regamey, ETH Zürich; DOI `10.3929/ethz-b-000666313`) | Traffic of a corridor that has no count (requirement D9) | to verify | Open download, 3.3 GB; the server limits the request rate | CC BY 4.0 (read from the repository record on 28 Nov 2026) | checked on 28 Nov 2026; **not used for euros** (requirement D9), background only | **Modelled** (a quantile regression forest; median with a 5 %-95 % range) | Counts only; other roads "traffic unknown" |
| Code | pytest (`https://pytest.org`) | Runs the automatic tests of the data work (`dimitar/tests/`) | Dimitar | Open, no key; installed on the developer's computer | MIT (read from the installed package, 29 Nov 2026) | in use | – | The test files are run by hand |
| Code | OSMnx (`https://osmnx.readthedocs.io`) | Downloads the roads, bridges and places of an area from OpenStreetMap and cuts the roads at junctions and at the ends of bridges (`dimitar/data/`) | Dimitar | Open, no key | MIT (checked on PyPI for version 2.2.0 by the plan review of 27 Nov 2026; read from the installed package, 29 Nov 2026). It brings requests (Apache-2.0), which `dimitar/data/check_cache.py` imports | in use (first used on 28 Nov 2026 to find the bridge of the measured position) | – | First: the answers already kept in the cache folder of a recipe, used with no request when the area and the settings are the same (done for Gabrovo on 28 Nov 2026, when `overpass-api.de` did not accept connections; `dimitar/data/check_cache.py` says without sending anything whether a recipe can be built that way; `dimitar/data/README.md`, section 3). Then, not tried: another server of the same service, or a Geofabrik extract read with other tools |
| Code | geopandas, shapely, pyproj, pyogrio | Lay the roads over the water outlines; read the files of the map packages (`dimitar/data/`) | Dimitar | Open, no key | BSD-3-Clause, BSD-3-Clause, MIT, MIT (read from the installed packages, 29 Nov 2026) | in use | – | None; the measuring of roads against water needs them |
| Code | rasterio (`https://rasterio.readthedocs.io`) | Reads the depth picture of a map package and the population grid (`dimitar/data/`) | Dimitar | Open, no key | BSD-3-Clause (read from the installed package, 29 Nov 2026) | in use | – | Depth written as "unknown" |
| Code | numpy (`https://numpy.org`) | Arithmetic on tables of numbers in the data work | Dimitar | Open, no key | BSD-3-Clause, with parts under 0BSD, MIT, Zlib and CC0-1.0 (read from the installed package, 29 Nov 2026) | in use | – | Plain Python, slower |
| Code | pandas (`https://pandas.pydata.org`) | Tables in the data work (it comes with geopandas) | Dimitar | Open, no key | BSD-3-Clause (read from the installed package, 29 Nov 2026) | in use | – | Plain Python lists |
| Code | scipy (`https://scipy.org`) | Finds the junction nearest to each place (`dimitar/data/people.py`) | Dimitar | Open, no key | BSD (its licence file; read from the installed package, 29 Nov 2026) | in use | – | A plain search over all junctions, slower |
| Code | networkx (`https://networkx.org`) | The road network as a graph: in the tests of the data work, and inside OSMnx (it comes with it) | Dimitar | Open, no key | BSD-3-Clause (read from the installed package, 29 Nov 2026) | in use | – | None; OSMnx needs it |
| Code | Leaflet 1.9.4, the single-file build (`https://leafletjs.com`; files from `https://unpkg.com/leaflet@1.9.4/dist/`) | Draws the map of the page from our own map file. No background map from the internet. Stored in `dimitar/web/vendor/` | Dimitar | Open, no key; two files downloaded once on 28 Nov 2026 with Dimitar's yes; nothing is loaded from the internet when the page runs | BSD-2-Clause (its licence file is stored next to it) | in use | – | The map is left out and the page shows the numbers only |
| Code | Node.js 24 (`https://nodejs.org`) | Runs the tests of the page's middle layer (`node --test`), nothing else. Not needed to open the page | Dimitar | Open, no key; installed on the developer's computer | MIT (to verify) | in use | – | The tests are read by a person |
| Data | Copernicus DEM, GLO-30 Public (`https://copernicus-dem-30m.s3.amazonaws.com/`; tile `Copernicus_DSM_COG_10_N41_00_E026_00_DEM`) | The shadow and colour of the relief under the two maps of the pitch deck (`docs/presentation/`), and, since 29 Nov 2026 (decision 031), an optional backdrop of the page's map for Evros 2026, off until the user switches it on (`dimitar/data/backdrop.py` makes two pictures from the tile). A picture only: the engine does not read it and no number uses it | Dimitar | Open download, no key; one tile (44.4 MB) downloaded on 29 Nov 2026 with Dimitar's yes, kept in `dimitar/data/raw/copernicus-dem/` and not committed | "Available on a free basis for the general public under the terms and conditions of the Licence" (the store's own page, read 29 Nov 2026); the licence text itself was not opened: to verify. The credit line on slide 4 ("© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA") was written as the assistant recalls that licence: to verify | in use (the slide maps; an optional backdrop of the page, decision 031; never in a number) | Derived from satellite radar measurements: an edited surface model (**Modelled** by our labels) | The slide maps drawn without relief, as they were before 09:50 on 29 Nov 2026 |
| Data | Egnatia Odos SA, observatory: "Monthly mean daily traffic at the new counting stations, 2016" (`http://observatory.egnatia.gr/presentations/2016/EOAE_new_traffic_counts_2016.01-08_v01.pdf`) | Vehicles per day on road 51 (requirement D7): station 33, Didymoteicho - Thourio, 4,954 a day in December 2015 and up to 5,889 in July 2016. On the stretch Soufli - Didymoteicho, which has no count of its own, the same figure is an upper limit, shown as "at most". Station 32 (2,137 a day, February 2016) is not used: its source names no two ends | to verify | Open page; opened and read on Ivan's side on 28 Nov 2026; not downloaded by the data work, so no copy and no checksum is in the project | to verify | in use | **Observed** (a count; ten years older than the flood; the operator calls the figures a first analysis: to verify) | The corridor is written "traffic unknown" and gets no euros |
| Data | "Handbook on the external costs of transport" (2019), an EU handbook; its address is in `docs/spec/2026-11-28-final-idea.md`, section 9 | The value of one hour of one person's travel (table 87, Greece: 4.1 to 11.4 EUR, most likely 7.8, in 2016 prices) and the people per car (table 94: 1.7), in `ivan/settings/greece.settings.json` | to verify | Open document; opened on Ivan's side; no copy and no checksum in the project | to verify | in use | **Assumed** in the settings (a published range; the most likely value is our convention; an EU average is taken for our area) | None: without a value of time no euro is computed |
| Data | "Gabrovo - Shipka Highway Project, Cost Benefit Analysis" (AECOM, May 2012; the file is published by forthenature.org) | The cost of driving one kilometre (table 7.4: 0.129 EUR for 2015, 0.155 EUR for 2020), used for Greece as our assumption; and the traffic of road I-5 Gabrovo - Shipka in the Gabrovo folder (table 5.1: 1,788 vehicles a day in 2008, 2,215 forecast for 2020) | to verify | Open document; opened on Ivan's side; no copy and no checksum in the project | to verify | in use | **Modelled** (a study's traffic model and forecast, not a count); the cost per kilometre is **Assumed** in the settings | The kilometre part of the cost is left out; the corridor is written "traffic unknown" |

Reference only, not used in the product: the design rules were read from the open skills `heydamir/unslop`
(CC BY 4.0), `Nutlope/hallmark` (MIT) and `felipebasurto/unslop-ui` (MIT). Nothing was installed or copied.
Looked at on 28 Nov 2026 and **not used**: the `supplychain` module of CLIMADA petals (ETH Zürich) with `pymrio`, for
indirect impacts through input-output tables. Both are under the GNU GPL version 3, which requirement X3 does not
allow, and they work per country and sector. Named in the pitch as the next step for the supply-chain gap.
For task T5d (28 Nov 2026), also as reference only: the GOV.UK Design System, task list and summary list (content
under the Open Government Licence v3.0); the Financial Times Visual Vocabulary (© The Financial Times, all rights
reserved: read only); the Copernicus Emergency Management Service citation guidelines. Details: `docs/design/DESIGN.md`,
section 11.

## 2. Code dependencies

| Part | Depends on | Version on the build machine | Licence | Note |
|---|---|---|---|---|
| Engine core (`ivan/engine/status.py`, `cost.py`) | The Python standard library only (routes by Dijkstra's algorithm with `heapq`) | Python 3.14.4 | Python Software Foundation licence | No road-network library is needed for the cost of a state |
| Engine tests | `unittest`, standard library | Python 3.14.4 | The same | - |
| Business calculator (`ivan/calc/business.js`) and its tests | Plain JavaScript; `node:test` for the tests | Node.js 24.20.0 | Node.js: MIT (to confirm from its licence file) | The page loads the calculator as one plain script |

The data work and the page will add their own rows (a reader for the flood and population grids; Leaflet).

## 3. Organisational platforms

(To fill in: TAIKAI, GitHub and others. Columns: platform, what for, owner, account (no password), deadline, fallback.)

## 4. Still "to verify"

- Owners for every row above.
- The licence of Sofia Sans (SIL Open Font License 1.1 expected; its licence file goes next to the font file).
- The licences and terms of GFM, GHS-POP and Eurostat data.
- The licence and terms of Copernicus EMS products, and the attribution text to use. The submission needs it
  (team guide: "© Copernicus EMS").
- The terms of Sentinel-1 data and of the CDSE services (account, Jupyter, compute). The 28 Nov summary
  (section 4.2) also names Copernicus Browser.
- Which phone app shows the Galileo satellites used in a fix: GPSTest or GnssLogger.
- The licence of the Geofabrik extracts (OSM data, ODbL expected).
- Rows still missing from this register: the Python libraries of the plan and the organisational platforms.
- Rows to add before first use (decision 014): the EU handbook on the external costs of transport (money values);
  the Gabrovo - Shipka cost-benefit report (traffic on road I-5); `traffic.api.bg` of the Road Infrastructure
  Agency; Leaflet (licence to verify). Their links are in `docs/spec/2026-11-28-final-idea.md`, section 9.
- Not yet in the Galileo row of section 1: the report fields `gnss_constellations`, `galileo_used`,
  `osnma_status`, `position_accuracy_m` (self-declared); the GPX detour export (own code; P3 in plan
  revision 4). Status: one measured report planned on a Yantra bridge in Gabrovo; all other reports are
  replays, labelled. No OSNMA claim.
