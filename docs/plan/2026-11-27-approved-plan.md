# Approved plan (revision 3): CASSINI Hackathon 12, Gabrovo

- Date: 27 Nov 2026
- Status:
  - Approved by the team on 27 Nov 2026.
  - Revision 2 applied decisions 001 and 002.
  - Revision 3 applies decisions 003-007, confirmed in chat by a team member on 27 Nov 2026.
  - **The detailed text of revisions 2 and 3 (steps, hours, timeline) has not yet been reviewed by the team.**
- **Note, 28 Nov 2026: parts of this plan are out of date.**
  - Decision 008 makes the indirect cost the lead result (this plan says hospital access leads).
  - Decision 009 replaces more of it:
    - the base plan is now the teammate's review (`docs/reviews/2026-11-27-plan-review-and-model-proposal.md`);
    - floods and indirect costs only, with water depth;
    - no hospital access in the demo; NACH only if time; priority F dropped;
    - the numbers are broken down by cost type.
  - Revision 4 exists as a **draft, not approved**: `docs/plan/2026-11-28-plan-revision-4.md` (28 Nov 2026, 10:50). Until the team approves it, read this plan together with decisions 008 and 009.
- Challenge: 2, space-enabled crisis response and civil resilience
- Background:
  - `context/cassini12-hackathon-facts.md`
  - `context/tehnichesko-reshenie.docx` (the technical solution "Следващият час")
  - `context/feasibility-assessment.md`
  - `context/scenarios-and-tools.md`
  - `docs/reviews/2026-11-27-cassinihackathons-review.md`
  - `docs/log/2026-11-27-session-log.md`

## 0. What changed

### Revision 2

1. **New code only** (decision 001). We rebuild the app during the hackathon. The earlier `resilience-live` prototype is not used.
2. **A real past event** (decision 002): Evros, EMSR868. Its "no modelled scenarios" rule is replaced by decision 003.

### Revision 3

1. **Three scenarios, each with the full loop** (decision 003): Evros 2026 (real), Tsarevo 2023 (real), Gabrovo (hypothetical, Modelled).
2. **Traffic** is a gravity-model proxy only, labelled Assumed (decision 004).
3. **No mobile cell data** (decision 005).
4. **NACH moves to "if time"**. A README task is added to step 6. The organisers' CDSE Sentinel Hub example is the template for our own Sentinel-1 maps (decision 006).
5. **The repository is `DMzinev/Last-Hour`**. It is private now, becomes public before submission, and `docs/` and `howto/` go to the branch `prototype` (decision 007).

## 1. Understanding

**Goal.** A working app that estimates the indirect costs of floods with Copernicus, Galileo and CASSINI (CDSE) data, and supports a quick choice between recovery alternatives.

**Concept: one closed loop, shown on three scenarios.**

1. **The satellite (or a source) flags.** The flood input is overlaid on the road graph. The road sections it touches become "probable cut".
2. **The app says what to check first.** For each probable crossing, it tests whether the best recovery option changes when the crossing is open or closed. Crossings that change the decision are listed as "check first".
3. **A crew confirms in the field.** The crew reaches the crossing on an exported detour route (GPX). It confirms with a report that carries Galileo positioning metadata. In all three scenarios this report is a **replay** and is labelled so.
4. **The decision screen compares 2-4 recovery options.** For each one it shows:
   - the money loss over time, as a range (Assumed);
   - the days without hospital access, as a hard flag;
   - the switching value: how wrong one assumption must be before the choice changes.

**The story:** Tsarevo shows why the tool is needed, Evros shows how it works on real satellite data, and Gabrovo shows what comes next for the host city.

**Innovation in one sentence:** we do not only estimate losses - we say what to check first and how wrong we would have to be to change the decision.

**Lead criterion:** people without hospital access. Money is a range labelled Assumed: there are no traffic counts and no repair costs.

## 2. Scenarios

| | E1. Evros / Maritsa, Greece | T1. Tsarevo, Bulgaria | G1. Gabrovo, Bulgaria |
|---|---|---|---|
| Type | Real | Real | **Hypothetical** |
| Event | CEMS EMSR868, event date 18 Feb 2026 | Flood of Sep 2023 (date 5 Sep to verify); CEMS EMSR693 without a delineation | 100-year river flood |
| Flood input | CEMS delineations, Orestiada AOI (Observed) | Own Sentinel-1 map (2 h time box); fallback: river crossings from OSM (Derived) | JRC European river flood hazard map, 100-year (Modelled) |
| Field reports (replay) | Simulated | Real closures from API, the municipality and the media (Observed, with sources) | Simulated |
| Dates on the timeline | 19 Feb, then 24 or 26 Feb 2026 | Before / after the flood | One state |
| Labels | Observed / Derived | Observed / Derived | Modelled, "hypothetical scenario" on every screen |

**E1 details** (checked on 27 Nov 2026 in the CEMS Rapid Mapping public API):

- Two AOIs: Orestiada (near the Bulgarian border) and Feres.
- Orestiada delineation packages that can be downloaded:
  - first product: Sentinel-1, 19 Feb 2026 16:07;
  - monitoring 2: Sentinel-1, 24 Feb 2026 04:22;
  - monitoring 3: TerraSAR-X, 26 Feb 2026 16:07;
  - monitoring 4: date to be read from the package.
  - Monitoring 1 (ICEYE, 22 Feb) has no maps.
- Study area: the Orestiada AOI extent, plus a buffer that includes the nearest hospitals.
- Fallback event if EMSR868 data fails: EMSR758, Romania, Sep 2024 (downloads not verified).

**T1 details:**

- Sentinel-1 scenes in CDSE (checked 27 Nov 2026): 28 Aug 2023 and 9 Sep 2023, both Sentinel-1A, relative orbit 131, ascending, 16:08 UTC.
- The 9 Sep scene is about 4 days after the flash flood. The water has probably drained, so the map may show little.
- An empty map is a finding, not a failure: the satellite alone was not enough here, which is why the field check matters.
- Study area: the affected part of Tsarevo municipality, plus a buffer that includes the nearest hospitals (to define in step 1).

**G1 details:**

- The JRC map is downloaded again from the public source. Nothing is taken from the old prototype.
- Its resolution may be coarse for the narrow Yantra valley (to verify). State it on the screen.

**Known limits, to state openly:**

- Road closures in E1 and G1 are **derived** from a flood extent, not observed at the road.
- There are no traffic counts and no repair costs (both Assumed).
- Field reports are a replay in all scenarios. Only T1 uses real closure records.

## 3. Models and tools (all new code)

| Model | Method | Tool (licence) |
|---|---|---|
| Road graph | OSM drive network per study area | OSMnx 2.2.0 (MIT); OSM data ODbL, attribution required |
| Flood overlay | Intersect the flood polygons with edges; buffer to decide | geopandas 1.2.0, shapely 2.x (BSD) |
| Raster to polygons (G1, own maps) | Threshold and polygonise | rasterio (BSD) - to add to `docs/stack.md` if used |
| Shortest paths | Travel time on edges, before and after closures | networkx 3.7 (BSD). igraph 1.0 is GPL-2.0: use it only if speed demands it, and check the licence first |
| **B**: generalised travel cost | ΔC = Σ trips_ij × (VOT × Δt_ij + c_km × Δd_ij). Trips come from a gravity model on settlement population and distance, with a road-class factor (decision 004) | Own code. Trips, VOT and c_km are Assumed |
| **C**: access to life-critical services | Time to the nearest hospital before and after; isolated people; people over 30 min. Not monetised; a hard flag | Own code; hospitals and services from OSM |
| **A**: NACH (**if time**, decision 006) | NACH = log(choice + 1) / log(total depth + 3) on the angular (dual) graph. Check the formula against Hillier, Yang and Turner (2012) | momepy 1.0.0 (BSD) plus networkx betweenness. cityseer 5.8.0 is AGPL-3.0: if used, the whole app must follow the AGPL |
| **F**: priority | (w_B·B̂ + w_C·Ĉ [+ w_A·Â]) / (cost × duration), adjustable weights, sensitivity. Without NACH, F uses B and C, and we say so | Own code |
| Option timeline, cost of delay | Closure set per day for each option; evaluate each state once (cache); accumulate | Own code |
| Uncertainty | Monte Carlo with triangular min-likely-max on VOT, traffic factor and repair days; fixed seed | numpy |
| Switching values | The value of one assumption at which the best option changes | scipy `brentq` |
| Check first | Open/closed test per probable crossing: does the best option change? | Own code |
| Own flood map (E1 optional, T1 first try) | Sentinel-1 VV before/after change detection with a threshold (Assumed, calibrated against CEMS for E1). IoU against the CEMS map for E1 | Template: `cassinihackathons/intdev-humaid-examples` (sentinelhub-py, CDSE OAuth client, Process API, evalscript). Alternative: openEO 0.54.0. Free CDSE account |
| Galileo loop | Report fields, an interference flag and a GPX export (simple XML) | Own code |
| App | Variant 1 first: notebook with a Folium map and a scenario selector. Variant 2 if time: an interactive Python app (tool to choose, e.g. Streamlit) | Jupyter on CDSE, Folium |

**Scene pairs for our own Sentinel-1 maps** (checked in the CDSE STAC catalogue on 27 Nov 2026):

| Scenario | Before | After | Notes |
|---|---|---|---|
| E1 | 7 Feb 2026, 16:07 UTC, Sentinel-1C, ascending | 19 Feb 2026, 16:07 UTC, Sentinel-1C, ascending | The "after" scene matches the first CEMS product |
| E1 | 12 Feb 2026, 04:22 UTC, Sentinel-1A, descending | 24 Feb 2026, 04:22 UTC, Sentinel-1A, descending | The "after" scene matches CEMS monitoring 2 |
| T1 | 28 Aug 2023, 16:08 UTC, Sentinel-1A, orbit 131 | 9 Sep 2023, 16:08 UTC, Sentinel-1A, orbit 131 | About 4 days after the flood |

**Install:**

```
pip install osmnx geopandas momepy networkx scipy numpy openeo sentinelhub folium rasterio
```

Add the app tool if variant 2 is chosen. Record every package in `docs/stack.md`.

## 4. Steps

**Rule for all steps:** the code is scenario-agnostic. A scenario is a folder of data (`data/<scenario>/`: network, flood input per date, settlements, hospitals, field reports) plus a short config. No scenario-specific logic in `src/`.

### Step 0. Setup (P1, 1-2 h, Friday 22:00-24:00, coordinator)

1. Repository `DMzinev/Last-Hour` (decision 007):
   - add every team member as a collaborator (the repository is private);
   - copy `docs/` and `howto/` from this folder into the branch `prototype`, after a separate confirmation;
   - run `/hk-repo-roundtrip` for each member.
2. Ask the organisers two questions and record the answers in `docs/decisions/`:
   - Which Rules of Contest apply to the 12th edition?
   - Are there OSNMA-capable GNSS receivers at the hub?
3. Each data person registers a free CDSE account and creates an OAuth client in the CDSE dashboard. A person does this, not the AI.
4. Install the packages. Download the EMSR868 delineation packages from the CEMS public API.

- **Done when:** the repository works for every member, a CDSE login works, and the EMSR868 packages are on disk.

### Step 1. Track A - Data for the three scenarios (P1, 8-11 h in total, data person + help)

- **Goal:** cut road sections per scenario and date, with labels.
- **Files:** `notebooks/01_data.ipynb`, `src/data.py`, `data/e1/`, `data/t1/`, `data/g1/`, `docs/stack.md`.
- **Actions, E1 first (P1):**
  1. Take the Orestiada AOI extent from the CEMS API and add the buffer.
  2. Download the OSM drive network with OSMnx. If Overpass is slow, use the Geofabrik Greece extract.
  3. Settlements and population: OSM `population` tags; the Greek 2021 census (ELSTAT) only if found and verified. Hospitals and services from OSM.
  4. Convert each delineation package to GeoJSON, labelled Observed, with the product ID and acquisition time.
  5. Overlay to get the cut edges and crossings per date, labelled Derived.
  6. Optional, only if a CDSE login works by Saturday 10:00: our own Sentinel-1 map for 19 Feb 2026 and its IoU against the CEMS map.
- **Actions, T1:**
  1. Network, settlements and hospitals for the Tsarevo study area (Geofabrik Bulgaria extract if Overpass is slow).
  2. Own Sentinel-1 map from the 28 Aug / 9 Sep 2023 pair. **Time box: 2 h.**
  3. If the map does not show the flood: river crossings in the affected area from OSM become "probable" (Derived).
  4. Closure records: list the real closures with date, place and source (API, municipality, media). This is research work and can be done by the business person on Saturday morning (to confirm who).
- **Actions, G1:**
  1. Network, settlements and hospitals for Gabrovo.
  2. Download the JRC 100-year flood hazard map, clip it to the study area, convert to polygons. Label Modelled.
- **Done when:** for each scenario, the cut sections are saved, labelled and plotted (E1: 19 Feb and one later date).

### Step 2. Track B - Indicators and options (P1, 7-9 h, model person)

- **Goal:** ranked recovery options with ranges, a hospital flag and switching values, for any scenario.
- **Files:** `src/indicators.py` (B, C, F; A if time), `src/options.py` (timeline, Monte Carlo, switching, check first), `tests/`.
- **Actions:**
  1. Compute B and C for the E1 19 Feb state. Measure the runtime first; if one state takes more than 2 s, shrink the study area.
  2. Compute F with B and C, adjustable weights and a sensitivity check. Add A (NACH) only if time allows.
  3. Options: up to 4. Each has up to 6 actions (crossing, `repair` or `temporary`, days, crews). Build the per-day closure sets and the cumulative timeline. Unknown traffic gives "unknown", never zero.
  4. Add the Monte Carlo ranges, the switching values and the check-first test.
  5. Run the same code on T1 and G1 data.
- **How to check:** unit tests for the schedule, the hospital flag, unknown traffic and one switching value. A hand check of one detour on the map per scenario.
- **Done when:** a notebook cell returns the ranked options for each scenario with ranges, flags and switching values in under 30 s.

### Step 3. Track C - App and Galileo loop (P1, 6-8 h, app person)

- **Goal:** the whole loop on one screen, with a scenario selector.
- **Files:** `notebooks/02_demo.ipynb` (variant 1), `app/` (variant 2, if chosen), `src/galileo.py`, `tests/`.
- **Actions:**
  1. **Map:** flood input, probable and confirmed crossings, detours, hospitals. G1 shows "hypothetical scenario" on every view.
  2. **Report form:** `gnss_constellations`, `galileo_used`, `osnma_status` and `position_accuracy_m`, stored as self-declared. The interference flag blocks an upgrade to confirmed on that report alone.
  3. **Field-report replay per scenario:** T1 replays the real closure records (with sources); E1 and G1 replay simulated reports. Each is labelled.
  4. **GPX:** export the detour to the crossing to be checked.
  5. **Options panel:** the money range, hospital person-days and flag, switching values, and the timeline chart. Observed / Derived / Modelled / Assumed labels everywhere.
- **Done when:** the loop runs in under 2 minutes per scenario. For E1: 19 Feb map → check first → simulated Galileo report → recompute → compare → 24 Feb update.

### Step 4. Track D - Pitch, business and submission (P1, 5-6 h, business person, from Saturday 17:00)

- **Story:** past, present, future: Tsarevo (why), Evros (how, real satellite maps), Gabrovo (what next).
- **Users:**
  - Bulgarian civil protection (GDPBZN) and the Road Infrastructure Agency, for shared river basins (Maritsa/Evros, Danube) and the Black Sea coast;
  - municipalities, with Gabrovo as the next pilot.
- **Next 6 months:** the plan, real traffic data (decision 004), one named pilot conversation, team roles.
- **Space data, exactly as built:**
  - CEMS delineations (Sentinel-1, TerraSAR-X) for E1;
  - our own Sentinel-1 maps for T1 and, if done, E1;
  - the JRC hazard map for G1 (Modelled);
  - Galileo as the field-report metadata and route export, with no OSNMA claim unless verified.
- **Commands:** `/hk-presentation 5`, `/hk-stack-summary`, `/hk-licenses`.
- **Upload:** to TAIKAI between 15:00 and 15:30 EET on Sunday (hard deadline 16:00 EET), with the Gabrovo location tag and the Challenge 2 category.

### Step 5. Integration and demo freeze (P1, 2-3 h, all, Saturday 21:00-23:00)

- Run all tests.
- Script:
  - T1, why (45 s);
  - E1, the full loop on 19 Feb and the update to 24 or 26 Feb (90 s);
  - G1, what next (45 s).
- Record the backup video and rehearse 3 times.

### Step 6. Final checks (P1, 2-3 h, Sunday 11:00-14:30)

- Write the README:
  - what the app does, in three sentences;
  - for each scenario, what is Observed, Derived, Modelled, Assumed and simulated;
  - how to run the demo in one command;
  - data sources and licences (OSM ODbL attribution, CEMS, JRC, Copernicus).
- Run `/hk-comments src/`, `/hk-help`, `/hk-stack-check`, `/hk-repo-check` and `/hk-verify`.
- Make the last commit.
- Make `DMzinev/Last-Hour` public before the TAIKAI upload (decision 007), after `/hk-repo-check` and `/hk-repo-publish`.

## 5. Timeline (EET)

| When | Checkpoint |
|---|---|
| Fri 24:00 | Step 0 done |
| Sat 10:00 | E1 network and 19 Feb overlay; first B and C numbers; CDSE login works or not |
| Sat 12:00 | T1 Sentinel-1 time box ends: map kept or fallback chosen. T1 closure list started |
| Sat 15:00 (technical mentors) | F and option timeline on E1; first map in the notebook. **Decision: do T1 and G1 keep the full loop or become light?** |
| Sat 17:00-20:00 (pitch workshop) | Draft pitch and summary; mentor feedback |
| Sat 23:00 | Demo frozen, video recorded |
| Sun 11:00-14:30 | README, polish, rehearse, final checks, repository public |
| Sun 15:00-15:30 | Upload to TAIKAI |

The buffer is small, about 1 hour. The plan needs 4 people working in parallel.

## 6. Cut order if we fall behind

0. NACH is not started unless we are ahead (decision 006).
1. Our own Sentinel-1 map for E1 (keep the CEMS delineation).
2. Variant 2 app (stay with the notebook and Folium).
3. **At Sat 15:00:** T1 and G1 become light (map, hospital access, one option comparison, no field check and no Galileo report). All three scenarios stay (decision 003).
4. GPX export.
5. Extra dates (keep E1 19 Feb and one later date).

Never cut the real events, the honest labels, the "hypothetical" label on Gabrovo, the hospital criterion, or the submission.

## 7. Out of scope

- Any synthetic flood other than the G1 hypothetical scenario.
- Any code from `resilience-live`.
- Real traffic counts this weekend (decision 004).
- Mobile cell data (decision 005).
- Validated euro losses.
- OSNMA verification from phones or a browser.
- The stock-depletion phase beyond a parameter with a range.
- Other hazards.
- LLM narratives.
- Any military or targeting use.

## 8. Risks

| Risk | Early sign | Fallback |
|---|---|---|
| Three full scenarios do not fit the time | E1 B and C not running by Sat 10:00 | Notebook only; T1 and G1 light at Sat 15:00; cut by section 6 |
| No CDSE login in time | Not working by Sat 10:00 | E1: CEMS delineations only. T1: river crossings and closure records |
| T1 Sentinel-1 map shows no flood | Empty or noisy map at Sat 12:00 | Fallback in decision 003; present the empty map as a finding |
| T1 closure records are hard to source | Fewer than 3 sourced closures by Sat 15:00 | Use what is sourced; T1 becomes light |
| JRC map too coarse for the Yantra valley | Flood polygons miss the river corridor | State the resolution on screen; G1 stays labelled hypothetical |
| Overpass slow or rate-limited | Network not loaded in 30 min | Geofabrik extracts (Greece, Bulgaria) |
| No usable population data for settlements | Gaps after step 1 | OSM tags only, with coverage reported; label Assumed |
| Licence conflict (AGPL, GPL) | A library choice | Prefer networkx and momepy (BSD) |
| Jury sees Galileo as cosmetic | Mentor feedback | Lead with the confirmation loop and the interference safeguard; state what is simulated |

## 9. Open questions

1. Which Rules of Contest apply to the 12th edition? (organisers)
2. Are OSNMA-capable receivers available at the hub? (organisers)
3. Notebook only, or notebook plus an interactive app, and with which tool? (team)
4. Who takes each track (A, B, C, D), who compiles the Tsarevo closure list, and who is the coordinator? (team)
5. The exact Tsarevo flood date and the sources for each closure. (to verify)
6. The JRC map version and resolution for Gabrovo. (to verify)
