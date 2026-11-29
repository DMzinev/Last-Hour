# Plan: a better-looking front end, with React as the drawing layer

- Written: 28 Nov 2026, 21:15 EET, by Dimitar's assistant, with the guide's command `/hk-plan`.
- Asked by Dimitar in chat at 21:08: "by the whole documentation and the plan, make a plan for building a front end that looks good, with React or a library that looks good; a plan in which I put this assistant to work, so that we finish things."
- Status: **approved by Dimitar in chat at about 21:17 ("Одобрявам") for way A: no React, the design work only (steps 5, 6 and 7).** His four answers are at the end of "Open questions". Ways B and C stay written down and are not taken. Ivan has not seen it.
- **Done by 21:22, on the side branch `build-dimitar-design`: steps 5 and 6.** Left: step 7 (Dimitar opens the page from disk; then his yes for `build`). The times of the approval were first written two to four minutes ahead of the clock and are corrected here.
- **It changes a recorded decision.** Decision 017 (Ivan, accepted) chose "plain script files in three layers, no framework and no build step" and named React with its cost; `docs/SPEC.md`, section 4, repeats it. Ways B and C need a new decision record and a word to Ivan before any code.

## Understanding

Dimitar wants a front end that looks good, built with React or with a ready library, and wants the assistant to
do the work while he finishes the rest.

What the documents fix, whatever is chosen:

| Fixed by | What |
|---|---|
| Requirement S1 (Must) | One page that opens from disk, with no server and no internet. It computes nothing |
| Decision 017, point 3 | Three layers: the data as loaded, the view state (all choosing and formatting, tested without a browser), the drawing |
| Requirement S12, decision 022 | The look is Ivan's: the dark screen, the map first, the ten colours of `docs/design/DESIGN.md` |
| Decision 001, requirement X2 | All product code is written new |
| Working rules | Every library is a row of `docs/stack.md` with its licence, after Dimitar's "да". Licences like MIT and BSD are preferred; another kind is flagged first. A download needs a yes with name, source and size |
| Plan revision 4 | The upload is on Sunday by 14:30. Sunday morning is for finishing, not for new features |

What exists today (commit `6ee5b61`): the view state (136 KB, 74 tests with the drawing tests), eleven drawing
files (68 KB), one stylesheet (35 KB), and `dimitar/web/SCREEN.md`, which describes the object that the view
state hands to the drawing.

**The main point: React changes how the page is built, not how it looks.** The drawing layer takes the ready
object and puts it on the screen; whether plain script or React does that, the same stylesheet gives the same
pixels. What makes the page look better is design work (step 5 below), and that work is the same in every way.
React makes the parts quicker to build and to keep, and it is what most people expect to see in a repository.

## Three ways

| | A. Keep plain scripts, do the design work | B. React as the drawing layer, no build step | C. React with a build tool and a ready component library |
|---|---|---|---|
| What changes | Nothing of the structure. Step 5 only, then steps 6 and 7 | The eleven drawing files become React components. The view state, the data and the stylesheet stay | The whole front end is rebuilt in a new project; the library brings its own look |
| New files from the internet | None | Three small files kept in `dimitar/web/vendor/`, as Leaflet is: React 18.3.1 and React DOM 18.3.1 (MIT), and `htm` 3.1.1 (Apache 2.0), which lets a component be written as a template without a build. About 150 KB in all; the host gave no sizes: read at the download | A package manager fetches some hundreds of packages (a build tool, React, the library); about 150 to 300 MB on the computer, not committed |
| Opening from disk (S1) | As today | As today: plain script files, no build | **At risk.** A build tool writes module scripts, which a browser refuses to load from disk (to verify); the output must be packed into one plain file by an extra tool |
| The look | Ours (decision 022) | Ours (decision 022) | The library's. It replaces `docs/design/DESIGN.md`, which is Ivan's part, and a ready look is what the anti-slop rules used today call machine-made |
| The map | As today | The same Leaflet code inside one component. The React wrapper for Leaflet is not used: its licence is not of the permissive kind (to verify at the source) | The same |
| Tests | Unchanged | View-state tests unchanged; the drawing tests are rewritten with React's own renderer (one more vendored file, used by the tests only) | All rewritten; a test runner is added |
| Time of the assistant | About 2 hours (steps 5 to 7) | About 4.5 hours (steps 1 to 7) | 6 to 8 hours, and more if S1 fails |
| What must be agreed | Nothing | A decision record that replaces the words "no framework" of decision 017; three rows in `docs/stack.md`; a word to Ivan | The same, and Ivan's yes to give up his design system |
| The assistant's view | **The same look by tomorrow, at the least risk** | **The way to have React and keep S1, the tests and the look.** Recommended if React itself is wanted | Not before the upload |

React 19 no longer ships the single files that way B needs (to verify at step 1); 18.3.1 is the last version that does.

## Steps

Written for way B. **Way A is steps 5, 6 and 7 alone.** The work is done on a side branch, `build-dimitar-react`,
so that `build` keeps the working page of `6ee5b61` until the new one passes step 7.

| # | Goal | Files | How we check | Minutes | Priority |
|---|---|---|---|---|---|
| 1 | **Decide and fetch.** A decision record (`/hk-decision`): React 18 as the drawing layer, with no build step; it replaces "no framework" in decision 017, point 3, and nothing else of it. Three rows for `docs/stack.md` (`/hk-stack-add`, each after "да"). The three files and their licence files into `dimitar/web/vendor/`, with their checksums written down. One line to Ivan on the shared board | `docs/decisions/029-...md`, `docs/stack.md`, `dimitar/web/vendor/` | The page of today still opens; the three files are the versions named; the licences are read, not assumed | 15 | P1 |
| 2 | **The frame in React:** the top, the tabs, the dates under the map, and the part "Now". The other parts are still drawn by the plain files, side by side, so the page works after this step | new `dimitar/web/js/ui/` (one file per part), `js/app.js`, `index.html` | The tests of the view state pass untouched; a new drawing test renders "Now" of the worked example and finds 700 people; a look in the browser | 45 | P1 |
| 3 | **The other parts in React,** one at a time, the plain file of each removed as its part is replaced: "check first", options with their bars, the table, records, field reports, sources, help | `js/ui/`, `js/views/` (files removed), `tests/views.test.js` (rewritten part by part) | After each part: the tests pass and the part is seen in the browser. At the end no plain drawing file is left except the map | 75 | P1 |
| 4 | **The map as one component** around the Leaflet code that exists: made once, drawn again from the object, the pick, the fit, the legend | `js/ui/map.js` (from `js/views/map.js`) | The map survives a change of tab, date and scenario; a press on a road still picks it; no error in the log | 30 | P1 |
| 5 | **The design work: what makes it look better.** (a) A strip "detour cost by date" beside the lead number, as Ivan's sketch has it: one bar per date, read from the file, the chosen date marked. (b) The four numbers beside the lead as a row of figures with their words, not as lines of text. (c) The option bars and the table set as one piece, with the numbers in line. (d) What a part shows when it has nothing: one plain sentence, the same everywhere. (e) A pass by the Hallmark rules by hand. The typeface stays the fallback unless Ivan puts Sofia Sans into `ivan/design/` | `js/viewstate.js` (the strip: one new block and its tests), the drawing files, `css/page.css` | Compared with `docs/design/canvas-v2/Dashboard.dc.html` side by side; the first screen of Evros still fits one window; the tests pass | 60 | P1 |
| 6 | **What is left of the earlier plan:** the roads that the chosen option reopens are marked on the map (S14); the scenario, date and tab are kept in the address of the page; a link to the business calculator | `js/viewstate.js`, drawing files, tests | Tried for two options; a reload keeps the view; the link opens the calculator | 30 | P2 |
| 7 | **Check and hand over.** All four test sets. The page opened **from disk with the network off by a person** (Dimitar), on the four scenarios. A phone width, the print view. `SCREEN.md`, `docs/help/`, the lines of `README.md` on how to open the page, the boards. `/hk-verify`. Then, after Dimitar's yes: the side branch into `build`; at the end `build` into `main` | docs and boards | No error in the browser's log on the four scenarios, from disk; every test passes; Dimitar has seen it | 30 | P1 |

## Priority

- P1: steps 1, 2, 3, 4, 5 and 7: **4 hours 15 minutes** for way B. For way A: steps 5 and 7, **1 hour 30 minutes.**
- P2: step 6, 30 minutes.
- Order: as numbered. After every step the page works and the tests pass, so the work can stop after any step and what is done can be kept or left on the side branch.

## Who does what ("the assistant put to work")

| Who | What | When |
|---|---|---|
| The assistant | Steps 1 to 7: the code, the tests, a look in the browser after every step, one line in the log per step, a report in chat at the end of each step with what was checked and what was not | From the approval on |
| Independent readers (assistant runs that write nothing) | One after step 3 and one after step 5: they read the diff and the page and report what is broken or misleading. They do not build: two writers never touch the same files | About 10 minutes each, in the background |
| Dimitar | The yes to each download and each row of the stack; the look at the page from disk with the network off (the assistant's browser cannot do it); the word with Ivan; and, while the assistant builds, **what the jury reads: the deck, the two-page summary, the two-minute video** | Tonight and Sunday morning |
| Ivan | A yes or no to the decision record; the engine again on Evros and on Gabrovo; his look at the page against his sketch | When he is reached |

## Out of scope

- A new look of its own: the colours, the sizes and the words of decision 022 and of the stylesheet stay.
- A component library with its own look (way C), a build tool, TypeScript, a test runner beyond Node's own.
- The view state's logic and its tests, the data, the engine, the business calculator: none of them changes, except the one new block of step 5 (a).
- Any new number. The page still computes nothing.
- The views "For residents" and "For a business" inside the page, the exports.
- The deck, the summary, the video: they are Dimitar's and Ivan's, and they are the larger risk (risk 4 of `docs/reviews/2026-11-28-audit-of-1726-checked-and-risks.md`).

## Open questions

1. **Which way: A, B or C?** The assistant's view is in the table. If the aim is "it looks good tomorrow", A gives that soonest. If the aim is also "it is built with React", B.
2. **Until when may the work run?** Way B is 4 hours 15 minutes of the assistant's work: started at 21:30 it ends about 01:45, and the checkpoint of 23:00 passes during step 3. The page of `6ee5b61` on `build` stays the complete demo until then. May Sunday morning be used for steps 5 to 7, against plan revision 4?
3. **A side branch `build-dimitar-react`?** Proposed, so that a half-moved page never stands on `build`.
4. **Pushes.** Proposed: one yes now for pushing to the side branch after every step whose tests pass (nothing on it is shown to anyone); a separate yes for `build` and for `main`.
5. **Who tells Ivan, and does the work wait for his answer?** Decision 017 is his record; the page is Dimitar's part. Proposed: Dimitar decides for his part, the record says so, and a message goes on the shared board.
6. **`htm` or plain calls?** `htm` (Apache 2.0, one small file) lets a component be written as a readable template. Without it every element is a function call: one file fewer, harder to read. Proposed: with `htm`.

### Dimitar's answers (in chat, 28 Nov 2026, about 21:15)

1. **Way A: no React; the design work only** (steps 5, 6 and 7). Ways B and C are not taken; no file is downloaded and no decision changes.
2. **The work runs this evening until it is done,** also past 23:00. Sunday morning stays without new features.
3. **A side branch, and one yes:** the work goes to a side branch (named `build-dimitar-design`, because no React is in it) and is pushed there after every step whose tests pass, without a question each time. `build` and `main` each need their own yes.
4. **Ivan:** Dimitar decides for his part and the assistant writes to Ivan. With way A no decision of Ivan's changes; the message says that React was weighed and not taken, and what the design work adds.

## Risk

Points from 1 (low) to 3 (high), for way B.

| Step | Unknowns | Dependencies | Size | Cost of failure | Sum |
|---|---|---|---|---|---|
| 1 Decide and fetch | 2 | 3 | 1 | 1 | 7 |
| 2 The frame | 2 | 1 | 2 | 2 | 7 |
| 3 The other parts | 1 | 1 | 3 | 2 | 7 |
| 4 The map | 2 | 1 | 2 | 3 | 8 |
| 5 The design work | 1 | 2 | 2 | 1 | 6 |
| 6 The rest of the earlier plan | 2 | 1 | 1 | 1 | 5 |
| 7 Check and hand over | 1 | 3 | 1 | 2 | 7 |

- Sum: 47 of 84. Step 3 is over 60 minutes (size 3): it is split by part, and each part ends with green tests.
- **Time is the rule that bites.** From 21:30 to the upload (Sunday 14:30) are 17 hours, of which the plan of the weekend gives the page perhaps 4 this evening. Way B takes all of them (106 %); way A takes 38 %. **So by the rule of this command (a step or a plan over half of the time left is cut): way B is cut to steps 1 to 4 this evening, with step 5 on Sunday morning only if Dimitar allows it; or way A is taken.**
- The three largest risks:
  1. **The page stops opening from disk** (S1, Must). Early sign: after step 2, an error in the log when `index.html` is opened from disk. Only Dimitar can see it. Fallback: `build` still has the working page; the side branch is not merged.
  2. **A half-moved page at the upload.** Early sign: step 3 not finished 2 hours after the start. Fallback: the parts already moved stay beside the plain ones (they work side by side by design), or the side branch is left alone.
  3. **The evening goes into the front end and nothing the jury reads exists.** Early sign: at 23:00 there is still no deck and no summary. Fallback: way A, or stop after the step in hand; the assistant's hours are not Dimitar's hours, so he can write the deck while it builds.
- Claims of this plan that are not verified yet, each checked in step 1 before anything depends on it: that a browser refuses module scripts opened from disk; that React 19 has no single-file builds; the licence of the React wrapper for Leaflet; the sizes of the three files.
