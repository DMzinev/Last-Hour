# Dimitar's tasks: the data and the page

- Only Dimitar and his assistant write in the folder `dimitar/`. Everything may be read.
- This first version was written in Ivan's working folder on 28 Nov 2026 (decision 017). **From now on the file is Dimitar's:** change anything in it.
- What to build: `docs/SPEC.md`, section 3. The folders and the two agreements: section 4. How a slice gets built, with the guide's commands for each step: section 8. Joint tasks and the cut order: `docs/TASKS.md`.
- Last update: 28 Nov 2026, 14:07 EET.

## Now

- **Question Q10** (`docs/SPEC.md`, section 6): Dimitar said in chat at 14:05 to work by the latest version of the specification. The seven points were not answered one by one. One reservation was raised at 14:00: three options to compare in Tsarevo and Gabrovo too, not one comparison (point 4 of Q10).
- **T1a is done** (14:07) and on `build` (commit `f914cac`, 14:10). **Next: T1c** with Ivan (he reads `contracts/worked-example/`; Dimitar reads `contracts/worked-example.results.json` when it exists). After that: T2a.
- **Branch:** from 15:18 Dimitar's work goes to **`build-dimitar`** (made from `build` at Dimitar's request) and is merged into `build` when a task is done and checked. T1a is already on `build`.
- **The plan of slice D1 is in execution since 15:18:** `docs/plan/2026-11-28-dimitar-evros-data.md`. Its section 5 holds six choices that Ivan must see; its section 9 the open questions.
- **Prompt for the next session:** `Read docs/SPEC.md and dimitar/TASKS.md and continue with task T1c.`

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
| 0 | T1a | Write the worked example as a scenario folder: `contracts/worked-example/`, with every file of `docs/SPEC.md`, section 4.3, the map file included. The network and the trips are in `docs/spec/2026-11-28-technical-proposal-refined.md`, section 6 | X1, D1 | 30 | Q10 | The folder holds towns A, B and C, the crossings X1 and X2, and the three trip flows; every value has a label | **done** 14:07: 9 files; 15 tests pass (`dimitar/tests/test_worked_example_folder.py`) |
| D1 | T2a | Evros 2026 scenario folder for 19 Feb: sections, bridges, water, people, the two traffic counts on road 51, the map file | D1-D3, D6-D8 | 80 | T1c | Our flooded kilometres are compared with the service's figures (1.6 / 4.6 / 0.5 km) and the difference is written down | **in progress** since 15:18. Plan: `docs/plan/2026-11-28-dimitar-evros-data.md`. Step 1 of 7 done (the check of a scenario folder, 15:19) |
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
| In `contracts/worked-example.settings.json`: a slow speed of 24 km/h. The example's "temporary bypass at half speed" is written as status `slow` on X1 (48 km/h halved); with 20 km/h the example's numbers do not come out | T1c | T1b |
| A yes or a change to the field names chosen in T1a (below) | T1c | T1c |
| A yes or no to one more field in `flood.json`: metres in water the satellite saw, next to metres in any water (plan of slice D1, section 5, choice 2). Rule P1 needs both | T2a, step 3 | T1c |
| The monthly figures of the two counting stations on road 51 for May to August 2016 (decision 018, point 7), or a word that the assistant should open the source | T2a, step 4 | - |

## What T1a chose where the specification names no field

Section 4.3 of the specification lists what each file holds, in words. T1a had to pick the exact names. Ivan reads them in T1c and may ask for a change before the freeze.

| File | Chosen form |
|---|---|
| `scenario.json` | `contract_version`, `id`, `name`, `kind`, `banner`, `country`, `dates` (a list of `id` and `label`), `main_town` (a place id), `sources`, `notes` |
| `network.json` | `junctions`: `id`, `lon`, `lat`. `pieces`: `id`, `from`, `to`, `length_m`, `speed_kmh`, `section`, `road_type`, `bridge`, `name`. A section is all pieces with the same `section` |
| `places.json` | A list: `id`, `name`, `junction`, `people` (empty when unknown), `label`, `source` |
| `flood.json` | `depth_limit_m`, and `rows`: `date`, `section`, `under_water_m`, `deep_m` (empty when no depth is known), `evidence`, `bridge_over_water` |
| `options.json` | A list: `id`, `name`, `steps`. A step: `name`, `set` (section id to `open`, `slow` or `closed`), `days`, `label`, `source` |
| `trips.json` | A list: `from` and `to` (place ids), `trips_per_day`, `label`, `source` |
| `records.json` | A list: `section`, `lat`, `lon`, `status`, `kind`, `source`, `time`, `position_error_m`, `interference`, `satellite_systems`, `galileo_satellites` |
| `counts.json` | A list; empty in the example. For T2a: `section`, `vehicles_per_day`, `by_class`, `year`, `month`, `label`, `source`, `use` (`fit`, `upper_limit` or `check_range`) |
| `map.json` | `sections` (section id to a line of `[lon, lat]` points), `water` (date id to `deep` and `shallow` areas), `places` (place id to `[lon, lat]`) |

Two choices worth a look:

- The example's country is `"EX"`: its money values are toy values from the example's own settings file, not those of a country.
- X2 is two pieces, a road and a bridge, and `flood.json` says the bridge lies over the water. By rule P1 that makes X2 `unclear`, shown as closed. So the example also has one "check first" crossing, as the worked example says.

## Done

| When | Task | Result |
|---|---|---|
| 28 Nov, 14:07 | T1a | `contracts/worked-example/` (9 files) and `dimitar/tests/test_worked_example_folder.py`. With the example's toy values the folder gives 30,360, 68,220 and 110,460 euros, split as in plan revision 4, section 4 |
