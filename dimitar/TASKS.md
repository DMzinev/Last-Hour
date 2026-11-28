# Dimitar's tasks: the data and the page

- Only Dimitar and his assistant write in the folder `dimitar/`. Everything may be read.
- This first version was written in Ivan's working folder on 28 Nov 2026 (decision 017). **From now on the file is Dimitar's:** change anything in it.
- What to build: `docs/SPEC.md`, section 3. The folders and the two agreements: section 4. How a slice gets built, with the guide's commands for each step: section 8. Joint tasks and the cut order: `docs/TASKS.md`.
- Last update: 28 Nov 2026, 16:36 EET.

## Now

- **State at 16:11.** The operating order is `dimitar/CLAUDE-SINGLE-SOURCE.md` (steps S0-S9). Nothing after commit `cb7cf14` is committed or pushed.
  - The Evros data (steps S2-S4) are written and under review: `dimitar/data/roads.py`, `people.py`, `water.py`, `build_scenario.py`, `dimitar/scenarios/evros-2026/`. Still to do before a commit: compare the report with the files.
  - **16:29, after the review of the Evros data by three readers** (folder rebuilt; 77 tests pass; the folder check gives no error and three warnings):
    - The seen-water field is named `observed_water_m`. `contract_version` of the Evros folder is 2 (two added fields in `flood.json`, two optional ones in `counts.json`).
    - `counts.json`: only station 32 (February 2016) is marked `fit`; station 33 is `check_range` with its range 4,954 to 5,889. Station 32 now stands on the bypass (trunk piece `1506375646-2416892860-0`, 1,475.8 m), not on a 119 m street in Soufli. **A person must confirm that place before Ivan fits to it.**
    - `deep_m` and the deep water of the map now also use the package's areas of depth classes: a metre is deep when the depth picture or a class of 0.50 m or more says so. On 24 and 27 Feb the two sources disagree (2.54 km and 1.12 km of road); the numbers are in `scenario.json`, block `checks`. **Which source is right is to verify by a person.**
    - Road types with no tagged speed in the area (living streets, three kinds of link roads) take the assumed speed of a similar type instead of 61.5 km/h (recipe, `roads.speed_like`). Our own choice (Assumed); **Dimitar said yes to it in chat at 16:57.**
    - Still open after the review, each needing a person: the three points for Ivan in "Needs from the other" below (how rule P1 reads a row with depth for a part; pieces addressed by id; the counts); the monthly counts of May to August 2016.
  - The page (step S5) is being built on our own example file: the model, the view state and its tests exist; the views, the stylesheet and `index.html` do not yet. Plan: `docs/plan/2026-11-28-dimitar-page.md`.
  - The demo runs as three pillars: past (Tsarevo 2023), present (Evros 2026), future (Gabrovo). `dimitar/scaling-plan.md` is the plan for growing after the hackathon (a proposal; Ivan has not seen it).
  - Tsarevo: the closure records read so far are in `dimitar/data/recipes/tsarevo-2023.closure-records.json`. A search for dated sources of each closure and repair is running. No duration is assumed.
  - Gabrovo: the measured position is in `dimitar/data/recipes/gabrovo-measurement.json`. The folder is built on Sunday morning, after Evros.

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
| D1 | T2a | Evros 2026 scenario folder for 19 Feb: sections, bridges, water, people, the two traffic counts on road 51, the map file | D1-D3, D6-D8 | 80 | T1c | Our flooded kilometres are compared with the service's figures (1.6 / 4.6 / 0.5 km) and the difference is written down | **built and checked** 16:36, waiting for Ivan's reading (T1c) and a person's look at one picture. 77 tests pass; ours 1.59 / 4.86 / 0.52 km. Review: `docs/reviews/2026-11-28-dimitar-evros-data.md`. The population grid (step 5 of the plan) is left for step S8 |
| D1 | T2b | Evros 2026 for 24 Feb, then 26 and 27 Feb | D3 | 40 | T2a | The bypass street is dry on 24 Feb | **built and checked** 16:36: all four dates are in the folder. On 24 Feb the bypass street has 0.0 m in water the satellite saw (92.9 m in modelled water). Open: which depth source is right on 24 and 27 Feb |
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
| A yes or no to two more fields in `flood.json` (the Evros folder has `contract_version` 2 because of them). `observed_water_m`: metres in water the satellite saw, next to metres in any water (plan of slice D1, section 5, choice 2); rule P1 needs both. `depth_known_m`: metres of the piece's water for which the depth is known | T2a, step 3 | T1c |
| **One sentence for rule P1, before T4.** In the Evros folder `deep_m` can be a number (also 0.0) although the depth of a part of the water is not known: 19 rows on 24 Feb and 15 on 27 Feb have `deep_m` below 20 m and 20 m or more of water without a known depth; 3 and 9 of them are neither a bridge nor model-only water, so P1 as written calls them `slow`, where it says `closed` when no depth is known. Proposal: the engine reads `under_water_m - depth_known_m >= 20` as "no depth is known" (closed). The other way: the data write `deep_m` as empty on such rows. The folder check lists the rows as a warning | T2b | T4 |
| **Address a piece by its id, never by its two junctions.** In the Evros network 27 pairs of junctions are joined by two pieces (54 pieces) and 4 pieces start and end at the same junction. The worked example has no such case, so a road graph keyed by the two junctions passes its tests and then loses one of two parallel roads (one pair has a dry road and a flooded one) | T2a | T3, T4 |
| **How the counts of Evros are marked.** Station 32 (2,137, February 2016) is the only count with `use: fit`: the level. Station 33 (4,954, December 2015) is `check_range` with `range_vehicles_per_day` 4,954 to 5,889: it has no February figure, so its ratio to station 32 is not the ratio of decision 018. The entries for the ratio (the same months at both stations, May to August 2016) are added when the monthly table is read. Two optional fields are new in `counts.json`: `use_note`, `range_vehicles_per_day` | T2a, step 4 | T4 |
| **A person confirms where station 32 stands.** The source says "Soufli bypass". The count is now on the nearest piece of road 51 of road type trunk at least 100 m long (`1506375646-2416892860-0`, 1,420 m from the centre of Soufli); the road number also lies on the street through the town | T2a, step 4 | T4 |
| **Which depth source is right on 24 and 27 Feb?** Each map package gives the depth as a picture and as areas of classes. On 19 and 26 Feb they agree on the roads. On 24 and 27 Feb the picture is below 0.3 m on 2.54 km and 1.12 km of road where the class is 0.50 m or more, and it has no value for much of the model-only water. The folder counts a metre as deep when either says so (to verify with the service's documents). In the package of 27 Feb the classes and the modelled water are those of 26 Feb | T2b | T4 |
| Requirement D3, the cause of the difference on local roads (+0.26 km): one piece that joins a tertiary and an unclassified stretch carries the type tertiary, so 0.34 km of flooded unclassified road is counted as local. By the type of each stretch the local figure is 4.52 km against the service's 4.6. Written in `scenario.json`, block `checks`. Ivan's acceptance is asked before T4 | T2a | T4 |
| The monthly figures of the two counting stations on road 51 for May to August 2016 (decision 018, point 7), or a word that the assistant should open the source | T2a, step 4 | - |
| **Three options in every scenario.** `options.json` of Evros, Tsarevo and Gabrovo each lists three options (Dimitar's reservation on question Q10, point 4). The engine should work out every option that the file lists, whatever their number, with no option named in its code | T6b, T6c | T6e |
| **Requirement D5 must change.** The European 100-year flood map has no water on any road of Gabrovo city; its nearest flooded road is about 20 km away, near Sevlievo (found on 28 Nov 2026 from the map file and our road data; Derived). Proposed wording: "Gabrovo: check the European flood hazard map and report what it has (Modelled). Where it has no water, draw none; the closures are a stated what-if, labelled Assumed. 'Hypothetical scenario' is shown on every view." It needs a decision record and a line in the change log of the specification | T6c | The specification |
| For Gabrovo, no new engine function: the what-if closures arrive in `records.json` as records of kind `simulated` with status closed; `flood.json` has no rows; the run must not stop on that. A report of kind `measured` may have an empty status (it then changes no status) | T6c | T6e |
| **The order of the demo changes (requirement X5, decision 013).** Dimitar, in chat, 28 Nov 2026, 15:58: the demo and the page run as three pillars in the order past, present, future: Tsarevo 2023 (after the flood: the order of repairs), Evros 2026 (during the flood: what one more day costs, what to check first), Gabrovo (before a flood: which bridge is worth most to keep passable). It needs Ivan's yes, a decision record and a line in the change log | The pitch; T5b | The specification |
| **No assumed repair times in Tsarevo.** Dimitar's rule: a duration goes into `options.json` only with a dated source; otherwise it is empty. The engine must show an option without days as "not computed" and must not stop | T6b | T6e |
| For the acceptance rule of field reports (requirement O5): how "the nearest other candidate crossing" is found, and that distance and the limit written into the field-reports block of the results file, so that the page shows the engine's numbers | T5b | T4 |

## What T1a chose where the specification names no field

Section 4.3 of the specification lists what each file holds, in words. T1a had to pick the exact names. Ivan reads them in T1c and may ask for a change before the freeze.

| File | Chosen form |
|---|---|
| `scenario.json` | `contract_version`, `id`, `name`, `kind`, `banner`, `country`, `dates` (a list of `id` and `label`), `main_town` (a place id), `sources`, `notes` |
| `network.json` | `junctions`: `id`, `lon`, `lat`. `pieces`: `id`, `from`, `to`, `length_m`, `speed_kmh`, `section`, `road_type`, `bridge`, `name`. A section is all pieces with the same `section` |
| `places.json` | A list: `id`, `name`, `junction`, `people` (empty when unknown), `label`, `source` |
| `flood.json` | `depth_limit_m`, and `rows`: `date`, `section`, `under_water_m`, `deep_m` (empty when no depth is known), `evidence`, `bridge_over_water`. Added in the Evros folder (version 2, waiting for Ivan's yes): `observed_water_m` (empty when the satellite image does not cover the piece), `depth_known_m`; and a block `fields` that explains each field |
| `options.json` | A list: `id`, `name`, `steps`. A step: `name`, `set` (section id to `open`, `slow` or `closed`), `days`, `label`, `source` |
| `trips.json` | A list: `from` and `to` (place ids), `trips_per_day`, `label`, `source` |
| `records.json` | A list: `section`, `lat`, `lon`, `status`, `kind`, `source`, `time`, `position_error_m`, `interference`, `satellite_systems`, `galileo_satellites` |
| `counts.json` | A list; empty in the example. For T2a: `section`, `vehicles_per_day`, `by_class`, `year`, `month`, `label`, `source`, `use` (`fit`, `upper_limit` or `check_range`). Added in the Evros folder: `station`, `where`, `placed`, `place_label`, and the optional `use_note` and `range_vehicles_per_day` (`[lowest, highest]`) |
| `map.json` | `sections` (section id to a line of `[lon, lat]` points), `water` (date id to `deep` and `shallow` areas), `places` (place id to `[lon, lat]`) |

Two choices worth a look:

- The example's country is `"EX"`: its money values are toy values from the example's own settings file, not those of a country.
- X2 is two pieces, a road and a bridge, and `flood.json` says the bridge lies over the water. By rule P1 that makes X2 `unclear`, shown as closed. So the example also has one "check first" crossing, as the worked example says.

## Done

| When | Task | Result |
|---|---|---|
| 28 Nov, 14:07 | T1a | `contracts/worked-example/` (9 files) and `dimitar/tests/test_worked_example_folder.py`. With the example's toy values the folder gives 30,360, 68,220 and 110,460 euros, split as in plan revision 4, section 4 |
