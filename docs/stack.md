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

## 1. Technical platforms, data and services

| Category | Name and link | What we use it for | Owner | Access | License and terms | Status | Measured or modelled | Fallback |
|---|---|---|---|---|---|---|---|---|
| AI | Claude Code | AI-assisted review, research and design sketches | to verify | Personal subscription; nothing stored here | to verify | in use | – | Manual work |
| AI | Design canvas (claude.ai) | Sketches of the screen in `docs/design/canvas/`; not part of the app | to verify | Personal account; the canvas is private | to verify | in use (sketches only) | – | Paper sketches |
| Code | Sofia Sans, via Google Fonts (`https://fonts.google.com/specimen/Sofia+Sans`) | The typeface of the interface: Latin, Greek and Cyrillic | to verify | Open, no key; loaded from Google Fonts or self-hosted (to decide) | SIL Open Font License 1.1 (to verify) | planned | – | Fallback stack: DIN Next, Helvetica Neue, Arial |
| Data | OpenStreetMap through the Overpass API (`https://overpass-api.de/api/interpreter`) | Road network, settlements, hospitals | to verify | Open, no key (used in a review test on 28 Nov 2026) | ODbL, attribution "© OpenStreetMap contributors" required | planned | Observed (map), completeness varies | Geofabrik extracts |
| Data | Copernicus EMS Rapid Mapping, public API (`https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/`) | Flood extent and depth for EMSR868; activation facts for EMSR693 | to verify | Open, no key (checked 27-28 Nov 2026) | to verify | planned | Extent **Observed**; the modelled-extent and depth layers are **Modelled** | Recorded packages in `data/` |
| Data | Copernicus Global Flood Monitoring (GFM), `https://stac.eodc.eu/api/v1`, collection `GFM` | Candidate supplementary layer: early signal and where the satellite cannot judge | to verify | Open, no key (checked 28 Nov 2026) | to verify | planned | Observed (Sentinel-1), incomplete | CEMS Rapid Mapping products |
| Data | GHS-POP, JRC, release R2023A (`https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/`) | Candidate population source, 100 m grid | to verify | Open download (checked 28 Nov 2026) | to verify | planned | **Modelled** | OSM population tags (incomplete) |
| Data | Eurostat, tables `nama_10r_3gva` and `nama_10r_3empers` | Candidate anchor for money values at NUTS 3 | to verify | Open API (checked 28 Nov 2026) | to verify | planned | Observed (statistics) | Assumed values, labelled |

Reference only, not used in the product: the design rules were read from the open skills `heydamir/unslop`
(CC BY 4.0), `Nutlope/hallmark` (MIT) and `felipebasurto/unslop-ui` (MIT). Nothing was installed or copied.

## 2. Code dependencies

(Empty until the first dependency file exists. Filled in from `requirements.txt` or equivalent.)

## 3. Organisational platforms

(To fill in: TAIKAI, GitHub and others. Columns: platform, what for, owner, account (no password), deadline, fallback.)

## 4. Still "to verify"

- Owners for every row above.
- The licence of Sofia Sans and whether it is loaded from Google Fonts or self-hosted.
- The licences and terms of GFM, GHS-POP and Eurostat data.
- The licence and terms of Copernicus EMS products, and the attribution text to use.
- Rows still missing from this register: the JRC flood hazard map,
  the Python libraries of the plan, CDSE, Galileo field reports, and the organisational platforms.
