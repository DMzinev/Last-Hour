# Ivan's tasks: the engine and the look

- Only Ivan and his assistant write in the folder `ivan/`. Everything may be read.
- What to build: `docs/SPEC.md`, section 3. The folders and the two agreements: section 4. How a slice gets built: section 8. Joint tasks and the cut order: `docs/TASKS.md`.
- Last update: 28 Nov 2026, midnight, after the one review of Ivan's side and its fixes.

## Now

- **29 Nov, morning:** the remote `build` (Dimitar's 21 commits of 28-29 Nov) is merged into the local `build`;
  nothing is pushed. The review of both sides is `docs/reviews/2026-11-29-review-of-both-sides.md`: one grade A
  and three B wait for Ivan's ruling there; its section "Open, needs no ruling" is the list of what to fix next.
- **Open tasks, 29 Nov:** T18 is done (direction C of the canvas, built in `ivan/calc/`). T19 (the rest of the
  page) is done: built, tested, and looked at by eye in Chrome on the repacked data. Both are rows of the table.
- **Next task (as of 28 Nov, midnight):** nothing is open on this board that the assistant can do alone. What is left needs Ivan
  (below), Dimitar (his page and his test suite) or a person (the checks named in
  `docs/reviews/2026-11-28-ivan-side-review.md`, "Not checked").
- **First prompt:** `Read docs/SPEC.md and ivan/TASKS.md and continue with what Ivan decides from "Waiting on Ivan".`
- **Done on 28 Nov, late evening** (each is a row of the table below): T5c (stylesheet, specimen, typeface);
  the three things Dimitar found in the Evros results (decision 031); the one review of Ivan's side and its
  fixes (decisions 032, 033); O6 and the importance of a section (decision 034); the calculator's date choice
  and levels of verification (B5); the best order of repairs from an optional file (O2, decision 035); and, on 29 Nov, a ceiling for the repair cost of
  the flooded roads (C13, decision 036).
  **Nothing is pushed**: seventeen commits are local on `build`.

## Waiting on Ivan

- **A word to push.** `build` is seventeen commits ahead of the remote `build`; Dimitar's seven commits of 20:49 are
  merged in. `docs/presentation/` is local only and is not in any commit (Ivan, 28 Nov).
- **A read of decisions 031 to 036.** They were taken by the assistant on Ivan's instruction; their wording is
  the assistant's.
- **Finding 9 of the review: route by total cost or by time?** On Evros, 19 Feb, "Reopen the main road" costs
  more than "Wait" and ranks last, because the cost is measured on the fastest route (C3, a Must) and that
  route is longer in kilometres. Routing by total cost ends it and changes C3, C8, a test and all four
  results files. Until then the option's own sentence says why (decision 034).
- **Tell Dimitar** (the message is written in `docs/TASKS.md`): the results file is at `contract_version` 5;
  **eight files of his folder were changed by Ivan's side** and his test suite was not run here (no pytest).
- **A person looks at table 5.1 of the AECOM report** to confirm 4,379 vehicles a day on the pass (decision 032).
- **A yes on the look:** the dashboard sketch (decision 022, `docs/design/canvas-v2/Dashboard.dc.html`) and the
  specimen `ivan/design/specimen.html` (seen by the assistant in Chrome, not by Ivan).
- **T1c:** Ivan's yes to Dimitar's example folder and the field names he chose (`dimitar/TASKS.md`, "What T1a
  chose"). The engine reads every one of them today.
- **Dimitar's questions that only Ivan answers** (`dimitar/TASKS.md`, "Needs from the other"): the measured
  report on a footbridge (decision 028); the order of the demo (Evros first, or past, present, future); the
  grid or the tag for the number of people (D6); his switch "only where the answer changes the cost" (the
  file now holds `answer_changes_the_result`, so the page would compute nothing).
- **B8** (the supply-chain ripple): not built; "if time", and its data is not in the repository.
- **C13 is built as a ceiling** (decision 036, 29 Nov): Ivan's read of the method, and a person's look at the
  tables with the paper open. The page does not show it.

## Known state

- The proof of concept does not need to be fully verifiable: the checks of `docs/SPEC.md`, section 3.8, are goals,
  not gates. A figure that has not passed its check is shown as "preliminary" or "illustrative".
- Real Copernicus flood data for Evros (19 and 24 Feb) is on this machine in `../local-work/data/emsr868_del` and
  `emsr868_m2`, outside the repository. A one-off overlay found 529 m of road 51 under the observed water
  (`docs/experiments/2026-11-28-road-51-under-observed-water.md`). It is not in the engine yet.
- The engine needs only Python's standard library. `pytest`, `geopandas` and `networkx` are not installed, so
  `dimitar/tests` cannot run here. Tests: `python3 -m unittest ivan/tests/test_engine_core.py
  ivan/tests/test_engine_run.py ivan/tests/test_gravity.py ivan/tests/test_engine_repair.py` (122) and `node --test ivan/tests/business.test.js
  dimitar/web/tests/` (94). A full Evros run takes 75 to 90 seconds.
- The browser tool cannot open a `file://` address: the page and the calculator were seen through a local
  server only. Opened from disk with the network off (requirement S1) is still a person's check.
- Dimitar's board still names the files of an older agreement A. Only Dimitar writes in `dimitar/`.

## Folder

| Path | What goes there |
|---|---|
| `ivan/engine/` | The calculation and its settings file (every assumed value with its label and source) |
| `ivan/tests/` | The tests of the engine |
| `ivan/results/` | The results files that the engine writes |
| `ivan/design/` | The "Signpost" stylesheet, the typeface and the specimen page |

## Slices and tasks

Status: `to do`, `in progress`, `blocked`, `done`. Time boxes are from plan revision 4; those of T1b, T5c, T5d and T6e are the manager's (Assumed). "Effort" is the row of Ivan's own model table.

| Slice | # | Task | Serves | Minutes | Needs first | Done when | Effort | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | T1b | Write the example of the results file from the worked example: `contracts/worked-example.results.json`, with every block of `docs/SPEC.md`, section 4.4, and the toy values as `contracts/worked-example.settings.json` | X1, C7 | 30 | - | The file holds the three options (12,360 / 14,220 / 2,460 euros of detour cost; 500 / 1,500 / 3,000 trip-days with no route; 700 / 2,100 / 4,200 person-days cut off; 21,000 / 63,000 / 126,000 euros of output exposed at the toy value of 30 euros per person per day; decisions 019 and 020), and every number has a label | judgement | done 28 Nov; waits for Dimitar's yes in T1c |
| I4 | T10 | The business calculator: one function in `ivan/calc/business.js` and its tests in `ivan/tests/business.test.js` | B2, B4 | 30 | T1b | The automatic test of requirement B2 passes with the three options of the worked example | routine | done 28 Nov: 9 tests pass (`node --test ivan/tests/business.test.js`) |
| I4 | T11 | The business section: a form for a business's own figures and its result, as a page of its own until the main page exists (decision 023) | B1-B4 | 45 | T10, T3 | With the figures of requirement B2 the page shows its three results; an empty figure shows "not entered" | routine | done 28 Nov: `ivan/calc/business.html` and `business-page.js`. Tried in Chrome through a local server: 426 / 0, 0 / 1,000 and 246 / 4,000 euros. Not tried: opened from disk, and by Ivan. The levels of verification (B5) are task T14; the evidence file (B6) is cut |
| I1 | T5d | Bring the design in step with `docs/SPEC.md` version 4, keeping the "Signpost" look: one screen and a print view in `docs/design/canvas/`, and a component in `docs/design/DESIGN.md`, section 7, for each of: the "check first" block and the field report with the Galileo position (S5, X7); the date slider and the banner (S6); label and source on a number (S7); the "For residents" view (S10); two depth classes of water and the six statuses (S3); the third headline number (C6); the two sentences of O3 and O6. Five labels (H1); the wording "detour cost" (H2) | S3, S5-S7, S10, S12, H1, H2, X7 | 45 | - | Every requirement of `docs/SPEC.md`, section 3.5, has a named component in section 7; the main sketch shows the worked example on one screen; Ivan says yes | judgement | redrawn as a dark dashboard on the real Evros map (decision 022; `docs/design/canvas-v2/Dashboard.dc.html`); seen in a browser; waits for Ivan's yes |
| I1 | T5c | The look of decision 022 (dark dashboard; white print view) as one stylesheet and a specimen page, lifted from the sketches in `docs/design/canvas/` | S12 | 30 | T5d | `ivan/design/specimen.html` shows every element of `docs/design/DESIGN.md`, section 7, with its class name, with the network off | polish | done 28 Nov (`c95250c`): `ivan/design/signpost.css`, `specimen.html`, `fonts/SofiaSans-wght.ttf` with its licence (SIL OFL 1.1). All 46 classes of section 7 are in both files; no network resource. Seen in Chrome through a local server: the font loads, the print view is white. Not seen by Ivan. The page does not load it; its class names clash with `page.css` in places (`docs/backlog.md`) |
| I2 | T3 | Engine, part 1: status of sections, cost of one state in three parts | P1-P3, C1-C3, C7-C10 | 150 | T1c | The worked example and the automatic tests pass | judgement | done 28 Nov: `ivan/engine/status.py`, `cost.py` and `run.py`; 30 tests pass (`python3 -m unittest ivan/tests/test_engine_core.py ivan/tests/test_engine_run.py`). The command: `python3 -m ivan.engine.run <scenario folder> --settings <settings file>`. Not tried by a person yet |
| I2 | T4 | Engine, part 2: traffic per corridor (decision 019), ranges, options, "check first", the results file | C4-C6, C11, O1, O3-O6, H4 | 150 | T3; the Evros folder (T2a) | `ivan/results/evros-2026.json` exists. A person recomputes one corridor by hand from the results file (C10); the difference to the two earlier trials is written down (C11) | judgement | **done** 28 Nov (C11 in `docs/log/2026-11-28-session-log.md`) |
| I2 | T12 | Traffic on a road with no count from a gravity model, scaled to the counted road; its distance parameter with a range from a published source (decision 023) | C4 | 90 | T4; a real scenario folder; the source of the parameter; `docs/SPEC.md` changed first | The results file holds a modelled line apart from the counted one, labelled Modelled | judgement | done 28 Nov: `ivan/engine/gravity.py`; the three results files hold `gravity` and a `modelled` line per state and option (`traffic_label` Modelled); the ranking stays on the counted line. Checks: Evros count 4,954, model 4,087; Gabrovo I-5 study 1,788, model 993. Tsarevo now has modelled euros. 54 tests pass. Not tried by a person. Open: `docs/backlog.md`, four T12 lines |
| I3 | T6e | Engine runs for Tsarevo and Gabrovo: one comparison each; our traffic on road I-5 against the report's range | O1, O2, C4 | 30 | T4; the two folders (T6b, T6c) | Two results files; the Gabrovo file says "Hypothetical scenario" | routine | done 28 Nov: `ivan/results/tsarevo-2023.json` and `gabrovo-hypothetical.json` with `ivan/settings/bulgaria.settings.json`. Gabrovo: banner in the file; I-5 uses the report's 1,788 (1,788-2,215) vehicles a day; the Galileo report is accepted (X7). The six centre bridges cost 0 (off the route of I-5); the added option "Hemus boulevard (road I-5) closed" costs 109 euros a day (96-130), decision 029. Tsarevo: the engine now reads `records_on_some_dates` and `steps_start_from` (two bugs): 5 Sep has 480 people cut off (Sinemorets, Rezovo), as the folder's own check says; the options cut nobody off and have no euros (no traffic figure) |
| I2 | T13 | The three things Dimitar found in the Evros results: the order of "check first", the minutes on the main corridor, state names of 2,500 characters | O4, C6 | 45 | T4 | The order ranks; the headline minutes are those of the corridor that carries the cost; no name over 120 characters | judgement | done 28 Nov (`fb6f1e9`, decision 031): Evros reads 2.0 / 28.8 / 21.9 / 34.1 extra minutes; each entry holds `if_closed_minus_if_open` and `answer_changes_the_result` |
| I2 | T14 | The one review of slice I2 and of the rest of Ivan's side, and its fixes | P1, C2, O4, H1, B1-B5 | 120 | T13 | Every A and B finding is fixed with a test, or waits for Ivan with a reason | judgement | done 28 Nov: `docs/reviews/2026-11-28-ivan-side-review.md`. 13 findings confirmed, 12 fixed (`f911aec`, `9b55960`, `51cad1f`, `3037a41`; decisions 032, 033), 1 waits for Ivan (finding 9), 14 in `docs/backlog.md`. The calculator gained a date choice, counted roads only, a note for an invalid figure, and the levels of verification (B5); tried in Chrome on the worked example and Tsarevo |
| I2 | T15 | What an option avoids per day and its sentence (O6); what returns when a section alone is reopened, and its importance (S3) | O6, S3 | 60 | T14 | Both fields are in the results file and on the page, with no invented value | judgement | done 28 Nov (`b4b7de2`, decision 034). An independent check recomputed every option and every section: 0 mismatches. On Evros one section per date is "high" and most are "low" (road 51 is cut in several places at once). Three page tests of Dimitar's were changed |
| I2 | T16 | The best order of repairs by trying all orders, from an optional `repairs.json` (O2) | O2 | 60 | T15 | No hand-written order is cheaper than the best order (an automatic test) | judgement | done 28 Nov (`7b623e1`, decision 035). `repair_order` is `null` in all four results files (no folder holds repair days for more than one site) and the page does not read it: **nothing of O2 is on the screen** |
| I2 | T17 | A ceiling for the repair cost of the flooded roads, from the tables of van Ginkel et al. (2021) (C13) | C13 | 60 | T16; Q17 | One section recomputed by hand | judgement | done 29 Nov (decision 036): `ivan/engine/repair.py`, the block `road_repair`. Evros, at most: 2.65 / 4.25 / 2.68 / 3.01 million euros on the four dates (the low-flow curve: 1.06 / 1.82 / 1.36 / 1.20). Every value compared with the article's text by a second agent; sections of each road type recomputed by hand; 122 engine tests. The first build took the low-flow curve as the headline, which the check found is the bottom of the article's range, not a ceiling: corrected. **Not on the page** |
| I4 | T18 | The business page through Claude Design: two to four directions of the same screen on one canvas (each a full artboard with the page's real fields, labels and sample figures of the worked example, differing in structure and not only in colour), Ivan picks one, and the pick is built in `ivan/calc/business.html` in the "Signpost" look | B1-B5, S12 | 60 (Assumed) | T11; the layout of 29 Nov (three steps, the result in sight) as one of the directions | Ivan has named his pick in chat; the built page shows the three results of requirement B2 with the worked example's figures; a person who has not seen it reaches a result without help; `node --test ivan/tests/business.test.js` passes; seen in a browser by a person | polish | **done** 29 Nov: Ivan picked direction C of the canvas (one table, a row per action); it is built in `ivan/calc/` (`business.html`, `business.js`, `business-page.js`) |
| I1 | T19 | The rest of the page: it shows what the data work of 29 Nov added and passes one look by eye. (a) A what-if date says its premise in sight, for a river rise and for a flood of a published map alike; (b) water that is only the river in its channel is drawn apart from water on land, and a bridge over it says so; (c) the timeline holds every date of Gabrovo; (d) a field report shows what the Galileo satellites added, as the engine words it; (e) the new sources are credited on the page and explained under Help; (f) the texts left from the check of 29 Nov read plainly (the "plan followed" lines of "check first", two row names of the numbers table, the note under the Evros map, the calculator's footnote); (g) one walk through the four scenarios and the calculator in a browser, with a list of what is wrong and its fixes | S3, S5-S7, S10, S12, P4, X7, H1, H2 | 120 (Assumed) | The Gabrovo folder with its dates installed; the engine writing the Galileo sentence; a browser window that can be captured | Every point (a) to (g) is on the page and named in `dimitar/web/SCREEN.md`; the page and calculator tests pass; the walk of point (g) is written down with a screenshot per scenario; Ivan has looked | judgement | done 29 Nov: built, tested and looked at by eye in Chrome on the repacked data (commits `d284d1c`, `2e05a6e`, `dab8b72`) |

- Slice I2 is size M, with one review after T4. The plan file `docs/plan/2026-11-28-ivan-engine.md` was never
  written: T3 was built against the example results file, which states its behaviour.
- **Open for T4, found while building T3:**
  - With a real range the middle of the 1,000 repeats (`p50`) is not the product of the most likely inputs, and
    the low and high of the two cost parts do not add up to the low and high of the total. Requirements C1 and
    C10 hold only for the figure computed from the most likely inputs. T4 decides which one the file calls
    "most likely".
  - The importance of a section needs class limits (section 4.4). No source gives them, so the engine writes
    "not computed". A rank needs no limit.
  - "Check first" becomes a decision tree with no probability (decision 023): for each unclear section, what the
    best plan under one answer costs under the other. A break-even probability is not one number here, because
    the ranking puts vehicle-days with no route first. Worked by hand, not by the engine: if X2 is open, O3
    costs 10,470 euros and is still the best, so in the example the check changes the cost and not the choice.
  - A business in the main town is not in the place list of the business section: the results file has no row
    for the main town.
  - "The main corridor" of requirement C6 has no definition. The engine takes the corridor with the most traffic
    and says in the code that this is a convention.
- Order: T5d and T5c first (Ivan, in chat on 28 Nov: the look first; Dimitar's page waits for it). T5d exists because the design was written before specification versions 2-4. Then T1b, then T1c with Dimitar, then T3 and T4.
- T3 and the first half of T4 need only the worked example in `contracts/`. Only the Evros run needs Dimitar's folder.

## Needs from the other

| What | For which task | From which of Dimitar's tasks |
|---|---|---|
| `contracts/worked-example/` in the form of specification version 5 and later: `traffic.json` in place of `trips.json` and `counts.json` (a list of `id`, `from`, `to`, `vehicles_per_day` with `value`, `low`, `high`, then `vehicle_classes`, `year`, `month`, `kind`, `provider`, `label`, `source`), `sources.json`, and the region in `scenario.json`. Until then the engine's test adds the two files to a copy of the folder, and the command cannot run on the folder itself | T3, T1c | T1a |
| In `records.json`: the id of the date a record belongs to. `time` is free text, so the engine applies a record to every date and refuses two records for one section | T4 | T2b |
| `dimitar/scenarios/evros-2026/` for 19 Feb, with the two traffic counts | T4 | T2a |
| Evros `places.json` with no made-up population: grid or null (decision 024). Until then the engine refuses the folder | T4 | T2c |
| Evros `traffic.json`, the two ends of each corridor from the count's source | T4 | T2d |
| `dimitar/scenarios/tsarevo-2023/` and `dimitar/scenarios/gabrovo-hypothetical/` | T6e | T6b, T6c |

## Done

| When | Task | Result |
|---|---|---|
| - | - | Nothing yet |
