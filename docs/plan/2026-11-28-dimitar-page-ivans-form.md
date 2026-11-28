# Plan: the page reads Ivan's results form (slice D2, revision)

- Written: 28 Nov 2026, 17:58 EET, by Dimitar's assistant. It revises `docs/plan/2026-11-28-dimitar-page.md`, which was written before the example of agreement B existed.
- Goal in one sentence: `contracts/worked-example.results.json` (the engine's own output) goes in, and the page shows it right, in the look of decision 022, with nothing computed by the page.
- Why now: Dimitar, in chat at 17:44: "continue with working with the task that Ivan gave us and don't work on the own solution." The page was built on an earlier results form (`dimitar/web/fixtures/worked-example.results.json`) and on the method that decision 019 replaced.
- Approval: Dimitar's instruction above orders the work; this file was not separately approved with "одобрявам". It holds no code.
- "vs" below is `dimitar/web/js/viewstate.js`. Line numbers are as read at 17:45 and may have drifted.

## 1. State of the page before this plan

- An earlier session stopped its fixing step at 17:51 in the middle. 43 of 47 page tests pass. Three fail because sentences and the order of scenarios were changed in vs and the tests were not; one fails because the packed data are older than the Tsarevo folder (`python -X utf8 dimitar/publish.py --fixtures` repacks). The review findings of that step are in `handoff/2026-11-28-note-1747-tsarevo-build.md`, section 4 (local only).
- `ivan/results/` and `ivan/design/` do not exist. `dimitar/web/data/data.js` is packed in `--fixtures` mode.
- `dimitar/results/*.json` (written by the stopped own calculation) are in the earlier form. They are never packed.
- Stories (the three pillars) are packed only in `--fixtures` mode, and no real `map.json` has a `story` block yet.

## 2. Field by field: the earlier form against Ivan's

| Earlier field | In `contracts/worked-example.results.json` | What the page does |
|---|---|---|
| `fixture`, `fixture_note` | not in the engine's file | Still read for test data and folders; the notice is off for a real file |
| `scenario.name`, `kind`, `banner`, `dates[].id`, `label`, `main_town` | the same | Stays |
| - | `scenario.dates[].state` | New: the only way to find the state of a date |
| `scenario.sources[]` with `what`, `label`, `source` | top-level `sources[]`: `provider`, `address`, `licence`, `downloaded`, `checksum` | Changed: a row has no label and no `what` |
| `scenario.notes` | gone | The `note` of each input replaces it |
| `inputs` as a list with `name`, `unit` | `inputs` as a dict by id, with `low`, `likely`, `high`, `label`, `source`, `note` | The name and the unit are the page's own words, by id (six ids) |
| `fit.*` | gone | `traffic[]`: `corridor`, `from`, `to`, `vehicles_per_day{value, low, high}`, `kind`, `provider`, `year`, `month` |
| top-level `sections[date]` | `states[].sections[]` of the state on show | Moved. `depth_class` and `importance` are empty for now |
| `shown_as` | gone | Fixed words "shown as closed" for an unclear section |
| `states[].step`, `case` | gone | A state is found by its id; its `name` is shown |
| `lost_time_eur`, `extra_km_eur` on a state | `states[].totals.lost_time_eur`, `extra_km_eur` | Moved under `totals` |
| `total_eur` on a state | `totals.detour_cost_eur_per_day` | Renamed |
| `unmade_trips_eur`, `unmade_trips_per_day` | gone | Counts beside the cost, never added in: `totals.vehicles_per_day_with_no_route`, `people_cut_off`, `output_exposed_eur_per_day` with `output_exposed_note` |
| `travel_cost_rise_pct` | gone | The third headline number is `totals.extra_minutes_main_corridor` |
| top-level `places[date]` | `states[].places[]`: `id`, `name`, `route`, `extra_minutes_to_main_town`, `people` | Moved |
| `options[date]` | `options`: one list, or empty ("not computed") | Changed |
| `actions` as texts | `steps[]`: `name`, `state`, `days` | Changed |
| `days{value}`, `basis` | `days`, a plain number | `basis` is gone |
| `total_eur` on an option | `detour_cost_eur` | Renamed |
| `rank` | the same | New meaning: fewer vehicle-days with no route first, then lower detour cost |
| `cheaper_than[]` | `ranks_ahead_of_share_pct` {other id: per cent} | The page writes the sentence around the engine's number |
| `pays_for_itself` | `pays_for_itself_sentence` (empty for now) | Renamed |
| - | `vehicle_days_with_no_route`, `person_days_cut_off`, `output_exposed_eur` on an option | New, must be shown |
| `check_first[date]` with `name`, `sections` | a list; each entry has `date`, `section` | The name comes from the section row of the state |
| `loss_if_wrong_eur` | `loss_if_wrong` (empty for now) | Renamed |
| `if_open.state` / `if_closed.state` as objects | a state id, plus a copy of its `totals` | Changed |
| `field_reports` | empty for now | "not computed" |
| `p10`, `p50`, `p90`, `label`, `source` on each figure | the same three numbers; `label` and `source` sit on the parent object | Every figure takes the label and source of its parent |
| The map file, the story, the folder-only view, records, `options.json`, `counts.json` | unchanged | Stays |

## 3. Tasks

Each task leaves the page tests green and the page opening from disk with no error in the browser's log.

| # | Task | Files | Done when |
|---|---|---|---|
| 1 | The view state and its tests move to Ivan's form together (the change cannot be split). `--fixtures` packs `contracts/worked-example.results.json`; the earlier example file and the Evros-shaped test file with its maker are deleted | `dimitar/web/js/viewstate.js`, `dimitar/web/tests/viewstate.test.js`, `dimitar/publish.py`, `dimitar/web/fixtures/` | The tests of section 4 pass; no test reads the earlier form |
| 2 | The views draw the new shape: two cost parts, the three counts beside them, the option rows ranked by the engine | `dimitar/web/js/views/options.js`, `headline.js`, `checkfirst.js`, `sources.js`, `table.js`; `dimitar/web/css/page.css`; `dimitar/web/SCREEN.md` | The worked example is on the screen from disk; a person reads O3, O1, O2 in that order |
| 3 | The dark look of decision 022: dark panels, the map first, a white print view. Colours only through the ten tokens at the top of `page.css` | `dimitar/web/css/page.css`, a few lines in `views/map.js` | Compared with `docs/design/canvas-v2/Dashboard.dc.html`; printed view is white |
| 4 | A link to the business section `ivan/calc/business.html` (it opens from disk; the person chooses the results file) | `dimitar/web/index.html` or one view | The link opens the calculator from disk |
| 5 | `publish.py` keeps a real results file small: only the states that a date, an option step or a "check first" answer names; for a state named only by "check first", only the rows that differ from the date's own state; a warning above 5 MB | `dimitar/publish.py`, about six lines in vs, one test | A slimmed copy gives the same screen as the full file |

## 4. Tests that prove task 1, on the contract file

1. Order: the rows are O3, O1, O2. Detour cost 12,360, 14,220 and 2,460 euros. Vehicle-days with no route 500, 1,500, 3,000. Person-days cut off 700, 2,100, 4,200. Output exposed 21,000, 63,000, 126,000. O2 is the cheapest and still last; no heading says "cheapest".
2. The lead of state S0: 700 people cut off lead (requirement C6). Then 500 vehicles a day with no route, 21,000 euros a day of output exposed (the words hold "upper bound" and never "loss"), detour cost 0 euros a day. Label Assumed.
3. The table: no route 500 / 500 / 1,500 / 3,000; people 700 / 700 / 2,100 / 4,200; exposed 21,000 / 21,000 / 63,000 / 126,000; lost time 0 / 11,100 / 7,200 / 1,200; extra km 0 / 1,260 / 7,020 / 1,260; detour 0 / 12,360 / 14,220 / 2,460. "Trips that cannot be made" appears nowhere.
4. "Check first" on X2, named "Road A - C (crossing X2)". If closed (S1): 0 euros a day, 700 people, 500 vehicles. If open (S2): 2,370 euros a day, 0 people. After the answer "open" the lead is 2,370 euros a day and X2 is `confirmed_open`. Taking the answer back gives the screen of before.
5. States are found by id: the states of a copy in reverse order give the same screen.
6. The bars: the shares of vehicle-days with no route are 500/3,000, 1,500/3,000 and 1.
7. Sureness: O3 "ranks ahead of 'X2 first' in 100 % of the repeats".
8. Sources: six inputs; traffic AB 300, AC 200, BC 50; one source row.
9. `options` empty gives "The options are not computed".
10. Every figure on the screen has a label and a source (the existing test of the five labels; "Fitted" is no longer a label, "Declared" is).

## 5. What is left out

- A play button on the timeline, the information line of requirement S13, the mark of the reopened road (S14): cut first if time is short.
- A form for the business calculator inside the page: the link of task 4 stands in for it.
- The "For residents" view and the exports (slice D4).

## 6. Questions for Ivan that the page cannot answer by itself

1. The main town has no name in the results file: `states[].places` lists only the other places.
2. `extra_minutes_main_corridor` is empty when the main corridor has no route, and no field names the main corridor: "no route" cannot be told from "not computed".
3. Both answers of "check first" have `options` empty, so after any answer the options read "not computed".
4. `loss_if_wrong` and `sentence` are empty, so the entries of a date have no order. Evros has about 57 a date; the page shows the first five and folds the rest.
5. `field_reports` is empty although a record made X1 `confirmed_closed`: the page cannot say that the report was simulated (requirements O5, H3).
6. `options` is empty for a scenario with several dates: Evros has no options yet.
7. `importance` is empty: the legend for line width is hidden.
8. A real Evros results file is about 49 MB (458 states): task 5 slims the packed copy; the file itself stays over the 20 MB limit of requirement X6.

## 7. Risk

| Risk | What we do |
|---|---|
| Task T1c is not closed, so Ivan's form may still move | Every field name lives in one map at the top of vs; a renamed field is one line |
| The page is shown between tasks 1 and 2, when the earlier bars would make O2 look best | Tasks 1 and 2 are done as one piece of work and shown only after both |
| The earlier session left vs half-fixed | Task 1 starts by making the 47 tests tell the truth: repack, then decide each of the three wording failures from the review note |
| Time: a complete demo by 23:00 | Order of cutting: task 5 only if real Evros results exist; then S13, S14 and the play button; the dark look is not cut (requirement S12 is Must) |
