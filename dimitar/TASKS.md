# Dimitar's tasks: the data and the page

- Only Dimitar and his assistant write in the folder `dimitar/`. Everything may be read.
- This first version was written in Ivan's working folder on 28 Nov 2026 (decision 017). **From now on the file is Dimitar's:** change anything in it.
- What to build: `docs/SPEC.md`, section 3. The folders and the two agreements: section 4. How a slice gets built, with the guide's commands for each step: section 8. Joint tasks and the cut order: `docs/TASKS.md`.
- Last update: 28 Nov 2026, 13:15 EET.

## Now

- **Before anything else:** read decision 017 and answer question Q10 of `docs/SPEC.md`, section 6.
- **Next task:** T1a.
- **First prompt:** `Read docs/SPEC.md and dimitar/TASKS.md and continue with task T1a.`

## Folder

| Path | What goes there |
|---|---|
| `dimitar/data/` | The code that prepares the data |
| `dimitar/tests/` | The tests of that code |
| `dimitar/scenarios/` | One folder per scenario, in the form of `docs/SPEC.md`, section 4.3 |
| `dimitar/web/` | The page: `index.html`, `js/` (model, view state, views), `tests/`, `vendor/` (the map tool), `data/` (packed by the tool below) |
| `dimitar/publish.py` | Copies each results file and map file into `dimitar/web/data/` as a script file |

## Slices and tasks

Status: `to do`, `in progress`, `blocked`, `done`. Time boxes are from plan revision 4; those of T1a, T6b, T6c, T8 and T9 are the manager's (Assumed).

| Slice | # | Task | Serves | Minutes | Needs first | Done when | Status |
|---|---|---|---|---|---|---|---|
| 0 | T1a | Write the worked example as a scenario folder: `contracts/worked-example/`, with every file of `docs/SPEC.md`, section 4.3, the map file included. The network and the trips are in `docs/spec/2026-11-28-technical-proposal-refined.md`, section 6 | X1, D1 | 30 | Q10 | The folder holds towns A, B and C, the crossings X1 and X2, and the three trip flows; every value has a label | to do |
| D1 | T2a | Evros 2026 scenario folder for 19 Feb: sections, bridges, water, people, the two traffic counts on road 51, the map file | D1-D3, D6-D8 | 80 | T1c | Our flooded kilometres are compared with the service's figures (1.6 / 4.6 / 0.5 km) and the difference is written down | to do |
| D1 | T2b | Evros 2026 for 24 Feb, then 26 and 27 Feb | D3 | 40 | T2a | The bypass street is dry on 24 Feb | to do |
| D2 | T5a | The page on the example file, in three layers: model, view state with its tests, views for layout, map, headline, chart and table. **First ten minutes: check that the page and its data open from disk** | S1-S4, S7 | 120 | T1c; the stylesheet (T5c) | It opens with the network off; the view-state tests pass; one person outside the team passes the ten-second test | to do |
| D2 | T5b | The page on real results: scenario selector, date slider, "check first" block and button | S5, S6, S8 | 120 | T5a; the Evros results file (T4) | Looked at in a browser for each scenario that has a results file | to do |
| D3 | T6b | Tsarevo 2023: scenario folder, light, from the closure records | D4, D7 | 35 | T2a; the placed records (T6a) | The engine reads the folder without an error | to do |
| D3 | T6c | Gabrovo: scenario folder, light, with the measured position when it arrives (T6d) | D5, D7 | 35 | T2a | The engine reads the folder without an error | to do |
| D4 | T8 | The "For residents" view | S10 | 45 | T5b | Tried for two places: extra minutes, or "no route" | to do (Should) |
| D4 | T9 | Exports: the table for spreadsheets and the print view (Should); the closures file for navigation apps (If time) | S9, S11 | 30 | T5b | Each export is opened once | to do (Should / If time) |

- Slices D1 and D2 are size M: one plan each (`docs/plan/2026-11-28-dimitar-evros-data.md`, `docs/plan/2026-11-28-dimitar-page.md`) and one review each.
- Order: T1a, then T1c with Ivan, then T2a. T5a can start as soon as Ivan's stylesheet is in `ivan/design/`.
- T5a needs only the two examples in `contracts/`. Only T5b needs Ivan's results file.

## Needs from the other

| What | For which task | From which of Ivan's tasks |
|---|---|---|
| The example results file `contracts/worked-example.results.json` | T5a | T1b |
| The stylesheet and the specimen page in `ivan/design/` | T5a | T5c |
| `ivan/results/evros-2026.json` | T5b | T4 |
| The results files of Tsarevo and Gabrovo | T5b, T7a | T6e |

## Done

| When | Task | Result |
|---|---|---|
| - | - | Nothing yet |
