# Review of the evening's changes to the page (28 Nov 2026, 22:10 to 22:46)

- **What was reviewed:** the changes to `dimitar/web/` of 28 Nov 2026, 20:20 to 21:25: the tabs, the timeline of dates, the strip of the cost by date, the pick of a road, the rings of an option, the address of the page, the help. Commit `f28d922` of branch `build-dimitar-design`.
- **How:** four independent readers (the logic of `js/viewstate.js`; the drawing in `js/views/`; the words; the look), each given the code and not our opinion of it. Then a second, sceptical reader per report tried to knock every finding down by running the page itself.
- **Result:** 29 findings were checked. **27 stand, 1 falls, 1 could not be decided.** Several of the 27 are the same defect seen by two readers; there are 21 different defects.
- **No number on the page was found wrong.** Every finding is about what the page says, marks or lets the user do.
- **Fixed on the same evening:** 19 of the 21. Left: 2 (section 3).
- After the fixes: 85 page tests pass (`node --test dimitar/web/tests/`), 174 data tests pass; seen in a browser on Evros, Gabrovo and Tsarevo at window widths 1280 and 1680; the browser's log is empty.

## 1. The findings that could mislead or that broke a function

| # | Finding | How it was confirmed | What was done |
|---|---|---|---|
| 1 | After an answer to "check first", the option "Wait for the water to drain" got a dashed ring on the answered road, as if the option changed it | 454 of 454 answers of the Evros file | No ring of an option is drawn while an answer is on show; the legend says so in one sentence (`map.option_marks_note`) |
| 2 | After an answer the rings of the other options vanished without a word | 881 of 908 cases: the states behind the options of an answer hold no list of sections in the results file | The same sentence in the legend. The real cure is in the results file (section 4, point 1) |
| 3 | Under an answer the strip showed the date's own cost (46,634) beside a lead number that the answer had changed (36,265), under the same words | 13 of 454 answers change the lead number | The strip keeps the numbers of the dates and says, while an answer is on show, that it does so |
| 4 | A press on the date that was already on show threw away the answer and the picked road | Reproduced with the page's own actions; only when the page was opened without a date in its address | The button of the date on show carries `keep`; the press changes nothing |
| 5 | After an answer, the tabs "Options" and "Numbers and sources" showed the numbers of the answer and nothing on them said so | The line "On show: your answer ... not a field report" stood only in the tab "Now" | A line under the tabs on "Check first", "Options" and "Numbers and sources" (`panels.notes`) |
| 6 | Gabrovo and Tsarevo: the marked road could not be pressed, because the ring of its record lay over it | Geometry computed at the opening zoom: the hit line of the 30 m footbridge lies wholly inside the ring | A press on the ring picks the road of its record (`map.markers[].pick_action`) |
| 7 | "Check first": after an answer the three buttons took the row and the name of the road was squeezed (117 px at a window of 1440 px, 0 px at 1024 px) | A browser of the reviewer's own, measured at seven widths | The name keeps its width; the buttons go under it where the row is too narrow. Measured after the fix: 543 px at 1280, with and without an answer |
| 8 | Print: the map was printed without its legend on a window lower than 1,100 px, and every "Details" was printed closed | A real print to a file, text taken out and searched | Every folded text is opened for the print and closed after it (`js/app.js`) |

## 2. The smaller findings

| # | Finding | What was done |
|---|---|---|
| 9 | The words "detour cost, one part of the indirect loss" were out of sight on the tabs "Check first" and "Options", where euros are shown (requirement H2) | The sentence stands under the tabs on both |
| 10 | The help said that a ring marks a field report; a field report of a results file gets no ring | The help of a scenario with a result no longer says it |
| 11 | The help described only a scenario with a result; four statements were wrong for Gabrovo and Tsarevo | A scenario shown from its folder gets its own help texts (no "Check first", a text on "Records") |
| 12 | The dashed ring of a picked road was named nowhere | A line of the legend while a road is picked; a sentence in the help |
| 13 | On paper the strip kept its heading and lost every row | The rows are printed, with their bars |
| 14 | An address pasted into the open page changed nothing | Fixed at 22:32, before the review ended |
| 15 | The "Details" of a row shut at every press in that row | The open rows are remembered over a redraw |
| 16 | The keyboard focus was lost after "Take the answer back" | The focus goes to the first button of the same row |
| 17 | The focus ring was cut off on the tabs and the date buttons | Drawn inside the button there |
| 18 | The ring of a road stood on the end of a line of two points, not on its middle (38 of 102 marked sections on 19 Feb) | Half-way between the two ends |
| 19 | The date labels of Tsarevo ran out of their buttons | A long label wraps inside its button |
| 20 | Phone width: "Show on the map" changed a map that was out of sight | The page scrolls to the map when it is out of sight |
| 21 | `SCREEN.md`: three parts missing in the table of the top level; the table of the map cut in two | Rows added, the table rejoined |

## 3. What was left

- **A closed or slow road can be picked only with a pointer.** "Show on the map" exists only in the rows of "check first". Requirement S13 (a "Should") asks for the keyboard too. Not built.
- **Could not be decided:** whether a scroll bar that appears or goes makes the map fit itself again and lose the user's zoom. The mechanism is real; nobody saw it happen. The page now keeps the room of the scroll bar (`scrollbar-gutter: stable`), which removes the likely cause. To verify by a person on the demo machine: zoom in, open "Legend", press a tab; the zoom must stay.
- **The finding that fell:** that `docs/help/the-page.md` named the old server. It had been corrected before the review ended.
- **Not covered by any reader:** the Gabrovo and Tsarevo folders record by record; the copy of the results inside `data.js` against `ivan/results/evros-2026.json` byte for byte (that comparison was made in the earlier hunt of 20:05, on the file of that time); a print on paper after the fixes (the folds were seen to open on the print event in the browser; no page was printed).

## 4. For Ivan (the engine)

1. In `ivan/results/evros-2026.json`, 881 of the 1,347 states hold an empty list of sections: the states behind the options of an answer to "check first". So the page cannot mark the roads that an option changes while an answer is on show. If each such state listed the id and the status of its sections, the page could. Not urgent: the page says in the legend that the roads are not marked then.
2. A field report of a results file has a position but the page draws no ring for it (the rings are built from the records of a scenario folder). The Evros file has no field report, so nothing is missing today. To decide together whether such a ring is wanted.

## 5. Where the raw material is

- The full answers of the eight readers: `handoff/records-2026-11-28-evening/review-outputs/page-review-2238/` (local only, never pushed).
- The tests written for the fixes: the last six of `dimitar/web/tests/viewstate.test.js`.
