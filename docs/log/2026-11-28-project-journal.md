# Project journal: "The Next Hour", 11 Aug - 28 Nov 2026

A chronological record of the project: which files existed at each stage, what they decided or changed, the
reasoning, and the results. It covers the team's two documents of August, the earlier prototype, the plan and
decisions in this repository, and the review session of 27-28 Nov.

**How it was compiled.** By an AI assistant on 28 Nov 2026, at the request of a team member, from the files
themselves. Where only part of a source was read, the entry says so. People are named by role only. Test
numbers in stage 4 are **preliminary** and must be reproduced by the team's own code.

## Stage 1. 11 Aug 2026: the idea on paper

**Files** (Bulgarian, kept locally, not in this repository): `tehnichesko-reshenie.docx` (technical solution),
`prezentacia.docx` (presentation plan).

**What they set out:**

- The subject: indirect losses from broken road connectivity after a flood, meaning losses outside the flooded
  area. Direct damage is out of scope.
- The question: "What do we lose if this road stays cut another 24 hours, and how does that change if we act
  here first?"
- Three indicators: B (generalised travel cost), C (access to life-critical services, never converted to
  money), A (NACH, topological).
- A priority formula with adjustable weights, the "cost of delay" over time, a comparison of 2-3 recovery
  options, rules against double counting, ranges by Monte Carlo, and confidence labels.
- Three build variants: a notebook with a map, an interactive app, a web service.
- A pitch plan for about 5 minutes and 9 slides.

**Decisions in them (scope):** flood only; road network only; one case chosen in advance; two or three options,
no multi-crew optimisation; hospital access as a separate indicator and a hard constraint.

**Reasoning:** methods for indirect losses already exist (World Bank approaches, FEMA Hazus). The claimed
added value is the combination: input built quickly from European space data, explainable ranges, comparison
of options, and hospital access kept separate from money.

**Left open:** no validation case chosen; no traffic data (a proxy by population or road class, labelled as an
assumption); pitch length not confirmed; "which missing information should we check first?" rated 2 of 5 for
feasibility and left for the roadmap.

**Result:** the baseline for everything later. The documents also state what is not promised: no instant
assessment and no claim of world novelty.

## Stage 2. 5-25 Nov 2026: the first prototype (`resilience-live`)

**Files:** the public repository `DMzinev/resilience-live` (MIT), 127 commits. Read for this journal: commit
subjects and dates, and parts of `docs/cost-model.md`, `docs/proposal-assessment.md` and
`docs/gabrovo-nach-repair.md`. The code itself was not read.

| Date | Commits | What changed (from commit subjects) |
|---|---|---|
| 5 Nov | 1 | First version: a real-time API and an operator console |
| 18 Nov | 11 | Cost engine (C1-C6), scenarios with a backtest, Monte Carlo, MIT licence; the Gabrovo extension (NACH, repair order, hybrid score F, JRC 100-year flood scenario) |
| 19 Nov | 10 | Interface aligned with "The Next Hour": cost of delay, options A / B / temporary, weight sliders |
| 20-21 Nov | 51 | Hardening and fixes; the project's own assessment withdraws its score and corrects the A/B recommendation; clean-up |
| 22-24 Nov | 54 | A "why this number" breakdown, switching values, regret, labels for observed / derived / assumed closures, a correction that default traffic by road class understated the cost, value of information, interface work |
| 25 Nov | - | Branch `howto-hackathon`: the team's working guide and command sheets |

**Reasoning recorded in its documents:**

- Trips come from a gravity model with exponential decay; the decay parameter (0.05 per minute, band
  0.02-0.10) is labelled an assumption, not calibrated.
- Unknown traffic gives no euro value instead of an invented one.
- Every closure carries a label for its evidence.

**Results recorded there:** the modelled Gabrovo scenario closes 382 edges, merged into 187 repair sections
(83.1 km). Its note says that only a small share of people is affected in hospital access. The assessment
score was withdrawn by its own authors.

**What it changed:** ideas that were "roadmap" in August (what to check first, switching values, regret) had
been built once. The code was not carried over (decision 001).

## Stage 3. 27 Nov 2026, evening: the hackathon starts; decisions and the plan

**Files:** this repository, branch `prototype`: `docs/decisions/001` to `007`, `docs/plan/2026-11-27-approved-plan.md`,
`docs/reviews/2026-11-27-cassinihackathons-review.md`, `docs/log/2026-11-27-session-log.md`, `howto/`.

| When | What happened | Reasoning | Result |
|---|---|---|---|
| 21:18 | Repository `DMzinev/Last-Hour` created: private, MIT, one commit on `main`; branch `prototype` | A new repository for hackathon work | Decision 007 |
| evening | **001: new code only** | A "fresh code" rule in the organiser guide; ownership; confusion with the old code in the working folder | The prototype is not used; formulas are implemented again |
| evening | **002: a real past event only** | The team wanted an event that happened. Options: Gabrovo (modelled), Tsarevo 2023 (no flood map), Evros 2026 (maps available), Romania 2024 | Evros, CEMS EMSR868; plan revision 2 |
| evening | Review of the organisers' code archive, against revision 2 | To see what earlier teams built and what is realistic | No precedent and no reusable code; five proposed changes |
| evening | **004: traffic by a gravity proxy only** | No open traffic counts were found for the study areas; hospital access leads and does not depend on traffic | Money is always a range labelled Assumed |
| evening | **005: no mobile cell data** | Keep the scope | Nothing to build |
| evening | **003: three scenarios, each with the full loop** (replaces part of 002) | One story: a past event in Bulgaria, a recent one across the border, a "what if" for the host city | Evros (real), Tsarevo (real), Gabrovo (hypothetical); cut rule at Saturday 15:00 |
| evening | **006: plan changes after the archive review** | Each accepted change saves time or adds a visible strength | NACH moves to "if time"; README task; CDSE example as a template. Compute limits rejected |
| evening | **007: repository visibility** | Private work during the weekend, public for the jury | Public on Sunday before the upload |
| 23:33 | Plan revision 3, decisions, log, review and `howto/` committed (`be925ec`) | - | Revision 3 states that its detailed text was not yet reviewed by the team |

The decisions are listed in the order of the session log, not by number.

**The plan, revision 3, in short:** one closed loop (the satellite flags, the app says what to check first, a
crew confirms with a Galileo-tagged report, the decision screen compares 2-4 options), shown on three
scenarios; four tracks for four people; demo frozen on Saturday at 23:00; upload on Sunday at 15:00-15:30.

## Stage 4. 27 Nov 23:35 - 28 Nov 01:25: external review, research and tests

**Files:** `docs/reviews/2026-11-27-plan-review-and-model-proposal.md` (commit `059f71a`, addendum `ca7a7af`),
this journal. A plain-language summary in Bulgarian is kept as a .docx outside the repository.

| № | What happened | Why | Result |
|---|---|---|---|
| 1 | The plan and the decisions were read and their facts checked (PyPI, CEMS API) | Asked for errors, gaps and omissions | Versions and data claims hold; 5 critical and 10 significant findings |
| 2 | Team size clarified: 4 members, 2 developers | The plan assumes 4 people on 4 tracks, 3 of them coding | Code work fits with no reserve; one code track has no owner |
| 3 | A model and app proposal | Requested as a target design | "One engine, three modes"; no weights; drop F and NACH; "check first" as regret; a static page |
| 4 | The 19 Feb EMSR868 package was opened | To know the main input | Three layers: observed water, modelled water, modelled depth |
| 5 | The Rules of Contest and the official pages were read | To see what can win | Deadline 15:00; three criteria; Challenge 2 text; no "fresh code" rule in the Rules |
| 6 | GFM, GHS-POP and Eurostat were checked | To find usable data | All usable. GFM shows zero flooded pixels at Tsarevo on 9 Sep 2023 |
| 7 | Access test for Evros | Nobody had checked whether the event affects hospital access | GFM: no effect. CEMS: nobody cut off, 16 settlements delayed on 19 Feb |
| 8 | Gravity model and Monte Carlo | Asked whether these calculations should be applied | About EUR 11,650 per day (6,430-20,030); relative rise 8.8-11% |
| 9 | The closures behind the delay were traced | EO51 alone explained only 1.2% of the cost | Two roads together cause it: EO51 and a 157 m secondary street |
| 10 | The lead scenario was questioned by the team member | The tests followed the plan's order without asking | Recorded as an open question |

**Corrections made during this stage:** "2 people" became "4 members, 2 developers"; "use GFM as the main
input" was withdrawn; area figures counted in a rectangle were replaced by figures inside the AOI polygon;
"one section of EO51 decides the loss" became "two roads together".

## How the main ideas moved over time

| Topic | August | First prototype | Plan, revision 3 | After the review |
|---|---|---|---|---|
| Case | One, not chosen | Burgas region and a modelled Gabrovo | Three scenarios | Lead case open; only Evros tested |
| Traffic | Proxy by population or road class | Gravity model; unknown traffic gives no euros | Gravity proxy only | Keep it; lead with a relative index, euros as a range |
| Priority score F | A formula with weights | Built ("hybrid F") | Kept, with B and C | Proposed to drop: losses do not add up per section |
| NACH | One of three indicators | Built | "If time" | Proposed to drop |
| "Check first" | Roadmap, feasibility 2 of 5 | Built as value of information and regret | The headline innovation | A real case found south of Didymoteicho |
| Uncertainty | Monte Carlo ranges | Monte Carlo and sensitivity | Triangular ranges | Same draws for all options; two kinds kept apart |
| App | Three variants | Web app with an operator console | Notebook first | Static page over precomputed results |
| Flood input | CEMS products preferred | CEMS and JRC layers | CEMS; own Sentinel-1 maps optional | CEMS observed and modelled layers; GFM supplementary |
| Deadline | "By 15:00" | - | Upload 15:00-15:30 | 15:00 confirmed by the Rules |
| Earlier code | A working skeleton planned before the event | 127 commits | Not used (decision 001) | The Rules of Contest contain no such rule |
| Pitch | About 5 minutes, 9 slides | - | Step 4 | 3 minutes, 7 blocks |

## Results so far

- **Verified:** the data for Evros exist and can be processed; the contest deadline and criteria; the
  population and economic data sources.
- **Preliminary (Evros, 19 Feb 2026):** no settlement cut off; 16 settlements with a longer route to the
  hospital (5,658 people by OSM tags); Soufli from 20.5 to 46 minutes; detour cost about EUR 11,650 per day,
  range 6,430-20,030; total travel cost in the network up by 8.8-11%.
- **Not done:** no project code; nothing tested for Tsarevo or Gabrovo; nothing confirmed in the field.

## Open questions

1. Which case leads the demo and the pitch: Gabrovo, Tsarevo or Evros?
2. Where does the "fresh code" rule come from, and does it apply to the 12th edition?
3. Pitch and submission language.
4. Sources for the value of time and the cost per km.
5. Do the local agenda times differ from the 15:00 in the Rules?
6. Has the team reviewed the detailed text of plan revision 3?

## Stage 5. 28 Nov, 01:30 - 03:00: the screen and its design system

**Meanwhile in the repository:** the team recorded decisions 008 and 009, the refined technical proposal, the
interface concept and an A/B experiment. Decision 009 takes hospital access out of the demo and fixes the
screen: the map for the picture, charts and tables for the numbers, by cost type.

**Files:** `docs/design/DESIGN.md`, `docs/design/canvas/`, `docs/decisions/010-interface-design-system.md`
(proposed), `docs/stack.md` (started).

| № | What happened | Why | Result |
|---|---|---|---|
| 1 | Three layouts of one screen were sketched on a design canvas | To choose a look before any UI code | Map first, a brief, decision cards |
| 2 | The sketches were redrawn as templates over one data object | The page should hold no logic and only show a results file | Numbers left the markup; missing values show as "not computed" |
| 3 | The team member judged the sketches generic and machine-made | Default typeface, identical rounded cards, capital labels, equal big numbers | Rules against that look were read from three open skills and two local ones |
| 4 | A sketch built around a hospital road sign was made, then dropped | Decision 009 arrived: no hospital access in the demo | Its visual language was kept, its content was not |
| 5 | The three screens were redrawn on the interface concept, with the worked example | The concept asks to test the design with those numbers | Screens A, B and C, and a specimen of the system |
| 6 | The "Signpost" design system was written down | The team member asked for a system tied to the hackathon, the theme and the idea | `docs/design/DESIGN.md`; decision 010 proposed |

**Checks:** the three chart colours passed a palette check; a static design linter found no issues.
**Not checked:** nobody has yet looked at how the screens render.

**Log line (28 Nov, about 03:00).** Step: interface sketches and design system. Done: three screens and a
specimen as sketches, the design system document, a proposed decision, the stack register started. Remaining:
a person looks at the sketches; the team accepts or changes decision 010; the real page is built from screen A
once `results/<scenario>.json` exists.

**A working note.** Until this stage the review session followed the project's agent guide but not the team
guide in `howto/` step by step: no decision records for its own choices, no stack register, no log lines.
From this stage on it does.

**Gaps closed against the guide (28 Nov, about 02:40):**

- `.gitignore` added, before any code or keys arrive (secrets, local databases, environments, caches).
- `docs/stack.md` extended with the two data sources the review tests used (OpenStreetMap, Copernicus EMS).
- The review file's addendum now says which of its parts decisions 008 and 009 supersede.

**Still missing, for a person to do:** `README.md`; `docs/plan/00-goal.md` (the goal in 3-5 sentences, written
by a person); owners and licences in `docs/stack.md`; plan revision 4 with the 15:00 deadline.

## Stage 6. 28 Nov, 12:55 - 13:15: specification versions 2 and 3

- Ivan's instruction in chat: spec-driven work, the jobs split by name, three parts (data, engine, presentation).
- `docs/SPEC.md` version 2 brings in the final idea (decisions 014-016) and adds section 4: parts, owners, the
  two agreements and the three-layer page. `docs/TASKS.md` follows it. Decision 017 records the roles and the
  structure. Nothing is checked by running: no code exists yet.
- Version 3, after a second instruction: the branch `build` with the work folders `ivan/` and `dimitar/`, a
  task board in each, the examples of the agreements in `contracts/`, and section 8 of the specification
  (slices, plans, one review, the guide's commands for each step, the first prompts).
- Remaining: Dimitar's yes (question Q10), then tasks T1a and T1b.
- 13:31, one document review: `docs/reviews/2026-11-28-spec-stack-decisions.md`. One A and thirteen B findings.
  Fixed in `docs/SPEC.md` version 4, the final idea, status lines on ten decisions and decision 018. Remaining:
  Ivan reads decision 018 (points 10-12); Q10 (Dimitar).
- Task T5d: the design brought in step with specification version 4. One screen and a print view drawn in
  `docs/design/canvas-v2/`; `docs/design/DESIGN.md`, section 7, names a component and a class for every screen
  requirement. Not checked: how the artboards render. Q10 answered by Ivan on Dimitar's behalf.
- A mentor's feedback on the method, twice. Research brief: `docs/spec/2026-11-28-method-basis-and-data.md`.
  Decision 019 and `docs/SPEC.md` version 5: traffic per road times its detour, no trip estimate between
  places; verifiable at five points (section 3.8). Open: Q16, the published forest against our counts.
- The forest was checked against our counts and is not used for euros
  (`docs/experiments/2026-11-28-forest-against-counts.md`). Decision 020 and `docs/SPEC.md` version 6: three
  computed parts (detour cost; output exposed in places cut off, from Eurostat; road repair cost if time) and
  two named gaps; the architecture choices in one table; what is new for the pitch.
- Task T1b done: `contracts/worked-example.results.json` and `contracts/worked-example.settings.json`, with every
  block of agreement B. Check: the parts add up to requirement C7 (12,360 / 14,220 / 2,460 euros; order O3, O1,
  O2). Not checked: Dimitar has not read it (T1c). Remaining for Ivan: T3.
- Decision 021 and `docs/SPEC.md` version 7: a business enters its own figures. Task T10 done: the calculator
  `ivan/calc/business.js`, nine tests pass. The original idea of 11 Aug was compared with the day's evidence in
  `docs/spec/2026-11-28-verifiable-indirect-cost-system.md`, with four diagrams; requirements B5-B7 follow from it.
- `docs/SPEC.md` version 8 and the idea document version 9: a proof of concept. The canvas and `DESIGN.md` redrawn
  for three readers and the business calculator. Engine started (task T3): the status rule and the cost of one
  state, with Python's standard library only; 19 tests pass. Left in T3: reading a scenario folder, options,
  the results file.
- Decision 022: the screen is a dark dashboard with the real map first. Sketch on the real Evros roads from
  OpenStreetMap, with a timeline, pointing, option marks, zoom and drag; looked at in a browser. The
  real flood extent of 19 and 24 Feb was then added from the two downloaded Copernicus products; our overlay finds
  529 m of road 51 under it. Section 3.8 of the specification: the checks are goals, not gates, for the proof of
  concept.
- Task T3 done: `ivan/engine/run.py` reads a scenario folder and writes a results file in one command. On the
  worked example it gives every number of the hand-typed example (12,360 / 14,220 / 2,460 euros; order O3, O1,
  O2); 32 tests pass. Not checked: no person has run it by hand; the example folder is still in the form of
  specification version 4, so the test adds `traffic.json` and `sources.json` to a copy of it. Remaining: T4.
- At Ivan's word the hand-typed `contracts/worked-example.results.json` was replaced by the engine's output: eight
  states, the date `day-0`, the six statuses. The engine's tests now compare with it exactly (30 pass); the
  calculator's tests still pass (9). Not checked: Dimitar has not read the new file (T1c).
- 17:15. Decision 023: each method on the link where it has data (Monte Carlo built; gravity for roads with no
  count and a decision tree for "check first" to build; linear programming and learned models on the roadmap).
  Task T11 done: the business section `ivan/calc/business.html`. Check: in Chrome through a local server it
  gives the three results of requirement B2. Not checked: opened from disk; tried by a person.
