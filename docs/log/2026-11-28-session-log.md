# Session log: 28 Nov 2026, night (decisions, tests and documents)

- **What it covers:** the second part of the planning session of a team member with an AI assistant. The first part is in `docs/log/2026-11-27-session-log.md`.
- **The teammate's journal:** `docs/log/2026-11-28-project-journal.md` covers the parallel review session. This log does not change it.
- **What it records:**
  - what the team member asked and answered;
  - what the assistant checked and produced.
- Exact times were not recorded.

## 1. Requests and answers, in order

| # | Request by the team member | What was done | Answer or decision |
|---|---|---|---|
| 1 | Run A/B tests on what works best across the scenarios; add nothing to GitHub yet; a teammate is working on a plan revision | Four test groups proposed. Questions on downloads and on igraph (GPL) | Chosen: only "decision robustness" (number of Monte Carlo draws, traffic formula). Downloads allowed: about 350 MB. igraph not used |
| 2 | A summary of the latest plan, with names that make sense instead of E1, T1, G1 | Summary given in chat | Names: **Evros 2026**, **Tsarevo 2023**, **Gabrovo (hypothetical)**. Agreed: rename the codes in the documents after the teammate's plan revision. **Not done yet** |
| 3 | Refine the technical proposal; no code yet; practices that clean up the idea so the team does not go round in circles | Draft: `docs/spec/2026-11-28-technical-proposal-refined.md` | Not reviewed by the team |
| 4 | "Our key idea is the indirect costs of floods; hospital access is the next feature of the app" | Four questions | **Decision 008**: indirect cost in EUR leads; hospital access secondary; detour cost only; up to 1 h per scenario for a real traffic value; NACH back in the core |
| 5 | Take the plan from the `prototype` branch; follow it; compare with our proposal; refine; look for extensions that do not add complexity | The teammate's review read in full and copied to the local folder unchanged. Comparison written: `docs/reviews/2026-11-28-refinement-of-plan-review.md`. A/B test finished for Evros | No decision at this step |
| 6 | Follow the colleague's plan without bloating it; floods and indirect costs, with depth and precision; simple for professional organisations (state institutions and private companies); interface: qualitative on the map, quantitative in charts and tables for breakdown | Three questions. The message said "direct costs" (преките разходи); the question clarified it | **Decision 009**: indirect costs only, with water depth; no hospital access; NACH only if time; breakdown by cost type. A proposal for the screen: `docs/spec/2026-11-28-interface-concept.md` |
| 7 | Push the decision notes of the whole session and the latest refined plan to GitHub, without conflicts with the teammate's files, objectively and without filling gaps | This log; wording of earlier records corrected (section 5); one commit on `prototype` | The teammate's files are not changed |
| 8 | Where does the data for the gravity model and the Monte Carlo come from? Save the answer locally | Existing documents searched; summary written: `docs/spec/2026-11-28-model-input-sources.md` | No decision. Only the road network is real data; the population source, trip rate, decay, value of time, cost per km and durations are assumed. Gaps listed in the note |
| 9 | How do we use Galileo and Copernicus, and which parts? Save the gaps locally | Existing documents searched (stack, decisions, plan, refined spec, 28 Nov summary). Gaps added to `docs/stack.md` section 4 and section 6 below | No decision. Copernicus gives the flood extent and depth; Galileo only the crew position in the field report |
| 10 | Combine all the information into one final version of the idea: data, the two models, the business model, what Copernicus and Galileo offer; take the open decisions | Documents, journal and trial data read; public sources checked on 28 Nov 2026. Written: `docs/spec/2026-11-28-final-idea.md` | **Decision 014** (a team member's instruction: "take the best decisions"): thirteen points, in its section 0. Point 7, the early cut, waits for the other developer. Sources opened and read are marked Checked in the file |
| 11 | A mentor's feedback: the users and the use case are too narrow, a "five in one" competitor could push us aside, a subscription is not effective. Widen to institutions and ordinary people without adding functions; keep it easy to use; a summary document for the team | Further sources searched. Section 6 of `docs/spec/2026-11-28-final-idea.md` rewritten (version 5). A Bulgarian summary written outside the repository | **Decision 015**: three audiences on one map; two ways to pay (per job, or a yearly plan for continuous use); two small additions (a view for residents, a closures file for navigation apps) |
| 12 | Four gaps remained (two assumed inputs, trial figures, old counts, no price amounts): find a way to close them with our own methods; save all the decisions | Section 8b added to `docs/spec/2026-11-28-final-idea.md`; the Bulgarian summary updated | **Decision 016**: five rules (fit to the two counts; limits for a trip that cannot be made; the product code repeats the trial; the age of the counts as an uncertain input; the price rule). Nothing is computed yet |

## 2. Decisions

| Decision | Content | How it was taken |
|---|---|---|
| **008** Indirect costs lead | The key result is the indirect (detour) cost in EUR, as a range; options are ranked by it. Up to 1 h per scenario to find a real traffic value on the main roads. (Its points on the hospital flag and NACH were replaced by 009) | Answers to four questions in chat |
| **009** Focus and interface | Base plan: the teammate's review, kept small. Floods and indirect costs only. Water depth decides passability (below 0.3 m slow, 0.3 m or more closed). No hospital access. NACH only if time. Users: state institutions and private companies. Map = qualitative picture; charts and tables = numbers broken down by cost type (lost time, extra km, trips that cannot be made) | Stated and chosen in chat. Two points follow from the base plan and were not asked separately: priority F dropped; the 20 m rule for a section under water |

**Effect on earlier decisions:**

- **004:** the search for a real traffic value is added.
- **006:** NACH went back into the core (008) and then out again (009). So "NACH only if time" applies.
- **003:** the base plan proposes "one engine, three modes" instead of the full loop in every scenario. This was not decided one by one.

## 3. Facts checked on 28 Nov 2026 (Observed)

| Topic | Result | Source |
|---|---|---|
| EMSR868 Orestiada packages | 19 Feb: 9.2 MB; 24 Feb: 9.5 MB; 26 Feb: 9.8 MB; 27 Feb (ICEYE, 13:43): 10.1 MB | CEMS Rapid Mapping public API and downloads |
| JRC 100-year flood map | `floodMap_RP100.zip`, 163.5 MB, one Europe-wide GeoTIFF, 100 m; licence CC BY 4.0 | `jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/FLOODS/EuropeanMaps/` and its `copyright.txt` |
| Geofabrik extracts (not downloaded) | Greece 328 MB, Bulgaria 170 MB | `download.geofabrik.de` |
| CEMS depth, Evros 19 Feb | A raster of continuous depth in metres, about 0.00031° pixels. The vector has 5 classes: below 0.50 m (794 polygons), 0.50-1.00 (267), 1.00-2.00 (404), 2.00-4.00 (443), above 4.00 (35). Method: "Modelling" | The 19 Feb package |
| JRC depth, Gabrovo study area | 582 wet pixels; depth 0.10-7.67 m, median 1.67 m; 5.5 % below 0.3 m | The JRC GeoTIFF |
| OSM population tags | Evros 29 of 68 places; Tsarevo 18 of 20; Gabrovo 21 of 211 | OSM through Overpass (osmnx) |
| OSM `amenity=hospital` | Evros: 4, of which one general hospital (Didymoteicho); the others a health centre, a local surgery and a military hospital. Tsarevo: 4 (a polyclinic and three without a name). Gabrovo: 9 (one is a historic partisan medical dugout) | Same |

## 4. Test results (preliminary; all parameters Assumed)

Full tables and limits: `docs/experiments/2026-11-28-ab-robustness-results.md`. The code is kept outside the repository.

- **Monte Carlo draws:**
  - the recommended option was the same at 100, 250 and 1,000 draws as with 20,000;
  - the noise in P50 is 2.4-3 % at 250 draws and 1-1.5 % at 1,000;
  - the draws take under 1 ms once the network states are cached.
- **Traffic formula** (1/d, 1/d², exp(-d/10 km)):
  - the same ranking of options in all three scenarios;
  - the P50 of the best option changed by 30 % (Evros), 17 % (Tsarevo) and 2.6x (Gabrovo).
- **The order "by the benefit of each crossing alone"** was never best: 3rd of 4 in Tsarevo and Gabrovo, 2nd in Evros.
- **Evros, 19 Feb:**
  - two roads carry almost all of the detour cost: Agias Paraskevis street and EO51 Ardanio - Orestiada (with a bridge);
  - reopening either one recovers 87-94 % of about 8,400 EUR per day;
  - the teammate's review found the same two roads with different code.
- **The options tested were generic fixtures, not the team's options.** In Evros the repair days were invented, so there the test checks only the method.

## 5. Documents created or changed in this part of the session

| File | Change |
|---|---|
| `docs/decisions/008-indirect-costs-lead.md` | New |
| `docs/decisions/009-focus-and-interface.md` | New |
| `docs/decisions/003`, `004`, `005`, `006`, `007` | Status lines only: "a team member" instead of "the team"; links to the review, 008 and 009 where they replace parts |
| `docs/plan/2026-11-27-approved-plan.md` | A note at the top: which parts decisions 008 and 009 replace; revision 4 not written |
| `docs/spec/2026-11-28-technical-proposal-refined.md` | New (draft) |
| `docs/spec/2026-11-28-interface-concept.md` | New (proposal; it marks what was decided and what is proposed) |
| `docs/reviews/2026-11-28-refinement-of-plan-review.md` | New (proposal; its outcome note says what was decided, carried over or left open) |
| `docs/experiments/2026-11-28-ab-robustness-results.md` | New |
| `docs/log/2026-11-28-session-log.md` | This file |

**Not changed:**

- `docs/reviews/2026-11-27-plan-review-and-model-proposal.md` and `docs/log/2026-11-28-project-journal.md` (the teammate's files);
- `howto/`.

## 6. Not done and open

- **Not done:**
  - plan revision 4 has not been written;
  - E1, T1, G1 are not yet renamed in the documents;
  - nothing has been merged into `main`; the repository is still private;
  - no app code.
- **Open (team):**
  - which case leads the demo;
  - whether to cancel the Tsarevo Sentinel-1 time box;
  - the population source (GHS-POP or OSM);
  - the upload time before the 15:00 deadline;
  - who owns each track and the Tsarevo closure list;
  - the 28 Nov summary (`obobshtenie-28-noemvri.docx`, section 8) drops our own Sentinel-1 maps and the
    separate app (notebook with a map instead), and adds one measured Galileo report on a Yantra bridge.
    Settled since (section 7 below): plan revision 4 and decision 011 cancel the own Sentinel-1 maps and keep
    the measured Galileo report (task T6d in `docs/TASKS.md`). The summary's "notebook with a map" does not
    match them: revision 4 and `docs/SPEC.md` (S1) build one static page;
  - who records the measured Galileo report, with which phone app, and when (`docs/SPEC.md`, question Q5).
- **To verify:**
  - the 0.3 m threshold and the low speed below it (Pregnolato et al. 2017);
  - the NACH formula (Hillier, Yang and Turner 2012);
  - sources for the value of time and the cost per km;
  - the Tsarevo flood date.

## 7. Addendum, 28 Nov 2026 (09:45-13:45 EET)

| Time | Step | Done | Left |
|---|---|---|---|
| 09:46 | Independent review by a different AI model family (Antigravity / Gemini), requested by a team member | `docs/reviews/2026-11-28-antigravity-review.md`. It changed no existing file | The team has not discussed it |
| 10:50 | `/hk-plan` and `/hk-risk`: plan revision 4, with the best proposals of that review | `docs/plan/2026-11-28-plan-revision-4.md` (**draft, not approved**). Its section 7 lists what was taken and what was not; its section 0 lists the points that change recorded decisions | The team's "одобрявам"; the teammate's view on decision 010 and point G; the open questions in its section 9 |
| 11:05 | `/hk-review-plan` on revision 4 (in chat): "execute after fixes". Four fixes applied on a team member's answers | Depth rule: a section is closed when at least 20 m of it lie under water 0.3 m deep or more. Steps 2 and 5 split. Owners stay as roles. From `experiments/` only the downloaded data may be reused; all code is new. Also stated: the deadline is 15:00 on Sunday, and Sunday morning is for finishing work | The team's "одобрявам"; the names of the two developers; the working hours as a number |
| 11:12 | A team member approved revision 4 in chat ("одобрявам"). `/hk-decision` | `docs/decisions/011-plan-revision-4-approved.md`. Revision 4 replaces revision 3. Status lines updated in decision 003, in revision 3 and in the interface concept | The teammate's review of the plan; point G and decision 010; the names of the two developers; step 1 |
| 11:20 | A team member asked for spec-driven work, managed by the AI assistant, with questions asked for everything unanswered and with plain wording. Four questions answered in chat. `/hk-decision` twice | `docs/SPEC.md` (requirements with checks, plain words, open questions Q1-Q9) and `docs/TASKS.md` (tasks, rules, "Later" list). Decision 012 (way of working; the assistant writes the code of this folder's tasks). Decision 013 (Evros 2026 leads; screen in English; one main user, which replaces point 7 of decision 009) | The teammate has not seen these files. Questions Q1 and Q6 block the first task |
| 12:10-12:20 | Stress test of the idea, local and not committed (a team member's request): contest requirements checked; new calculation code; first run on the Evros map of 19 Feb | `experiments/stress-test/` (`PLAN.md`, `FINDINGS.md`, code, 17 tests). Finding: with the approved passability rules about 100 euros per day are certain and about 6,000 depend on "unclear" roads. The simple rule of the earlier tests gives 9,213, so the code agrees with them | Tsarevo and Gabrovo not run |
| 12:20-12:35 | A team member asked to build the demo from the specification, with a plan of folders, tools and hosting, and with the decisions left for the team to accept. `/hk-execute` on tasks T1-T5b of `docs/TASKS.md`; `/hk-decision` twice | New code in `src/`, `tests/` (20 pass), `web/`; data and results for Evros 2026, four dates (35 seconds); the page looked at in a browser. `docs/ARCHITECTURE.md`. Decisions 019 and 020, **both proposed**. `docs/SPEC.md` version 2; `docs/TASKS.md` updated. **Nothing pushed** | The team's acceptance of 019 and 020; rows in `docs/stack.md`; Tsarevo, Gabrovo; the field-report rules; the ten-second test |
| 12:46 | A team member: the teammate will write the specification; each developer builds and checks their own part; the assistant writes and checks this folder's part; everything made here stays local. `/hk-decision` | `docs/decisions/021-teammate-writes-the-spec.md` (local). Status lines in `docs/SPEC.md` and `docs/TASKS.md`: local working drafts | The teammate's specification; which part belongs to which developer |
| 13:24 | The teammate's push of 12:50 (`939f7bd`) pulled into the working folder, on a team member's yes. Before it, another assistant's local work of 12:58-13:11 was checked | The teammate's final idea, input sources and decisions 014-016 are in the folder. The three local decisions were renumbered to 019-021. This log was merged (the teammate's rows 8-12 and our rows of section 7). Check of the other assistant's work: 28 tests pass, Evros numbers unchanged, nothing pushed; its Gabrovo result is not presentable (the water is at Sevlievo, not in the Yantra valley; 84 % of the cost comes from trips that cannot be made at an assumed 3 hours) | The team member's yes or no to the teammate's decision 7; the calculation brought in line with the teammate's inputs; the stress-test finding told to the teammate |
| 13:30-13:45 | A team member: do Tsarevo and Gabrovo as far as possible; start again from zero and do it well; code. `/hk-decision`; `/hk-execute` on the calculation (tasks T3 and T4) | Decision 022. The first demo moved to `experiments/first-demo/`. New calculation in `src/` by the teammate's final idea (`network.py`, `trips.py`, `passability.py`, `cost.py`, `options.py`, `field_report.py`, `run.py`, `inputs.json`); 46 tests pass. `docs/spec/2026-11-28-files-contract.md` (what the calculation reads and writes; four open points; first results). The check of the teammate's decision 19 passes: 6,977 / 10,735 / 16,245 EUR per day on 19 Feb with the trial's rule and inputs, the same two roads lead. With the approved rule: 325 certain, 4,757 if every unclear road is closed. **Nothing pushed** | The teammate's data step in the agreed layout; Gabrovo needs a wider study area (Sevlievo is cut off at the boundary); Tsarevo needs the closure records placed on road sections; rows in `docs/stack.md` for the Python libraries |
| 13:45-13:55 | A team member: the teammate will push an updated specification to follow; find useful work meanwhile. Then the specification was found on a new branch, `build` | Meanwhile: `src/check_folder.py` (checks a scenario folder and a results file for mistakes; it flagged the Gabrovo boundary effect), `src/README.md`, a Tsarevo run on real roads from the two placed closure records (the order of repairs works; numbers not to show). Then: Ivan's branch `build` read and pulled (`docs/SPEC.md` version 4, `dimitar/TASKS.md`, `ivan/TASKS.md`, `contracts/`, decisions 017 and 018). **Decision 017 gives the engine to Ivan and the data and the page to Dimitar**, the reverse of what this folder assumed at 13:25. The four local decision records were renumbered to 019-022. **Nothing pushed** | Dimitar's yes or no to question Q10; then task T1a; what to do with the calculation written here |

- One claim of the independent review was checked and holds: `docs/design/canvas/Main.dc.html` defines `checkFirst` and never shows it.
- Not taken from it, because recorded decisions or instructions say otherwise: leading with the % rise instead of euros (decision 008); one primary user (decision 009, left as an open question); a separate `docs/SPEC.md`; fewer hk-* gates.
- T4, first half (Ivan's assistant): `likely` in every range; options per date; "check first" regret and sentence (O4); field-report verdict (O5). Worked example unchanged in its figures; 30 + 9 tests pass. Remaining: the Evros run (T2a), C11, O6 baseline.
- T4, Evros (Ivan's assistant, evening): `ivan/results/evros-2026.json` with `ivan/settings/greece.settings.json`. Road 51 Soufli - Didymoteicho priced from station 33 as an upper limit (C4). Detour cost per day, at most (likely; p10-p90): 19 Feb 2,665 (2,187-3,431); 24 Feb 46,634; 26 Feb 36,265; 27 Feb 55,740 euros. Best option: keep the bypass on 19 Feb, reopen road 51 on 24-27 Feb, ahead in 100 % of repeats. No vehicles with no route and no people cut off on any date.
- C11, 19 Feb against the earlier trials (6,430 to 20,030 euros per day; about 8,400): ours is at most 2,665, three to eight times lower. Reasons: the trials priced trips from a gravity model on every road, the local roads included; we price one corridor of road 51 from a count, and the 40 local sections cut on 19 Feb have no traffic data (unknown, no euros). On 19 Feb the cut near Didymoteicho adds only 2 minutes on road 51. From 24 Feb the cuts toward Soufli add 29 minutes, and the figure passes the trials' range.
- C10: road 51 Soufli - Didymoteicho, 19 Feb: 4,954 vehicles x 1.7 x 2.0002 min / 60 x 7.8 = 2,189.89 euros lost time; 4,954 x 0.6191 km x 0.155 = 475.39 euros extra km. The file holds the same figures. To be repeated by a person.
- T6e (Ivan's assistant, evening): `ivan/settings/bulgaria.settings.json` (Greek file with Bulgaria's value of time 3.0 / 5.8 / 8.5 EUR, table 87, decision 014); `ivan/results/tsarevo-2023.json`, `gabrovo-hypothetical.json`. Galileo report on Kadraviyat most: accepted (X7). Both comparisons are 0 EUR: the one corridor of each scenario never crosses a closed bridge. Remaining: T12 gives the city roads a traffic figure.
- T6e fixes (Ivan's assistant, evening): the engine now reads records of some dates (`records_on_some_dates`, `holds_on`) and `steps_start_from: all_open`; Tsarevo 5 Sep: 480 people cut off. Gabrovo: option Hemus (road I-5) closed, 109 EUR/day (96-130), decision 029. Engine 43 tests, page and calculator 73 pass; `data.js` repacked. Dimitar's Python tests not run (no pytest, shapely). Remaining: T12.
- T12 (Ivan's assistant, ~20:00-20:40): gravity estimate as its own Modelled line (`ivan/engine/gravity.py`; SPEC C4, decision 023). Trip rate 0.2715 car trips per resident per day (AECOM 2012 table 4.1, x 480/365, / Eurostat 6,437,360 for 2025, Ivan's choice of year); beta fitted to the mean trip 18.9 km (10.2-27.8). Checks: Evros station 33 count 4,954, model 4,087; Gabrovo I-5 study 1,788, model 993 (a floor). Modelled detour per day: Evros 19 Feb 7,501 (6,112-8,769), inside the earlier trials' 6,430-20,030 (C11); 24 Feb 32,758; 26 Feb 17,409; 27 Feb 27,109. Tsarevo 5 Sep 107 and 299 vehicles a day with no route; temporary crossing 4,688 against 29,643 euros without. Gabrovo: Sazaklyatie 428 euros a day, Skobelevska -10 (backlog). Ranking unchanged (counted line); on 19 Feb the modelled line would put "reopen main road" first. Evros run 55 s, file 19.1 MiB. 54 tests pass. Remaining: Dimitar's page does not show the `modelled` line yet.
- Pull and T5c (Ivan's assistant, ~21:00): Dimitar's seven commits merged into `build` with no conflict; `data.js` repacked. T5c: `ivan/design/` (stylesheet, specimen, Sofia Sans with its licence). Seen in Chrome. Remaining: Ivan's look.
- T13 (~21:20): the order of "check first", the main corridor of a state, state names of at most 120 characters (decision 031). Old against new: nothing else differed in the four results files. 60 + 81 tests.
- T14, the one review of Ivan's side (~21:25-22:55): five finders and one second reviewer per finding; 13 confirmed, 1 refuted, 14 graded C. Fixed: P1 with unknown depth; the "if closed" answer that reopened the bridge; a crash on unknown vehicle-days; Tsarevo's "0 vehicles"; the sentence; gravity rows without a source; Gabrovo's traffic figure (4,379, decision 032) and date label; four calculator defects; the README's JRC row. Decisions 032, 033. Waiting for Ivan: finding 9 (routing by total cost).
- T14, calculator (~22:45): date choice, counted roads only, invalid figures, levels of verification (B5). 21 tests; tried in Chrome on the worked example and Tsarevo.
- T15 (~23:25): what an option avoids per day and its sentence (O6); what returns when a section alone is reopened and its importance by rank (decision 034). `contract_version` 4. Three page tests changed, one added. 92 + 94 tests.
- T16 (~23:55): the best order of repairs from an optional `repairs.json` (O2, decision 035). `repair_order` is null in every results file of today. `contract_version` 5. 104 + 94 tests.
- Docs (~23:40): `docs/help/README.md`, README and `docs/stack.md` brought in step and fact-checked; the review file; the stage report `docs/log/2026-11-28-stage.md`. The pitch material is local only (Ivan). Not done by anyone yet: the page from disk with the network off; Dimitar's data tests; a person's look at table 5.1.
- T17 (29 Nov, ~00:40): a ceiling for the repair cost of the flooded roads (C13, decision 036), `ivan/engine/repair.py`. Evros, at most: 2.65 / 4.25 / 2.68 / 3.01 million euros. The independent check found the first headline (the low-flow curve) was the bottom of the article's range, not a ceiling; corrected to the high-flow curve, with a test. `contract_version` 6. 122 + 94 tests. Not on the page.
