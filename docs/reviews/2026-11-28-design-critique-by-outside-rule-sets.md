# A critique of the page by three outside rule sets (28 Nov 2026, 22:55 to 23:30)

- **Why:** Dimitar's word at 22:52: use the most useful of the outside repositories and skills "to give wings" to the work. A list of such repositories had been collected by another assistant (a local file, not in the repository).
- **What was used, for reading only** (cloned into a temporary folder outside the project; no script, launcher or installer of any of them was run; nothing of them is in the product):

| Rule set | Source | Licence | What was read |
|---|---|---|---|
| impeccable | `github.com/pbakaus/impeccable`, commit `2fc5e14` | Apache-2.0 | `skill/reference/`: critique, critique-rubric, mode-operate, operate, craft-floor, distill, clarify, layout, typeset, audit, harden, adapt, optimize, bolder, quieter |
| frontend-design | `github.com/anthropics/skills`, commit `e4bb5d9` | its own `LICENSE.txt` in the skill folder (to verify before any reuse of text) | `skills/frontend-design/SKILL.md` |
| superpowers | `github.com/obra/superpowers`, commit `22f0b46` | MIT | `skills/verification-before-completion/SKILL.md` (the rule "no claim without fresh evidence", applied to the checks below) |

- **How:** four critics, each with one rule set and one lens (the first minutes of a jury member; what to cut and reword; what is templated and where to be bold; the technical audit), then one judge who opened the code behind every proposal, rejected what breaks a rule of the project, settled the conflicts and kept nine changes. 30 proposals in (several of them the same change seen by two or more critics); the judge's list: 9 changes kept, 3 held for a decision, 13 rejected, 2 merged into a kept change.
- **The rules of the project that no proposal was allowed to break:** the ten colour tokens; no new font, library, build step or network request; the page opens from disk; `js/viewstate.js` prepares every word and number and the views only draw; no number added, hidden, re-rounded or re-labelled; the honesty sentences stay in sight.

## 1. What the critics agreed on

The first screen should say, in this order: "at most N EUR per day" for the chosen date; directly under it what the euros are and what the number rests on; then how the cost moved over the four dates; beside a taller map on which the only yellow is the roads that are slow, closed or unclear. Before tonight the sentence on the detour cost and the strip of the dates were the last things of the tab, under four figures that are all 0 for Evros; the map left about 90 px of the window unused; and the loudest marks of the map were the rings of an option chosen on another tab.

## 2. The nine changes made

| # | Change | Seen after the change (Evros, 24 Feb, window 1280 x 800) |
|---|---|---|
| 1 | Tab "Now": the scope sentence stands under the number; the cost by date stands before the four second numbers; the line of an answer stands directly under the date sentence | "Detour cost, one part of the indirect loss" at 425 px from the top (it was about 1,394); the strip at 749 |
| 2 | The map takes the unused height of the window (the window's height less 350, at most 720 px); the plain roads are drawn at 0.75 in place of 0.55 opacity; the legend opens by itself from a window height of 1,180 px | Map 450 px high (it was 380); the four dates whole on the first screen (lower edge at 775 of 800) |
| 3 | The dashed yellow rings of the chosen option are drawn on the tab "Options" only | 0 of 8 rings in sight on "Now"; 8 on "Options" |
| 4 | The line under the map is a short key of the map while no road is picked ("Yellow line: ... White line: open. Blue hatching: ... Press a yellow road ...") | Read on the page; Gabrovo reads the words of a scenario without statuses |
| 5 | The label of the lead number is in sight ("Label of this number: Assumed"), not only as hover text | Under "Low to high" |
| 6 | The four second numbers are short sentences in body size, still in two columns | Each item 62 to 83 px high |
| 7 | A row of "Check first": the name in bold, the id of the section as a small grey line under it, the two buttons beside the name | Five of five rows in sight have the buttons on the line of the name |
| 8 | Options: no empty bar under "0 vehicle-days" | The three empty tracks take no height |
| 9 | One line of words while the page loads, which stays if the page does not start | In `index.html`; not tried with a blocked script |

- Change 6 alters a step that Dimitar approved at about 21:22 ("the second numbers as figures in two columns"): the two columns stay, the figures are smaller. To undo it: the rules `.second-item` and `.second-value` of `css/page.css`.
- Tests: 88 page tests pass (`node --test dimitar/web/tests/`; three new ones, one expectation changed for the new line under the map). The browser's log is empty.

## 3. Held for Dimitar's word (not built)

1. **BUILT at 23:32, at Dimitar's yes ("Да, изведи ги"): "Check first" shows first the rows whose answer changes a number.** Seen in the browser on the Evros file: 19 Feb none of 58 (the page says so); 24 Feb 4 of 74; 26 Feb 6 of 54; 27 Feb 3 of 41; a press on "Confirmed open" of the sixth row of 26 Feb takes the lead number from at most 36,265 to at most 5,675 EUR per day. A row whose two prepared results hold the same numbers is written as one line ("If it is closed or open"). 91 page tests pass. What it was before: Today 13 of the 227 rows differ between "if closed" and "if open" (0 of 58 on 19 Feb, 4 of 74 on 24 Feb, 6 of 54 on 26 Feb, 3 of 41 on 27 Feb), and all 13 stand behind the fold. Three critics call it the most valuable change left. It was held because Dimitar tied a change of this kind in "check first" to Ivan's yes (20:31), and the rows now stand in the order of the results file. Until then, with no code: open `#scenario=evros-2026&date=2026-02-26&tab=check`, open "Further unclear sections" and use its last row (open: at most 5,675; closed: at most 36,265 EUR per day).
2. **The words Past, Present, Future and one question per scenario** (the story block). No map file holds a story, so the switch at the top shows no such word. The effect would be large, but it is a change of the data build and the three questions are the team's words to agree.
3. **Gabrovo and Tsarevo open on "Records"** in place of "Now" (which shows "not computed"). Dimitar chose "Now first" at 20:31. With no code the presenter opens `#scenario=gabrovo-hypothetical&tab=records` and `#scenario=tsarevo-2023&tab=records`.

## 4. Rejected, and why (the main ones)

- A road-sign typeface: no new font; a different face on every system.
- A wider page and a wider map column: decision 022 says about half; it pushed the strip off the first screen again.
- Fainter place names: they are how a person finds Didymoteicho on a map without a background.
- The outline of "What this number rests on" replaced by a rule: it would make the worst-case caveat quieter.
- Hiding the lines of an option that is not chosen: it hides numbers.
- A rewrite of the sentence "If they are open, the cost is lower": the critic's count was wrong (13 rows do show a lower cost).

## 5. What was not done

- The page was not opened from disk with the network off by a person, and not seen on a projector.
- The loading line (change 9) was not tried with a damaged copy of the page.
- `:has()` hides the legend line of the option rings on the other tabs; in a browser without it that one legend line stays in sight (the rings themselves are hidden either way).
- The three repositories are not in `docs/stack.md`: a row for each waits for Dimitar's "да" (with the two of the earlier evening, Hallmark and Claude-BugHunter).

## 6. Where the raw material is

The full answers of the four critics and of the judge: `handoff/records-2026-11-28-evening/review-outputs/design-critique-2325/` (local only).
