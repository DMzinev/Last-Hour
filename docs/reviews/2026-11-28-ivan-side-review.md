# Review — Ivan's side (engine, results, calculator, design, docs) — 28 Nov 2026 — Opus 5.5 and Sonnet 5.5 — SUBAGENT

Verdict: **accepted with fixes made; one A stays open by decision and waits for Ivan (finding 9).**

- Asked for by Ivan in chat ("one more ultracode review for fixing issues"). One round: five finders, one per
  dimension, then one second reviewer per A or B finding, told to refute it. 13 findings confirmed as A or B,
  1 refuted, 14 graded C. Failure class of what was found: PRODUCT.
- Reviewed at commit `fb6f1e9`. Graded by how the input arises in normal use (the demo, a juror clicking, a
  team member running the documented command), not by precedent.
- The fixes were checked once each by an independent agent that reproduced the finding and matched every
  changed number to its cause. No second review was run.

## Findings

| # | Grade | How it happens | file:function | Status |
|---|---|---|---|---|
| 1 | A | A juror opens "check first" on Evros. Under the answer "closed" the option "Reopen road 51 if its bridge is found passable" reopened the bridge just found closed. This, not the data, made every Evros loss 0 | `ivan/engine/run.py:options` | fixed `9b55960` (decision 033) |
| 2 | A | Evros, 24 and 27 Feb: 34 rows with 20 m or more of water of unknown depth read "slow"; 12 sections were drawn passable | `ivan/engine/status.py:section_status` | fixed `9b55960` (decision 033) |
| 3 | B | A scenario with an unclear section and a corridor of unknown traffic: the documented command stops with a TypeError | `ivan/engine/run.py:_regret` | fixed `9b55960` |
| 4 | A | Gabrovo, the closing case: the one traffic figure, 1,788 a day, is the study's approach from the north; the corridor crosses the pass, 4,379 | `dimitar/scenarios/gabrovo-hypothetical/traffic.json` | fixed `f911aec` (decision 032); a person still reads table 5.1 |
| 5 | A | The sources tab lists 5,039 traffic rows as "Source: not given in the file" | `ivan/engine/run.py:run` | fixed `9b55960` |
| 6 | A | Every "check first" card: the sentence said "changes the cost" with two equal costs (212 of 227), left out "at most", named plans by id | `ivan/engine/run.py:_check_first_sentence` | fixed `9b55960` |
| 7 | A | Tsarevo opens on 5 Sep: "0 vehicles per day with no route" beside 480 people cut off; the figure is unknown | `ivan/engine/cost.py:state_cost` | fixed `9b55960` (decision 033) |
| 8 | A | Gabrovo: the state with every bridge open was named "A day with one bridge of the centre closed" on every view | `dimitar/scenarios/gabrovo-hypothetical/scenario.json` | fixed `f911aec` |
| 9 | A | Evros opens on 19 Feb: "Reopen the main road" costs more than "Wait" and ranks last. The cost is measured on the fastest route (C3, a Must), which is longer in kilometres | `ivan/engine/cost.py:_fastest_from` | **open, Ivan's decision**: routing by total cost changes C3 and C8. Since `b4b7de2` the option's own sentence says why (decision 034); `docs/backlog.md` |
| 10 | A | The calculator with the Evros or Tsarevo file: an option of a later date showed the first date's result | `ivan/calc/business-page.js` | fixed `51cad1f` |
| 11 | B | The calculator's road list offered thousands of gravity pairs that give no detour | `ivan/calc/business-page.js` | fixed `51cad1f` |
| 12 | B | A minus sign typed by mistake: the figure was replaced in silence and still called "your figure" | `ivan/calc/business.js` | fixed `51cad1f` |
| 13 | B | The README's space-data table said the JRC flood hazard map is used for Gabrovo; decision 030 says it is not | `README.md` | fixed `3037a41` |
| 14-27 | C | Wording, style, hypotheticals and nicer designs (14 findings) | several | `docs/backlog.md`, one line each (`3037a41`); the calculator's "null days" was fixed in passing (`51cad1f`) |
| - | refuted | "An accepted 'open' field report is overridden by every option step that closes its section": the second reviewer reproduced the mechanism and found it is what an option step means | `ivan/engine/run.py:options` | no change |

Found by the checks of the fixes, all C: the state cache keys on the statuses only (one display field);
three sentence forms that no file reaches. They are in `docs/backlog.md`.

## What was checked and is fine

- The worked example's three options recomputed by hand with the reviewer's own shortest-path code: 12,360 /
  14,220 / 2,460 euros; 500 / 1,500 / 3,000 vehicle-days.
- Evros, 24 Feb, the corridor Soufli - Didymoteicho recomputed from the folder and the inputs of the file:
  the extra minutes, the extra kilometres and both euro parts agree with the results file.
- The gravity estimate rebuilt for Gabrovo from the folder and the settings: the flow on road I-5 and the
  modelled detour agree with the file. The modelled line is never added to a counted figure or used in a rank.
- Nothing a business types leaves the calculator page: no storage, no request, no value in the address.
- No key, token or password in any tracked file; no file over 20 MB; `.gitignore` covers `.env`, `*.db`,
  virtual environments and caches.

## Acceptance (commands and their last line, at `b4b7de2`)

- `python3 -m unittest ivan/tests/test_engine_core.py ivan/tests/test_engine_run.py ivan/tests/test_gravity.py`:
  `Ran 92 tests` / `OK`
- `node --test ivan/tests/business.test.js dimitar/web/tests/`: `tests 94` / `pass 94` / `fail 0`
- Old against new for the four results files after each change: every kind of difference matched to one fix.

## Not checked (and why)

- `dimitar/tests` (the data work, 170 tests on Dimitar's computer): no pytest and no geopandas on this
  machine. Two of its files were changed by Ivan's side (the Hemus option, the Gabrovo traffic figure).
- The page and the calculator opened from disk with the network off (requirement S1): the browser tool cannot
  open a `file://` address. Both were seen through a local server, with no error in the console.
- Table 5.1 of the AECOM report by a person: two reviewers read the report's text taken out of the PDF by a
  program.
- How the page looks: Dimitar's part, not reviewed here beyond the fields it reads from the results file.
