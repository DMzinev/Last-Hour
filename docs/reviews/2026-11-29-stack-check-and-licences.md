# The register of tools and data against the project, and the licences (29 Nov 2026, 10:30)

- **Why:** the team's steps before submission (`/hk-stack-check`, `/hk-licenses`), done at Dimitar's word to tidy up while Ivan writes the shared changes.
- **How:** `docs/stack.md` was compared with `requirements.txt`, with the imports and addresses in the code, and with what the page and the data folders use. The licence of each Python library was read from the library as installed on Dimitar's computer. No licence page on the internet was opened for this file, except the store page of the Copernicus elevation model (earlier today).
- **Nothing in `docs/stack.md` was changed by the check itself.** Section 3 lists the changes it proposes.
- **Written at 10:27 the same day, after Dimitar's "да" ("yes, write them"): changes 1 to 5 of section 3.** Twenty edits, each made only where its text stood exactly once; every row of the first table still has its nine columns (28 rows: 21 "in use", 6 "not used", 1 "checked, not used for euros"). Change 6 (owners) changes nothing by its own words. The first row of section 1 below ("a library without a row") is settled by the word on requests in the OSMnx row; rows 4, 5 and 6 of that table are settled; what is "to verify" stays so.

## 1. The check

| Check | Result | What to do |
|---|---|---|
| Every library of `requirements.txt` has a row | OK: all eleven (OSMnx, geopandas, shapely, pyproj, pyogrio, rasterio, numpy, pandas, scipy, networkx, pytest) | Nothing |
| A library used in the code without a row | PROBLEM, small: `requests` is imported by `dimitar/data/check_cache.py`. It comes with OSMnx and is not in `requirements.txt` | One word in the OSMnx row ("with requests, Apache-2.0"), or nothing |
| Every outside address in the code has a row | OK: the code holds no outside address (only `localhost` in `dimitar/serve.py`). The addresses of the data are in the recipes and in `sources.json` of each folder | Nothing |
| Data that the product uses and that have no row | PROBLEM: three. The traffic counts of Egnatia Odos SA (they multiply every Evros euro); the EU handbook on the external costs of transport (value of time, people per car); the Gabrovo - Shipka transport report by AECOM (cost per kilometre; the Gabrovo traffic). Section 4 of the register already names them as "rows to add before first use" | Three rows (section 3) |
| Rows that nothing in the code uses | To mark: Sofia Sans (planned; no font file is in the repository, the page uses its fallback typefaces); Copernicus Global Flood Monitoring (checked for Tsarevo, not used); the European flood hazard map of the Joint Research Centre (no product code reads it; Gabrovo is a stated what-if); CDSE Jupyter (not used); Geofabrik extracts (a fallback never used); the design canvas (sketches only) | Status "not used" on each before submission, so that the register claims nothing extra |
| Rows whose status is behind | PROBLEM: four rows say "planned" and are in use: OpenStreetMap through Overpass; Copernicus EMS rapid mapping; Eurostat; Galileo through a phone app (one measured report exists). The rasterio row says it reads the European flood hazard map; no product code does | Status "in use" on the four; one clause out of the rasterio row |
| A row "in use" that is a mock | OK: none. The one field report is a real measurement and is labelled so; the hypothetical scenario is labelled on every view | Nothing |
| Still "to verify" | 38 mentions. The ones that matter for the upload: the owner of most rows; the terms of Eurostat, of the Egnatia Odos counts, of the EU handbook and of the AECOM report; commercial use of Copernicus EMS products; the licence text of the Copernicus elevation model and its credit line; which phone app showed the satellites | Section 2 says which are now settled; the rest needs a person |
| Bulgarian text in the register | OK: none | Nothing |
| Keys, passwords or tokens in the register or the code | OK: none (the repository check of 10:14 and of each push) | Nothing |

## 2. Licences

**Python libraries, read from the installed packages (settles the "to verify" of these rows):**

| Library | Version | Licence |
|---|---|---|
| OSMnx | 2.2.0 | MIT |
| geopandas | 1.2.0 | BSD-3-Clause |
| shapely | 2.2.0 | BSD-3-Clause |
| pyproj | 3.8.0 | MIT |
| pyogrio | 0.13.0 | MIT |
| rasterio | 1.5.2 | BSD-3-Clause |
| numpy | 2.5.4 | BSD-3-Clause (with parts under 0BSD, MIT, Zlib, CC0-1.0) |
| pandas | 3.1.1 | BSD-3-Clause |
| scipy | 1.18.1 | BSD (its licence file) |
| networkx | 3.7 | BSD-3-Clause |
| pytest | 9.2.0 | MIT |
| requests (comes with OSMnx) | 2.34.2 | Apache-2.0 |
| Leaflet | 1.9.4 | BSD-2-Clause (its licence file is stored beside it) |

**Data and services:**

| Source | Terms as far as the project's files say | Credit needed |
|---|---|---|
| Copernicus EMS rapid mapping (EMSR868) | Free, full and open access under Regulation (EU) 2021/696; the source must be named (the service's terms page, opened 28 Nov). Commercial use: to verify | Yes: "Copernicus Emergency Management Service (© 2026 European Union), [EMSR868] Orestiada: ..." |
| OpenStreetMap | Open Database License (ODbL) 1.0 | Yes: "© OpenStreetMap contributors" |
| GHS-POP R2023A | Reuse authorised with the source acknowledged (Commission Decision 2011/833/EU; read inside the data package, 28 Nov) | Yes: the citation of the register |
| Eurostat regional accounts | To verify (`https://ec.europa.eu/eurostat/about-us/policies/copyright`) | To verify |
| Egnatia Odos SA traffic counts | To verify (the operator's page; the file was opened on Ivan's side only) | To verify |
| EU handbook on the external costs of transport; the AECOM report | To verify (only single numbers are taken, each with its table) | Name the source |
| Copernicus DEM (slides only) | "Free basis for the general public under the terms and conditions of the Licence" (the store page, 29 Nov); the licence text: to verify | Yes; the line on slide 4 is to verify |

**Where the credits stand today:** under the map of the page (OpenStreetMap; the flood map of the date with its provider), in the tab "Numbers and sources", in `README.md`, on slide 4 of the deck and under each slide map.

**Against our own licence (MIT, the file `LICENSE`):**

- No library under the GPL or the AGPL is used. Two were looked at and not used for that reason (CLIMADA petals and pymrio; the register says so).
- **To say in `README.md` (Ivan's file):** the scenario folders (`dimitar/scenarios/`) and `dimitar/web/data/data.js` hold roads and places taken from OpenStreetMap. Data taken from OpenStreetMap stay under its own licence, the ODbL, which asks that a database made from it be shared under the same terms; the MIT licence of the repository covers the code. The same holds, each by its own terms, for the flood rows made from the Copernicus maps and for the population numbers. This is a note, not legal advice.
- The four raw map packages, the population tiles and the elevation tile are not in the repository.

**The rules of the contest (as read on 27 Nov, the version of 2024):** winners add the marks of Galileo, Copernicus and EUSPA to their promotional material. If the team is among them: the last slide of the deck, `README.md` and the page's "Numbers and sources".

## 3. Changes proposed for `docs/stack.md` (none is written; each after "да")

1. Status "in use" for: OpenStreetMap through Overpass; Copernicus EMS rapid mapping; Eurostat; Galileo through a phone app (with: one measured report of 28 Nov 2026 in the Gabrovo folder, no check of the signal).
2. Status "not used" for: Sofia Sans; Copernicus Global Flood Monitoring; the European flood hazard map; CDSE Jupyter; Geofabrik extracts.
3. Three new rows: Egnatia Odos SA traffic counts (in use; Observed; licence to verify; opened on Ivan's side only); the EU handbook on the external costs of transport (in use; a published range; licence to verify); the AECOM Gabrovo - Shipka report (in use; Modelled; licence to verify).
4. The licence column of the eleven library rows: the "(to verify)" taken away where section 2 read it from the installed package; "requests, Apache-2.0" added to the OSMnx row.
5. The rasterio row without "and the European flood hazard map".
6. Owners: Dimitar for the rows of the data work and the page (as now); Ivan to name the owner of his rows.

## 4. For a person

- Open the terms of Eurostat, of Egnatia Odos and of the Copernicus elevation model once, and write the day into the register.
- Decide who owns the rows that say "to verify" under "Owner".
- Read the ODbL note of section 2 and put one sentence into `README.md`.
