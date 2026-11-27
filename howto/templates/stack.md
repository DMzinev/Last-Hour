# Platforms and tools register (docs/stack.md)

This file lists everything technical the project uses: data, APIs, services, libraries and AI tools. Every new platform, API or library is added **in the same commit** that introduces it.

Rules:
- Do not write keys, passwords or tokens here - only where they are kept (for example "environment variable").
- "To verify" means nobody has confirmed the information yet. Do not replace it with a guess.
- Modelled, estimated and mock data are marked as such.
- Organisational platforms (TAIKAI, GitHub, OpenRouter, etc.) are added with the `/hk-stack-org` command in a separate section below this table.

## 1. Technical platforms, data and services

The example rows come from the earlier `resilience-live` prototype, which this project does not use. Treat them only as a checklist of candidates. **They are not confirmed for the new repository.** Check every row and delete the unused ones.

| Category | Name and link | What we use it for | Owner | Access | License and terms | Status | Measured or modelled | Fallback |
|---|---|---|---|---|---|---|---|---|
| AI | AiderDesk or Claude Code | AI-assisted work on the project | (name) | Local app; model key or Claude subscription in its settings | to verify | in use | – | Manual changes without AI |
| AI | OpenRouter, model `anthropic/claude-sonnet-5.5` | Access to the model | (name) | Personal key; NOT stored here | to verify | in use | – | Second model via `/model` |
| Data | OpenStreetMap / Overpass | Road network | to verify | Open, no key (to verify) | ODbL, attribution required (to verify) | to verify | Observed data (map) | Pre-recorded data in `data/` |
| Data | Copernicus EMS / Rapid Mapping | Flood extent | to verify | to verify | to verify | to verify | to verify | Recorded data in `data/` |
| Data | EFAS / GloFAS (Copernicus) | Modelled flood probability | to verify | to verify | to verify | to verify | **Modelled** | Recorded layer in `data/` |
| Data | Sentinel-1, Sentinel-2 (CDSE) | Radar and optical imagery | to verify | CDSE registration (to verify) | to verify | to verify | Measured (imagery); derived products are modelled | Ready-made products from Copernicus Browser |
| Data | GHSL, WorldPop | Population and built-up area | to verify | to verify | to verify | to verify | Modelled estimates | to verify |
| Data | Open-Meteo | Weather data | to verify | No key (to verify) | to verify | to verify | Forecast data | Recorded data |
| Data | Galileo | Positioning metadata in field reports; detour export | to verify | to verify | to verify | planned | Self-declared by the device; OSNMA not verified | Clearly labelled simulated report |
| Cloud | CDSE and Jupyter Lab (per hackathon Playbook) | Cloud processing | (name) | Registration (to verify) | to verify | planned | – | Local processing |
| Cloud | FlyPix AI (per hackathon Playbook) | Object detection on imagery | (name) | to verify | to verify | planned | to verify | Without this tool |

## 2. Code dependencies

Filled in from the dependency file (`requirements.txt` or equivalent). The `/hk-stack-check` command compares this table with the file.

| Package | Version | What for | License |
|---|---|---|---|
| fastapi | >=0.115 | Web application | to verify |
| uvicorn | >=0.30 | Server | to verify |
| httpx | >=0.27 | Requests to external APIs | to verify |
| sqlalchemy | >=2.0 | Database | to verify |
| aiosqlite, asyncpg | >=0.20, >=0.29 | Database drivers | to verify |
| tzdata | – | Time zones | to verify |
| Leaflet | to verify | Map in the browser | to verify |

## 3. Organisational platforms

(Filled in with `/hk-stack-org`. Example: TAIKAI, GitHub, OpenRouter. Columns: platform, what for, owner, account (no password), deadline, fallback.)

## 4. Still "to verify"

- (filled in by `/hk-stack-check`)
