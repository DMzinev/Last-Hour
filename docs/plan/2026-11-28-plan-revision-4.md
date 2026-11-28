# Plan, revision 4: indirect flood costs on three scenarios

- Date and time: 28 Nov 2026, 10:50 EET
- Status: **approved by a team member in chat on 28 Nov 2026, 11:12 EET ("одобрявам").** Decision record: `docs/decisions/011-plan-revision-4-approved.md`.
  - Written by an AI assistant at that team member's request (`/hk-plan`).
  - Points A-F of section 0 are confirmed with the approval. **Point G waits for the teammate** (it concerns decision 010).
  - The teammate has not yet reviewed this plan.
  - Nothing in it has been built.
- Revised 28 Nov 2026, 11:05 EET, after `/hk-review-plan`. Four fixes, on a team member's answers in chat:
  1. the depth rule for a section (section 2);
  2. steps 2 and 5 are split (section 5);
  3. owners stay as roles; the team names them before step 1;
  4. what may be reused from `experiments/` (section 5).
  The same answers also set the deadline at 15:00 on Sunday and allow finishing work on Sunday morning (section 6).
- Desired result (from the team member): update the plan with the best proposals of the independent review.
- What it is built from:
  1. the base plan: the teammate's review, `docs/reviews/2026-11-27-plan-review-and-model-proposal.md` (decision 009);
  2. decisions 001-009; decision 010 is still a proposal;
  3. the independent review, `docs/reviews/2026-11-28-antigravity-review.md` (a different AI model family). Section 7 says what was taken from it and what was not.
- **This file is meant to be read alone.** It replaces revision 3 (`2026-11-27-approved-plan.md`), which is kept as history.
- Scenario names: **Evros 2026**, **Tsarevo 2023**, **Gabrovo (hypothetical)**. Folder names: `evros-2026`, `tsarevo-2023`, `gabrovo-hypothetical`.

## 0. What approving this plan confirms

Each point changes or completes a recorded decision, so it is listed here and not hidden in the text.

**Outcome, 28 Nov 2026, 11:12:** points A-F are confirmed by a team member's approval (decision 011). Point G is still open.

| # | Point | What it changes | Who proposed it |
|---|---|---|---|
| A | The 2-hour own Sentinel-1 map for Tsarevo 2023 is cancelled. The empty GFM result of 9 Sep 2023 is kept as a finding | Decision 003 | The teammate's review, our refinement and the independent review |
| B | One options table in all three scenarios. The kind of action differs per scenario (section 3) | Decision 003; the "three modes" of the base plan | The independent review |
| C | The "check first" block and the Galileo field report are on the main screen | Adds to the interface concept; it is in the base plan (6.1.8, 6.3) | The base plan; the independent review found it missing |
| D | The order of evidence for passability (section 2), with the bridge rule and the depth rule for a section | Completes decision 009, point 3 | The base plan (6.1.1); ordered by the independent review; the depth rule chosen in chat by a team member |
| E | Population from GHS-POP (licence to verify); OSM tags are the fallback | Open question since the base plan | All three reviews |
| F | Upload by 14:30 on Sunday | Revision 3 (15:00-15:30) | Our refinement |
| G | One interactive screen, with a print view for the brief; the map drawn from real road geometry | Decision 010 (proposed, the teammate's) | The independent review. **For the teammate to confirm** |

## 1. Understanding

- The app estimates the **indirect cost of a flood from broken road connections** (detour cost), in EUR per day as a range, and breaks it down by cost type. It compares a few actions and says which uncertain crossing to check first in the field.
- Copernicus data give the flood. Galileo gives the position of the field report that confirms a crossing. The past events use replayed reports; only the Gabrovo report is measured.
- One engine writes one results file per scenario. One static page shows it. Nothing is computed in front of the jury.

**Scope note for every screen and the pitch:** the figure covers one part of the indirect losses, the detour cost. Lost working time and stopped business are not counted, so the wider indirect loss is expected to be higher (not computed).

## 2. Rules for the engine

**Scope (decisions 008 and 009):** floods only; indirect costs only; no hospital access; no priority F; NACH only if time.

**Passability of a road section, in this order of evidence:**

| Order | Evidence | Status |
|---|---|---|
| 1 | A field report or a sourced closure record | `confirmed_open` or `confirmed_closed`. It overrides everything below |
| 2 | A bridge or embankment over the water (OSM `bridge=yes`), or water only in the modelled layer where an observed layer exists (Evros 2026) | `unclear`. It becomes a "check first" candidate |
| 3 | At least 20 m of the section lie under water that is 0.3 m deep or more. Or: at least 20 m lie under water and there is no depth data | `closed` (probable) |
| 4 | At least 20 m of the section lie under water, but less than 20 m of that is 0.3 m deep or more | `slow` (20 km/h, Assumed) |

- Less than 20 m under water: `open`.
- The depth rule was chosen in chat by a team member (28 Nov 2026) over "the deepest point" and "the mean depth": it uses the same 20 m as the cut rule, so one pixel alone cannot close a road.
- An `unclear` section is computed in both states. The screen shows the "closed" branch until a report arrives, and says so.
- Gabrovo (hypothetical) has only modelled water, so rule 2 applies there to bridges only.
- To verify: the 0.3 m threshold and the slow speed (Pregnolato et al. 2017).

**Cost, kept in three types (decision 009):**

| Cost type | Formula | Also reported |
|---|---|---|
| Lost time | extra vehicle-hours × value of time | hours per day |
| Extra kilometres | extra vehicle-km × cost per km | km per day |
| Trips that cannot be made | number of such trips × hours per trip × value of time | **trips per day** (a count, not only euros) |

- The extra time and the extra distance of a trip are measured on **the same route**: the fastest one. Never from two separate searches.
- Trips come from the gravity proxy (decision 004, Assumed). Up to 1 h per scenario to find a real traffic value (decision 008).
- Through traffic enters at border nodes of the study area (base plan 6.1.6). P2.

**Uncertainty:**

- 1,000 draws, fixed seed, the same draws for all options.
- Drawn parameters (all Assumed, sources to verify): value of time, cost per km, trips per person, hours per trip that cannot be made, repair days.
- Shown: P10 / P50 / P90, and "Option A beats B in N % of draws".

**Headline (decision 008 stays):**

1. Indirect cost per day in EUR, as a range. Options are ranked by it.
2. Rise of total travel cost in the network, in %.
3. Trips that cannot be made, per day.

**One derived sentence per option (P2):** "This action avoids X-Y EUR per day, so a measure that costs less than K × X pays for itself in K days." It needs no repair cost data.

## 3. Options per scenario

No invented repair schedule for Evros 2026. All options are comparisons of states that the engine already computes.

| Scenario | Flood input | Options compared | Field report |
|---|---|---|---|
| **Evros 2026** (real) | CEMS EMSR868, Orestiada, 19, 24, 26 and 27 Feb 2026: extent Observed, depth Modelled | 1. Wait: roads reopen on the dates of the maps. 2. Keep the bypass street passable. 3. Reopen the main road if the field check finds its bridge passable | Simulated replay, labelled |
| **Tsarevo 2023** (real) | No flood map. Closures from records, each with a source (Observed). River crossings from OSM (Derived) | 1. Best order with at most one temporary bridge. 2. Best order, repairs only. 3. A simple order (nearest first). One crew; repair days Assumed | Replay of the closure records. Galileo fields stay empty |
| **Gabrovo (hypothetical)** | JRC 100-year map, 100 m, Modelled | 1. No action. 2. Protect weak link 1. 3. Protect weak link 2. The weak links are the two closures with the highest cost of one more day | One position measured by phone on a Yantra bridge. The flood stays hypothetical |

- The best order is found by search over all orders of up to 6 sites.
- "Check first": for each `unclear` section, the loss if we act on its wrong state. Both branches are in the results file; the button on the screen only switches between them.
- A report confirms a crossing only if its accuracy is below half the distance to the nearest other candidate. With an interference flag, a second report is needed. No OSNMA claim.

## 4. The results file: the contract between the engine and the page

One file per scenario: `results/<scenario>.json`. Frozen in step 1. After that, fields are only added, never renamed.

| Block | Fields |
|---|---|
| `scenario` | id, name, kind (`real` or `hypothetical`), banner text, dates, sources |
| `sections` (per date) | id, name, status, evidence (`field`, `record`, `observed`, `modelled`), depth class, flooded metres, bridge, importance (`high`, `medium`, `low`) |
| `states` (per date or step) | lost time, extra km and trips that cannot be made in EUR (P10 / P50 / P90 each); total; trips that cannot be made per day; rise of network travel cost in % |
| `options` | id, name, actions; totals by cost type (P10 / P50 / P90); share of draws in which it beats each other option; avoided EUR per day |
| `check_first` | section id, loss if wrong, the result in the open branch and in the closed branch, one sentence |
| `field_reports` | section id, kind (`measured`, `replay_of_record`, `simulated`), source, accuracy in metres, interference flag, Galileo fields (empty for records) |
| Every number | label (Observed, Derived, Modelled, Assumed) and source |

**First test (the worked example, all numbers Assumed).** Totals are from `docs/spec/2026-11-28-technical-proposal-refined.md`, section 6. The split by cost type was computed by hand for this plan; a person should recheck it.

| Option | Lost time | Extra km | Trips that cannot be made | Total, EUR |
|---|---|---|---|---|
| O3: temporary X1, then X2, then repair X1 | 11,100 | 1,260 | 18,000 | **30,360** |
| O1: X2 first | 7,200 | 7,020 | 54,000 | **68,220** |
| O2: X1 first | 1,200 | 1,260 | 108,000 | **110,460** |

## 5. Steps

Written on Saturday at 11:05. Owners are roles. **The team names the two developers before step 1** (a team member's answer in chat, 28 Nov 2026).

| # | Step | Goal | Files | How we check | Minutes | Priority | Owner |
|---|---|---|---|---|---|---|---|
| 1 | Contract and mock | Both developers agree on section 4; a mock results file exists | `web/mock/worked-example.json` | The mock holds the table of section 4, and both developers have read it | 45 | P1 | Both developers |
| 2a | Evros 2026 data, 19 Feb | Scenario folder for one date: sections, bridges, status, population, labels | `src/build_data.py`, `data/evros-2026/` | Our flooded km by road class against the CEMS figures for 19 Feb (1.6 / 4.6 / 0.5 km) | 80 | P1 | Developer 2 |
| 2b | Evros 2026 data, later dates | 24 Feb first; then 26 and 27 Feb | `data/evros-2026/` | The bypass street is dry on 24 Feb, as in the teammate's test | 40 | P1 for 24 Feb; P2 for the rest | Developer 2 |
| 3 | Engine core | Passability, state cost in three types, cache | `src/engine.py`, `tests/` | The worked example gives the numbers of section 4. Added closure never lowers cost. The three types sum to the total. Time and distance come from the same route | 150 | P1 | Developer 1 |
| 4 | Engine decisions | Options, paired draws, best order, check first, the results file | `src/engine.py`, `tests/`, `results/evros-2026.json` | No hand-written order beats the best order. Evros 19 Feb reproduces the two roads south of Didymoteicho | 150 | P1 | Developer 1 |
| 5a | Static page on the mock | The layout, the map, the headline, the chart and the table, filled from the mock | `web/` | Opens offline in a browser. A person outside the team answers "what does this flood cost per day, and where?" in ten seconds | 120 | P1 | Developer 2 |
| 5b | Static page on real results | Scenario selector, date slider, the "check first" block with its button, labels and sources on hover | `web/`, `results/` | Opened in a browser for each scenario that has a results file | 120 | P1 | Developer 2 |
| 6 | Tsarevo 2023 and Gabrovo | Two more scenario folders; closure list; one measured Galileo position | `data/tsarevo-2023/`, `data/gabrovo-hypothetical/`, `results/` | At least 3 sourced closures for Tsarevo. The Gabrovo page shows "Hypothetical scenario" on every view | 180 | P2 | Developer 2; non-developers for the closure list and the measurement |
| 7 | Integration and submission | Demo frozen; README; `prototype` merged into `main`; upload | `README.md`, all | All tests pass. The demo runs offline. The repository is public before the upload | 180 | P1 | All |

- Steps 2a, 3 and 5a start together after step 1. Step 5b needs the results file of step 4.
- **What may be reused from `experiments/`** (a team member's answer in chat, 28 Nov 2026): only the downloaded data. That is the raw files (the CEMS packages, the JRC GeoTIFF), the cache of OSM requests and the study-area boundaries. They stay out of the repository.
- **All code is new.** No code is copied from `experiments/` or from `resilience-live` (decision 001). The numbers of the A/B test and of the teammate's test are reproduced by the new code before anyone shows them.
- Every new library or dataset gets its row in `docs/stack.md` with `/hk-stack-add` when it is first used. Expected: GHS-POP (row exists), a map library for the page (Leaflet proposed; licence to verify).

**P2 inside the steps:** border nodes for through traffic; the print view; CSV export; the "pays for itself" sentence; Evros dates other than 19 Feb and one later date.

**P3:** NACH; GPX export.

## 6. Timeline and cut order (EET)

| When | Checkpoint |
|---|---|
| Sat 12:15 | Contract frozen; the mock file exists (step 1) |
| Sat 15:00 (technical mentors) | The worked example passes (step 3). Evros 19 Feb checked against the CEMS figures (step 2a). The page opens on the mock (step 5a). **Decision: do Tsarevo and Gabrovo stay full or become light?** |
| Sat 17:00-20:00 | Pitch workshop |
| Sat 23:00 | First complete demo; backup video recorded |
| Sun morning, until 13:00 | Finishing work: clean up the idea, fix, polish (a team member's answer in chat, 28 Nov 2026). No new features |
| Sun 11:00 | `prototype` merged into `main` for the first time, so `main` is never empty at the end |
| Sun 13:00-14:00 | README, final checks, repository public |
| Sun 14:30 at the latest | Upload to TAIKAI |
| **Sun 15:00** | **Deadline** |

The deadline is 15:00 on Sunday: stated by a team member in chat on 28 Nov 2026, and read so by the teammate in the Rules of Contest (3.2.2). Our facts file also lists a platform deadline of 16:00 EET; the plan uses 15:00.

**Cut order:**

1. P3 items are not started unless we are ahead.
2. P2 items inside the steps.
3. **At Sat 15:00:** Tsarevo 2023 and Gabrovo become light: the map and one comparison, without "check first" and the field report. All three scenarios stay (decision 003).
4. Never cut: the real Evros event, the labels, the "hypothetical" banner, the three cost types, the submission.

## 7. What was taken from the independent review

Checked on 28 Nov 2026: its claim that `Main.dc.html` defines `checkFirst` but never shows it is correct (lines 121 and 149 only).

| Its proposal | Outcome here | Reason |
|---|---|---|
| Restore "check first" and the Galileo report on the main screen | **Taken** (point C) | It is in the base plan. Without it the screen has no Galileo, and relevance to the challenge decides ties |
| Order of evidence for passability; bridges are `unclear` | **Taken**, with one limit (point D) | "Modelled-only water is unclear" would mark all of Gabrovo unclear, so it applies only where an observed layer exists |
| One options schema in all three scenarios | **Taken** (point B) | One page layout instead of three. The options are differences of cached states, so no new computation |
| One crew, at most one temporary bridge | **Taken**, Assumed | In our A/B test "temporary first" won everywhere, which made the comparison empty |
| Trips that cannot be made as a count; their hours drawn in the Monte Carlo | **Taken** | Small and clearer |
| Time and distance on the same route | **Taken** | Prevents a real error |
| Tests: worked example, monotonic, sum of types, same route, best order | **Taken** | Two were in the base plan; three are new |
| "Pays for itself" sentence | **Taken as P2** | It uses numbers we already have |
| Scope wording: "losses from broken road connectivity" | **Taken**, reworded | We do not call it a "conservative lower bound": the figure rests on Assumed traffic |
| Engine and page built in parallel against a frozen results file | **Taken** (step 1) | It lets two developers work without waiting |
| One screen with a print view; real map with a map library | **Proposed to the teammate** (point G) | It concerns decision 010 and the sketches, which are the teammate's |
| Cancel the Tsarevo Sentinel-1 map; GHS-POP | **Taken** (points A, E) | Third review with the same advice |
| Lead with the % rise instead of euros | **Not taken** | Decision 008: the euro range is the key result. The % stays next to it |
| One primary user; companies as secondary | **Not taken; open question 2** | Decision 009, point 7, names both groups |
| One `docs/SPEC.md` instead of plan revision 4 | **Not taken as a file** | This plan is written to be read alone and holds the contract. One more document type would add to the problem it describes |
| Fewer hk-* gates during coding | **Not taken** | The team member's instruction of 28 Nov: apply them after each step |

## 8. Out of scope

- Hospital access; priority F; direct damage; other hazards; mobile cell data.
- Lost working time and stopped business (roadmap).
- Our own Sentinel-1 flood maps.
- A live server; text from a language model.
- Scheduling more than one crew.
- Any OSNMA claim.
- Code from `resilience-live` or `experiments/`.

## 9. Open questions (for the team)

1. Which case leads the demo and the pitch? (AI suggestion: Evros 2026 as the proof on real satellite data, Gabrovo for the local story, Tsarevo 2023 for the repair order.)
2. Users: keep "state institutions and private companies" (decision 009), or name one primary user for the pitch as the independent review proposes?
3. Decision 010 and point G: does the teammate confirm one screen, the print view and a map library?
4. Which developer takes the engine and which the data and the page? (To name before step 1.) Who compiles the Tsarevo closure list? Who takes the Galileo measurement, and with which phone app?
5. How many working hours does each developer have? (Not stated as a number. Sunday morning is available for finishing work.)
6. Sources for the value of time, the cost per km, the hours per trip that cannot be made, and the slow speed. (to verify)

## 10. Risk (`/hk-risk`)

Scores: 1 low, 3 high.

| Step | Unknowns | Dependencies | Size | Cost of failure | Sum |
|---|---|---|---|---|---|
| 1 Contract and mock | 1 | 1 | 1 | 3 | 6 |
| 2 Evros 2026 data (2a and 2b) | 2 | 2 | 3 | 2 | 9 |
| 3 Engine core | 2 | 1 | 3 | 3 | 9 |
| 4 Engine decisions | 2 | 1 | 3 | 2 | 8 |
| 5 Static page (5a and 5b) | 2 | 2 | 3 | 2 | 9 |
| 6 Tsarevo 2023 and Gabrovo | 3 | 3 | 3 | 1 | 10 |
| 7 Integration and submission | 2 | 3 | 3 | 3 | 11 |

- **Total:** 62 of 84. Planned work: 1,065 minutes (about 18 hours). The split of steps 2 and 5 did not change the total.
- **Share of the remaining time:** the team has not stated the hours as a number (open question 5). A team member said that Sunday morning is also available. With 2 developers × about 15 hours each (11 on Saturday until 23:00 and 4 on Sunday until 13:00, **Assumed**), the plan takes about 60 % of the developer time. Parts of steps 6 and 7 fall to non-developers.
- **No step is above 50 % of the time.** Every step except step 1 and step 2b is above 60 minutes. Step 6 has the most unknowns: its light version is the cut at 15:00.

| Risk | Early sign | Fallback |
|---|---|---|
| The engine is not correct by 15:00 | The worked example fails at 14:00 | Evros 2026 only, with the state comparisons of section 3; Tsarevo and Gabrovo light |
| Step 6 depends on people and on the field | Fewer than 3 sourced closures by 15:00; no phone shows the Galileo satellites in the fix | Use what is sourced; a clearly labelled simulated report for Gabrovo |
| Submission: Sunday's finishing work runs into the deadline; `main` is empty | Open fixes at Sunday 13:00 | No new features on Sunday; merge into `main` at 11:00; upload by 14:30 with what works |
