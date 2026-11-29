# The branch `finish-plan` and gpenchev's mail of 11:45, checked (29 Nov 2026, 12:05)

- **Why:** Dimitar's word: "review the plan uploaded in GitHub and also this" (a mail from gpenchev, pasted into the chat: every fix is made and pushed to `finish-plan`, commit `beb52c5`; nothing pushed to `main`, `build` or `build-dimitar`).
- **How:** the team's command `/hk-review-plan`, read only. The branch was checked out in a throwaway copy beside the clone; every claim of the mail was checked with a command; the engine of that branch was run again on the Evros folder (134 seconds) and its output compared with the results file he committed; his deck was opened in PowerPoint; his page was opened from disk in Edge without a window. Nothing of `finish-plan` was changed and nothing of it was taken into `build-dimitar`.
- **In one line: the mail is true in every point that could be checked, and the work is sound. It changes a headline number in Ivan's folder two hours before the upload, so it needs Ivan's yes and six small fixes before it can be the final version.**

## 1. What `finish-plan` is now

`build-dimitar` as of 10:54 (it lacks our five later commits, among them `docs/FOR-IVAN.md`; a merge with `build-dimitar` goes through with no conflict, tried at 12:01) plus:

| Commit | What | Whose files |
|---|---|---|
| `4f32082`, `8260771`, `5a2f833`, `1e40146` (11:18 to 11:22) | The calculator takes the action by row with its date and does not price a step of unknown length; softer words about "at most"; facts of an unnamed section; three lines of `README.md`. The two page commits are already on `build-dimitar` | Ivan's (calculator, README), Dimitar's (page) |
| **`beb52c5` (11:45), one commit** | **The engine:** a bridge over water is unclear only from 20 m of water, or when the whole section is wet, or when its length is unknown; 20 m or more of water of unknown depth close a section; of two corridors with equal traffic the one with more extra minutes is "the main corridor"; for every date a new state with every unclear section open (`state_all_unclear_open`). **With it:** the Evros results file and `data.js` made again, the contract file with the new field, the page (a sentence with both ends; the lead number rolls after "at most"), the deck as a PowerPoint file, the pitch plan, the summary, `README.md`, his notes | Ivan's (`ivan/engine/run.py`, `status.py`, the results file, a test file), shared (`contracts/`), Dimitar's (the page, `data.js`, the deck, two documents) |
| Folders `comments/` (5 files) and `web-suggested/` (30 files, 0.5 MB) | His review notes (four of the five are in Bulgarian) and a second copy of the page's code with his earlier suggestions | His own |

## 2. The claims of the mail, one by one

| Claim | Checked how | Result |
|---|---|---|
| Nothing pushed to `main`, `build`, `build-dimitar` | The heads on GitHub at 11:57 and 12:02 | True: `3cace84`, `ce488af`, `76c0e48` |
| Page tests 98; calculator 12; `web-suggested` 83; Python 263 with 3 skipped | Run in the copy | True, all four |
| 27 Feb falls from 55,740 to 46,634 EUR per day; the other three dates as before | Read from his results file; our tool for the deck's figures | True: 2,665 / 46,634 / 36,265 / 46,634. Of the 13 figures of the deck only this one differs |
| The other end: 1,547 / 0 / 0 / 22,129 EUR per day | Read from the new states | True |
| `data.js` is 18,025,436 bytes | The size as stored in the repository | True. The results file is 19,259,713 bytes, under the limit of 20,000,000 |
| The results file is the engine's own | The engine of his branch run again on the Evros folder; the two files compared whole | **True: equal** (1,335 states, 12 options) |
| The page says both ends under "What this number rests on" | The page opened from disk, 27 Feb | True: "If every unclear section turned out to be open, the detour cost would be 22,129 EUR per day, against 46,634 EUR per day with all of them closed. The real figure lies between the two..." No error |
| The lead number rolls after "at most" | The code read (`dom.js`); his tests | True by reading; not watched |
| Slide 3 has 46,634, bars in the new scale, "373 automatic tests" on slides 3 and 5 | His deck opened in PowerPoint (5 slides, no repair asked); slide 3 looked at; the words of every slide and note compared with ours | True |
| The PDF still says 55,740 and 362 | The words of the PDF read | True: 55,740 once, 362 twice. It is our file of 10:04, untouched |
| The picture on slide 3 may show old numbers | Looked at | No old lead number is in sight (the strip in the picture ends at 26 Feb). Out of date in it: the chips "5 Slow, 16 Closed" (his data: 2 and 19) and the new sentence, which is missing |
| "373 automatic tests" | Counted | True for a copy without the raw downloads: 218 data + 45 engine + 98 page + 12 calculator. On Dimitar's computer three more data tests run |

Also checked, not in the mail: the demonstration still holds on his data (26 Feb, 54 unclear, 6 that change the number, the sixth row gives at most 5,675 with +4.8 minutes; 24 Feb, 4 of 74). On 27 Feb the rows that change a number are now 2 of 39 (they were 3 of 41), and on 19 Feb 0 of 57 (58). The chips of the map change: 24 Feb reads 2 slow, 19 closed, 74 unclear (5, 16, 74 before); 27 Feb reads 19, 23, 39 (28, 14, 41 before). The label of the corridor Soufli - Didymoteicho is now Derived, as the folder says.

## 3. The review, by the six questions of the command

1. **What is missing.**
   - **Ivan's yes.** The change is in his folder and in rule P1 of his specification. `docs/SPEC.md` is not changed, so the rule as written ("a bridge over the water is unclear") and the code now differ.
   - **A decision record.** A rule changed and a headline number with it; `docs/decisions/` has no entry. Our approved plan for today says: no change of a number unless both developers decide by 12:00.
   - The five later commits of `build-dimitar` (a merge without conflict brings them).
   - The PDF of the deck; the picture on slide 3; two stale places in the speaker notes of his deck ("362 automatic tests" under slide 3; "217 ... 96 ... 49" under slide 5).
2. **What is larger than it looks.** "Tell Ivan about the contract" hides the real size. Ivan is preparing his own large push. If it changes `ivan/engine/` or holds a results file run again, his file and this one cannot be joined line by line (each is one whole file of 19 MB, and so is `data.js`): one of the two is given up, the engine runs again (134 seconds), the page is packed again, every test and the deck's figures are checked again. If his version does not touch the engine, there is nothing to join and `finish-plan` saves him the work.
3. **What repeats something we have.** The deck is built by a script (`handoff/records-2026-11-29/deck/build-deck5b.ps1`, local) and was changed here by hand in the file. The next build by the script would bring the old numbers back unless the script gets the four new values.
4. **What is said and not proven.** One sentence of the page: "The real figure lies between the two". Both ends are priced with the count borrowed from the next stretch of the road, an upper limit; with the only count at the stretch itself (2,137 a day) each end would be 43 % of what is shown. So the real figure can lie below the lower end. Proposed words: "As far as the unclear sections go, the figure lies between the two".
5. **Observed against modelled.** Kept. The lower end is the engine's result and the page says "would be". One thing to say aloud: the two bridges that are now open at 5.5 m and 6.8 m carry water that the satellite did see; they are open because less than 20 m of them is wet, as for any other road, not because someone looked.
6. **If time runs short.** Keep the engine change, the results, the page and the calculator. Leave out of the final version the folders `comments/` and `web-suggested/` (the team's files are in English, and a second copy of the page's code confuses a reader). Do not change the deck by hand again: build it once by the script, with a new picture, and export the PDF from it.

## 4. Is the change itself right

- **The bridge rule:** yes, as a rule, and it is tested (four cases: an end that touches, a short bridge wholly in water, 20 m, an unknown length). It removes the weakest point of the old 27 Feb figure: 9,106 EUR a day that rested on 6.8 m of water. Three flood rows change their status, and one of them changes money.
- **Water of unknown depth closes:** yes; it is what rule P1 already said in words. Twelve pieces go from slow to closed. It is the reason why the lower end of 27 Feb is 22,129 and not the 18,054 that the audit of 28 Nov computed under the old rule.
- **The main corridor:** yes; the page no longer has "0 minutes" beside a cost. No test of its own.
- **The state with every unclear section open:** yes; it is point 1 of section 6 of the audit of the numbers, the change that the audit called the most useful. The contract file gains one key per date, and its version number stays 1.
- **The size:** 19,259,713 bytes: 740,000 bytes under the limit.

## 5. Recommendation

**Carry it out after fixes, and only with Ivan's yes.** In this order:

1. **Ask Ivan now** (one line): "Does your version change `ivan/engine/` or the Evros results file? `finish-plan` at `beb52c5` holds a tested change of rule P1: 27 Feb becomes at most 46,634, and every date gets its lower end. Yes or no to taking it?" If he says no, or says nothing, the final version keeps 55,740 and this branch waits until after the pitch: the figures of our deck and documents stand as they are.
2. If yes: a decision record (the rule, who agreed, when); Ivan changes the words of rule P1 in `docs/SPEC.md`.
3. The sentence of point 4 above, in `dimitar/web/js/viewstate.js`, with its test.
4. `finish-plan` merged with the head of `build-dimitar`; every test run on Dimitar's computer, where the three skipped data tests run too.
5. The deck built once by the script with the new values, a new picture of the page for slide 3, the notes corrected, the PDF exported from it. `docs/FOR-IVAN.md` and the plan corrected for the new figures (27 Feb; 2 of 39; the chips).
6. `comments/` and `web-suggested/` kept out of `build` and `main`, or taken in knowingly.

**Not checked:** the lead number rolling, by eye; the page of his branch on any tab but "Now", in a browser (his 98 tests draw every tab); the deck's slide 5 by eye (its words were compared); whether Ivan's own version exists in a form that meets this one: nobody on Dimitar's side has seen it.
