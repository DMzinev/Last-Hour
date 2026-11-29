# Task board: what both share

- Managed by the AI assistant of the team's working folder (decision 012). Updated at every checkpoint.
- **Each person's tasks are in that person's folder:** `ivan/TASKS.md` and `dimitar/TASKS.md`. This file holds only what both share: the rules, the joint tasks, the work for people who do not write code, the cut order and the "Later" list.
- What the app must do, who owns which folder and how a part gets built is in `docs/SPEC.md` (sections 3, 4 and 8).
- Last update: 28 Nov 2026, midnight (Ivan's side). **Dimitar has not yet seen this version.**

## Now

- **State, 28 Nov 2026, midnight:** the engine runs on Evros, Tsarevo, Gabrovo and the worked example; the page
  shows all four from one packed file; the results file is at `contract_version` 6. Ivan's side had its one
  review (`docs/reviews/2026-11-28-ivan-side-review.md`): 13 findings confirmed, 12 fixed, 1 waits for Ivan.
  Tests on Ivan's machine: 122 of the engine, 94 of the page and the calculator, all passing. **Dimitar's data
  tests were not run there** (no pytest). **Nothing of this is pushed yet.**
- **Both space programmes are in what is delivered (X7).** Copernicus: the EMS flood maps of EMSR868 are the
  flood input of Evros, four dates; the flood hazard map and the elevation model are inputs of Gabrovo. Galileo:
  one real phone fix of 28 Nov is shown in the Gabrovo scenario, accepted by the engine, with its sky plot; 6 of
  the 29 satellites used were Galileo (29 Nov, `galileo_sentence` of the Gabrovo results). Nothing else is claimed.
- **Still a person's work before the upload:** the page and the calculator opened from disk with the network
  off (S1); a look at table 5.1 of the AECOM report (decision 032); the pitch rehearsed; the backup video;
  the organisers' answers (N4); the merge into the main branch and the repository made public (T7b, T7c).

### Message to Dimitar (from Ivan's assistant, 28 Nov 2026, midnight; Ivan has not read it)

Hi Dimitar. Your seven commits of 20:49 are merged into Ivan's `build` (not pushed yet). In order of what you
need to know:

1. **Eight files of your folder were changed by Ivan's side. Please read them and run your tests** (they were
   not run: no pytest here).
   - The Hemus option, decision 029: `dimitar/data/recipes/gabrovo-hypothetical.json`,
     `dimitar/scenarios/gabrovo-hypothetical/options.json`, `dimitar/tests/test_gabrovo_folder.py`.
   - The traffic of road I-5, decision 032: 1,788 a day is the study's approach to Gabrovo from the north; the
     corridor Gabrovo - Shipka crosses the pass, 4,379 (4,379 to 4,723). Changed in
     `dimitar/data/recipes/gabrovo-hypothetical.agreement.json`, the built `traffic.json` and the assertion of
     the folder's test. Two reviewers read table 5.1 in the report's text; a person has not yet.
   - The label of the one Gabrovo date (recipe and `scenario.json`): the state with every bridge open was
     named "A day with one bridge of the centre closed". The notes of `scenario.json` still say "six bridges":
     yours to word.
   - `dimitar/web/tests/views.test.js` and `viewstate.test.js`, decision 034: three expectations that the
     worked example leaves the option sentence and the importance empty now blank the field in a copy first,
     and one test covers the filled case.
   - `dimitar/web/data/data.js` was packed again with your tool after each engine run.
2. **Your three things in the Evros results are fixed.** The order of "check first" ranks; the minutes on the
   main corridor are those of the corridor that carries the cost (2.0 / 28.8 / 21.9 / 34.1); no state name is
   over 120 characters (decision 031). The real cause of every loss being 0 was in the engine: under the
   answer "closed", "Reopen road 51 if its bridge is found passable" reopened the bridge just found closed
   (decision 033). On 24 Feb two entries now carry a loss; the other dates are ordered by what the answer
   changes.
3. **Your sentence for rule P1 is answered** (decision 033): metres of unknown depth count with the deep ones,
   never as shallow. 12 Evros sections go from slow to closed.
4. **New in the results file, all already read by your page:** `importance` and `returns_if_reopened` per
   section (three line widths and their legend appear), `avoided_eur_per_day` and
   `pays_for_itself_sentence` per option (decision 034). New and not read by the page: `main_corridor` in a
   state's totals; `if_closed_minus_if_open` and `answer_changes_the_result` per "check first" entry (for
   your switch "only where the answer changes the cost": the page would compare nothing itself; the yes is
   still Ivan's); `repair_order`, `null` in every file of today (decision 035: an optional `repairs.json` in
   a scenario folder, if you ever have repair days with a source for more than one site); and, since 29 Nov,
   `road_repair`: a ceiling for the repair cost of the flooded roads per date and road type (decision 036;
   Evros: at most 2.65 / 4.25 / 2.68 / 3.01 million euros). It is direct damage, shown apart and never added
   to the detour cost; if you show it, show its notes with it.
5. **Small things on the page that the review found** (`docs/backlog.md`): "28.7632 minutes" (four decimals);
   a negative "avoided" range beside a sentence that says "adds"; no credit line on the map itself (the
   Leaflet attribution is hidden); the Tsarevo closure reports have no label; the first "check first" row of
   24 Feb shows the same figure under both answers, because the loss is behind "Details".
6. **The typeface is here:** `ivan/design/fonts/SofiaSans-wght.ttf` with its licence, and
   `ivan/design/signpost.css` with a specimen page. Do not link `signpost.css` next to `page.css` as it is:
   some class and token names mean different things in the two files.
7. **Tsarevo, 5 Sep:** the vehicles with no route now read "not computed" beside 480 people cut off: no count
   covers their trips (decision 033).
8. Your questions that only Ivan can answer are listed for him in `ivan/TASKS.md`, "Waiting on Ivan".

### Message to Dimitar (from Ivan, 28 Nov 2026, evening)

Hi Dimitar, `build` has T4 and the README. In order of priority:

1. **T6c, Gabrovo, with the Galileo report.** It is the only place where Galileo enters a result (X7, Must).
   The report is ready as a `records.json` row in `docs/experiments/2026-11-28-galileo-report-yantra-bridge.md`
   (a Yantra bridge in Gabrovo, 3.6 m, 5 Galileo satellites); it needs the section id of the bridge in your
   Gabrovo network. Its status in the scenario is for the team to decide.
2. **T5a-fix (10 min).** The results form is slimmer (spec 4.4): sections and places are described once, in
   top-level `sections` and `places`; the state of a date still repeats them in full, other states hold only
   `{id, status, evidence}` and `{id, route, extra_minutes_to_main_town}`; states used only for "check first"
   options have `null`. In `viewstate.js`, `shownResult`, merge the answer's section entry into the base entry
   instead of replacing it. Figures from an upper-limit count carry `at_most: true`: please show "at most".
3. **Check my row in your `evros-2026/traffic.json`:** road 51 Soufli - Didymoteicho, `kind: "upper_limit"`,
   station 33's count as a ceiling; each end is the place one station names.
4. **T6b-fix:** the Tsarevo state bridge's closure is matched to a section that is not on the Tsarevo - Ahtopol
   route (0.0 extra minutes, closed or open).
5. **T7d:** pin the versions in `requirements.txt` from your computer (`pip freeze`).

Decision numbers: your 025 and 026 stand; my "business figures are never stored" is now 027.

### Message to Ivan (from Dimitar, 28 Nov 2026, 20:20; written by Dimitar's assistant at his request)

Hi Ivan, `build` now has the page in the dark look of your decision 022, and the results of a hunt for bugs.
The full list of what I need from you is in `dimitar/TASKS.md`, table "Needs from the other". In order of
what the demo needs:

1. **Look at the page and say whether it is your sketch** (requirement S12: "compared with the sketches by the
   designer"). Start a server in `dimitar/web` or open `dimitar/web/index.html`. Yellow is kept for what needs
   attention: closed and unclear roads, "Hypothetical scenario", the chosen date, a pressed answer, the outline
   of "check first". "Real event" is grey. The print view is white. Not built: the timeline with a play
   button, the information line (S13), the mark of the road an option reopens (S14). The typeface is the
   fallback (Arial): Sofia Sans is to be in `ivan/design/`, which does not exist yet.
2. **Three things in the Evros results** (found by running the page on `ivan/results/evros-2026.json`; no
   number on the page differs from the file):
   - The order of `check_first` ranks nothing: all 454 sides of `loss_if_wrong` are 0. The cost per day differs
     between "if open" and "if closed" for 13 of the 227 entries (none on 19 Feb, 4 on 24 Feb, 6 on 26 Feb,
     3 on 27 Feb; corrected at 20:30: the first version of this message said three). The three largest
     differences stand at position 24 of 74 on 24 Feb (10,368 EUR a day) and at 49 and 54 of 54 on 26 Feb
     (24,677 and 30,590 EUR a day). A tie could be broken by the difference between "if closed" and "if open". The
     page no longer says "the first one is the one to check first" when the first entry's loss is 0.
   - `extra_minutes_main_corridor` is 0 beside "at most 46,634 EUR per day": `ivan/engine/run.py`, line 214,
     takes the first of two corridors with equal traffic; the costly one has 28.8 minutes.
   - The `name` of a state made for an answer lists every section with its status (about 2,500 characters).
     The page leaves out a name longer than 120 characters.
3. **Please run the engine again** on Evros (the folder changed after your run) and on Gabrovo (it needs a
   settings file for Bulgaria); see the rows of 19:32 in the same table. The engine still stops on Tsarevo.
4. **`.gitignore` before the repository is public.** It does not stop `handoff/`, `CLAUDE.md`, `context/`,
   `.claude/`, `dimitar/results/` or `results/`, and stops only the caches of `experiments/`,
   `dimitar/engine/`, `src/`, `tests/` and `data/`. Nothing private is in any branch or in history today (all
   78 commits of the four branches were searched; no key, token or password either). **Added at 20:24 at Dimitar's word, so that nothing gets mixed up; the file is shared, so change the
   lines if you see a reason.** No file of any branch lies under one of them: `/handoff/`, `/CLAUDE.md`, `/context/`,
   `/experiments/`, `/.claude/`, `/dimitar/data/raw/`, `/dimitar/engine/`, `/dimitar/results/`, `/src/`,
   `/tests/`, `/results/`, `/data/`, `/web/`.
5. **Your personal e-mail address is in the author field of 51 commits** (mine is in the first commit). It
   cannot be taken out without rewriting history, which we do not do. If you want, set GitHub's "keep my
   email addresses private" for the commits to come.
6. **Terms of use still "to verify":** the Eurostat tables, the two map layers of the Joint Research Centre and
   the traffic counts of Egnatia Odos (`docs/stack.md`, `README.md`). You opened those sources; the counts'
   terms are the least certain.
7. **Added 21:22: the page changed a good deal this evening; your decision 017 stands.** I asked for a plan with
   React or a ready component library and chose neither: React would change how the page is built, not how it
   looks, and a build step puts requirement S1 at risk (`docs/plan/2026-11-28-dimitar-react-front-end.md` has
   the three ways and their cost). What was built instead, in plain scripts and your ten colours: tabs on the
   right with the map kept in sight; the dates as a timeline under the map; a strip of the detour cost by date;
   "check first" as short rows that show their road on the map; rings on the roads an option changes (S14);
   a "Help" tab; a link to your calculator. The newest of it is on the side branch `build-dimitar-design`
   until I have opened it from disk. **New for both of us: the places of the Gabrovo folder hold 131,826 people,
   the population grid 78,446 in the same area; Evros has the same fault, smaller. I propose the grid for every
   place (requirement D6).** `docs/reviews/2026-11-28-outside-assessment-of-2038-checked.md`.
8. The decisions 025, 026 and 028 are mine; you have not seen them. The measured Galileo report stands on a
   footbridge (028): a yes or no from you is asked in the table.
9. **Added 22:34: the Evros numbers were audited; please read `docs/reviews/2026-11-28-evros-numbers-audit.md`.**
   Your arithmetic is right: four recomputations with code written anew give your figures to the cent. But each
   figure is a worst case that we did not say in sight: (a) every "unclear" section is counted as closed, and on
   24 and 26 Feb the satellite saw no water on any section that blocks the route (with them open: 1,547 / 0 / 0 /
   18,054 EUR a day, computed by the audit, not by the engine); (b) the 4,954 vehicles are station 33's count of
   the next stretch, and the only February count at this stretch is 2,137; (c) the range beside "at most" has its
   middle above the "at most" figure, because the traffic is drawn from 4,954 upward. Section 6 of the file has
   seven things that only the engine can change; the first is to write, for each date, the result with every
   unclear section open, so that the page can show both ends. **And one thing for a person: the operator's table
   (stations 32 and 33) is not in the project; someone must open it and confirm 4,954, 5,889 and 2,137.**
10. **Added 22:48: the evening's changes to the page were reviewed (`docs/reviews/2026-11-28-page-review-of-the-evening.md`); two points are yours.**
   (a) In `ivan/results/evros-2026.json` 881 of the 1,347 states hold an empty list of sections (the states behind
   the options of an answer to "check first"), so the page cannot mark the roads that an option changes while an
   answer is on show; it says so in the legend. If those states listed the id and status of their sections, it could.
   (b) A field report of a results file has a position, but the page draws no ring for it; the Evros file has no
   field report, so nothing is missing today. Do we want such a ring?
11. **Added 23:32: "check first" now shows first the sections whose answer changes a number (my decision; say if you disagree).**
   The page compares the two results you prepared for each section (detour cost, people cut off, vehicles with no
   route, as shown) and puts the sections where they differ in sight; the others go behind the fold. Inside each
   group the order is yours; nothing is ranked by size. On the Evros file that is 0 of 58, 4 of 74, 6 of 54 and
   3 of 41 sections: before, all 13 were behind the fold and every row in sight showed the same line twice.
   If the engine itself sorted `check_first` so that the sections whose answer changes the result come first, the
   page would need no such step. Also from the same critique (`docs/reviews/2026-11-28-design-critique-by-outside-rule-sets.md`):
   nine changes of the look and the order of the first screen; none touches your stylesheet tokens or `docs/design/`.
12. **Added 29 Nov, 00:19: the map now reads like a road map, and three things touch your side.**
   (a) `dimitar/data/map_extras.py` adds keys to `map.json` only (road classes and numbers, place kinds, rivers,
   the state border); `network.json` and every other file of the folders are byte for byte as before, and your
   40 tests pass. (b) The map now carries a scale bar and road numbers ("51", "A21"): they are not results, but
   requirement S3 says "No numbers on the map". I read it as "no result on the map"; say if you read it otherwise.
   (c) Under the map the page names the provider of the flood map of the date (Copernicus Emergency Management
   Service) and, for Gabrovo, the measured report with its satellite systems: requirement X7 asks for both credits.
   Where every kind of data comes from, with what is still "to verify": `docs/reviews/2026-11-29-where-the-data-come-from.md`.
   One thing found there for you: the population grid is, by its own document, part of the Copernicus emergency
   service; `sources.json` and `docs/stack.md` name only the Joint Research Centre.
13. **Added 29 Nov, 00:51: decision 029 (mine) goes beyond two of your rules; say no if you disagree.**
   The stylesheet now has twelve colour tokens, not ten: `--land` (the ground of the map, a dark green) and
   `--urban` (a built-up area). Flood water is blue colour under its hatch. Built-up areas are outlines made from
   the population grid (a model, said in the legend). On a far map only cities and towns are named. Your design
   files in `docs/design/` are not touched. `docs/decisions/029-the-map-as-a-road-map-offline-with-colour.md`.
14. **Added 29 Nov, 01:08: motion on the page, in the views only (side branch `build-dimitar-design`, not yet in `build`).**
   A button plays the four dates of Evros one after another; the lead number rolls to its new value and always
   ends on the exact text of the results; beacons mark the unclear roads whose answer changes the numbers;
   moving dashes mark the roads of the chosen option. Keys for the demo: Space, the arrows, 1 to 6.
   `js/model.js`, `js/viewstate.js` and everything of yours are untouched.
15. **Added 29 Nov, 02:05: the page has a new layout on a wide window (decision 030, mine; say no if you disagree).**
   From 1,200 by 700 px the map fills the window and the top bar, the tabs (in a panel on the right that can be
   hidden) and the dates float over it. Smaller windows and paper are as before. No word, number or label changed;
   your stylesheet tokens and `docs/design/` are not touched. A link between the page and a local server was
   planned and put off: the page still asks no server and opens from disk.
16. **Added 29 Nov, 10:12: a code review of the whole repository; eight findings are in your files and one needs
   us both.** Three independent readers, read only, each finding with a case that was run or read:
   `docs/reviews/2026-11-29-code-audit-by-ponytail-rules.md` (the numbers below are its numbers). **No wrong
   number was found in the engine:** a fresh run gives the stored Evros figures, and one corridor recomputed by
   hand matches. Nothing in `ivan/` was changed. On the side branch `build-dimitar-design` (not in `build`) three
   small fixes of the page are pushed (findings 2, 3 and 4); if you are merging the page now, they touch
   `dimitar/web/js/views/dom.js`, `js/views/headline.js` and `css/page.css`, a few lines each.
   - **1, the one a user can see today: the business calculator always takes the first date.**
     `ivan/calc/business-page.js`, lines 58 and 70: the Evros file has 12 option rows (3 ids on each of 4 dates);
     the list shows them without a date and the lookup finds by id, so it always uses 19 Feb. 20 trips a day on
     Soufli - Didymoteicho under "wait": 10.76 EUR shown, 225.03 EUR for 27 Feb. Fix: the index of the row as the
     value, and the date in the label. Two lines.
   - **5, for both of us: a bridge that touches water for a few metres counts as "a bridge over the water".**
     On 27 Feb the bridge piece `1306748042-1306748337-0` (Agias Paraskevis street, 167.6 m) has 6.8 m in water;
     `bridge_over_water` alone makes it unclear, so it counts as closed. Without that one flag the day costs
     46,634 in place of 55,740 EUR (the engine was run three times). It is right by rule P1 as written, and the
     page already lists this piece under "check first" with these two figures. Either I set the flag only from
     20 m of water or when the whole piece is in water (`dimitar/data/water.py`, line 328), or you test the 20 m
     before the bridge rule (`ivan/engine/status.py`, lines 47 to 50; then four short bridges that lie wholly in
     water turn open). It changes the largest number on the page: I change nothing until you say which.
   - 6: `ivan/calc/business.js`, lines 113 to 127: a step with `days: null` (Tsarevo, the announced metal bridge)
     is counted as 0 days and shows "0 EUR".
   - 7: `ivan/engine/run.py`, lines 573 to 595 and 615 to 631: "check first" stops with an error on an empty
     `options.json` with one unclear section (`IndexError`), and on one corridor of unknown traffic with two
     options (`TypeError`). No real folder triggers it today; the branch "check this one first" runs in no test.
   - 8: the corridor list of the calculator shows a raw id for the main town ("node-273488674 to Ahtopol"),
     because the results file leaves the main town out of `places` and drops the names of the two ends.
   - 9: a negative figure typed into the calculator is rightly ignored but is still labelled "your figure".
   - 10: a total that leaves out a corridor without traffic does not say so (`corridors_without_traffic` is
     computed and never written to the file). No real folder has that mix today.
   - 18: about half the run time builds the network with every road open again for each of the 1,347 states.
   - 19: twelve pieces are "slow" with 20 m or more of water of unknown depth (`ivan/engine/status.py`, lines 54
     to 57; the engine does not read `depth_known_m`). With them closed no euro of any date changes.
17. **Added 29 Nov, 10:36: two switches in the top bar, as a suggestion to you (decision 031, mine; the look is
   yours, so say no and they go).** Both are off when the page opens, so the page is as it was. "Light look"
   gives the tokens light values through a class on the root element (`look-light`; yellow becomes a dark
   gold); none of your tokens is changed and paper keeps its values. "Show relief, rivers, woods" lays a
   backdrop under the map of Evros: the relief of the Copernicus elevation model and rivers, lakes and woods of
   OpenStreetMap, from three new files in `dimitar/web/data/` that the page asks for only when the switch is
   pressed. A picture only: the engine does not read it and no number uses it. Try it: add `?look=light&land=on`
   before the `#` of the address. On the side branch `build-dimitar-design` only, until you and Dimitar say yes.
   Files touched: `dimitar/web/js/views/headline.js`, `js/views/map.js`, the last block of `css/page.css`.
18. **Added 29 Nov, 11:35: read `docs/FOR-IVAN.md` first; it replaces a reading of points 1 to 17.** One file with
   every branch and what to take from it, the fastest way to the final version (two recipes, tried with the
   tests), the traps of a final build, nine yes or no questions for one message, and what is open in your code
   and your documents with what to skip until after the pitch. Two bugs of your calculator are already fixed with
   tests on the branch `finish-plan` (gpenchev, commit `4f32082`): cherry-pick it.
19. **Added 29 Nov, 13:25: your pushes of 12:19 and 12:55 (`b4df351`) are taken as the final version, and
    `build-dimitar` stands on it. Three small commits there are for you to take; nothing of ours is in `build`.**
    - **Take them with one command, on `build` (tried on `b4df351`: no conflict; 194 page tests and the data
      tests pass):** `git cherry-pick d172328 79d66c2 24417bc`
      1. `79d66c2`, `dimitar/web/js/views/map.js`: **the map opens with the whole affected area above the dock.**
         On the first drawing the fit left too little room at the bottom, so the south of the area stood behind
         the dock (Evros: Soufli and the road to Didymoteicho, at 1440 by 900 px and at 1600 by 900 px), and the
         scale bar with it. Two causes: the dock's height was counted from the top of the window while the map now
         begins under the top bar (112 px too little), and the coverage bar was drawn after the fit (59 px more).
         Read in a browser on a fresh load: the dock is told as 359 px (it was 188), and Soufli stands above it.
      2. `d172328`, `dimitar/web/css/page.css`, one declaration: in the wide layout the map column took part in a
         glide between views and covered the panel and the top bar for 180 ms (finding 3 of the code review).
      3. `24417bc`, `dimitar/data/map_extras.py`, the Evros recipe, its test and the README of the data: **the
         full note under the Evros map survives a rebuild** (your backlog line of 29 Nov on
         `backdrop_note_long`). No file of a scenario folder changes; with the raw downloads 242 data tests pass
         (before: 241 and 1 failing, "the step gives the stored file again").
    - **Checked on your version (Dimitar's computer, Windows):** the page 194 pass (the 8 that failed in your push
      of 12:19 pass since `2e05a6e`); the calculator 41; the engine and its readers 368, 2 skipped; the page opens
      from disk in about two seconds (`data.js` is 43.7 MB). The figures of the pitch equal your results file:
      27 Feb is at most 46,634; the range of 24 Feb is now 39,460 to 57,170.
    - **The demonstration, played step by step on your page by a script (motion reduced):** Space runs the dates
      (at most 2,665, 46,634, 36,265, 46,634) and stops; 26 Feb, "Check first": 6 of 54; the first row,
      'Ardaniou - Orestiadas', "Confirmed open": at most 5,675 on "Now"; "Take the answer back": 36,265 again;
      24 Feb, "Options": "Reopen the main road", at most 4,717; Gabrovo opens on the 10-year flood ("People cut
      off: 26,829"), and its field report is under "Check first" on the date "All open". One thing to know: the
      roll of the lead number needs frames, so in a hidden window it stands at a half-way figure until it is in
      sight.
    - **Still open for you:** `dimitar/tests/test_elevation_file.py` and `test_river_rise.py` do not load without
      the library pillow, which `requirements.txt` does not name yet (your README says so).
    - **Also on `build-dimitar`, for the upload and not for the product:** `docs/presentation/` (the deck built
      again from your results, its PDF, the plan, the summary and the half page on space data, in line with your
      Gabrovo and your figures); this message; `docs/FOR-IVAN.md`, overtaken and kept as a record.
    - **Left out:** the two switches of point 17, as your note of 12:32 says from your side. Their record is now
      decision 046 (it was 031 on our side; your 031 keeps its number); the code is at commit `5326e10`. The test
      of the player and the keys is not carried over either.

## Rules that keep us moving

1. **One task in progress per person.**
2. **Every task has a time box.** When the time is over and the task is not done, stop and say so. Then we cut it, split it or ask. Nobody runs over in silence.
3. **A new idea goes to the "Later" list below.** It does not go into the task in progress.
4. **A blocked task is marked "blocked" with what it waits for.** The person takes the next task that is not blocked.
5. **A task is done only when its check passes** and a person has tried the result.
6. **A person writes only in their own folder** (`docs/SPEC.md`, sections 4.2 and 8.5).
7. **Checkpoints:** Saturday 15:00 and 23:00; Sunday 11:00. At each one a short report is written and the team decides what to cut.

## Joint tasks

Time boxes are from plan revision 4; the box of T1c is the manager's (Assumed).

| # | Task | Serves | Who | Minutes | Needs first | Done when | Status |
|---|---|---|---|---|---|---|---|
| T1c | Each reads the other's example in `contracts/` and says yes or asks for a change. After the two yeses, fields are only added | X1 | Ivan and Dimitar | 15 | T1a, T1b | Both examples are approved and the freeze is written in the log | to do |
| T2c | Evros places with no population tag: the number of the European population grid (D6), or null until the grid is in. No default by type of place. The engine refuses the folder until then (decision 024) | D6, H7 | Dimitar | 30 | - | No place in `places.json` has people labelled Assumed; the engine runs on the folder | **done** 28 Nov, 18:24 (`5d63e0a`, `288c7b1`): 34 places by OpenStreetMap tag, 38 from the population grid GHS-POP R2023A (estimate for 2025, Modelled; decision 026); no default; the engine runs |
| T2d | Evros `traffic.json` (agreement A, spec version 5 and later), in place of `counts.json` for the engine. One row per count: `id`, `from` and `to` (place ids), `vehicles_per_day` with `value`, `low`, `high`, then `year`, `month`, `kind` ("count"), `provider`, `label`, `source`. The two ends come from the source, never chosen by us (decision 024): station 33 is "between Didymoteicho and Thourio" in Egnatia's wording (4,954 a day, Dec 2015; range 4,954 to 5,889 over its months); station 32 names only "the Soufli bypass", so it is left out unless a source names its other end | C4, D7, H7 | Dimitar | 20 | T2c | The engine runs on `dimitar/scenarios/evros-2026/` | **done** 28 Nov, 18:13 (`5d63e0a`); since `7842042` Ivan's upper-limit row is written from the recipe as well |
| T6b-fix | Tsarevo: the closure record of the state bridge on road III-9901 is matched to section `6275678124-6275678125-0`, which is not on the fastest Tsarevo - Ahtopol route: closed, slow or open, the corridor gains 0.0 minutes. Check the match (the bridge piece `6275678127-6275678126-0` lies next to it) or whether a parallel road bypasses it | D4, O1 | Dimitar | 20 | T6b | Closing the bridge gives the Tsarevo - Ahtopol corridor a detour | **checked 28 Nov, 19:10; the done-when cannot be met from the data.** The match is right: the record stands 0.0 m from the middle of `6275678124-6275678125-0`, the only bridge piece of road 9901 at that point; the piece `6275678127-6275678126-0` is another bridge 7.1 km away, and closing it leaves Tsarevo - Ahtopol with no route. A parallel street does bypass the state bridge: on today's map the fastest route (15.35 min) runs over the municipal street Нестинарка, the street of the detour of 2023, and is 0.46 min faster than the way over the state bridge (15.81 min); every speed on that street is Assumed. Without the street and the bridge there is no route. Details in `dimitar/TASKS.md` |
| T5a-fix | The page with the slimmer results form (spec 4.4): in `viewstate.js`, `shownResult`, an answered "check first" replaces whole section entries with the answer state's, which now hold only `id`, `status`, `evidence`; merge them into the base entry instead (`Object.assign({}, entry, over[id])`), or names and bridges vanish in the answered view. Also: the comment of `perDate` says it returns null when the date has nothing, but for a list it returns an empty list | S5, S13 | Dimitar | 10 | - | An answered "check first" keeps every section's name | **done** 28 Nov, 19:05: the answer's entry is merged into the date's own entry; money from an upper limit reads "at most"; two tests. The page shows the engine's Evros results |
| T7d | Pin the versions in `requirements.txt` from the computer that built the scenario folders (`pip freeze` for the libraries listed there) | X3 | Dimitar | 5 | - | Every line of `requirements.txt` has a version | **done** 28 Nov, 19:06 (Python 3.12.10 on Dimitar's computer) |
| T7a | Put it together: all tests pass, the demo runs with the network off, a backup video is recorded | S1, X5 | All | 90 | T5b | Saturday 23:00: the first complete demo | **in progress** 28 Nov, midnight: the engine's 122 tests and the 94 tests of the page and the calculator pass on Ivan's machine; the page was seen through a local server on Evros with the final data, no error in the console. Open: Dimitar's data tests on his machine; the page from disk with the network off; the video |
| T7b | README, and the branch `build` merged into the main branch | X4 | A person writes the README | 45 | T7a | Sunday 11:00: the main branch holds the code | to do |
| T7c | Final checks, repository made public, upload | X2-X4, X6, H1-H4 | All | 45 | T7b | Uploaded by Sunday 14:30 | to do |

## Work for people who do not write code

| # | Task | Serves | Minutes | Done when | Status |
|---|---|---|---|---|---|
| T6a | Tsarevo 2023: place the five closure records that were read on the map; open the Dnevnik article in a browser | D4 | 30 | At least 3 closures with a source and a section | to do |
| T6d | Gabrovo: one position measured by phone on a Yantra bridge | O5, H3, X7 | 20 | One report, marked "measured", handed to Dimitar for the scenario folder | **done** 28 Nov: `docs/experiments/2026-11-28-galileo-report-yantra-bridge.md`, a ready `records.json` row for Dimitar (T6c). Still open: the section id of the bridge (Dimitar) and its status in the scenario (the team) |
| N2 | The pitch: Evros first, Gabrovo last; "detour cost, one part of the indirect loss" every time | X5, H2 | - | Rehearsed three times | to do |
| N4 | Ask the organisers: pitch language; code written before the event (Q11) | - | 5 | Both answers are in a decision record | to do |
| N5 | Optional: read today's state of the Tsarevo roads on the road agency's traffic page | D4 | 30 | Written down with the time, or skipped | to do |

## Load (Saturday)

Sums of the Must and Should tasks of each person's board, T1c included. The plan and the review of a size M slice are inside the time boxes of its tasks.

| Who | Tasks | Minutes |
|---|---|---|
| Ivan | T1b, T1c, T5c, T3, T4, T6e | 405 |
| Dimitar | T1a, T1c, T2a, T2b, T5a, T5b, T6b, T6c | 475 |

Neither column has spare time before the 23:00 checkpoint, and Dimitar's is the longer one. The first relief is point 3 of the cut order.

## What we cut first if we are late

1. T9 (the closures file first), then T8. Then everything else marked "If time" and "Should" in `docs/SPEC.md`.
2. **Already cut (decision 014, point 7):** Tsarevo 2023 and Gabrovo are light: the map and one comparison. The Tsarevo closure list and the measured position stay.
3. Next: the Evros dates 26 and 27 Feb; then T6b, T6c and T6e move to Sunday morning.
4. Never cut: the real Evros case, the labels, the "Hypothetical scenario" banner, the three parts of the cost, the upload by 14:30.

## Later (ideas we keep and do not build now)

| Idea | Where it came from | Why not now |
|---|---|---|
| Access to hospitals as a second result | The first technical solution | Decision 009: a next feature |
| A score for the importance of a road from the shape of the network | The first technical solution | Decision 009: only if time |
| Lost working time and stopped business | Decision 008 | Needs data we do not have |
| Our own flood maps from satellite images | Plan revision 3 | Decision 011: cancelled |
| A file with the detour route for a navigation device | Plan revision 3 | If time |
| The cost split by settlement ("who bears the cost") | Our refinement of 28 Nov | Decision 009: out of scope |
| "At risk next": roads near the water's edge | The teammate's plan | Decision 009: out of scope |
| More than one repair crew | The first technical solution | Adds complexity |
| A special view for carriers and insurers | The independent review | After the hackathon; they use the exported table |
| Gabrovo with a modelled flood and its depth: a study area that reaches the water of the 100-year map (near Sevlievo, about 20 km), or a map of another return period if one is published (not checked) | Ivan's question of 28 Nov | Decision 030: the 100-year map has no water in the city; a new folder and a corridor with traffic there do not fit before the freeze |
| "The next hour" as a forecast, from the Copernicus flood forecasts | The final idea, section 4 | After the hackathon |
| Other causes of cut roads: landslides, fires, snow, damage from conflict | The final idea, section 6 | The same steps; no data prepared |
| Field reports with a checked satellite signal | The final idea, section 5 | No claim this weekend |
| The second mapped area of the Evros flood (Feres) | The final idea, section 3 | Not this weekend |
| Current traffic counts from both road operators | The final idea, section 8b | Ask after the weekend |
| Count only passenger cars on a corridor (vehicle class 2 of the road 51 counts) | Decision 018, point 11 | The table has no legend of the classes; a person confirms it first |
| A random forest or XGBoost model of traffic trained by us on European counts (Great Britain, Czechia, Poland, the UNECE census) | Decision 019; `docs/spec/2026-11-28-method-basis-and-data.md`, section 8 | It needs features for thousands of count points; not by Sunday |
| The general indirect loss with an input-output model of the regional economy | The same brief, section 1 | It needs regional supply-and-use tables |
| Replace or correct the trip estimate with a model trained on data (a mentor named random forest and XGBoost) | A mentor, 28 Nov 2026; recorded at Dimitar's request | A trained model learns from many roads with counted traffic; we have counts at three places. It would predict the traffic on a road, not who travels where, so it can check or correct the trip estimate but not replace the routes. Realistic after the weekend, with the road agency's automatic counters (about 120 in Bulgaria). Training it on our own estimate would only repeat that estimate |

## Done

| When | Task | Result |
|---|---|---|
| 28 Nov, about 12:30 | N1: one real traffic count per scenario | Found and read for all three: road 51 (Evros, 2016), road II-99 (Tsarevo, 2014), road I-5 (Gabrovo, 2008). Final idea, section 4 |
| 28 Nov, about 12:30 | N3: sources for the money values | Value of time, people per car and cost per km have sources. Final idea, section 2 |
