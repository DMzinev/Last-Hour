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

## 1. Technical platforms, data and services

| Category | Name and link | What we use it for | Owner | Access | License and terms | Status | Measured or modelled | Fallback |
|---|---|---|---|---|---|---|---|---|
| AI | Claude Code | AI-assisted review, research and design sketches | to verify | Personal subscription; nothing stored here | to verify | in use | – | Manual work |
| AI | Design canvas (claude.ai) | Sketches of the screen in `docs/design/canvas/`; not part of the app | to verify | Personal account; the canvas is private | to verify | in use (sketches only) | – | Paper sketches |
| Code | Sofia Sans, via Google Fonts (`https://fonts.google.com/specimen/Sofia+Sans`) | The typeface of the interface: Latin, Greek and Cyrillic | to verify | Open, no key; stored in `ivan/design/` and not loaded from the internet (`docs/SPEC.md`, section 4.5) | SIL Open Font License 1.1 (to verify) | planned | – | Fallback stack: DIN Next, Helvetica Neue, Arial |
| Data | OpenStreetMap through the Overpass API (`https://overpass-api.de/api/interpreter`) | Road network, settlements, hospitals | to verify | Open, no key (used in a review test on 28 Nov 2026) | ODbL, attribution "© OpenStreetMap contributors" required | planned | Observed (map), completeness varies | Geofabrik extracts |
| Data | Copernicus EMS Rapid Mapping, public API (`https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/`) | Flood extent and depth for EMSR868; activation facts for EMSR693 | to verify | Open, no key (checked 27-28 Nov 2026) | Free, full and open access under Regulation (EU) 2021/696, for reproduction, distribution, communication to the public, adaptation and combination with other data; the source must be named. Credit for a product: "Copernicus Emergency Management Service (© 2026 European Union), [EMSR868] <area name>: <product type>"; for the activation: the same without the area and product (the service's terms and citation pages, opened 28 Nov 2026). Commercial use is not mentioned on the terms page: to verify | planned | Extent **Observed**; the modelled-extent and depth layers are **Modelled** | Recorded packages in `data/` |
| Data | Copernicus Global Flood Monitoring (GFM), `https://stac.eodc.eu/api/v1`, collection `GFM` | Candidate supplementary layer: early signal and where the satellite cannot judge | to verify | Open, no key (checked 28 Nov 2026) | to verify | planned | Observed (Sentinel-1), incomplete | CEMS Rapid Mapping products |
| Data | GHS-POP, JRC, release R2023A (`https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/`) | Candidate population source, 100 m grid | to verify | Open download (checked 28 Nov 2026) | to verify | planned | **Modelled** | OSM population tags (incomplete) |
| Data | Eurostat, tables `nama_10r_3gva` and `nama_10r_3empers` | Candidate anchor for money values at NUTS 3 | to verify | Open API (checked 28 Nov 2026) | to verify | planned | Observed (statistics) | Assumed values, labelled |
| Data | JRC European river flood hazard map, 100-year (`https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/FLOODS/EuropeanMaps/`) | Flood extent and depth for Gabrovo (hypothetical) | to verify | Open download (163.5 MB, checked 28 Nov 2026) | CC BY 4.0 (its `copyright.txt`) | planned | **Modelled** | None; Gabrovo stays labelled hypothetical |
| Data | Sentinel-1 GRD through CDSE (`https://dataspace.copernicus.eu`) | Own flood maps. **Not used:** cancelled by decision 011 (`docs/SPEC.md`, section 5) | to verify | Free CDSE account and OAuth client, created by a person; not stored here | to verify | not used | Measured (imagery); a water map from it is Derived | CEMS products |
| Cloud | CDSE Jupyter and compute (hackathon tools) | Processing in the cloud | to verify | Registration | to verify | planned | – | Local processing |
| Data | Galileo, through a phone app (GPSTest or GnssLogger, to verify) | Positioning metadata in a field report (requirement X7) | to verify | Phone app | GPSTest: Apache-2.0, supports Galileo (its repository page, 28 Nov 2026). The phone itself reports, for each satellite, its system and whether it was used in the position fix (Android `GnssStatus`, since Android 7.0: `usedInFix`, `CONSTELLATION_GALILEO`; developer documentation opened 28 Nov 2026). That the app shows this count on its screen is to check on the phone, one minute. GnssLogger: to verify | planned | Self-declared by the device; OSNMA not verified | A clearly labelled simulated report |
| Data | Geofabrik extracts (`https://download.geofabrik.de`) | Road network if Overpass is slow | to verify | Open download (Greece 328 MB, Bulgaria 170 MB) | to verify (OSM data, ODbL expected) | planned (fallback) | Observed (map) | Overpass |
| Code | pytest (`https://pytest.org`) | Runs the automatic tests of the data work (`dimitar/tests/`) | Dimitar | Open, no key; installed on the developer's computer | MIT (to verify) | in use | – | The test files are run by hand |
| Code | OSMnx (`https://osmnx.readthedocs.io`) | Downloads the roads, bridges and places of an area from OpenStreetMap and cuts the roads at junctions and at the ends of bridges (`dimitar/data/`) | Dimitar | Open, no key | MIT (checked on PyPI for version 2.2.0 by the plan review of 27 Nov 2026) | in use (first used on 28 Nov 2026 to find the bridge of the measured position) | – | A Geofabrik extract read with other tools |
| Code | geopandas, shapely, pyproj, pyogrio | Lay the roads over the water outlines; read the files of the map packages (`dimitar/data/`) | Dimitar | Open, no key | BSD-3-Clause, BSD-3-Clause, MIT, MIT (to verify) | in use | – | None; the measuring of roads against water needs them |
| Code | rasterio (`https://rasterio.readthedocs.io`) | Reads the depth picture of a map package and the European flood hazard map (`dimitar/data/`) | Dimitar | Open, no key | BSD-3-Clause (to verify) | in use | – | Depth written as "unknown" |
| Code | numpy (`https://numpy.org`) | Arithmetic on tables of numbers in the data work | Dimitar | Open, no key | BSD-3-Clause (to verify) | in use | – | Plain Python, slower |
| Code | pandas (`https://pandas.pydata.org`) | Tables in the data work (it comes with geopandas) | Dimitar | Open, no key | BSD-3-Clause (to verify) | in use | – | Plain Python lists |
| Code | scipy (`https://scipy.org`) | Finds the junction nearest to each place (`dimitar/data/people.py`) | Dimitar | Open, no key | BSD-3-Clause (to verify) | in use | – | A plain search over all junctions, slower |
| Code | networkx (`https://networkx.org`) | The road network as a graph: in the tests of the data work, and inside OSMnx (it comes with it) | Dimitar | Open, no key | BSD-3-Clause (to verify) | in use | – | None; OSMnx needs it |
| Code | Leaflet 1.9.4, the single-file build (`https://leafletjs.com`; files from `https://unpkg.com/leaflet@1.9.4/dist/`) | Draws the map of the page from our own map file. No background map from the internet. Stored in `dimitar/web/vendor/` | Dimitar | Open, no key; two files downloaded once on 28 Nov 2026 with Dimitar's yes; nothing is loaded from the internet when the page runs | BSD-2-Clause (its licence file is stored next to it) | in use | – | The map is left out and the page shows the numbers only |
| Code | Node.js 24 (`https://nodejs.org`) | Runs the tests of the page's middle layer (`node --test`), nothing else. Not needed to open the page | Dimitar | Open, no key; installed on the developer's computer | MIT (to verify) | in use | – | The tests are read by a person |

Reference only, not used in the product: the design rules were read from the open skills `heydamir/unslop`
(CC BY 4.0), `Nutlope/hallmark` (MIT) and `felipebasurto/unslop-ui` (MIT). Nothing was installed or copied.

## 2. Code dependencies

(Empty until the first dependency file exists. Filled in from `requirements.txt` or equivalent.)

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
