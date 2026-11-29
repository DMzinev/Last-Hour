# Review of the engine, the calculator and the page, 29 Nov 2026

- SUBAGENT review, read only, run in the night of 28 to 29 Nov: 14 lenses, then one skeptic per finding and a
  second one on every grade A. 59 findings, 48 after duplicates, 32 checked, 30 confirmed, 2 refuted.
- **It looked at the page as it was before Dimitar's 21 commits of 28-29 Nov** (this clone had not fetched them).
  The page findings below were checked again on the merged page only where the last column says so.
- The engine held: every option, state and "check first" entry of the four results files was recomputed with
  0 mismatches, and the committed results are what today's code writes, byte for byte.
- Grades: A = a wrong number, lost data or a crash on a path normal use reaches; B = a real defect on a
  reachable path; C = wording, style or an input nobody would produce (those are in `docs/backlog.md`).

## Waits for Ivan (each changes a requirement, a decision or what is counted)

| Grade | Where | What | The choice |
|---|---|---|---|
| A | `dimitar/scenarios/tsarevo-2023/options.json:6`, `ivan/engine/run.py:720` | Tsarevo, 5 Sep, Options: "as it happened" and "no temporary crossing" show 0 person-days cut off and 0 EUR exposed over a step whose source says "5 Sep to 27 Sep", under a headline of 480 people cut off. Cause: `steps_start_from: all_open` leaves out the closures of 5 Sep; `test_engine_run.py:1010` asserts the 0 on purpose | Count the day (a one-day step, about 480 person-days and 13,070 EUR; the tied ranks go), or say on the screen that the options leave 5 Sep out |
| B | `ivan/engine/run.py:546` | Tsarevo totals read as exact (480 people; 0 on 7 Sep) while the date lists closures the engine cannot place (`closed_but_not_placed` is read nowhere) | A new field of agreement B (`at_least` and the ids), or only a sentence on the page |
| B | `ivan/engine/run.py:886` | Evros, 7 sentences: "a measure that costs less than K x X pays for itself" is drawn from a saving that is only "at most" | Drop the pay-back clause for an upper limit, or turn it round ("costs more than ... does not pay") |
| B | `ivan/engine/run.py:1055` | Evros, 19 and 27 Feb: the tie-break of decision 031 lists first four sections that change nothing; the three road-51 sections that move the best plan by 36,169 EUR a day stand lower. Dimitar's page now puts the sections whose answer changes a number first (`819d255`); the engine's order is unchanged | Change the tie-break of decision 031, or leave the order to the page |
| C | `docs/SPEC.md` S6, S13 | The play button and the keyboard path to the map were missing. Dimitar has since built "Play the dates" and lists that answer the map; not checked against S6 and S13 word for word | Nothing, if his build covers them |

## Open, needs no ruling

| Grade | Where | What | Checked on the merged page |
|---|---|---|---|
| B | `ivan/engine/run.py:543` | People cut off and output exposed take their label from the value of time: Tsarevo's "480 people" reads Assumed, its inputs are Observed. Fix: their own labels in `totals` | engine, unchanged |
| B | `ivan/engine/run.py:895` | Gabrovo, four bridges: "This action changes no detour cost" where no counted corridor uses the bridge at all (not measured, not zero) | engine, unchanged |
| B | `ivan/engine/run.py:932` | Importance "low" where the figures it rests on are unknown (Tsarevo's state bridge, drawn thinnest). Should be empty | engine, unchanged |
| B | `ivan/calc/business.js`, `ivan/engine/run.py` | Calculator, Tsarevo: the only road on offer gives 0 EUR over the 226-day closure, with no word why (the route from the town's junction never used the bridge) | calculator, unchanged |
| B | `ivan/calc/business-page.js:59` | A second file that is not a results file leaves the old result on screen, frozen | calculator, unchanged |
| B | `dimitar/web/js/viewstate.js` (`buildReports`) | Field-report cards ignore the date: Tsarevo, 7 Sep, shows three closures as held; the map shows one. `holdsOn` is used on the folder path only | yes: still there |
| B | `dimitar/web/js/viewstate.js` (`buildTraffic`), `views/sources.js` | Numbers tab: 1,620 traffic rows on Evros and 3,346 on Gabrovo, all gravity rows, unfolded | yes: still there |
| B | `dimitar/web/js/viewstate.js` (field table `F`) | The modelled gravity line (`totals.modelled`, `options[].modelled`, decision 023) is never shown: Tsarevo, 7 Sep, leads with "not computed" while the file holds a Modelled 131 EUR a day | yes: still there |
| B | `dimitar/web/js/viewstate.js` (`styleOf`) | A section with no importance is drawn at the "medium" width (4 px) while the legend shows medium at 4 px; on Evros the 24 open sections are wider than the 73 cut ones (2 px) | yes: the widths are the same; the map is in colour now, so how it reads was not judged again |
| B | `dimitar/web/js/views/checkfirst.js` | A row's "Details" closes on every click; after "Take the answer back" the keyboard focus is lost | not checked again |
| B | `dimitar/web/css/page.css` | Long date labels overflow their timeline buttons (Tsarevo); the Gabrovo cost table is wider than its column; folded parts stay closed on paper | not checked again (the layout changed) |
| B | `dimitar/web/js/viewstate.js` | `main_corridor` is not read, so the minutes are not named by their corridor; choosing an option did not change the map (S14) | not checked again (Dimitar added a preview of an option and a list of corridors) |

## Fixed

- On the merged page, by Ivan's side (`f2ef4a0`): modelled minutes and gravity vehicles with one decimal
  ("2.0 minutes", was "2.0002"; backlog line of 28 Nov); what an option avoids keeps "at most", and a range
  wholly below zero reads "Added per day" (backlog line of 28 Nov); options of which only some have a rank.
- By Dimitar's commits, seen on the merged page: a click on the date on show keeps the answer; the map names
  the main town; the map fills the window; the map credits are in sight.

## Not checked

- `dimitar/tests` (no pytest on this machine). The page opened from disk with the network off (S1). The print
  view on paper. The merged page by a person: it was opened once in Chrome through a local server on Evros,
  with no error in the console.
