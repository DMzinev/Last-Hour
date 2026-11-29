# The screen object: what `prepare()` gives and the views draw

- What this file does: it is the agreement between the view state (`js/viewstate.js`) and the views (`js/views/*.js`). A view draws from this file only.
- What it reads: nothing. What it gives: the exact shape of the object that `NextHour.viewstate.prepare(model, choices)` returns.
- Written 28 Nov 2026 for step 1 of `docs/plan/2026-11-28-dimitar-page.md`. Extended at 17:28: the story of a scenario and the three pillars, a scenario that has a folder but no results file yet, the two fits of the map.
- **Rewritten 28 Nov 2026, 18:30, for `docs/plan/2026-11-28-dimitar-page-ivans-form.md`, tasks 1 and 2:** the page now reads the results file in the form of `contracts/worked-example.results.json` (agreement B, the engine's own output, as it was at 18:04). Sections 2, 7, 8, 9, 10, 11 and 13 changed most.
- Checked by `node --test dimitar/web/tests/` (the view state in `viewstate.test.js`; the views, drawn into a stand-in for the page, in `views.test.js`).

## 0. How the results file is read

| Rule | What the page does |
|---|---|
| Shared lists are put back first | A results file may hold a top-level `shared` block (`{"b1": value, ...}`); inside `states` only, a state's `sections`, `places`, `corridors` or its `totals.modelled` may then be `{"$shared": "b1"}`. The model (`js/model.js`, `expandShared`) puts every such value back and drops `shared` before anything else sees the file, so the view state reads exactly the engine's own output. States that point to one id hold the very same object (not a copy), so a large file is not doubled in memory. A file without `shared` is held as loaded. A reference to an id that `shared` does not hold stops the page with an error naming the scenario and the id, never an empty list. Checked by `tests/shared-lists.test.js` |
| A state is found by its id | The state of a date is the one that `scenario.dates[].state` names; the state of an answer to "check first" is the one that `if_open.state` or `if_closed.state` names; the state of a step of an option is the one that the step names. Never by its position in the file. A date whose state is not in the file shows "not computed" |
| The main figure of a range is `likely` | A money figure is `{likely, p10, p50, p90}`. The screen shows `likely` (the figure computed from the most likely inputs: the one a person recomputes by hand) and, as its range, `p10` to `p90`. `p50` is not shown. A range without `likely` has no main figure: "not computed" |
| The label and the source of a number | Its own, or else those of the object it sits in (`totals`, an option, a corridor of `traffic`, an entry of `check_first`). Where neither has one, the label is empty and the hover text says "Label not given": the page gives no label of its own |
| `null`, or a field that is not there | "not computed". Never zero and never a default |
| The page computes nothing | No sum, no rank, no sentence about a result. The order of the options is the engine's `rank`. Three things are display work and happen in the view state only: formatting a number; the width of a bar (a number divided by the largest such number among the rows on show); the smallest and largest coordinate of the map |

## 1. How a view uses it

```
var model   = NextHour.model.fromGlobal();              // js/model.js, from data/data.js
var choices = NextHour.viewstate.initial(model);        // the first choices
var screen  = NextHour.viewstate.prepare(model, choices);
// draw every part of "screen"
// on a click:  choices = NextHour.viewstate.reduce(choices, thing.action);
//              screen  = NextHour.viewstate.prepare(model, choices);   then every view redraws
```

Rules for a view:

- **No arithmetic and no reading of the results file.** Every text is ready. Every bar width is ready as a CSS text (`"78.06%"`).
- **A part with `show: false` (or `on: false`) is not drawn and takes no room.** The view hides its whole place (`NextHour.dom.showMount`).
- **Every clickable thing carries its `action`.** A view never builds an action; it passes `thing.action` to `reduce()`.
- **A view keeps no copy of a choice.** What is chosen is in `chosen: true` and `pressed: true` of the screen object.
- **Positions are `[longitude, latitude]`**, as in the map file. Only `js/views/map.js` swaps them for the map tool.
- **The screen object shares lists with the frozen model** (lines, water areas). Do not change them.

## 2. A figure: every number on the screen

Every number is a *figure*. Show `text` (or `full`) and put `title` on the element as its `title` attribute: that is the label and the source under the pointer (requirement S7).

| Field | Type | Meaning |
|---|---|---|
| `figure` | true / false | `true`: a figure. `false`: a value of a field report that the file gives no label (section 11): drawn the same way, but it is not a labelled number, and its card says so |
| `computed` | true / false | `false`: the file holds no value; `text` is then `"not computed"` |
| `text` | text | The number alone: `"12,360"`, `"700"`, `"255 to 657"`; or a whole sentence of the engine; or `"not computed"` |
| `unit` | text | `"EUR per day"`, `"EUR"`, `"people"`, `"vehicles per day"`, `"vehicle-days"`, `"person-days"`, `"minutes"`, `"days"`, `"m"`, or `""` |
| `full` | text | The number with its unit, ready to show: `"12,360 EUR"`, `"700 people"`, `"over 10 days"` |
| `label` | text or null | Observed, Derived, Modelled, Declared or Assumed, as the file gives it ("Fitted" is no label any more). Null if neither the number nor the object it sits in has one |
| `source` | text or null | The source, as the file gives it |
| `title` | text | The hover text: `"Assumed. Source: ..."`, or `"Not computed: <why>. Note: ..."` |

A figure that is not computed never holds a digit in `text` or `full`.

## 3. The top level

| Field | Type | Meaning |
|---|---|---|
| `page` | object | The title and the sentence on the detour cost (section 4) |
| `chosen` | object | The choices as resolved: `scenario`, `date`, `option` (ids or null), `check_first` (`{section, answer}` or null), `map_fit` (`"affected"` or `"whole"`), `panel` (the id of the tab on show), `picked` (the id of the picked section or null). For reading only |
| `panels` | object | The tabs of the right side and the lines under them (the notes of section 12, 20:38 and 22:45) |
| `help` | object | The help of the page, a tab of its own (the notes of section 12, 20:59 and 22:45) |
| `banner` | object | Section 5 |
| `notice` | object | The test-data notice (section 5) |
| `scenarios` | list | The scenario switch (section 6) |
| `dates` | object | The date switch (section 6) |
| `strip` | object | The detour cost per day of every date (the notes of section 12, 21:22) |
| `rests_on` | object | What the lead number rests on (the notes of section 12, 22:34). Where the date carries `water_evidence`, also `hints[]` (one hover text per note; see section 12, 29 Nov, water evidence) |
| `corridors` | object | The corridors behind the cost (the notes of section 12, 22:34) |
| `credits` | object | Whose data this is, under the map (the notes of section 12, 29 Nov) |
| `story` | object | The story of the scenario, above the lead number (section 16) |
| `records` | object | The records of a scenario folder without a results file (section 17) |
| `lead` | object | The lead number (section 7) |
| `second` | list | The numbers beside the lead number (section 7) |
| `case_line` | object | Which case is on show (section 7) |
| `options` | object | The option rows with their bars (section 8) |
| `table` | object | The table of the numbers (section 9) |
| `check_first` | object | The "check first" block (section 10) |
| `reports` | object | The field-report cards (section 11) |
| `map` | object | The map (section 12) |
| `sources` | object | The sources, the inputs and the traffic (section 13) |

Every part is always there, also for an empty model. A list may be empty.

## 4. `page`

| Field | Type | Meaning |
|---|---|---|
| `title` | text | `"The Next Hour"` |
| `scope_short` | text | Exactly `"detour cost, one part of the indirect loss"` |
| `scope_sentence` | text | The full sentence that must be on the page (requirement H2): it contains `scope_short`, says what is counted and not priced, what is not counted, and that the output exposed is an upper bound that is never added to the detour cost |
| `has_scenario` | true / false | `false`: nothing is packed; `banner.text` then says what to do |
| `calculated` | true / false | `true`: a results file stands behind the screen. `false` with `has_scenario` true: the scenario has only its folder (section 18) |
| `no_calculation_text` | text | Exactly `"The calculation has not run for this scenario yet: no cost is shown."` for a scenario without a results file; `""` otherwise |

## 5. `banner` and `notice`

| Field | Type | Meaning |
|---|---|---|
| `banner.kind` | text | `"real"`, `"hypothetical"` or `"unknown"`. The kind of the file is read without regard to capitals and spaces around it; a missing kind or any other word is `"unknown"` |
| `banner.kind_text` | text | `"Real event"`, `"Hypothetical scenario"` or `"Kind of scenario: not computed"` |
| `banner.text` | text | The banner to show; never empty. For a hypothetical scenario it always contains "Hypothetical scenario". For an unknown kind it starts with "Kind of scenario: not computed": the page does not guess |
| `banner.hypothetical` | true / false | For a class name |
| `banner.name` | text | The name of the scenario |
| `notice.on` | true / false | `true` only when the file says it is test data (`"fixture": true` in a results file or in the `scenario.json` of a folder). **The engine's results file carries no such field, so the notice is off for it**, also for the worked example |
| `notice.heading` | text | `"Test data"` or `""`. Not drawn: the text below already starts with these words |
| `notice.text` | text | One short plain sentence, always the same: `"Test data: these numbers only try the page out. They are not results of the calculation."` The long note that a test file carries about itself (`fixture_note`) is **not** in the screen object |

## 6. `scenarios` and `dates`

`scenarios` is a list; `dates.items` is a list of the same form.

**The order of `scenarios` is the order of the demo: past, present, future, then the scenarios without a story; inside each group the packed order.** The pillar of a scenario is the word that its story holds (section 16). No scenario id or name is written in the code of the page.

**Which scenario the page opens with (`initial()`):** the first scenario of that switch. Only when `dimitar/publish.py` was told one (`--first <id>`, written into the pack as `packed.first_given: true`) does the page open with the first id of the packed order instead. A pack without any story opens with the first id of its order.

| Field | Type | Meaning |
|---|---|---|
| `id` | text | The id |
| `name` (scenario) / `label` (date) | text | The text of the switch button |
| `pillar` (scenario only) | `"past"`, `"present"`, `"future"` or null | The pillar of the scenario; null when it has no story or its story names no pillar |
| `pillar_text` (scenario only) | text | `"Past"`, `"Present"`, `"Future"` or `""`. Draw it before the name, inside the button |
| `test_data` (scenario only) | true / false | The file says it is test data |
| `calculated` (scenario only) | true / false | `false`: the scenario has a folder and no results file yet |
| `chosen` | true / false | The current one (3 px underline) |
| `action` | object | Pass to `reduce()` on a click |
| `dates.show` | true / false | `false` when the scenario has one date or none: draw no date switch |
| `what_if`, `mark` (date only, only on a what-if date) | `true`, text | A date of `scenario.dates` that holds a `what_if` block (requirement P4: its water is computed from the elevation model for a stated river rise) gains `what_if: true` and `mark: "What-if"`, drawn on its button (class `date-sub date-what-if`); also when the block cannot be read. Every other date has neither field, so it is exactly as before |

A date switches the state (through `scenario.dates[].state`), the options (the rows of `options` that name this date), the entries of "check first" (those that name this date), the sections of the map and the water.

## 7. `lead`, `second`, `case_line`

Requirement C6: three headline numbers. **The people cut off lead when there are any; otherwise the detour cost per day leads.** Choosing which number stands first is not arithmetic: both are the engine's.

| Field | Type | Meaning |
|---|---|---|
| `lead.kind` | `"people"` or `"cost"` | Which number leads. `"people"` when `totals.people_cut_off` is a number above zero |
| `lead.heading` | text | `"People cut off"` or `"Detour cost per day"` |
| `lead.meaning` | text | One sentence on what the lead number counts |
| `lead.scope` | text | `"detour cost, one part of the indirect loss"`. Always drawn (requirement H2) |
| `lead.calculated` | true / false | `false`: the scenario has no results file. Draw the heading, `lead.value` (it reads "not computed"), `lead.no_calculation_text` and `lead.sentence`, and nothing else of this section |
| `lead.no_calculation_text` | text | The one clear line (see `page.no_calculation_text`), or `""` |
| `lead.value` | figure | The lead number: `text` `"700"`, `unit` `"people"`; or `"2,370"`, `"EUR per day"` |
| `lead.unit` | text | `"people"` or `"EUR per day"` |
| `lead.sentence` | text | The label of the date and the name of the state: `"The day after the flood. X1 confirmed closed, X2 confirmed open."` A state whose name is the label of the date is named once. Without a results file: the label of the date and the words that `scenario.json` gives the date (`what`) |
| `lead.range` | figure or null | For a cost: low to high (`p10` to `p90`), or not computed. Null for a count of people |
| `lead.range_text` | text | Ready to show: `"Low to high: 2,370 to 2,370 EUR per day"`, `"Range: not computed"`, or `""` when `range` is null |
| `lead.modelled` | object | The engine's modelled estimate of the state on show (`totals.modelled`, decision 023), drawn as ONE line of its own under the label of the lead: `show` (`false` for a scenario folder), `name` (`"Modelled estimate from the gravity model"`), `value` (figure: `likely` of `detour_cost_eur_per_day`, `"131 EUR per day"`), `range_name` (`"low to high"`), `range` (figure: `p10` to `p90`), `note` (that it is never added to the counted figures and not used for the ranking). Label: the block's `traffic_label` (`"Modelled"`), else its `label`; source: the block's `source`. A block that is null or missing reads "not computed". It never takes the place of `lead.value` and is never added to it. Where the main figure lies outside its own `p10` to `p90` (the main figure comes from the most likely inputs, the range from the runs; `docs/backlog.md`, T12), `name` is `"Modelled estimate from the gravity model, from the most likely inputs"`, `range_name` is `"in the runs of the calculation"`, and the `title` of both figures ends with one sentence on why the two can differ; both numbers stay as the file holds them. Inside its range the line is as before |
| `lead.what_if` (only on a what-if date) | object | The premise of the date, in sight right under the number (class `notice what-if-line`): `text` (`"What-if: the river stands 2 m above its usual level. Not a forecast, and not a flood that happened."`, the number of the file's `what_if.river_rise_m` as the page writes numbers: "1 m", "2.5 m"), `value` (figure: the rise, `"2 m"`, with the block's `label` and `source`; its `title` is the hover text of the line). A block without a number above 0 (missing, a text, 0 or below, or a block that is not an object) gives `"What-if: the river rise of this date: not computed. Not a forecast, and not a flood that happened."` and a figure "not computed", never a default rise. Absent on every other date. `lead.value` and its hover text are unchanged on a what-if date |
| `second[]` | list of up to 4 | The headline numbers that do not lead, in this order. When the people lead: `no_route`, `exposed`, `detour`, `minutes`. When the cost leads: `people`, `no_route`, `exposed`, `minutes`. Since the fix pass of 29 Nov (section 21) an item whose number the file does not hold for this date is left out, so no `value` in the list is "not computed" |
| `second[].id` | text | `people` (people cut off), `no_route` (vehicles a day with no route), `exposed` (output exposed per day), `detour` (detour cost per day), `minutes` (extra minutes on the main corridor) |
| `second[].name` | text | The words next to the number |
| `second[].value` | figure | The number: `"500 vehicles per day"`, `"21,000 EUR per day"` |
| `second[].range` | figure or null | Low to high for `detour`; null for the others |
| `second[].note` | text | For `exposed`: `"An upper bound: what a day of full standstill would be worth. It is never added to the detour cost."` (requirement H5; the word "loss" is never used for this number). `""` for the others |
| `case_line.text` | text | `"On show: <name of the state>."`, with `" A section that is unclear is counted as closed until a report arrives."` when the state has an unclear section; after an answer to "check first", the answer once, in the words of the heading of its row, and nothing of the state's name (the date sentence above names the state): `"On show: your answer, 'Unnamed road' confirmed closed. This is a result prepared by the calculation for that answer, not a field report."` |
| `case_line.title` | text | The hover text of the line: under an answer `"Road section <id>."`; otherwise the engine's own name of the state where the line wrote it with names (`"As the calculation names it: X1 closed"`), else `""` |
| `case_line.answered` | true / false | `true` while an answer to "check first" is on show |

None of these numbers is added to another. `extra_minutes_main_corridor` is empty in the file also when the main corridor has no route, and no field says which of the two it is: the page shows "not computed" and says so in the hover text. A value that is not whole is shown with one decimal ("28.8 minutes" where the file holds 28.7632), and so are the vehicles a day of the gravity estimate in the traffic list; a value that one decimal would turn into nothing reads "under 0.1". An input (0.155 EUR per km) is never rounded.

## 8. `options`

The rows stand in the order of the engine's `rank`: **first by fewer vehicle-days with no route, then by lower detour cost** (requirement O1). The page ranks nothing: rows without a rank keep the order of the file and the heading then claims no order. No word on the page calls an option the least costly one: an option with a low detour cost may strand the most vehicles and stand last.

| Field | Type | Meaning |
|---|---|---|
| `heading` | text | `"Options, best first: fewest vehicles with no route, then lowest detour cost"`; `"Options"` when the rows carry no rank or are not computed |
| `computed` | true / false | `false`: the file holds no options for what is on show (`options` is null or empty, no row names the chosen date, or an answer to "check first" has none). After an answer the rows then keep their names, their order and the chosen one as they were before the answer, and show "not computed" |
| `ranked` | true / false | The rows carry the engine's rank and stand in its order. True also when only some options have a rank (the engine gives none to an option it could not cost): the ranked rows then stand first, in the engine's order, and the others follow in the order of the file |
| `calculated` | true / false | `false`: the options come from `options.json` of a scenario folder without a results file (see below) |
| `note` | text | `""`; `"Options: not computed."`; `"Options for this answer: not computed."`; or the sentence that the file gives no rank; or, where only some options have none, a sentence that names those options |
| `chosen` | text or null | The id of the chosen option (the first row until the user chooses); null without a results file |
| `scale_note` | text | One sentence on how the two bars are scaled and that they are never added; `""` when there is no bar |
| `legend[]` | list of 3, or empty | `id` (`no_route`, `time`, `km`), `name`, `css_class` (`part-noroute`, `part-time`, `part-km`), `colour_token` (`c-cannot`, `c-time`, `c-km`). Empty when there is no bar |
| `rows[]` | list | One row per option |

One row:

| Field | Type | Meaning |
|---|---|---|
| `id`, `name` | text | The option |
| `rank` | figure or null | The engine's rank (`"1"`); null without one |
| `first` | true / false | The first row of the engine's order |
| `chosen` | true / false | Underline the name |
| `computed` | true / false | The row has a detour cost |
| `selectable` | true / false | `true`: the name is a button. `false`: the name is plain text (nothing to choose between without a result) |
| `expanded` | true / false | Draw the details of the row: the chosen row, or every row of a scenario folder |
| `result_lines` | true / false | `true`: draw the numbers of the row, "how sure", "avoided" and "pays for itself". `false` (a scenario folder): draw only the line `total_name: total`, which reads "not computed" |
| `action` | object | Pass to `reduce()` on a click on the name |
| `period` | figure or null | `full` is `"over 10 days"`: the engine's own `days` of the option. Null for a scenario folder and for a row that is not computed |
| `no_route` | object | `name` (`"Vehicles with no route"`), `value` (figure, `"500 vehicle-days"`), `share` (number 0-1 or null), `width` (CSS text), `css_class`, `colour_token`. **The first bar of the row.** `share` is the number divided by the largest such number among the rows; null when not computed or when no row has any |
| `cut_off` | object | `name` (`"People cut off"`), `value` (figure, in person-days) |
| `exposed` | object | `name` (`"Output exposed (an upper bound)"`), `value` (figure, in EUR) |
| `total_name`, `total` | text, figure | `"Detour cost"` and its figure (`"12,360 EUR"`): the engine's `detour_cost_eur` |
| `range` | figure | Low to high of the detour cost, or not computed |
| `unit` | text | `"EUR"` |
| `parts[]` | list of 2 | The segments of the second bar in drawing order: `time` (lost time), `km` (extra kilometres) |
| `parts[].id`, `.name`, `.css_class`, `.colour_token` | text | As in the legend |
| `parts[].value` | figure | The euros of this part (its `title` is the hover text of the segment) |
| `parts[].share` | number 0-1 or null | The part divided by the largest detour cost among the rows (its high end, where the file holds one). Null when not computed |
| `parts[].width` | text | The same as a CSS width: `"78.06%"`; `"0%"` when not computed |
| `range_line.computed` | true / false | `false`: draw no range line |
| `range_line.from_share`, `.to_share` | number 0-1 or null | Low and high of the detour cost on the scale of the second bar |
| `range_line.left`, `.width` | text | CSS texts for the line |
| `range_line.text` | text | `"11,000 to 14,000 EUR"` or `"not computed"` |
| `steps` | list of text | The names of the steps, in order |
| `plan[]` | list | The steps of the option, in order. One step: `name`; `days_name` (`"Counted for"`: a real duration in one scenario, the unit of a per-day comparison in another; the source of the number says which); `days` (figure: `"3 days"`, or "not computed"); `sets_text`; `note`. For a results file `sets_text` is `"Roads in this step: <name of the state of the step>."`, `sets_title` is its hover text, and `note` is `""`. Where the engine's name of the state lists sections by id (`"X1 closed, X2 confirmed open"`, or `"the unnamed section <id>: confirmed closed"`) and every id is a section of the date's state, each id is written as the name of that section (in Latin letters, as the rows of "check first" write it), `"an unnamed road section"` where the name field is null or empty; pieces that read the same are said once with their count (`"D-r Nikola Vasiliadi closed (2 sections)"`); `sets_title` is then `"As the calculation names it: <the engine's words>"`, else `""`. A section whose row has no name field at all, an id that is not a section of the date, or any other name leaves the engine's words as written: no name is guessed. The same rule writes the state's name in `lead.sentence` and `case_line.text`; under an answer whose state is the answer alone (`"<name>: confirmed closed"`), `lead.sentence` leaves it out, as the line of the case says it. For a scenario folder see below |
| `sureness[]` | list of figures | How sure the choice is (requirement O3): one sentence per other option, written around the engine's number: `"Ranks ahead of 'X2 first' in 100 % of the runs of the calculation."`; or one figure "not computed" |
| `avoided_name` | text | `"Avoided per day"`; or `"Added per day"` when the whole range of the file lies below zero (the engine's sentence then says "adds") |
| `avoided` | figure | Euros avoided per day, low to high, with "at most" where the engine marks the option; "not computed" while the file leaves it empty. Under "Added per day" the same two numbers of the file stand without their minus signs, smaller first: a sign is how a number is written, nothing is computed. A range that crosses zero is shown as held |
| `pays_for_itself` | figure | The engine's "pays for itself" sentence in `text`; "not computed" while the file leaves it empty |
| `modelled` | object | The modelled estimate of the option (`options[].modelled`), in the form of `lead.modelled` with `detour_cost_eur` in EUR. One line of the expanded row, after "pays for itself"; never added, never ranked. `show: false` for a scenario folder |
| `starts_from_note` | text | The engine's `starts_from_note` of the option, as written, or `""`. Drawn as a line of the row that is in sight without expanding it |

**The two bars.** The first is the vehicle-days with no route (a count); the second is the detour cost in its two parts. They have different units, each has its own scale, and they are never added. This is the only scaling of numbers on the page and it happens in the view state.

**Without a results file nothing is added up.** The rows are those of `options.json` in the order of the file. The days of the steps are shown one by one and are never summed: `period` is null, every number of the row reads "not computed", there is no bar and no rank. A step of a folder: `sets_text` is `"Road status in this step: closed."` (the statuses that the step names, in words; `""` when it names none); `note` is `"No number of days in the data for this step."` for a step without days, or `"The number of days of this step is not in a form the page reads."` for days that are not a plain number; the text that the file gives as the source of such a step stays under the pointer (`days.title`) and is not printed.

## 9. `table`

| Field | Type | Meaning |
|---|---|---|
| `show` | true / false | `false` for a scenario without a results file: draw nothing |
| `caption` | text | `"The numbers: now and for each option"` |
| `scope` | text | `"detour cost, one part of the indirect loss"` |
| `note` | text | Under the table: the first three rows stand beside the detour cost and are never added to it; the output exposed is an upper bound |
| `head[]` | list | The first cell is the name column, the second is "Now", then one per option in the order of the rows of section 8 |
| `head[].text` | text | `"What is counted"`, `"Now"`, or the name of the option |
| `head[].unit` | text | `"per day"` for "Now"; `""` otherwise |
| `head[].period` | figure or null | `"over 10 days"` for an option |
| `head[].option` | text or null | The id of the option of this column |
| `head[].chosen` | true / false | The column of the chosen option |
| `rows[]` | list of 6 | In this order: `no_route` (vehicles with no route), `cut_off` (people cut off), `exposed` (output exposed), `time` (lost time), `km` (extra kilometres), `detour` (detour cost) |
| `rows[].id`, `.name`, `.css_class` | text | The row; `css_class` is the class of its colour key, or `""` |
| `rows[].unit_text` | text | In which unit the row counts, drawn under its name: `"vehicles a day now; vehicle-days for an option"`, `"EUR"` |
| `rows[].beside` | true / false | `true` for the first three rows: they stand beside the cost and are never added in |
| `rows[].is_total` | true / false | `true` for `detour`: the engine's own number, not a sum made on the page |
| `rows[].cells[]` | list of figures | One per column after the name column: "Now" first (the totals of the state on show), then the options. Show `text` |

## 10. `check_first`

| Field | Type | Meaning |
|---|---|---|
| `show` | true / false | `false` for a scenario without a results file ("check first" is a result of the calculation): draw nothing |
| `heading` | text | `"Check first"` |
| `intro` | text | What an answer does, and that the sections stand in the order the calculation gave them; `""` when the list is empty. The words "check the first one first" are added only where the file holds a loss above zero for its first entry: where both sides of that loss are 0 or empty, the order ranks nothing that the page can show. A name of a section that several entries share is followed by "(section <id>)" in `items[].name` |
| `empty_text` | text | Shown when there is nothing to check on this date; `""` otherwise |
| `items[]` | list | The entries of the chosen date that are in sight. **Where the answer of some sections (not none, not all, at most 12) changes a number that the row shows, those sections stand here, and the others are in `more[]`; inside each group the order is the file's (the engine's).** Otherwise the first five entries in the order of the file. The page compares the prepared texts of the three numbers of a row pair by pair; it ranks nothing by size and adds nothing up |
| `more[]` | list | The further entries, in the same form. Drawn folded behind one line |
| `more_heading` | text | `"More unclear road sections"`, or `""` |
| `more_open` | true / false | `true` while one of the folded entries carries the answer: the fold then stays open |

One item:

| Field | Type | Meaning |
|---|---|---|
| `section`, `name` | text | The section; its name comes from the section row of the date's state |
| `sentence` | figure | The engine's one sentence, as written; "not computed" where the file gives none |
| `shown_as_text` | text | `"Shown as closed until a report arrives."` |
| `loss` | object | What we lose if we act on the wrong status (`name`: `"What we lose if we act on the wrong status"`): `name`; `computed` (false: draw `missing`, a figure that reads "not computed"); `sides[]` |
| `loss.sides[]` | list of 2 | `planned_for_closed_found_open`, then `planned_for_open_found_closed`. One side: `id`; `name` (`"Planned for closed, found open"`); `computed`; `plan_text` (`"Plan followed: 'X'. Best plan: 'Y'."`, the names of the options behind the engine's two ids); `added_name` and `added` (figure: the vehicle-days with no route that following the wrong plan adds); `change_name` and `change` (figure: the change of the detour cost in EUR, which may be negative) |
| `answer` | `"open"`, `"closed"` or null | The current answer |
| `answer_text` | text | `"No answer yet."` or `"Your answer: confirmed open."` |
| `buttons[]` | list of 2 | `id` (`open`, `closed`), `text` (`"Confirmed open"`, `"Confirmed closed"`), `pressed`, `action`. A click on the pressed button takes the answer back |
| `undo` | object | `show`, `text` (`"Take the answer back"`), `action` |
| `if_open`, `if_closed` | object | `name` (`"If it is open"`), `state_name`, `total` (figure: detour cost per day, unit `"EUR per day of detour cost"`), `people` (figure: people cut off), `no_route` (figure, unit `"vehicles a day with no route at all"`), `has_options`. The numbers are the totals of the state that the answer names, found by its id; where the file does not hold that state, the copy of the totals that the entry itself carries |

A row's fold "Details" (class `check-details`, `data-section` its section) that the user opened stays open over a redraw, as the fold of the further sections does; after "Take the answer back" the keyboard focus goes to the first button of the same row (`js/app.js`, the group `check:<section>:` of the button's `data-key`).

One answer is kept at a time. An answer switches `lead`, `second`, `case_line`, `options` (to the option rows that the answer itself carries, ranked by the engine), `table` and the line of that section on the map. A new date or scenario forgets the answer.

## 11. `reports`

| Field | Type | Meaning |
|---|---|---|
| `show` | true / false | `false` for a scenario without a results file: its records are in `records` (section 17) |
| `computed` | true / false | `false`: the results file holds no list of reports; `empty_text` then reads `"Field reports: not computed."` |
| `heading` | text | `"Field reports"` |
| `honesty_note` | text | Show it with the cards: it says that nothing here claims a satellite signal was checked as genuine |
| `empty_text` | text | The line above, or `"No field report."` for an empty list; `""` otherwise (also when the list holds reports, but none of the date on show) |
| `other_dates_text` | text | `"Field reports of this results file that hold on another date are not shown for this one."` when reports were left out for that reason; `""` otherwise. Nothing is counted |
| `cards[]` | list | One per report **that holds on the date on show**, by the rule of the records of a folder: the date's `records_that_hold` decides where the date has that list (by the report's `id`); otherwise the report's own `holds_on`; a report with neither holds on every date |

One card:

| Field | Type | Meaning |
|---|---|---|
| `section`, `section_name` | text | The section; its name comes from the section row of the date's state. A section without a name is `"An unnamed road section"`, never its id (the id stays in `section`, not drawn) |
| `kind` | text | `measured`, `replay_of_record`, `simulated`, or `unknown` |
| `kind_text` | text | `"Measured with a phone"`, `"Replayed from a record"`, `"Simulated report"`. Always show it |
| `status_text` | text | `"Reports the crossing as closed"` |
| `what_text` | text | Only where the report holds `what` as text: what the report or record says, as written. Drawn under `status_text`. No key otherwise |
| `label_text` | text | `"How we know it: not given"` when the report carries no label (the engine's file gives a report a source and no label); `""` otherwise, and `""` for a `replay_of_record`, whose `kind_text` already says how we know it. Always draw it when it is not empty |
| `time` | figure | The time, as text |
| `error`, `error_name` | figure, text | The reported position error in metres |
| `satellites`, `satellites_name` | figure, text | The satellite systems used: `"GPS, Galileo"` |
| `galileo`, `galileo_name` | figure, text | The number of Galileo satellites |
| `galileo_sentence` | text | Only where the report holds `galileo_sentence` as a text that is not blank: the engine's one sentence on what the Galileo satellites added to the fix, **as written**. Drawn on a line of its own right under the Galileo line. No key otherwise (null, a number, `""`): nothing stands in for it |
| `galileo_limits` | text | The same for `galileo_limits`: what those figures do not show. Drawn directly under the sentence, in the muted style of a note (class `note`) |
| `interference_text` | text | What the phone said about signal interference; `""` for a `replay_of_record` that says nothing about it (not drawn then) |
| `verdict.kind` | text | `accepted`, `second_report_needed`, or `none` (for a class name) |
| `verdict.text` | text | The engine's verdict **as written** (`"accepted"`, `"second report needed"`), or `"not computed"` |
| `verdict.reason` | text | The engine's reason, as written, or `""` |
| `verdict.label`, `.source` | text or null | For the hover text |

Where the report carries no label, `time`, `error`, `satellites` and `galileo` have `figure: false`: they are drawn like figures, their hover text says "Label not given" and gives the source, and `label_text` is in sight (except for a replayed record, as above).

A `replay_of_record` is a written closure record, not a phone report: `error`, `satellites` and `galileo` are `null` where the record holds no value, and their lines are not drawn. A measured or simulated report keeps `"not computed"` for such a gap. A card whose report holds none of `what`, `galileo_sentence` and `galileo_limits` has exactly the keys it had before these were read (tests/field-report.test.js).

## 12. `map`

| Field | Type | Meaning |
|---|---|---|
| `available` | true / false | `false`: the scenario has no map file. Show `empty_text` on the map field and draw nothing else |
| `empty_text` | text | `"No map for this scenario."` or `""` |
| `position_order` | text | `"longitude, latitude"`: the order of every position below |
| `bounds` | `[[minLon, minLat], [maxLon, maxLat]]` or null | The whole area: every line, place and outline of the map file |
| `fit` | object | The area the map is fitted to, and the button that switches it (below) |
| `affected` | object | `available` (true / false) and `bounds` (a box or null): the affected part, whichever fit is chosen |
| `area_outline` | nest of positions or null | The outline of the mapped area, when the map file holds one that is not empty |
| `sections[]` | list | Every line of the map file |
| `markers[]` | list | Only for a scenario without a results file: one ring per record that holds on the chosen date (below). Empty otherwise |
| `markers_legend` | object | `show`, `text`: what the records behind the rings say (`"Ring: a record that says closed"`; `"Ring: a record, status not computed"`); `css_class`: the class of the ring in the legend (where all records say the same, the class of the rings on the map plus `record-mark-in-legend`; where they differ, `record-mark record-mark-sample`) |
| `water` | object | The water of the chosen date |
| `places[]` | list | `id`, `name` (may be `""`), `named`, `position` `[lon, lat]`. Draw with a circle marker and a text label. **The order matters:** where two names would meet, the earlier one is written. First the main town of the scenario; then, for a scenario folder, the places by their number of people, larger first; then the rest as the map file has them. The number of people is used for this order only and is shown nowhere. **A results file lists the places of a state without the main town, so it holds no name for it: the page writes `"Main town"` there, which is what the file does say about that place.** A place without a name is drawn as an unnamed dot |
| `legend[]` | list | The statuses that are on the map now: `status`, `text`, `style` (as below). Without a results file a plain road has status `"none"` and the text "Road (no status yet)", and a status reads "Closed, from a record" |
| `widths[]` | list of 3, or empty | `importance`, `text`, `weight` in px. Empty unless a section on show carries an importance |
| `widths_text` | text | `"Importance of the road sections: not computed, so every section is drawn in the same width."` for a results file whose sections carry no importance; `""` otherwise |
| `not_drawn_text` | text | A sentence when some sections of the results file, or a section that a record names, have no line; `""` otherwise |
| `picked` | object or null | The picked section: `id`, `text` (its hover text, written under the map), `position` (the middle point of its line; half-way between the two ends of a line of two points) |
| `info_empty_text` | text | The line under the map while nothing is picked |
| `picked_text` | text | The words of the legend for the ring of the picked road; drawn only while a road is picked |
| `option_marks[]` | list | `id`, `position`: the sections that the chosen option changes. Empty while an answer to "check first" is on show |
| `option_marks_text` | text | The words of the legend for those rings |
| `option_marks_note` | text | A sentence for the legend while an answer is on show and no such ring is drawn; `""` otherwise |
| `legend_heading` | text | "Legend": the line that the legend sits behind |

Changes of 28 Nov 2026, 20:14, after the hunt for bugs (they hold for sections 5, 10 and 13 as well):

- **The name of a state that is a listing.** The engine names a state made for an answer by listing every section with its status. A name longer than 120 characters is left out of `lead.sentence` and of `case_line.text`.
- **Traffic rows of a results file.** A row of kind `upper_limit` that holds a value writes it with "at most" (`vehicles`, `range`), and its `kind_text` ends with "(a count on a neighbouring stretch of the same road)". Where both ends of a corridor are places of the state on show, `name` is "<place> to <place>"; otherwise the ids stay. `when_text` is "Counted in ..." for the kinds that begin with `count` or `upper_limit` (and where no kind is given), and "Year of the value: ..." for every other kind.
- **Source rows of a results file.** Where the file gives `what`, it is the first line (`what`), and `details` begins with "Address: ..."; the file's `note` is the last entry of `details` ("Note: ..."). Without `what` the address is the first line, as before.
- **The table.** `table.note` ends with one sentence that each figure is rounded on its own.
- **The water note** without water reads "The map file holds no water: <label of the date>."
Changes of 28 Nov 2026, 20:38, for the simpler page (`docs/plan/2026-11-28-dimitar-simpler-page.md`, steps 1 to 3):

- **`panels`** (new, top level): the tabs of the right side. `name` ("Show"), `chosen` (the id of the tab on show), `items[]` with `id` (`now`, `check`, `options`, `records`, `numbers`), `text` ("Now", "Check first", "Options", "Records", "Numbers and sources"), `chosen`, `action` (`{ type: "choose_panel", id }`). A part that the scenario does not have gets no tab: `check` needs "check first" or the field reports, `records` needs the records of a scenario folder. A choice of a tab that the scenario does not have falls back to the first tab; another scenario opens on its first tab. `chosen.panel` repeats the id. The view writes it on the element `view-main` as `data-panel`; each part of `index.html` names its tab in `data-in`, and the stylesheet hides the parts of the other tabs on a screen (not on paper).
- **`second[]`** gains `label` (the short words beside the number; "upper bound" and "counted, not priced" stay in them) and `hint` (the full sentence, shown as hover text). `name` and `note` are unchanged. A number that is not computed is followed by `name`, not by `label`.
- **`check_first`** gains `details_heading` ("Details"): the engine's sentence, the note and the loss of a row sit behind that line. A section without a name is headed "Unnamed road"; its full `name`, "Unnamed road (road section <id>)", is the hover text of the heading (wording pass of 29 Nov 2026: no raw id in sight). The line "No answer yet." is no longer drawn; `answer_text` is drawn only for a given answer.
- **A step of an option** gains `sets_heading` ("Roads in this step") and `sets_folded` (true when `sets_text` is longer than 120 characters: the list is then behind that line).
- **`dates`** gains `name` ("Date") and, per item, `main` and `sub`: the label of the date in two lines, split at its bracket ("19 Feb 2026" and "Sentinel-1, 16:07 UTC"); a label without a bracket is `main` alone. The dates are drawn as a timeline under the map (element `view-dates`), no longer at the top.
- **A picked section** (step 4 of the plan, 20:53): the choice `picked` (an id of a section) and the action `{ type: "pick_section", id }`; the same id again takes the pick back, another date or scenario forgets it. `chosen.picked` repeats the id, or null where the map does not draw that section. `map.sections[]` gain `picked` and `pick_action` (null for a plain road of the map file); `map.picked` is null or `{ id, text, position }` (the hover text of the section, and the middle point of its line for the mark); `map.info_empty_text` is the line under the map while nothing is picked. `check_first.items[]` and `more[]` gain `picked` and `pick` (`show`, `text`: "Show on the map" or "Shown on the map", `action`); a picked row in `more` sets `more_open`.
- **`help`** (new, top level, 20:59): `heading` and `items[]` with `title` and `text`: the help of the page, the same for every scenario. It has a tab of its own (`panels` id `help`, always shown) and is drawn by `js/views/help.js` into `view-help`. Not printed.
- **The design work** (21:22): `strip` (new, top level): `show` (a scenario with a results file and more than one date), `name`, `heading`, `note`, `rows[]` with `id`, `main` and `label` (the date), `chosen`, `value` (a figure: the detour cost per day of that date's own state), `share` and `width` (against the largest of the dates), `action` (`choose_date`). `map.option_marks[]` (`id`, `position`) and `map.option_marks_text`: the sections whose status a state of a step of the chosen option gives differently from the date's own state. `page.calculator` (`text`, `href`, `hint`): the link to the business calculator. Two functions beside `prepare`: `toAddress(choices)` and `fromAddress(text, model)`: the scenario, the date and the tab as a piece of the address of the page.
- **After the audit of the Evros numbers** (22:34): `rests_on` (new, top level): `show`, `heading` ("What this number rests on"), `notes[]`: sentences drawn right under the lead number: (29 Nov, first) on a what-if date, that the water of this date is not observed but computed from an elevation model for a premise, with the premise's own label and source as the date's `what_if` block writes them (`"... for a premise. Assumed: <source>."`; "Label not given" or "source not given" where the block lacks one); that "at most" means a borrowed count (when the totals carry `at_most`); (29 Nov) where the date of the results file lists `closed_but_not_placed`, that the closures reported for this date that could not be placed on the road network are not in these figures, so the figures are a lower bound, naming them as the file names them (the last note); how many sections of the state on show are unclear and so counted as closed, and on how many of them the evidence is `modelled`; how many places of the date's own state keep a longer route to the main town, with the longest delay and its place (not under an answer). The page counts rows and compares; it adds nothing up. `corridors` (new, top level): `show`, `heading`, `note`, `rows[]` from `states[].corridors` of the state on show: `id`, `name` (as the traffic block names it), `has_route`, `no_route_text`, `vehicles`, `minutes` and `km` (figures with one decimal and a plus sign), `lost` and `km_cost` (figures; "at most" where the row carries `at_most`). The label of the second number `minutes` is "extra on the corridor the calculation calls main". A change of the part of the address after "#" opens that view without a reload.
- **`map`** gains `legend_heading` ("Legend"): the legend sits behind that line, open on a window at least 1,100 px high.
- **After the review of the evening's changes** (22:45, `docs/reviews/2026-11-28-page-review-of-the-evening.md`): `panels.notes[]` (`kind`: `scope` or `answer`, `text`): the lines under the tabs, drawn into `view-tabnotes`: the sentence on the detour cost on the tabs `check` and `options`, and the line of `case_line` on `check`, `options` and `numbers` while an answer is on show (the tab `now` draws both itself). The action of the date that is on show carries `keep: true`: a press on it throws away neither the answer nor the pick. `strip.note` gains one sentence under an answer (the strip keeps the dates as the file gives them). `map.markers[]` gain `pick_action` (the pick of the road of the record, or null): the ring lies over the road and takes its press. `help.items[]` differ for a scenario shown from its folder (`TEXT.helpFolder`, `TEXT.helpRecords`): no "Check first", a text on "Records".
- **After the critique by outside rule sets** (23:25, `docs/reviews/2026-11-28-design-critique-by-outside-rule-sets.md`): the order of the lead block (section 7) is: heading, number, date sentence, the line of `case_line` when an answer is on show, range, the label of the number, the scope sentence (for a cost lead; for a people lead it closes the block), meaning, `rests_on`, `strip`, `second`, `corridors`, the line of `case_line` when no answer is on show. `lead.label_name` ("How we know it"): the words before the label of the lead number, drawn only for a computed number that carries a label in the file. `map.info_empty_text` is a short key of the map while nothing is picked (yellow and white lines, the hatching where the map file holds water, what a press does; other words for a scenario shown from its folder); it is not printed. `check_first.items[]` and `more[]` gain `title` (the name alone) and `id_text` (since the wording pass of 29 Nov 2026 only a name in other letters, else ""; the id of the road section is in `name`, which the view puts in the hover text of the heading); `name` is unchanged and is what the buttons say to a screen reader. On a screen the stylesheet draws `map.option_marks` on the tab `options` only; paper shows them.
- **"Check first": the sections whose answer changes a number stand first** (23:32, at Dimitar's yes; Ivan is told in `docs/TASKS.md`): `check_first.regrouped` (true / false); per row `changes` (some number of the row is computed on both sides and its text differs), `same_result` (all three are computed on both sides and equal) and `if_either` (null, or `name` "Open or closed" with `total`, `people`, `no_route` of the closed case: the view writes that one line in place of the two equal ones). A number that is "not computed" on either side is neither. `intro` ends with "For N of the M sections an answer changes the numbers shown for this date. They stand first, in the order the calculation gave them." when regrouped, and begins its last part with "On this date no single answer changes the numbers shown ..." when every row holds equal numbers. `more_heading` is "Further unclear sections: open or closed, the numbers shown stay the same" when regrouped and every folded row holds equal numbers.
- **The map as a road map, and whose data it is** (29 Nov, 00:09, at Dimitar's word: "visualise the map nicer, like Google Maps", offline, from our own data): `map.sections[].style` gains `group` (`major`, `main`, `local`, `street`, or null for a road with a status or without a class) and `rank` (the order of drawing); a plain road takes the width of its group (3 / 2.25 / 1.5 / 1 px, always below the widths of a status). New parts of `map`: `rivers[]` (`kind`, `label` in Latin letters, `name_original`, `lines`), `border` (lines), `road_labels[]` (`text`, `position`, `group`), `roads_legend[]`, `backdrop_legend[]`, `backdrop_note` (what is drawn and what is missing, from the map file), `credit` (the credit line of the map). `map.places[]` gain `kind`, `rank` (1 city, 2 town, 3 village, 4 hamlet) and `name_original`; the name of a place that the results file does not name (the main town) is taken from `place_info` of the map file; names are written in Latin letters for display (`format.latin`). All of these come from keys of `map.json` written by `dimitar/data/map_extras.py` (`road_classes`, `road_refs`, `bridges`, `place_info`, `rivers`, `border`, `road_labels`, `backdrop_note`); a map file without them is drawn as before. New top-level part `credits`: `show`, `lines[]` (`kind`: `flood`, `other` or `measured`; `text`), `button` (opens the tab `numbers`): drawn under the dates into `view-credits`. `rests_on` now ends its sentence on the unclear sections with the count of rows of "check first" whose answer changes a number. The words for a scenario without a results file say that the page holds no results file (they no longer say that the calculation has not run). The scale bar and the road numbers are figures on the map; they are not results (requirement S3 says "no numbers on the map": told to Ivan).
- **A map that answers the hand** (29 Nov, 00:18, at Dimitar's word: "when you zoom and change the tab, the zoom of the map stays", "modern, dynamic"): the map view keeps the user's own zoom and place over a press on a tab, a date, an option or an answer, and over a field that got a little wider or narrower; the fit button and another scenario start the view anew (`js/views/map.js`, `fit()`). The wheel zooms while the pointer is over the map. A later fit and the move to a picked road glide; nothing glides for a person who asked the system for less motion. New choice `focus` and action `{ type: "focus_status", status }` (the same again takes it back; another scenario forgets it). `map.chips[]` (`status`, `text`, `count_text`: the drawn roads of that status that are not open, counted by the page; `chosen`, `key`, `action`), `map.chips_name`, `map.focus`; `map.sections[].dimmed` (true for every road that is not of the status brought forward). The stylesheet adds short motion on a change of tab (the part rises in, the bars grow once), a breathing ring on the picked road and a halo under the pointer on a road.
- **Colour on the map, and fewer names when far** (29 Nov, 00:51, decision `docs/decisions/029-the-map-as-a-road-map-offline-with-colour.md`): two colour tokens beyond the ten of decision 022: `--land` (the ground of the map) and `--urban` (a built-up area). `map.settled` (rings) and `map.settled_note` from the keys `settled` and `settled_note` of the map file (outlines made from the population grid: a model); `map.backdrop_legend` gains the entry `settled`. The flood water is drawn as blue colour under its hatch (`.water-wash`). Place names: 14 / 13 / 11 / 11 px by rank; on a far map only cities and towns are named, villages from the middle zoom, hamlets when near (the stylesheet, by the zoom class that `js/views/map.js` writes on the map field); a place without a written name keeps its dot and shows its name under the pointer. A surface pass for the screen only: rounded map with a shadow, the map's own buttons on a blurred ground, quick answers to the pointer.
- **Motion in the views only** (29 Nov, 01:08, at Dimitar's word; `js/model.js` and `js/viewstate.js` are not touched, so nothing of the screen object changed): `js/app.js` holds a player (`NextHour.player`: `playing`, `toggle()`, `step(delta)`, `preview(optionId)`) that shows the dates one after another by sending the action of the next date button (1.4 s a step; any other choice of a date or scenario stops it), keys (Space, the arrows, 1 to 6), and a glide between views where the browser offers one (not in a hidden window, not where less motion is asked for). `js/views/headline.js` draws the play button and a slider into `view-dates` and lets the lead number roll (`dom.roll`): the last frame writes exactly `lead.value.text`. `js/views/map.js` draws beacons on the rows of `check_first.items` that carry `changes` (only while `check_first.regrouped`) and on the places of the records, moving dashes along the sections of `map.option_marks`, and, through `views.map.preview(ids)`, the roads of the option under the pointer (the wiring asks `prepare` for them with that option chosen). The words of these controls ("Play the dates", "Pause", the legend line of the beacon) are literals of the views, because the view state was not to be touched; they belong in `TEXT` when it is opened again.
- **Layout A: the map fills the window** (29 Nov, 02:05, decision `docs/decisions/030-layout-a-and-a-local-server-that-the-page-talks-to.md`): nothing of the screen object changed. On a screen at least 1,200 px wide and 700 px high the stylesheet fixes the map to the whole window and floats over it the top bar (`view-top`), the panel (`view-side`: the tabs and all their parts) and a dock (the chips, the line of the picked road, the legend, `view-dates`, `view-credits`); the box of the map field is given up there (`display: contents`). `js/views/headline.js` draws one more button, "Hide the panel" / "Show the panel" (key `panel:toggle`): the state is the class `panel-hidden` on the root element, not a choice, and the event `nexthour:layout` tells the map. `js/views/map.js` measures the floating parts (`floatingRoom`), fits the map into the free area, and sets `--dock-h` and `--top-h` for the stylesheet; the user's own zoom still wins. A smaller window and paper keep the stacked layout. `js/app.js` offers `NextHour.app` (send, apply, screen, onDraw, onSend, reloadData) and calls `NextHour.live.start(app)`; `js/live.js` does nothing (a server link was planned and put off).
- **Water evidence** (29 Nov, decisions of the owner that morning: the Global Flood Monitoring is evidence only, and road that no product could judge stays open for routing): the engine may write `water_evidence` on a date of `scenario.dates` (`{ sentences: [text, ...], label, source }`) and `evidence_note` (a text or null) on a section row. Each text of `sentences` becomes a note of `rests_on`, after the page's own notes, as written, also under an answer (the sentences are about the date's products); `rests_on.show` is then true. `rests_on` then also holds `hints[]`, as long as `notes[]`: `""` for the page's own notes and `"<label>: <source>."` for each sentence of the engine ("Label not given" / "source not given" where the block lacks one); `js/views/headline.js` puts a non-empty hint on its note as hover text (class `has-hint`). A sentence that is not a non-empty text is left out; a block without one such sentence (absent, not an object, no list, an empty list) leaves `rests_on` exactly as before, without `hints`. A text `evidence_note` closes the section's `map.sections[].hover` (and so `map.picked.text`); any other value adds nothing. The page writes none of these sentences. Tests: `tests/water-evidence.test.js`.

`fit`: the two fits of the map.

| Field | Type | Meaning |
|---|---|---|
| `choice` | `"affected"` or `"whole"` | What the map is fitted to now. `"affected"` until the user presses the button, when there is an affected part that is smaller than the whole area |
| `bounds` | a box or null | The area to fit: `affected.bounds` or `bounds`. The map view fits it when it is another area than at the last drawing, and again when the map field changes size. A click on an option or on an answer to "check first" changes neither, so the user's zoom stays |
| `note` | text | One sentence for the legend on which part is on show; `""` when there is only one fit |
| `button.show` | true / false | `false`: there is one fit only (nothing is affected, or everything is) |
| `button.text` | text | `"Whole area"` or `"Affected part"`: the fit the button switches to |
| `button.action` | object | Pass to `reduce()` on a click |
| `button.key` | text | `"map:fit"`: the name of the button, for the keyboard focus |

**What the affected part is.** The smallest box around: every section whose status in the date's own state is not open (an answer on this page does not count, so an answer does not move the map); every section that a record names, and the ring of every record; the water of the chosen date. Around it a margin of 8 % of its own width and height on each side, never beyond the whole area. Finding the smallest and the largest coordinate of what the map file holds, and that margin, is display work, not a result.

One marker (a ring at the place of a record):

| Field | Type | Meaning |
|---|---|---|
| `id`, `section` | text or null | The record and the section it names |
| `position` | `[lon, lat]` | The position that the record states; without one, the start of its section's line |
| `status` | text | As for a section; the status of the record is read without regard to capitals and spaces |
| `colour_token`, `colour` | text | The colour of the ring: as the line of that status |
| `css_class` | text | `"record-mark record-mark-closed"` |
| `hover` | text | `"<what>. Closed, from a written record. Place on the map: Derived; to confirm by a person."` |

One section:

| Field | Type | Meaning |
|---|---|---|
| `id`, `name` | text | The section; `name` is `""` for a road that the state does not list |
| `in_results` | true / false | `true`: the state on show lists this section (the engine lists the flooded ones). `false`, unless `from_record` is true: a plain road of the map file, drawn thin, no hover (the stylesheet draws it grey, by its class `road-base`) |
| `from_record` | true / false | `true`: no results file, and a record that holds on the chosen date names this section. Draw it on its own, with its hover, like a section of the results file |
| `status` | text | `open`, `slow`, `closed`, `unclear`, `confirmed_open`, `confirmed_closed`, or `unknown`. A road that the state does not list is `open`. For `from_record`: the status that the record gives |
| `status_text` | text | `"Closed"`, `"Unclear"`, ...; for `from_record`: `"Closed, from a written record"`, `"Open, from a measured field report"` |
| `importance` | `low`, `medium`, `high` or null | From the file; null while the engine leaves it empty |
| `answered` | true / false | The status comes from the user's answer to "check first" |
| `line` | list of `[lon, lat]` | The line |
| `style.pattern` | text | `solid`, `long_dashes`, `short_dashes`, `dots` |
| `style.dash` | text or null | The dash pattern for the map tool (`"4 6"`); null for a solid line |
| `style.line_cap` | text | `round` or `butt` |
| `style.colour_token`, `style.colour` | text | `white` / `#FFFFFF` or `sign-yellow` / `#FFD500` |
| `style.weight` | number | Line width in px: low 2, medium 4, high 6; 4 for a section whose importance is not computed and for a section that a record names; 1.5 for a plain road |
| `style.css_class` | text | `"road road-closed road-w-medium"` |
| `hover` | text | Words only, no numbers: `"Road A - C (crossing X2). Unclear, shown as closed. Water the satellite saw. Depth class: not computed. Has a bridge. Importance: not computed."` The depth class and the importance are named also when the file leaves them empty. Where the row of the section carries `evidence_note` (a text), that sentence follows last, after one space, as the engine wrote it; it may hold a length ("55 m"), the one place where the hover holds a number, because the page changes no word of it |

Status to style: open is solid white; slow is long yellow dashes; closed is short yellow dashes; unclear is yellow dots; confirmed open is solid white; confirmed closed is short yellow dashes.

Since the dark look of decision 022 (28 Nov 2026) the stylesheet sets the colour of a line again by its class (`css/page.css`, "Road states"): on the screen the same white and yellow, on the dark panel; in the print view ink, where the dash pattern alone tells the states apart. `style.colour` stays what is drawn when no stylesheet is loaded.

`water`:

| Field | Type | Meaning |
|---|---|---|
| `date` | text or null | The chosen date |
| `note` | text | `"Water as mapped for <date>."` or `"The map file holds no water for <date>."` |
| `has_water` | true / false | The map file holds water for the date |
| `deep`, `shallow` | list of rings; a ring is a list of `[lon, lat]` | The two depth classes |
| `classes[]` | list of 2 | `id` (`deep`, `shallow`), `text` for the legend, `css_class`, `pattern` (`dense_hatch`, `light_hatch`), `colour_token` (`water`) |

## 13. `sources`

| Field | Type | Meaning |
|---|---|---|
| `heading` | text | `"Where the numbers come from"` |
| `rows_heading` | text | `"Sources of the data"` (a results file) or `"Labels and sources"` (a scenario folder) |
| `rows[]` | list | The two-column source list. One row: `label` (the left column), `what` (the first line), `source` (the second line, may be `""`), `details[]` (further lines), `title` (hover text, may be `""`), and `provider`, `address` (for the tests). **A results file:** `label` is the provider, `what` the address, `source` `"Licence: ..."`, `details` `["Downloaded: ..."]` (`"not given in the file"` where the file leaves it empty), `title` the checksum where there is one; a row has no label of the five. **A scenario folder:** `label` is the label of the row of `scenario.json`, `what` what it covers, `source` its source |
| `notes[]` | list of text | Empty for a results file (the note of each input stands with that input). For a scenario folder: only the list `screen_notes` of `scenario.json`. **The list `notes` of a folder is the working notes of the data build and is not put on the screen** |
| `notes_folded`, `notes_heading` | true / false, text | More than three notes are folded behind the one line `"Notes of the scenario"` |
| `inputs.show` | true / false | `false` for a scenario without a results file |
| `inputs.heading` | text | `"Inputs of the calculation"` |
| `inputs.rows[]` | list | One per entry of the object `inputs` of the file. `id`; `name` and the unit: **the page's own words for that id** (six ids are known; another id is shown by its id, without a unit); `value` (figure: the most likely value); `range` (figure: low to high, or not computed); `note` (the note of the file, or `""`) |
| `traffic` | object | The traffic of each corridor: `show`, `heading` (`"Traffic of each corridor"`), `available` (some row in either list), `empty_text`, `rows[]`, `more_heading`, `more_rows[]`. From the block `traffic` of a results file, or from `traffic.json` of a scenario folder that has one |
| `traffic.more_rows[]`, `traffic.more_heading` | list, text | The rows of kind `gravity` (the engine's modelled estimate; thousands on Evros and Gabrovo), in the form of `rows[]`; every other kind stays in `rows[]`. `more_heading` is `"Roads with modelled traffic (the gravity estimate)"`, or `""` without such rows. Drawn inside a fold that starts closed (`dom.foldedLater`: the rows are made only when it opens) and stays open over a redraw. The names of the corridors of both lists name the rows of `corridors` |
| `traffic.rows[]` | list | `corridor` (its id); `name` (`"AB: A to B"`, or the names of its two ends where the file gives them); `vehicles_name`, `vehicles` (figure in vehicles per day; "not computed" for a corridor without a value, which gets no euros); `range_name`, `range` (figure: low to high, or null); `at_most_name`, `at_most` (figure or null: the upper limit of a count on a neighbouring stretch, which prices nothing); `kind_text` (`"Kind of value: given"`); `provider_text`; `when_text` (`"Counted in February 2016"`, or `""`) |
| `counts` | object | The traffic counts of `counts.json`: only for a scenario folder without a results file **and without a traffic file**. `show`, `heading` (`"Traffic counts"`), `note`, `empty_text`, `rows[]`. One row: `name`, `station_text`, `counted_name` and `counted` (figure), `range_name` and `range` (figure or null), `when_text`, `use_text`, `use_title` |

## 14. Choices and actions

Choices: `{ scenario, date, option, check_first }`, and `map_fit` (`"whole"` or `"affected"`) only after the user pressed the fit button of the map. `date` and `option` may be null: `prepare()` then takes the first date and the first option of the engine's order. `check_first` is null or `{ section, answer }`. Without `map_fit` the map opens on the affected part.

| Action | Effect |
|---|---|
| `{ type: "choose_scenario", id }` | Sets the scenario; forgets the date, the option, the answer and the fit of the map |
| `{ type: "choose_map_fit", fit }` | `fit` is `"whole"` or `"affected"`; any other word changes nothing. It stays over a change of date |
| `{ type: "choose_date", id }` | Sets the date; forgets the answer |
| `{ type: "choose_option", id }` | Sets the option |
| `{ type: "answer_check_first", section, answer }` | `answer` is `"open"` or `"closed"`; replaces any earlier answer |
| `{ type: "clear_check_first", section }` | Takes the answer back |

`reduce()` always returns a new object and never changes the one it was given. An unknown action changes nothing.

## 15. Where the field names of the results file live

At the top of `js/viewstate.js`, in the object `F`, and nowhere else: a renamed field is a change of one line there (a test checks that no name of the results file is spelled below that object or in a view). The form they describe is `contracts/worked-example.results.json` with `contracts/README.md`. The field names of the map file's `story` block and of the files of a scenario folder (`scenario.json`, `records.json`, `options.json`, `counts.json`, `traffic.json`, `places.json`) are in the same object. The page's own words for the six inputs are in the table `INPUT_WORDS` next to it.

**In the results file and not shown yet:** the corridors of a state (`states[].corridors`: vehicles, extra minutes, extra kilometres and euros per corridor), the people, the route and the extra minutes of each place (`states[].places`: they serve the "For residents" view), `scenario.region`, `totals.output_per_person_per_day_eur` (the same value is in the inputs), `totals.output_exposed_note` (the page uses its own fixed words for the output exposed, section 7), the flooded metres of a section, `traffic[].vehicle_classes` and `background_model`, `road_repair`.

Not in the screen object yet: the audience (`decision` or `residents`), the chosen place, the exports.

## 16. `story`: the three pillars

The demo runs in a fixed order: **past** (after a flood: in which order to repair), **present** (during a flood: what one more day costs and what to check first), **future** (before a flood: which crossing is worth most to keep passable). Which scenario stands for which pillar is said by the data, not by the code.

A map file may hold an optional block (the map file is read by the page only, so the engine's results file is not touched):

```
"story": {
  "pillar":   "past" | "present" | "future",
  "moment":   "After the flood",
  "question": "one sentence",
  "text":     ["a short sentence", "..."],
  "facts":    [ { "text": "...", "label": "Observed", "source": "..." } ]
}
```

| Field | Type | Meaning |
|---|---|---|
| `on` | true / false | `false`: the scenario has no story. Draw nothing; the place takes no room |
| `pillar` | `"past"`, `"present"`, `"future"` or null | Read without regard to capitals and spaces around it. Any other word is null: the page does not guess |
| `pillar_text` | text | `"Past"`, `"Present"`, `"Future"` or `""` |
| `heading` | text | The pillar and the moment: `"Past. After the flood"` |
| `moment`, `question` | text | As the block gives them |
| `text[]` | list of text | The sentences, one per line |
| `facts[]` | list of figures | Each fact as a figure: show `text`, put `title` (label and source) on it as hover text, like every other number |
| `test_data`, `test_data_text` | true / false, text | `true` when the story does not come from the map file but from a story file of the test data (`fixtures/<id>.story.json`, packed by `dimitar/publish.py --fixtures` only); the text then says so and is shown under the facts |

The story is drawn above the lead number by `js/views/story.js`.

## 17. `records`: the records of a scenario folder

Only for a scenario without a results file (`show` is `false` otherwise, and `cards` is empty).

| Field | Type | Meaning |
|---|---|---|
| `show` | true / false | Draw the block |
| `heading` | text | `"Closure records and field reports"` |
| `intro` | text | What these are, and that a replayed record is not a field report |
| `honesty_note` | text | The same note as in section 11 |
| `empty_text` | text | `"No record in this scenario folder."` or `""` |
| `not_placed_text` | text | What the chosen date lists as closed without a place on the map (`closed_but_not_placed` of the date in `scenario.json`): the ids as the file writes them, uncounted; or `""` |
| `not_stated_text` | text | The records whose state on the chosen date is not stated (`state_not_stated`); or `""` |
| `cards[]` | list | One per record: those of `records.json` in the order of the file, then those that `scenario.json` keeps in `records_on_some_dates` (a record whose id is already there is left out) |

One card:

| Field | Type | Meaning |
|---|---|---|
| `id`, `section` | text or null | The record and the section it names |
| `title` | text | What the record is about (`what`); without it, the section id, then the record id; without all three, `"Record without a name"` |
| `kind`, `kind_text` | text | `replay_of_record`: "A written record, replayed". `simulated`: "A simulated what-if". `measured`: "A measured field report". Anything else: "Kind of record: not computed". Always show it |
| `status`, `status_text` | text | `"Recorded as closed"`; the status is read without regard to capitals and spaces; `"Status: not computed"` without one |
| `label`, `label_text` | text or null, text | The label of the record; `label_text` is `"How we know it: not given"` when it has none |
| `time_name`, `time`, `time_text` | text, figure or null, text | "Date or time". With a label: `time` is a figure. Without a label: `time` is null and `time_text` holds the date as the record writes it, to draw as plain text next to `label_text`. Without a date: `time` is a figure that reads "not computed" |
| `holds_now` | true / false | The record holds on the chosen date (then its section and its ring are on the map) |
| `holds_text` | text | `"Holds on: <the labels of its dates>."`; `"Holds on every date of the scenario."`; `"Holds on none of the dates of this scenario."` Where a date of `scenario.json` lists the records that hold on it (`records_that_hold`), that list decides; otherwise the record's own `holds_on`; a record without either holds on every date |
| `on_map`, `on_map_text` | true / false, text | Whether the map file has a line for its section |
| `reliability_text` | text | `"Who speaks: official"`, or `""` |
| `events[]` | list | `date_text` (the date as the file writes it, or `"Date not stated"`), `dated`, `text` |
| `days[]` | list | `name` and `value` (a figure in days). A number carries the words of its key in the file ("Closed until temporary crossing"). The keys whose number is empty give together one line, `"Number of days"` or `"A further number of days"`, that reads "not computed", with the file's reason under the pointer |
| `phone[]` | list | `name` and `value` (figure): the reported position error in metres, the satellite systems used, the number of Galileo satellites. For a measured report all three are listed, "not computed" where the record is empty; for another kind only what the record holds |
| `interference_text` | text | What the phone said about signal interference; `""` when the record says nothing and is not a measured report |
| `notes[]` | list | `name`, `text`: for example "Announced, not found to have happened" |
| `place_text`, `place_title` | text | `"Place on the map: Derived; to confirm by a person"`, and how it was placed as hover text |
| `source_name`, `source_text`, `source_folded` | text, text, true / false | The source of the record, in full. A long one is folded behind the line "Source" |

## 18. A scenario that has a folder but no results file yet

The engine is written by another person, and its results file may not exist for a scenario when the page is opened. `dimitar/publish.py` then packs the small files of the scenario folder (`scenario.json`, `map.json`, `records.json`, `options.json`, `counts.json`, `traffic.json`, and `places.json` for the names on the map; never `network.json` or `flood.json`), and the model holds them in `folders[<id>]`. When a results file exists for the scenario, the results are shown as always and the folder is not read.

What the screen object then holds:

| Part | What it shows |
|---|---|
| `page`, `lead` | `calculated: false` and the one line "The calculation has not run for this scenario yet: no cost is shown." Every figure of the lead and of the numbers beside it reads "not computed" |
| `banner`, `dates`, `notice` | From `scenario.json`: the name, the banner from the kind, the dates |
| `story` | As for any scenario (section 16) |
| `map` | Every line of the map file as a plain road without a status; the sections that records name, with the record's status and the words "from a written record" (or what-if, or field report); a ring at each record; the water of the chosen date if the map file has any |
| `records` | Section 17 |
| `options` | The steps and their days exactly as `options.json` gives them; days that are empty read "not computed"; no total, no bar, no order; nothing is added up |
| `table`, `check_first`, `reports`, `sources.inputs` | `show: false` |
| `sources` | The labelled sources of `scenario.json`; its `screen_notes`, if it has any; the traffic of `traffic.json`, or, in a folder without that file, the counts of `counts.json` |

## 19. The packed data (`data/data.js`)

`window.NEXT_HOUR_DATA = { packed, order, results: {<id>: results file}, maps: {<id>: map file}, folders: {<id>: {scenario, records, options, counts, traffic, places}}, stories: {<id>: story block of the test data} }`. A scenario is in `results` or in `folders`, never in both. `order` lists every scenario by id; with `--first <id>` that id stands first and `packed.first_given` is true (section 6). `packed.sources` names every file that was packed, so that a test can tell when `data.js` is older than a source file.

- `python -X utf8 dimitar/publish.py` packs the engine's results `ivan/results/*.json`, each with `dimitar/scenarios/<id>/map.json`.
- `python -X utf8 dimitar/publish.py --fixtures` packs `contracts/worked-example.results.json` with `contracts/worked-example/map.json`, the hand-made folder `fixtures/after-flood-example.folder/` and the story file `fixtures/worked-example.story.json`.
- Both pack every folder of `dimitar/scenarios/` that has no results file.
- **Nothing of `dimitar/results/` or `dimitar/engine/` is ever packed.**

## 20. The UI pass of 29 Nov 2026 (design plan of that day)

Every field below is **added only where the file holds what it reads**; without it the screen object is as before. Tests: `dimitar/web/tests/ui-pass.test.js`.

| Field | When | Shape and meaning |
|---|---|---|
| `dates.groups` | `scenario.date_groups` lists groups and every date names one of them (`date.group`) | `[{id, name, tag, illustration, items}]` in the order of `date_groups`; `items` are the same objects as `dates.items`. A group with a `tag` is an illustration (`illustration: true`, drawn with `data-illustration="true"`). Drawn as `div.date-groups > section.date-group > h3.date-group-name (+ span.date-group-tag) + div.timeline-dates`. |
| `dates.chosen_label` | with `groups` | The chosen date's full `label`, as written; drawn once as `p.date-chosen-label` (aria-live). |
| `dates.items[].main` | with `groups` | `date.short` where the date holds it (`sub` is then `""`). In groups an item has no `mark` (the group says "what-if" once) and has `group_start` (true where the group changes along the file's order). |
| `lead.what_if` | the date holds `what_if` | `{stamp: "What-if", tag, premise, text, value, more_heading, more_text}`. `what_if.kind` `"flood-map"` reads `return_period_years`; any other kind (or none) is a river rise and reads `river_rise_m`. `premise` is `what_if.premise` as written, or else the page's sentence around the file's number (`text` is the same, kept for old readers). `tag` is "Illustration, not validated" for a river rise, null for a flood map. `more_text` is the date's `what`. Drawn as `span.what-if-stamp` (+ `span.what-if-tag`) inside `p.lead-number`, `p.what-if-line`, `details.what-if-more`. On such a date `lead.sentence` leaves the date's label out, and `rests_on` no longer repeats the premise. |
| `lead.in_doubt` | the state holds `lead_in_doubt` | `{doubt, firm (figures of people_in_doubt / people_firm), grow_doubt, grow_firm (the two numbers, to size the bar), reason (the engine's, as written), rest_text ("<firm> elsewhere"), action (choose_panel "check"), note, more_heading}`. Drawn as `div.lead-split > span.lead-split-doubt + span.lead-split-firm` (flex-grow from the numbers), `p.lead-split-text > button.lead-split-link + span.lead-split-rest`. The note on unclear sections then leaves `rests_on` and stands in `note`, in a fold `details.lead-split-more`. Nothing is subtracted. |
| `check_first.items[].name`, `.title` | always | Never hold a raw section id. A section's `locator` (data) follows the name: "Unnamed road near <place>, <road>". |
| `check_first.items[].loss.sides[]` | always | `{id, if_text ("If we treat it as closed and it is open:" / "If we treat it as open and it is closed:"), computed, plan_text, added, added_name, change, change_name}` (`name` is gone). `loss.not_costed` (true where neither side is computed) and `not_costed_text` (since the fix pass, section 21: "Cost of a wrong guess: not worked out for this date."). Drawn as `div.wrong-status > div.wrong-row > span.wrong-if + span.wrong-then`, in sight; the plans go into the row's details; a not-costed row draws `not_costed_text` as one muted line `p.check-line.note` in place of the two rows (no tag in its heading since section 21). |
| `check_first.summary` | more than one section and none changes a number shown | `{text ("<n> sections to check. On this date none of them changes the numbers on its own."), fold ("Show them"), open, open_text, closed_text}`; the intro is then its first sentences only. Drawn as `div.check-summary` with `details.check-list` of compact rows `li.check-row`. |
| `reports.elsewhere` | no report holds on the date and one holds on another | `{text ("1 field report holds on <short or label>"), button ("Show it"), action (choose_date of the first such date)}`; `other_dates_text` is then `""`. Drawn as `p.reports-elsewhere > button.reports-elsewhere-go`. |
| `reports.cards[].section_name` | the report holds `place` | The place, with its Latin form. |
| `reports.cards[].sky` | the report holds `sky` | `{name, points: [{x, y, galileo, used, name}], hdop: {name, with_name, without_name, with, without, with_width, without_width} or null, details_heading}`. x and y place a satellite on a 100 x 100 plot from its azimuth and elevation (radius 45 x (90 - elevation) / 90, north up): placement, not a result. Drawn as `div.report-galileo > svg.sky-plot (circle.sky-ring, circle.sky-sat, path.sky-sat-galileo; is-used / is-unused) + div.sky-text > p.galileo-sentence + div.hdop > div.hdop-row > span.hdop-name + span.hdop-bar + p.galileo-limits`; the label/value lines move into `details.report-details`. |
| `options.rows[].same_as`, `options.same` | an option holds `same_as` naming another option on the list | `same: {text ("<n> options change nothing on this date"), ids, names}`; the chosen option keeps its row. Drawn as `details.options-same`. "How sure the choice is" is always a fold, `details.options-sure`. |
| `table.rows` | always | `no_route`: unit "a day now · in total for an option"; `exposed`: "Output at risk, at most", unit "EUR; a ceiling, never added to the detour cost". |
| `map.water.channel`, a class `channel` | the map's water of the date holds `channel` | Rings of the river in its channel; class `{id: "channel", css_class: "water water-channel", key_class: "key-water-channel", pattern: null}`: a solid fill, no hatch. |
| `map.sections[].over_channel`, `.arch_at` | the section holds `over_channel: true` | An arch (`.bridge-arch`) at `arch_at`, the middle of its line. Its hover starts "River under the bridge, not on the deck (published map). Unclear until someone looks." and the engine's `evidence_note` follows on a new line (`\n` in `hover`). |
| `map.coverage` | always (`show: false` unless the date's `water_evidence.road_km` is an object) | `{show, name, parts: [{id: dry|wet|unjudged, grow, text}], text, title, how, sentences}`. Drawn under the chips as `div.coverage > span.coverage-name + div.coverage-bar > span.coverage-dry|wet|unjudged + span.coverage-text + details.coverage-how`. Where it shows, the evidence sentences leave `rests_on`. |
| `map.notes_heading` | always | "About this map": the map's notes (water, backdrop, settled areas, widths, fit) stand as `li.legend-note` in one fold `details.legend-notes-fold` of the legend. |
| `credits.lines[].title` | the flood line | "Product <id>": the product id is the hover, not the line. A source row's own `credit` text stands for it in the "Other data" line in place of its provider. |
| `help.items` | always | Gains "Where the water on the map comes from". |

Not built in this pass: the Global Flood Monitoring layer with its chip (`water.gfm`, action `toggle_layer`), and the gaps on the slider between groups.

## 21. The fix pass of 29 Nov 2026 (the page read like a database)

The rule of this pass: **a figure the file does not hold is left out of a headline place, never drawn as a big "not computed" and never as 0.** Tests: `dimitar/web/tests/fix-pass.test.js`.

| Field | When | Shape and meaning |
|---|---|---|
| `second[]` | always | Leaves out every item whose `value` the file does not hold for this date (section 7), so the list may have fewer than 4 items, or none. |
| `second[].ceiling` | the item `exposed` | `true`: the number is a ceiling, never added to the detour cost. The row gets the class `second-ceiling`; the stylesheet draws its figure muted and at the note size. Absent on every other item. Its words are "of output at risk, at most: a ceiling, never added to the detour cost"; `name` is "Output at risk, at most", the name the options and the table use too. |
| `lead.before_text`, `case_line.before_text` | an answer to "check first" is on show | The figure of the date without the answer, as the file holds it: `"700 people cut off before your answer"`, or, where the date cuts nobody off, `"<n> EUR per day of detour cost before your answer"`. `""` without an answer, where the file holds no such figure, or where it equals the lead number on show. `case_line.before_text` is the same text; the view draws it as `p.case-before` under the line of the case. |
| `panels.notes[].before_text` | a note of `kind` `answer` | `case_line.before_text`, so the tabs `check`, `options` and `numbers` show the change too; drawn as `strong.case-before` ("Was: ...") after the note. `""` where there is none. |
| `sources.traffic.rows[].name_title` | the two ends of a corridor are not places of the file | The node ids behind the row, as hover text of `p.count-name`: `"AB: A to B"`. `name` is then the corridor's id, in words where it has the shape `road-<class>-<number>-<from>-<to>` (`"Road I-5, North to South"`), else as written. `""` where `name` already holds place names. The `corridors.rows[].name` take the same names. |
| `reports.cards[].sky.key_text` | the report holds `sky` | A key in words, drawn under the plot as `p.note.sky-key`: `"◆ Galileo · ● other systems · hollow = not used"`. Without a `galileo_sentence` the card keeps the lines "Satellite systems used" and "Galileo satellites" in sight. |
| `check_first.items[].loss.not_costed_text` | `not_costed` | "Cost of a wrong guess: not worked out for this date.", one muted line. The "If it is closed / open" lines leave out a figure the file does not hold. |
| `rests_on.notes[]` | a hypothetical scenario (`banner.hypothetical`) whose unclear sections all stand in modelled water | `"<n> road sections stand in modelled water and count as closed until someone checks them."` with no clause on the satellite: no satellite looked at a what-if. A real scenario keeps "On none of them did the satellite see water ...". |
| `table.rows[]` (view only) | always | `js/views/table.js` drops a row none of whose cells the file holds; a single missing cell shows "—" (`span.fig.fig-missing`) with the reason as its hover text. The screen object is unchanged. |

The date slider of `view-dates` sends its choice on `change` (when it is let go), not on `input`: a redraw at every step took the slider from under the pointer.
