# Review: github.com/cassinihackathons compared with our plan

- Date: 27 Nov 2026, evening
- Compared with: `docs/plan/2026-11-27-approved-plan.md` (revision 2), decisions 001 and 002.
- Method: the GitHub public API for the repository list, plus the README of every repository. The file lists and notebooks of the eight closest repositories were read.

## 1. What the organisation is

- It is the organisers' archive of open-source code from earlier CASSINI Hackathons. Its `Welcome` repository says so. It is **not** a starter kit for the 12th edition.
- 50 public repositories (Observed). They were created in June 2021, Nov 2021, May 2022, Nov 2022, Mar 2023, Jun 2023 and Nov 2023. **Nothing from 2024-2026.**
- Of the 50, 48 are team projects and 2 are organiser example notebooks (`mundi-examples`, `intdev-humaid-examples`).
- 11 have no README, and about 15 more have a README of under 100 characters (Observed).

## 2. What earlier teams built

| Pattern | Examples | What it tells us |
|---|---|---|
| One notebook with Sentinel-2 imagery (Earth Engine, Sentinel Hub, WMS) | Awetrix, LuteaSystems, NatureDiscoverer, ArcticMonkeys | The usual depth is "one satellite layer plus a chart" |
| A small web app (Flask, Vue, Angular, React Native) that is mostly the front end | ProjectHIVE, AllyApp, Turista, HorusFrontend, FRAE | Many entries are a UI around an idea, with little analysis |
| A concept with little code | Fusion4Fire (smart-contract insurance), AnyDrop (Arduino plan), ShadowScope (1.7 KB) | Some teams submit a story, not a working tool |
| **Satellite events + road travel time + optimisation** | **Extinguisher**: FIRMS fire points, slope, Sentinel-2 vegetation, OSRM car travel times, k-means placement of fire stations. One Flask file of about 6.6 KB | **The closest analogue to us.** The pattern "satellite event layer → road network → decision" fits a weekend at this size |
| Galileo | TeamPistacchio's README says "we will use Galileo" for accuracy and route reports | Galileo appears as a promise in text, not as built code |

**No repository in the organisation does flood impact on a road network, hospital access, indirect costs or option comparison.** Our idea has no precedent there, and there is no code to reuse. This agrees with decision 001 (new code only).

## 3. Organiser example notebooks

- `intdev-humaid-examples/Water_Quality_Visualization.ipynb` (Nov 2023):
  - It uses **CDSE** through `sentinelhub-py`, the Process API, an OAuth client from the CDSE dashboard, and an evalscript.
  - **Useful for us:** it is a current template for the optional "own Sentinel-1 map" step. It is an alternative to openEO, if openEO is slow to set up.
- `mundi-examples` (Mar 2023):
  - It uses the Mundi DIAS libraries.
  - `03_protecting_critical_infrastructure` is Sentinel-2 imagery of a power plant.
  - `01_cross_terrain_mobility` draws a straight route over a Sentinel-2 scene classification. It has no road graph.
  - **Not useful for us.** Mundi was one of the DIAS platforms that CDSE replaced, so the endpoints may not work. To verify, but do not plan on them.

## 4. Our plan against this baseline: what is realistic

Hours are the plan's own estimates (Assumed). The "Verdict" column is the judgement of this review.

| Plan item | Verdict | Reason |
|---|---|---|
| CEMS EMSR868 delineation over an OSMnx road graph (19 Feb, plus one later date) | **Realistic, P1** | Public API, already checked. Same size as Extinguisher's core |
| C: hospital access, isolated people, hard flag | **Realistic, P1, the strongest part** | Shortest paths before and after closures. OSM hospitals. Clear story |
| B: generalised travel cost as a range | **Realistic if kept simple** | One gravity model, labelled Assumed. Do not tune it |
| 2-4 recovery options with per-day closures and a timeline | **Realistic with limits** | Keep a hard cap (4 options × 6 actions) and a small study area. Cache each closure state |
| "Check first" (open/closed test per crossing) | **Realistic with a cap** | It reruns the comparison twice per crossing. Limit it to the 10 most important crossings |
| Switching value for one or two assumptions (`brentq`) | **Realistic** | A few dozen re-evaluations |
| Monte Carlo ranges | **Realistic only on the final comparison** | Running it inside "check first" multiplies the runtime. Run it once at the end |
| Simulated Galileo report fields, interference flag, GPX export | **Realistic, small** | A form and a simple XML file. Earlier teams only promised Galileo, so an honest, built loop is already more than the archive shows. Do not spend more than 2-3 hours on it |
| Notebook + Folium demo | **Realistic, P1** | This is above the typical depth in the archive |
| A: NACH on the dual graph (momepy) | **Risky; move it from P1 to "if time"** | It is the least needed for the decision story, and it is already 5th in the cut order. Cutting it now frees 1-2 hours for the option screen |
| Own Sentinel-1 flood map + IoU against CEMS | **Stretch only** | It needs a CDSE login, an OAuth client and processing on Feb 2026 scenes. Use the humaid notebook as the template. Keep the cut rule (only if a login works by Sat 10:00) |
| Variant 2 app (Streamlit or similar) | **Stretch only** | The notebook already beats the archive. Build the app only if the loop runs by Sat 21:00 |
| Third date (26 Feb, TerraSAR-X) | **Optional** | Two dates already show "the next hour" |
| OSNMA, validated euros, stock-depletion | **Not realistic; do not claim** | Already out of scope in the plan |

**Overall:**

- The plan is realistic for **4 people** working in tracks A-D, with the scope above.
- With **3 people**, drop NACH, our own Sentinel-1 map and variant 2 from the start. Merge track C into tracks A and B, and make the business person own the demo notebook's story.
- The plan's ambition is well above the archive's typical entry. The risk is not "too little"; it is "unfinished". Getting one closed loop to run end to end matters more than any extra model.

## 5. Lessons from the archive for submission

1. **A clear README is a cheap edge.** About half of the earlier repositories have no README or an almost empty one (Observed). Ours should say what is observed, derived, simulated and assumed, and how to run the demo in one command.
2. **Licence:** only 8 of the 50 repositories show a licence (Observed: 5 MIT, 2 MPL-2.0, 1 GPL-3.0). Ours has MIT, which is good.
3. **Repository visibility:** the plan (step 0) says the hackathon repository is **public**. `DMzinev/Last-Hour` is currently **private**. Make it public before submission, or decide otherwise as a team and record the decision.
4. **Show, don't promise:** entries like Fusion4Fire and AnyDrop stopped at the concept stage. Our demo should run live, with the backup video as plan B.

## 6. Proposed changes to the plan

> **Outcome (27 Nov 2026):** the team accepted changes 1, 3 and 4 (`docs/decisions/006-plan-changes-after-archive-review.md`). Change 2 was not accepted. Change 5 was decided in `docs/decisions/007-repository-last-hour.md`: Last-Hour becomes public before submission.

1. Move NACH (A) from P1 to "if time". F then uses B and C, and we say so.
2. Cap "check first" at 10 crossings, and run the Monte Carlo only on the final comparison.
3. Add the CDSE Sentinel Hub notebook (`intdev-humaid-examples`) as the template for the optional Sentinel-1 step, next to openEO.
4. Add a README task to step 6.
5. Decide whether `Last-Hour` stays private or becomes public.
