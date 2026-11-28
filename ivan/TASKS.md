# Ivan's tasks: the engine and the look

- Only Ivan and his assistant write in the folder `ivan/`. Everything may be read.
- What to build: `docs/SPEC.md`, section 3. The folders and the two agreements: section 4. How a slice gets built: section 8. Joint tasks and the cut order: `docs/TASKS.md`.
- Last update: 28 Nov 2026, after the document review.

## Now

- **Next task:** T5c (the stylesheet and specimen page), after Ivan's yes on T5d. T12 is done (see its row).
- **First prompt:** `Read docs/SPEC.md and ivan/TASKS.md and continue with task T5c.`
- **Done on 28 Nov:** T1b (the example results file), T10 (the business calculator), T3, T11 (the business
  section, a page of its own: open `ivan/calc/business.html` and choose `contracts/worked-example.results.json`).
  T5d is drawn and waits for Ivan's yes.

## Waiting on Ivan

- **Tell Dimitar the results file changed** (28 Nov, T12, `contract_version` 2): each state's and option's `modelled`
  line (null in "check first"), the block `gravity`; a state's `corridors` stay counted only. His page does not show
  the modelled line yet. Also **three files of his** (decision 029): the Hemus option in `dimitar/data/recipes/gabrovo-hypothetical.json` and `options.json`, and his test `test_gabrovo_folder.py` extended to it (not run here: no pytest). The notes of his `scenario.json` still say "six bridges".
- **Tell Dimitar that `build` is pushed** (28 Nov): the specification from version 4 on, decisions 018-023, the
  engine, the example results file and the business section. The remote also has a branch `build-dimitar` that
  nobody on this machine has read.
- **The Galileo report (T6d)** is read: `docs/experiments/2026-11-28-galileo-report-yantra-bridge.md` (a Yantra
  bridge in Gabrovo, 3.6 m, 5 Galileo satellites). Its `status` in the hypothetical scenario is for the team to decide.
- **A yes on the dashboard sketch** (decision 022): `docs/design/canvas-v2/Dashboard.dc.html`, also on the design
  canvas at https://claude.ai/code/artifact/aff0f40a-9ef9-44f9-8c1e-c520f747f294 (private to Ivan).
- **A read of decisions 019 to 022.** Their wording is the assistant's.
- **B8:** build the supply-chain ripple line, or leave it as a pitch sentence.

## Known state

- The proof of concept does not need to be fully verifiable: the checks of `docs/SPEC.md`, section 3.8, are goals,
  not gates. A figure that has not passed its check is shown as "preliminary" or "illustrative".
- Real Copernicus flood data for Evros (19 and 24 Feb) is on this machine in `../local-work/data/emsr868_del` and
  `emsr868_m2`, outside the repository. A one-off overlay found 529 m of road 51 under the observed water
  (`docs/experiments/2026-11-28-road-51-under-observed-water.md`). It is not in the engine yet.
- The engine core needs only Python's standard library. `pytest` and `networkx` are not installed; tests run with
  `python3 -m unittest ivan/tests/test_engine_core.py` and `node --test ivan/tests/business.test.js`.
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
| I4 | T11 | The business section: a form for a business's own figures and its result, as a page of its own until the main page exists (decision 023) | B1-B4 | 45 | T10, T3 | With the figures of requirement B2 the page shows its three results; an empty figure shows "not entered" | routine | done 28 Nov: `ivan/calc/business.html` and `business-page.js`. Tried in Chrome through a local server: 426 / 0, 0 / 1,000 and 246 / 4,000 euros. Not tried: opened from disk, and by Ivan. Not built: levels of verification (B5), the evidence file (B6) |
| I1 | T5d | Bring the design in step with `docs/SPEC.md` version 4, keeping the "Signpost" look: one screen and a print view in `docs/design/canvas/`, and a component in `docs/design/DESIGN.md`, section 7, for each of: the "check first" block and the field report with the Galileo position (S5, X7); the date slider and the banner (S6); label and source on a number (S7); the "For residents" view (S10); two depth classes of water and the six statuses (S3); the third headline number (C6); the two sentences of O3 and O6. Five labels (H1); the wording "detour cost" (H2) | S3, S5-S7, S10, S12, H1, H2, X7 | 45 | - | Every requirement of `docs/SPEC.md`, section 3.5, has a named component in section 7; the main sketch shows the worked example on one screen; Ivan says yes | judgement | redrawn as a dark dashboard on the real Evros map (decision 022; `docs/design/canvas-v2/Dashboard.dc.html`); seen in a browser; waits for Ivan's yes |
| I1 | T5c | The look of decision 022 (dark dashboard; white print view) as one stylesheet and a specimen page, lifted from the sketches in `docs/design/canvas/` | S12 | 30 | T5d | `ivan/design/specimen.html` shows every element of `docs/design/DESIGN.md`, section 7, with its class name, with the network off | polish | to do |
| I2 | T3 | Engine, part 1: status of sections, cost of one state in three parts | P1-P3, C1-C3, C7-C10 | 150 | T1c | The worked example and the automatic tests pass | judgement | done 28 Nov: `ivan/engine/status.py`, `cost.py` and `run.py`; 30 tests pass (`python3 -m unittest ivan/tests/test_engine_core.py ivan/tests/test_engine_run.py`). The command: `python3 -m ivan.engine.run <scenario folder> --settings <settings file>`. Not tried by a person yet |
| I2 | T4 | Engine, part 2: traffic per corridor (decision 019), ranges, options, "check first", the results file | C4-C6, C11, O1, O3-O6, H4 | 150 | T3; the Evros folder (T2a) | `ivan/results/evros-2026.json` exists. A person recomputes one corridor by hand from the results file (C10); the difference to the two earlier trials is written down (C11) | judgement | **done** 28 Nov (C11 in `docs/log/2026-11-28-session-log.md`) |
| I2 | T12 | Traffic on a road with no count from a gravity model, scaled to the counted road; its distance parameter with a range from a published source (decision 023) | C4 | 90 | T4; a real scenario folder; the source of the parameter; `docs/SPEC.md` changed first | The results file holds a modelled line apart from the counted one, labelled Modelled | judgement | done 28 Nov: `ivan/engine/gravity.py`; the three results files hold `gravity` and a `modelled` line per state and option (`traffic_label` Modelled); the ranking stays on the counted line. Checks: Evros count 4,954, model 4,087; Gabrovo I-5 study 1,788, model 993. Tsarevo now has modelled euros. 54 tests pass. Not tried by a person. Open: `docs/backlog.md`, four T12 lines |
| I3 | T6e | Engine runs for Tsarevo and Gabrovo: one comparison each; our traffic on road I-5 against the report's range | O1, O2, C4 | 30 | T4; the two folders (T6b, T6c) | Two results files; the Gabrovo file says "Hypothetical scenario" | routine | done 28 Nov: `ivan/results/tsarevo-2023.json` and `gabrovo-hypothetical.json` with `ivan/settings/bulgaria.settings.json`. Gabrovo: banner in the file; I-5 uses the report's 1,788 (1,788-2,215) vehicles a day; the Galileo report is accepted (X7). The six centre bridges cost 0 (off the route of I-5); the added option "Hemus boulevard (road I-5) closed" costs 109 euros a day (96-130), decision 029. Tsarevo: the engine now reads `records_on_some_dates` and `steps_start_from` (two bugs): 5 Sep has 480 people cut off (Sinemorets, Rezovo), as the folder's own check says; the options cut nobody off and have no euros (no traffic figure) |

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
