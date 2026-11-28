# Plan for slice D2: the page (tasks T5a and T5b)

- Date and time: 28 Nov 2026, 15:53 EET
- Status: **in execution.** Dimitar asked in chat at 15:49 to start the page at once, against an example file, without waiting for Ivan's example (T1b) or stylesheet (T5c). Written by Dimitar's assistant. **It holds no code.**
- Slice: D2 of `docs/SPEC.md`, section 8.4, size M. Serves requirements S1-S9, S12, H1-H3. Operating order: `dimitar/CLAUDE-SINGLE-SOURCE.md`, steps S5 and S6.
- Owner: Dimitar. Everything is written inside `dimitar/web/` and `dimitar/publish.py`.

## 1. Understanding

**Goal in one sentence:** one page that opens from disk with the network off and shows a results file and a map file: the map for the picture, the numbers in a chart and a table, a "check first" block, the field reports.

- The page computes nothing. It picks, formats and scales numbers that the results file already holds (requirement S1).
- Ivan's example of the results file does not exist yet. So the page is built on our own example in the form of `docs/SPEC.md`, section 4.4. **The exact field names are our guess until task T1c.** They are read in one place of one file, so that a change of name costs minutes.
- Ivan's stylesheet does not exist yet. The page starts with its own small stylesheet that uses the colours and sizes of `docs/design/DESIGN.md`. It is replaced by Ivan's in step S6.

## 2. Questions asked once, with the answers

| # | Question | Answer (Dimitar, in chat, 28 Nov 2026, 15:50) |
|---|---|---|
| 1 | Rows in `docs/stack.md` for Leaflet 1.9.4, Node.js and pandas? | Yes |
| 2 | Download the two Leaflet files into `dimitar/web/vendor/`? | Yes. Done at 15:52: `leaflet.js` (144 KB), `leaflet.css` (15 KB), and its licence text |

## 3. Structure (from `docs/SPEC.md`, section 4.5)

Plain script files loaded in order from `index.html`. No modules that import each other, no framework, no build step, nothing from the internet.

| File | Layer | What it does | What it must not do |
|---|---|---|---|
| `dimitar/publish.py` | Packaging | Copies each results file and map file into `dimitar/web/data/data.js` as one script file, because a page opened from disk may not read data files | Change any number |
| `js/model.js` | Model | Holds the results and the maps exactly as loaded | Change them |
| `js/viewstate.js` | View state | Remembers the choices (scenario, date, option, the answer to "check first"). From the model and the choices it prepares one plain object, "the screen": every text, number, bar length, line style, label and source that will be shown. Works in a browser and in Node.js | Touch the page or the map tool; add up money |
| `js/views/*.js` | Views | Draw the screen object: `map.js`, `headline.js`, `options.js`, `table.js`, `checkfirst.js`, `reports.js`, `sources.js`. Send every click back as an action | Arithmetic; reading the results file |
| `js/app.js` | Wiring | Starts the page; after each action asks the view state for a new screen and lets every view redraw | Keep a copy of a choice |
| `css/page.css` | Look, for now | The colours, sizes and line patterns of `docs/design/DESIGN.md` | - |
| `vendor/` | Map tool | Leaflet, one plain script | - |
| `tests/viewstate.test.js` | Tests | Run with `node --test` | Need a browser |
| `fixtures/` | Example files | The worked example as a results file; a second example with several dates and ranges, clearly marked as test data | Be shown as results |

**Two rules that prevent known mistakes:**

- `map.json` keeps positions as longitude then latitude. The map tool wants latitude then longitude. The swap happens in `js/views/map.js` and nowhere else.
- A value that the results file does not hold is shown as "not computed". Nothing is filled in.

## 4. The agreement between the view state and the views

The view state offers three functions. `initial(model)` gives the first choices. `reduce(choices, action)` gives the choices after one click. `prepare(model, choices)` gives the screen object. All three are plain: the same input always gives the same output.

Actions: choose a scenario; choose a date; choose an option; answer "check first" for one crossing as open or closed, or take the answer back.

The screen object holds, each ready to draw: the banner; the list of scenarios and of dates with the chosen one marked; the test-data notice if the file is an example; the lead number with its unit, its sentence, its range, its label and source; the second numbers; the line that says which case is on show; the option rows (name, total, range, the three bar shares, the range line, how sure the choice is, the "pays for itself" sentence); the table (head and rows); the "check first" list with the current answer of each; the field-report cards (kind, time, reported error, satellites, Galileo satellites, the limit, the verdict); the map (each section with its line, line style, width and hover text; the water areas; the place names; the area to show); the sources; the sentence "detour cost, one part of the indirect loss".

## 5. Steps

The command that shows a step is done: `node --test dimitar/web/tests/` and, for the page itself, opening `dimitar/web/index.html` from disk with the network off.

| # | Step | Files | True afterwards | Minutes |
|---|---|---|---|---|
| 1 | The example results file, the packaging tool, the model and the view state, with tests | `fixtures/`, `publish.py`, `js/model.js`, `js/viewstate.js`, `tests/viewstate.test.js` | The worked example goes in; the screen object comes out with 30,360, 68,220 and 110,460 euros; a missing value comes out as "not computed"; the tests pass in Node.js | 40 |
| 2 | The views, the stylesheet and `index.html` | `js/views/*.js`, `js/app.js`, `css/page.css`, `index.html` | Every part of the screen object is drawn; the map shows roads, water and names from our own map file on the blue field; no number is computed in a view | 40 |
| 3 | Put together and try from disk | all | `index.html` opens from disk in a browser without a network; no error in the browser's log; a click on a date, an option and a "check first" answer changes the screen | 10 |
| 4 | Review, fixes, a last check | - | The findings of the review with grade A are fixed | - |
| 5 (step S6 of the operating order) | Ivan's stylesheet and Ivan's results file replace our examples | `publish.py`, `index.html` | The page shows Evros 2026 from the engine's file | 60, later |

## 6. Checks for the whole slice

1. `node --test dimitar/web/tests/` passes.
2. `dimitar/web/index.html` opens from disk with the network off, and the browser's log has no error.
3. A search of `dimitar/web/js/views/` finds no sum, product or percentage of money.
4. A search of `dimitar/web/` (outside `vendor/`) finds no address on the internet.
5. Every number on the screen shows its label and source when the pointer is over it (tried on five numbers).
6. The example data are marked on the screen as test data.
7. A person outside the team answers in ten seconds: "What does this flood cost per day, and where?" (needs a person).

## 7. Out of scope now

- The "For residents" view, the closures file, the export for spreadsheets and the print view (steps S8 of the operating order; cut first).
- Any change to the engine's file or to Ivan's folders.

## 8. Risk

| Risk | Early sign | Fallback |
|---|---|---|
| Ivan's results file has other field names than our example | His example (T1b) appears | The names are read in one place of `js/viewstate.js`; change them there and rerun the tests |
| The browser refuses a file when the page is opened from disk | Step 3: an error in the browser's log | `publish.py` already packs the data as a script; the stylesheet and the map tool are inside `dimitar/web/` |
| The map is unreadable with 8,000 road pieces | The Evros map file is slow to draw | `map.json` holds only the main roads and the pieces that touch water (plan of slice D1, choice 3) |
