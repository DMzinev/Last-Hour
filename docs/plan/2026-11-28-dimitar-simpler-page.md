# Plan: a simpler page (slice D2, second revision)

- Written: 28 Nov 2026, 20:25 EET, by Dimitar's assistant, with the guide's command `/hk-plan`.
- Asked by Dimitar in chat at 20:23: "fix the front end and also simplify the user's interaction with the system."
- Status: **approved by Dimitar in chat at 20:31 ("Одобрявам"), with his four answers at the end of "Open questions".** Ivan has not seen it.
- **Done at 20:48: step 5 (the timeline). Done at 20:53: step 4, first half (a section picked in the list or on the map; the mark of the roads an option reopens is not done).**
- **Done at 20:38: steps 1, 2, 3 and 7.** Results and what is left: `dimitar/TASKS.md`, "Now", block 20:38.
- It follows `docs/plan/2026-11-28-dimitar-page-ivans-form.md` (tasks 1 to 3 done; its tasks 4 and 5 are taken up below or left out).
- Roles (decision 017): the structure and the behaviour of the page are Dimitar's; the look is Ivan's. This plan changes structure and behaviour and keeps the look of decision 022 and its ten colours.

## Understanding

The page shows the right numbers, but a person has to work to find them. Measured at 20:24 on the Evros
scenario, in a window of 1440 by 900:

| What | Now |
|---|---|
| Height of the page | 6,726 px: seven and a half screens |
| Words on the page | 2,718 |
| Buttons | 128, of which 116 are the two answer buttons of 58 "check first" cards |
| "Check first" | 1,366 px; five open cards of about 150 words each, nearly the same text in each |
| One step of one option | 2,581 characters: a run of section ids |
| "Where the numbers come from" | 2,478 px |
| A click on a card or an option | changes nothing on the map; a road on the map answers only to the pointer |

The page has one main reader (decision 013): the person who decides which road to check or restore first.
That person asks three things, in this order: **what does it cost now, what do I check first, which option
is best.** The plan makes the page answer them in that order on one screen, with the map always in sight,
and joins the lists to the map. No number, label or source is added or taken away, and the page still
computes nothing (requirement S1).

## Steps

| # | Goal | Files | How we check | Minutes | Priority |
|---|---|---|---|---|---|
| 1 | **One screen, four tabs.** The map stays on the left and stays in sight. The right side shows one part at a time, chosen by a row of tabs: "Now" (the lead number and the four numbers beside it), "Check first", "Options", "Numbers and sources" (the table, the inputs, the traffic, the sources, the field reports). A tab with nothing in it for the scenario is not shown (Tsarevo and Gabrovo have "Now", "Records", "Options", "Sources") | `dimitar/web/js/viewstate.js` (one new choice, `panel`, and its action), `js/views/headline.js` (the tabs), `js/app.js`, `index.html`, `css/page.css`, `tests/viewstate.test.js` | Evros at 1440 by 900: each tab fits in at most two screens; the map is in sight on every tab; the keyboard reaches every tab; the tests pass | 35 | P1 |
| 2 | **"Check first" as short rows.** One row per section: its name; "if closed" and "if open" as two figures side by side; the two answer buttons. The engine's sentence, the note and "what we lose" go behind one line, "Details". The first five rows are in sight and the rest folded, as now. The order stays the engine's | `js/viewstate.js` (no new number: the row uses what the card has), `js/views/checkfirst.js`, `css/page.css`, tests | The block of Evros is under one screen; an answer still switches the numbers; taking it back still works | 30 | P1 |
| 3 | **Less text where the eye lands.** The lead: the number, its unit, one sentence. The four numbers beside it in one short list, each with its words on the same line; the long explanations move to the hover text that every number already has, except the words that the rules require in sight ("upper bound", "counted, not priced", "detour cost, one part of the indirect loss"). An option: its steps behind "Steps"; the roads of a step behind "Roads in this step" | `js/viewstate.js` (texts only), `js/views/headline.js`, `js/views/options.js`, `css/page.css`, tests | The "Now" tab fits on one screen without scrolling; the three required phrases are still on the screen (the existing tests of the labels and of the scope line pass) | 25 | P1 |
| 4 | **The lists and the map answer each other** (requirements S13 and S14, both "Should"). A click on a "check first" row or on an option marks its road or roads on the map with a ring and moves the map to them. A click on a road, a place or a record on the map writes what we know about it in one line under the map (status, evidence, label and source: the hover text of today) and marks its row in the list, if it has one | `js/viewstate.js` (one new choice, `picked`), `js/views/map.js`, `js/views/checkfirst.js`, `js/views/options.js`, `css/page.css`, tests | Tried on one road, one place and one record, also with the keyboard; tried for two options | 35 | P2 |
| 5 | **The dates as a timeline under the map** (requirement S6): four short buttons ("19 Feb", "24 Feb", ...) with the satellite and the hour under each, read from the fields of the date in the file. The chosen one is marked in yellow. A play button is P3 | `js/viewstate.js`, `js/views/headline.js` or `map.js`, `css/page.css`, tests | The four dates of Evros fit on one line under the map at 1440 and at a phone width; a scenario with one date shows no timeline | 20 | P2 |
| 6 | **The view survives a reload, and the calculator is one click away.** The scenario, the date and the tab are written into the address of the page after "#", and read from it when the page opens. A link "For a business" opens `ivan/calc/business.html` (task 4 of the earlier plan) | `js/app.js`, `js/viewstate.js`, `js/views/headline.js`, tests | Reload on the "Options" tab of 24 Feb: the same view; the link opens the calculator from disk | 20 | P3 |
| 7 | **Check and write down.** Both test sets; a look in the browser at 1440, at a phone width and with the print rules; `SCREEN.md`, `dimitar/TASKS.md`, the log; the guide's `/hk-verify` | `dimitar/web/SCREEN.md`, `dimitar/TASKS.md`, `docs/log/2026-11-28-dimitar.md` | 69 or more page tests pass; no error in the browser's log on the four scenarios | 15 | P1 |

Before step 1: a copy of `dimitar/web/` as it is goes to `handoff/backup-2026-11-28-web-2030/`. The same
state is in the repository as commit `6c1de7f`.

Added after the review of the plan (`/hk-review-plan`, in chat, 20:30):

- **Step 1 holds one more thing: the map must fit the window.** The map field is 812 px tall today (640 px
  of map and about 170 px of legend); a laptop window is often 700 px or less. A map that stays in sight
  must be no taller than the window: its height follows the height of the window, and the legend goes
  behind one line, "Legend", open at the start on a tall window. Counted inside the 35 minutes; if it does
  not fit, the legend fold is done and the height stays fixed.
- **Step 3 is checked against the list of phrases first.** Before any text moves, the phrases that a
  requirement wants in sight are listed from `docs/SPEC.md` (H2, H5, C6, S7) and from the 14 places where the
  tests name them; only what is not on that list moves into hover text.
- **Steps 4 and 6 touch `js/app.js`,** which keeps the keyboard focus after a redraw: each new button gets
  its own key there, or the focus is lost after a click.

## Priority

- **P1 (without it the page is not simpler): steps 1, 2, 3 and 7. 105 minutes.**
- P2 (wanted): steps 4 and 5. 55 minutes.
- P3 (if time is left): step 6 and the play button. 20 minutes and more.
- The order of work is 1, 2, 3, 7; then 4, 5, 7 again; then 6.
- Each step ends with the tests green and the page usable, so the work can stop after any step.

## Out of scope

- No new number, no changed number, no new source. The page reads the results file as it is.
- No order of its own: the lists stay in the order the engine gave them (see question 2).
- The views "For residents" and "For a business" inside the page (requirement S10); the exports (S9, S11).
- The typeface: Sofia Sans is Ivan's part and a download.
- The colours and the look of decision 022. Nothing in `ivan/`, `docs/design/` or `docs/SPEC.md`.
- A background map, new map data, a rebuild of any scenario folder.
- What the engine writes: the sentences of "check first", the names of states, the order of the entries.

## Open questions

1. **Tabs, or one long page with the map kept in sight and links that jump to each part?** Tabs are proposed:
   they are what makes the page one screen. The other way is less work (about 15 minutes for step 1) and
   keeps everything on one page for printing; the print view shows all parts in both cases.
2. **May the "check first" list offer a switch "only where the answer changes the cost"?** On Evros 214 of
   the 227 entries have the same cost per day, people cut off and vehicles with no route whether the road is
   open or closed (counted from `ivan/results/evros-2026.json` at 20:29; 13 differ: none on 19 Feb, 4 on
   24 Feb, 6 on 26 Feb, 3 on 27 Feb). The switch would compare
   two numbers of the file and hide the rows where they are equal; it adds, subtracts and ranks nothing. It
   is still the page deciding what to show, which is close to the rule "the page computes nothing": Ivan
   should say yes too. Proposed: yes, off at the start, and the page says how many rows it hides. Without a
   yes it is left out.
3. **Which tab is open first?** Proposed: "Now". The other choice is "Check first", which decision 011 calls
   the main function.
4. **How much time do we have for this?** The plan assumes 150 minutes, until the checkpoint of 23:00, and
   that Sunday morning is for finishing and not for new features (plan revision 4). If Sunday morning may
   be used, steps 4 to 6 can wait for it.

### Dimitar's answers (in chat, 28 Nov 2026, 20:31)

1. **Tabs.**
2. **The switch "only where the answer changes the cost": yes, but only after Ivan's yes.** It is not built
   until Ivan answers; the question is put to him in `dimitar/TASKS.md`, "Needs from the other".
3. **"Now" is open first.**
4. **Until 23:00, the P1 steps only** (1, 2, 3 and 7). Steps 4, 5 and 6 are done this evening only if time is
   left; Sunday morning stays without new features.

## Risk

Points from 1 (low) to 3 (high).

| Step | Unknowns | Dependencies | Size | Cost of failure | Sum |
|---|---|---|---|---|---|
| 1 Tabs | 1 | 1 | 2 | 2 | 6 |
| 2 Short rows | 1 | 1 | 2 | 1 | 5 |
| 3 Less text | 1 | 1 | 2 | 2 | 6 |
| 4 Lists and map | 2 | 1 | 2 | 2 | 7 |
| 5 Timeline | 1 | 1 | 1 | 1 | 4 |
| 6 Address, link | 2 | 2 | 1 | 1 | 6 |
| 7 Check | 1 | 1 | 1 | 1 | 4 |

- Sum: 38 of 84. No step has more than two unknowns and none takes more than half of the time left.
- Time: P1 is 105 of the assumed 150 minutes (70 %); P1 and P2 together are 160 minutes (107 %). **So P2 does
  not fit before 23:00 unless a P1 step goes faster than planned; it is cut first, in the order 5, then 4.**
- The three largest risks:
  1. **The map inside a part that is shown and hidden.** The map tool measures its field when it is drawn;
     a field that is hidden or changes size can leave the map empty or badly fitted (seen today, fixed for
     a window of no size). In this plan the map is never hidden, only the right side changes. Early sign:
     an empty or shifted map after a click on a tab. Fallback: question 1, the long page with links.
  2. **Required words fall out of sight.** Moving explanations into hover text can hide a phrase that a
     requirement wants on the screen (H2 "one part of the indirect loss", H5 "upper bound", C6 the people
     cut off first). Early sign: the existing tests of those phrases fail. Fallback: the phrase stays in
     sight and only the longer sentence moves.
  3. **Time.** The first complete demo is due at 23:00 and nothing the jury reads exists yet (risk 4 of
     `docs/reviews/2026-11-28-audit-of-1726-checked-and-risks.md`). Early sign: step 1 is not done 45
     minutes after the start. Fallback: stop after the step in hand; the page of commit `6c1de7f` is
     complete and shown as it is.
- What this plan does not touch and what stays the larger risk for the demo: the deck, the two-page
  summary, the demo script, `main`, and Ivan's answers on the Evros results.
