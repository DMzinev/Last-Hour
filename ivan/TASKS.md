# Ivan's tasks: the engine and the look

- Only Ivan and his assistant write in the folder `ivan/`. Everything may be read.
- What to build: `docs/SPEC.md`, section 3. The folders and the two agreements: section 4. How a slice gets built: section 8. Joint tasks and the cut order: `docs/TASKS.md`.
- Last update: 28 Nov 2026, after the document review.

## Now

- **Before the engine (T1b, T3, T4): the method question.** A mentor's feedback on 28 Nov says the gravity model has too few inputs here. `docs/spec/2026-11-28-method-basis-and-data.md`, section 8, proposes traffic per road from counts and a published random forest, with a go or no-go check. **Decided: decisions 019 and 020, and `docs/SPEC.md` version 6.** Q16 is answered: the forest is not used for euros (`docs/experiments/2026-11-28-forest-against-counts.md`).
- **Next task:** finish T3 (read the scenario folder, options, write the results file), then T4. T1b and T10 are done; T5d waits for Ivan's yes on the canvas.
- **First prompt:** `Read docs/SPEC.md and ivan/TASKS.md and continue with task T3.`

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
| I1 | T5d | Bring the design in step with `docs/SPEC.md` version 4, keeping the "Signpost" look: one screen and a print view in `docs/design/canvas/`, and a component in `docs/design/DESIGN.md`, section 7, for each of: the "check first" block and the field report with the Galileo position (S5, X7); the date slider and the banner (S6); label and source on a number (S7); the "For residents" view (S10); two depth classes of water and the six statuses (S3); the third headline number (C6); the two sentences of O3 and O6. Five labels (H1); the wording "detour cost" (H2) | S3, S5-S7, S10, S12, H1, H2, X7 | 45 | - | Every requirement of `docs/SPEC.md`, section 3.5, has a named component in section 7; the main sketch shows the worked example on one screen; Ivan says yes | judgement | redrawn as a dark dashboard on the real Evros map (decision 022; `docs/design/canvas-v2/Dashboard.dc.html`); seen in a browser; waits for Ivan's yes |
| I1 | T5c | The look of decision 022 (dark dashboard; white print view) as one stylesheet and a specimen page, lifted from the sketches in `docs/design/canvas/` | S12 | 30 | T5d | `ivan/design/specimen.html` shows every element of `docs/design/DESIGN.md`, section 7, with its class name, with the network off | polish | to do |
| I2 | T3 | Engine, part 1: status of sections, cost of one state in three parts | P1-P3, C1-C3, C7-C10 | 150 | T1c | The worked example and the automatic tests pass | judgement | in progress. Done 28 Nov: the status rule (`ivan/engine/status.py`) and the cost of one state (`ivan/engine/cost.py`), 19 tests pass (`python3 -m unittest ivan/tests/test_engine_core.py`). Left: read a scenario folder, apply options and their days, write the results file and compare it with the example |
| I2 | T4 | Engine, part 2: traffic per corridor (decision 019), ranges, options, "check first", the results file | C4-C6, C11, O1, O3-O6, H4 | 150 | T3; the Evros folder (T2a) | `ivan/results/evros-2026.json` exists. A person recomputes one corridor by hand from the results file (C10); the difference to the two earlier trials is written down (C11) | judgement | to do |
| I3 | T6e | Engine runs for Tsarevo and Gabrovo: one comparison each; our traffic on road I-5 against the report's range | O1, O2, C4 | 30 | T4; the two folders (T6b, T6c) | Two results files; the Gabrovo file says "Hypothetical scenario" | routine | to do |

- Slice I2 is size M: one plan for T3 and T4 (`docs/plan/2026-11-28-ivan-engine.md`) and one review after T4.
- Order: T5d and T5c first (Ivan, in chat on 28 Nov: the look first; Dimitar's page waits for it). T5d exists because the design was written before specification versions 2-4. Then T1b, then T1c with Dimitar, then T3 and T4.
- T3 and the first half of T4 need only the worked example in `contracts/`. Only the Evros run needs Dimitar's folder.

## Needs from the other

| What | For which task | From which of Dimitar's tasks |
|---|---|---|
| The example scenario folder `contracts/worked-example/` | T3 | T1a |
| `dimitar/scenarios/evros-2026/` for 19 Feb, with the two traffic counts | T4 | T2a |
| `dimitar/scenarios/tsarevo-2023/` and `dimitar/scenarios/gabrovo-hypothetical/` | T6e | T6b, T6c |

## Done

| When | Task | Result |
|---|---|---|
| - | - | Nothing yet |
