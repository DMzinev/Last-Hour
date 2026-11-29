# For Ivan: everything that is open, in one place, and the fastest way to the final version

> **29 Nov 2026, 13:05: overtaken.** Ivan pushed his full version to `build` at 12:19 (`d77873b`) and nine more commits by 12:55 (`b4df351`): that is the final version; `build-dimitar` now stands on it. What we found in it and what stands on top: point 19 of the message to Ivan in `docs/TASKS.md`. The rest of this file is kept as the record of what was asked and offered that morning: its recipes and its figures (27 Feb = 55,740) are no longer current.

- Written: 29 Nov 2026, 11:30 EET, by Dimitar's assistant, at Dimitar's word: "analyse the repository and make one file for Ivan that ties together the loose ends, the comments in the code, all the branches and all the documents, so that he can build the final version smarter and faster until 2".
- How: every branch on GitHub was read at 11:24; the boards, the specification, the reviews and the decision records were searched for what is open; the code of every branch was searched for open notes; three recipes below were tried in a throwaway copy with the tests. Where something was only read and not run, it says so.
- This file is on the branch `build-dimitar` only. Nothing of Dimitar's side goes into `build` until your version is there.
- The upload is planned for 14:00. The pitch is 3 minutes and 2 minutes of questions (the organisers' training slides). The repository stays private (Dimitar's decision of today).

## 1. In one minute

1. **`build` is as it was at 02:05 last night: commit `ce488af`. Push your full version there.** Between 09:59 and 10:49 today it held six commits of ours; Dimitar had them taken out again (one forced push, his choice) so that your push meets nothing new. If you pulled `build` in that window, say so: your push then brings them back, which harms nothing.
2. **Since your last push (`046809f`, 28 Nov, 18:57) `build` gained 32 commits, none of them in `ivan/`, `contracts/`, `docs/SPEC.md` or `docs/design/`.** Shared files that changed: `docs/TASKS.md` (+111 lines: the message to you), `.gitignore` (+23), `requirements.txt` (the pinned versions you asked for), `docs/stack.md` (4 lines). **And the page changed a great deal: 15 of the 32 files under `dimitar/web/` (5,370 lines added, 10,592 removed), and 38 other files under `dimitar/`.** If you have not pulled since, `git pull --rebase origin build` first. If your full version changed files under `dimitar/` starting from a copy older than `ce488af`, that is where lines will meet: tell us which commit your copy of `dimitar/web/` started from before you rebase, and we help.
3. **Two bugs of your business calculator are already fixed, with tests, by gpenchev: commit `4f32082` on the branch `finish-plan`.** Do not write them again: `git cherry-pick 4f32082` (tried: it applies on `ce488af` and on `build-dimitar` with no conflict; 12 calculator tests pass).
4. **If you run the engine again, two things break the demo quietly:** the results file must stay under 20,000,000 bytes, and the pitch deck is built on thirteen figures of it (section 4). Pack again after it and run the page tests before you push.
5. **We need nine yes or no answers from you (section 5).** One message is enough. With no answer, things stay as they are on `build-dimitar`.
6. **Nothing below is needed before the pitch except points 3 and 4.** Section 6 says what to skip.

## 2. Where everything is

| Branch | Head at 11:24 | What it holds | What to take from it |
|---|---|---|---|
| `build` | `ce488af` (29 Nov, 02:05) | Your engine and calculator as you pushed them, and Dimitar's work up to the night: the three scenario folders, the page (dark look, tabs, "check first", the road map, motion, the wide layout) | It is the base. Your version goes here |
| `build-dimitar` (= `build-dimitar-design`) | `a69def6` and later | `build` plus this morning: three small fixes of the page, the pitch documents and deck, a tidy-up of the data code, the register brought up to date, two switches in the page (a light look; relief, rivers and woods), the plan to finish, this file, and, since 11:33, gpenchev's two commits on the words of the page (`8260771` and `5a2f833`, picked with his name as `6ee5d8e` and `f63c63f`). **0 files changed in `ivan/`, `README.md`, `docs/SPEC.md`, `docs/design/`, `contracts/`, the scenario folders, `ivan/results/`, `dimitar/web/data/data.js`, `requirements.txt`, `.gitignore`** | Everything, after your push, laid on by us (section 3) |
| `finish-plan` (gpenchev) | `1e40146` (11:22) | `build-dimitar` as of 10:54 plus four commits: `4f32082` (your calculator: the action is chosen by row with its date; a step of unknown length is not priced as 0 days; 3 new tests), `8260771` (the page says "a worst case, not a proven ceiling" about "at most"; a note that routes are chosen by time), `5a2f833` ("check first": an unnamed section says how many metres are flooded and whether it is a bridge), `1e40146` (three lines of `README.md`). Also his folders `comments/` and `web-suggested/` (a second copy of the page with his suggestions) | `4f32082`, your calculator (section 3). His other two code commits are in `build-dimitar` since 11:33. Not the two folders: they are review material |
| `review-comments` (gpenchev) | `d432cab` | An older base with `comments/` and `web-suggested/` | Nothing: all of it is inside `finish-plan` |
| `prototype` | `939f7bd` | `docs/` and `howto/` of 28 Nov, 12:50 (your "final idea") | Nothing: history |
| `main` | `3cace84` | The licence file only | It gets the final version at the end, by a plain move forward |

Checked by us at 11:26 to 11:28: on `finish-plan` 97 page tests, 12 calculator tests and 40 engine tests pass; `finish-plan` merges with `build-dimitar` with no conflict.

## 3. The fastest way to the final version

**Way 1: you push, we lay ours on top (what Dimitar asked; the least work for you).**

```sh
git fetch origin
git log --oneline -1 origin/build        # must print ce488af
git pull --rebase origin build           # nothing happens if you already have ce488af
git cherry-pick 4f32082                  # the two calculator fixes, with their tests
# the checks of section 9
git push origin build
```

Then tell Dimitar. His assistant lays the pieces of `build-dimitar` on top of your commit on `build-dimitar`, one at a time, with the tests after each (about 25 minutes), and nothing goes into `build` without your yes and his. To make that exact, send the output of this with your push:

```sh
git diff --stat ce488af HEAD -- dimitar docs/TASKS.md docs/stack.md README.md
```

**Way 2: you take ours yourself, in one go.**

```sh
git fetch origin
git merge origin/build-dimitar           # our commits of this morning; nothing of yours is touched unless you changed the files below
git cherry-pick 4f32082                  # the calculator; tried on build-dimitar: no conflict, 97 page tests and 12 calculator tests pass
```

**Where a line of yours can meet one of ours** (only if your version changed these files; all else is new files):

| File | What we changed this morning | How to keep it if you rewrote the file |
|---|---|---|
| `dimitar/web/js/views/dom.js` | 8 lines: in `button`, a press with the pointer takes the focus off the button | Keep yours; we put the 8 lines back |
| `dimitar/web/js/views/headline.js` | The date slider listens to `change`; a block of constants after `PANEL_SHOW`; two buttons after the panel button in `drawTop` | Keep yours; we put them back |
| `dimitar/web/js/views/map.js` | Two panes after the loop of renderers in `build`; five fields of `k`; one listener (`nexthour:backdrop`); one block of functions ("The optional backdrop"); two lines at the top of `views.map` | Keep yours; we put them back |
| `dimitar/web/js/app.js` | 3 lines: `stopPlayer()` in the `hashchange` listener | Keep yours |
| `dimitar/web/css/page.css` | One property in `.column-map` of the wide layout; one block at the very end ("Two switches of the top bar"), which stands alone and needs only the token names | Keep yours; the last block can be pasted under any version that keeps the tokens |
| `dimitar/web/tests/views.test.js` | `openPage(data, prepare)`; one new test (the player and the keys) | Keep yours |
| `dimitar/web/js/viewstate.js`, `tests/viewstate.test.js` | gpenchev's two commits: three texts about "at most" and the fastest route; `factsOfSection` for an unnamed section of "check first" (about 30 lines) | Keep yours; we put them back |
| `docs/TASKS.md` | Points 16 and 17 of the message to you, at the end of that message | Take both |
| `docs/stack.md` | Statuses, three new rows, the licences of the libraries | Take ours, then add your rows |
| `dimitar/data/agreement_files.py`, `people.py`, `dimitar/publish.py`, two test files | A second writer of `traffic.json` deleted; a tag "15.000"; a size check | Not yours: take ours |

Please do not re-indent or reorder these files: our pieces are a few lines each, and a reformatted file makes every line meet.

## 4. Traps of a final build

1. **Pack after every change of a results file or a scenario folder:** `python -X utf8 dimitar/publish.py --first evros-2026`. That is the command the demo was packed with. Without `--first` the scenarios stand by name; tried today with the page's own code on the packed data: it still opens on Evros 2026, because that id comes first by name. So the command of `README.md` is not wrong; `--first` makes the opening scenario a stated choice and not a matter of the alphabet.
2. **The size of the results file.** `ivan/results/evros-2026.json` is 19,241,615 bytes. A fresh run on today's folder wrote 20,105,569 bytes on Dimitar's computer (Windows line ends; 19,481,558 with plain ones): over the 20 MB of requirement X6. On `build-dimitar`, `publish.py` ends with an error when `data.js` is over 20,000,000 bytes (it is 17,959,122 now).
3. **You do not need to run the engine again for the numbers.** A fresh run on today's Evros folder gives every figure of the stored file (checked on 28 Nov at 21:34 and again today by the code review). What differs is one label: the corridor Soufli - Didymoteicho is Observed in the stored file and Derived in the folder's `traffic.json`. If you do run it, check trap 2.
4. **The pitch deck stands on thirteen figures of your results file.** If your final file changes one, say so at once: the deck is built by a script and takes ten minutes to make again.

   | Figure | Value |
   |---|---|
   | Detour cost per day, 19 / 24 / 26 / 27 Feb | at most 2,665 / 46,634 / 36,265 / 55,740 EUR |
   | 24 Feb, corridor `road-51-soufli-didymoteicho` | 4,954 vehicles a day; +28.8 minutes; +19.7 km |
   | 24 Feb, low to high | 39,730 to 57,900 EUR |
   | 26 Feb, the same corridor | +21.9 minutes; 54 sections unclear |
   | 26 Feb, section `7678511009-7678511010-0` confirmed open | at most 5,675 EUR per day; +4.8 minutes |

   One page test on `build-dimitar` names the four day figures on purpose (`views.test.js`, "the player and the keys"): it fails if they change.
5. **The page reads the results form of `contracts/worked-example.results.json` (contract version 1).** `node --test dimitar/web/tests/` draws every scenario of `data.js` on every date and compares the packed files with their sources: keep it green before you push, and pack again after any change of a results file or a scenario folder.
6. **Keep the ids.** The demo script and the address of the page use `evros-2026`, `gabrovo-hypothetical`, the dates `2026-02-19`, `-24`, `-26`, `-27`, the tab names `now`, `check`, `options`, `records`, and section `7678511009-7678511010-0`.
7. **The link "For a business: the calculator" works only when the page is opened from the folder of the repository** (it points to `ivan/calc/business.html`). A server started inside `dimitar/web` does not reach it. Use `python -X utf8 dimitar/serve.py` from the top folder (port 8766; it also never serves a stale copy of a script).
8. **`ivan/design/` does not exist and no font file is in the repository.** The look of decision 022 lives in `dimitar/web/css/page.css`, written from `docs/design/DESIGN.md`. Your look at the page is the check of requirement S12. If your version brings a stylesheet of its own, tell us which file wins.

## 5. Your yes or no, in one message

With no answer, each stays as it is on `build-dimitar`.

| # | Question | Where it is written | If you say no |
|---|---|---|---|
| 1 | The two switches in the top bar, off when the page opens ("Light look"; "Show relief, rivers, woods"): into the final version? | Decision 031; point 17 of the message to you | They stay on `build-dimitar` only |
| 2 | The map as a road map: a scale bar and road numbers on it (requirement S3 says "no numbers on the map"; we read it as "no result on the map"), and twelve colour tokens in place of ten | Decision 029; points 12 and 13 | The scale bar and the road numbers come off |
| 3 | The wide layout: from 1,200 by 700 pixels the map fills the window and the tabs float in a panel | Decision 030; point 15 | The stacked layout for every window |
| 4 | The measured Galileo report stands on a footbridge, as a section joined to no road (question Q5 of the specification says a footbridge is not a section) | Decision 028; point 8 | The report stays in the folder and off the network |
| 5 | "Check first" shows first the sections whose answer changes a number (0 of 58, 4 of 74, 6 of 54, 3 of 41); inside each group the order is the engine's | Point 11 | The engine's order only |
| 6 | The bridge that touches water for 6.8 m (`1306748042-1306748337-0`, 27 Feb) counts as "a bridge over the water" and carries 9,106 EUR a day of the 55,740. We propose: leave the rule for the pitch and keep the answer ready | Finding 5 of the code review; point 16 | One line in `dimitar/data/water.py` or in `ivan/engine/status.py`, then the engine, the pack and the deck again |
| 7 | Requirement D5 (Gabrovo uses the European flood hazard map): that map has no water on any road of the city, so Gabrovo is a stated what-if with no flood rows | `dimitar/TASKS.md`, "Needs from the other" | - |
| 8 | The thirteen lines added to `.gitignore` on 28 Nov | Point 4 | Change them: the file is shared |
| 9 | The team's names in `README.md`: Dimitar Mizinev (coordinator; the data and the page), Ivan Bardukov (the calculation and the look), Simeon Andreev (the business model), Natalia Stefanova (economist, experience in disasters). Are they right, and may they stand there? | The deck, slide 5 | - |

Also yours to read, with no answer needed today: decisions 025 (one calculation; Dimitar follows `build`) and 026 (people of places without a tag from the population grid).

## 6. What is open in your files

"Skip" means: it changes nothing that the jury sees today.

| What | Where | State | Before the pitch? |
|---|---|---|---|
| The calculator always takes the first date of an option (10.76 EUR shown where 27 Feb gives 225.03) | `ivan/calc/business-page.js`, lines 58 and 70 | **Fixed in `4f32082`** | Yes: one cherry-pick |
| A step with `days: null` is counted as 0 days ("0 EUR") | `ivan/calc/business.js`, lines 113 to 127 | **Fixed in `4f32082`** | Comes with it |
| A negative figure is ignored but labelled "your figure" | `ivan/calc/business-page.js`, lines 30 to 33 | Open; one line in `entered()` | Only if you have two minutes |
| The corridor list shows a raw id for the main town | `ivan/calc/business-page.js`, lines 53 to 57; `ivan/engine/run.py`, lines 663 to 708 | Open | Skip: it shows only on a Tsarevo or Gabrovo results file, and none exists |
| "Check first" stops with an error on an empty `options.json`, and on unknown traffic with two options | `ivan/engine/run.py`, lines 573 to 631 | Open; no real folder triggers it | Skip |
| A total that leaves out a corridor without traffic does not say so | `ivan/engine/cost.py`, lines 177 to 186 | Open; no real folder has that mix | Skip |
| Twelve pieces are "slow" with 20 m or more of water of unknown depth | `ivan/engine/status.py`, lines 54 to 57 | Open; with them closed no euro changes | Skip |
| Half the run time builds the open network again for each of 1,347 states | `ivan/engine/cost.py`, lines 100 to 109 | Open | Skip |
| "At most 46,634" beside "low to high 39,730 to 57,900": the traffic is drawn from 4,954 upward, so the range lies above the figure called "at most" | `ivan/engine/run.py` (the draw of an `upper_limit` corridor) | Open in the engine. The words on the page are softened on `build-dimitar` ("a worst case, not a proven ceiling"; gpenchev's `8260771`) | Comes with `build-dimitar`; the engine after the pitch |
| `extra_minutes_main_corridor` is 0 beside the cost: of two corridors with equal traffic the first wins | `ivan/engine/run.py`, line 211 (your note calls it a convention) | Open. The page lists every corridor instead | Skip |
| On 19 Feb "Reopen the main road" costs more (at most 4,717) than "Wait" (2,665): routes are chosen by time, and the faster route is 3 km longer | `ivan/engine/cost.py` | Open. A note on the tab "Options" says so on `build-dimitar` (gpenchev's `8260771`) | Comes with `build-dimitar` |
| The order of `check_first` ranks nothing: every `loss_if_wrong` is 0 | `ivan/engine/run.py`, line 580 (a convention, by your note) | Open. The page puts the 13 sections that change a number first | Skip |
| No result "with every unclear section open" per date. The audit computed 1,547 / 0 / 0 / 18,054 EUR with code of its own, not the engine's | The audit of the numbers, section 6, point 1 | Open: the most useful engine change for an honest range | After the pitch; the figures are in the speaker notes of slide 4 |
| 881 of 1,347 states hold an empty list of sections | The results file | Open: the page cannot mark an option's roads while an answer is on show, and says so | Skip |
| A second record for one section is refused | `ivan/engine/run.py`, line 94 ("until" Dimitar's task T2b) | T2b is done: the records carry the id of their date | Skip |
| No results file for Tsarevo or Gabrovo, and no settings file for Bulgaria (task T6e). Both folders ran through the engine today with the Greek settings, with no crash (output not kept) | `ivan/results/`, `ivan/settings/` | Open. The page shows both from their folders: the map, the records, "not computed" | Skip; say so if asked |
| Requirement X7 asks for a results file with a measured field report. None has one: the Evros file has `field_reports: []` | - | Open. The report is in the Gabrovo folder and the page shows it there | Skip; the pitch says exactly this |

## 7. What is open in your documents

- **`README.md`** (three of these are done in `1e40146` on `finish-plan`: the row of the flood hazard map is removed, "at most" is called a worst case, the limits of Gabrovo are said). Still open:
  - "Try it", step 1 says "about 40 seconds": the Evros run took 105 to 110 seconds on Dimitar's computer.
  - The first paragraph says the product "names the one uncertain crossing to check first". What the page does: it shows first the unclear sections whose answer changes a number.
  - The team table has two people and "(to complete)": the four names of question 9.
  - One sentence under "Licence and credits": the scenario folders and `data.js` hold roads and places taken from OpenStreetMap, which stay under its own licence (ODbL); the MIT licence covers the code.
- **`docs/SPEC.md`**: requirements S3, D5 and X5, question Q5 and the ten tokens of decision 022 are not what is built now (questions 2, 4 and 7 above; X5: the deck leads with Evros and the page opens on Evros; Dimitar's three pillars, past, present, future, are the order of the story, not of the screen). Yours to change or to leave.
- **`ivan/TASKS.md`** still says: next task T12, T5c and T6e to do, "Done: nothing yet".
- **`docs/TASKS.md`**, "Now", still says "Galileo is not yet used". The five tasks of your message to Dimitar are done (commits `7842042`, `e514037`, `45ecdf9`, `1192282`, `d5d2d0d`, 28 Nov, 19:40 to 19:46).
- **`docs/stack.md`**: the owner of most rows is "to verify"; so are the terms of Eurostat, of the Egnatia Odos counts, of the EU handbook and of the Gabrovo - Shipka report. You opened those sources.

## 8. For a person, not for code

- **Open the road operator's table once more and say "yes, 4,954, 5,889 and 2,137"**: it multiplies every Evros euro and nobody on Dimitar's side has seen it. Until then the pitch answers "read by one of us".
- The page from disk on the demo computer and on the projector; one rehearsal of the 3 minutes with the deck (`docs/presentation/The-Next-Hour-pitch.pdf`, on `build-dimitar`). The words are in the speaker notes; the demonstration step by step is in `docs/presentation/plan.md`, section 2.
- Who speaks, and who presses the keys.
- The upload form: the texts are ready in `docs/presentation/summary.md` and `stack-summary.md`.

## 9. Check before you push (three minutes)

```sh
python -X utf8 -m unittest ivan/tests/test_engine_core.py ivan/tests/test_engine_run.py   # 40
node --test ivan/tests/business.test.js                                                  # 9, or 12 with 4f32082
node --test dimitar/web/tests/                                                           # 96 on build, 97 on build-dimitar
python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider                         # 217 on build, 221 on build-dimitar; 3 are skipped without the raw downloads
python -X utf8 dimitar/publish.py --first evros-2026                                     # only if a results file or a folder changed
python -X utf8 dimitar/serve.py                                                          # then http://localhost:8766/
```

In the browser: Space plays the four dates; 26 Feb, "Check first", the row with the small line "section 7678511009-7678511010-0", "Confirmed open": at most 36,265 becomes at most 5,675.

## 10. Where to read more

| Topic | File (on `build-dimitar`) |
|---|---|
| Every finding in the code, with its case | `docs/reviews/2026-11-29-code-audit-by-ponytail-rules.md` |
| What the Evros numbers mean; seven points for the engine | `docs/reviews/2026-11-28-evros-numbers-audit.md` |
| Where each kind of data comes from; what is "to verify" | `docs/reviews/2026-11-29-where-the-data-come-from.md` |
| The register against the project; licences | `docs/reviews/2026-11-29-stack-check-and-licences.md` |
| The message to you, points 1 to 17 | `docs/TASKS.md` |
| What Dimitar's board needs from you, row by row | `dimitar/TASKS.md`, "Needs from the other" |
| The plan to finish | `docs/plan/2026-11-29-dimitar-finalize-by-1400.md` |
| The pitch: plan, deck, summary | `docs/presentation/` |
| gpenchev's review and his branch | branch `finish-plan`: `comments/2026-11-29-review-round-5.md`, `comments/2026-11-29-finish-plan-branch.md` |

## 11. What is open on Dimitar's side (so that you know we know)

- Nobody has opened the page from disk as a person, or on the projector, since the wide layout. A browser without a window did, today, with no error.
- Findings 11, 12, 15 and 17 of the code review; `build_scenario.py` does not call `map_extras.py` (after a rebuild of a folder that step is run by hand); the backdrop of relief exists for Evros only; the credit line of the Copernicus elevation model is "to verify".
- The people of the places: tags and the population grid overlap (Evros 65,105 against 53,928; Gabrovo 131,826 against 78,446). A choice for both of us, after the pitch.
- Tsarevo: 4 of the 7 closure records are not placed on the map, and one record probably stands on the wrong bridge.

## 12. Not before the pitch

Task T12 (traffic for roads without a count), a settings file for Bulgaria and task T6e, the result with every unclear section open, the order of `check_first`, the speed of the engine, the stylesheet and the font in `ivan/design/`, a video, a public repository.
