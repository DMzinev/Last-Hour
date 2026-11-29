# Branch `finish-plan`: what it holds and what was checked (29 Nov 2026, 11:20 EET)

Made by gpenchev's assistant. A standalone branch for the finish. Nothing was pushed to `main`, `build` or `build-dimitar`.

## What it holds

`finish-plan` = `build-dimitar` (f7d8157, the newest of the team, 29.11 10:54) + `review-comments` (d432cab: `comments/`, `web-suggested/`), merged with no conflict (the second branch only adds new folders).

Every other branch is already inside it: `main`, `prototype`, `build` (ce488af), `build-dimitar`, `build-dimitar-design`.

So it holds: the page (`dimitar/web`, with the two switches: light look, relief/rivers/woods), the engine (`ivan/`), the data and the three scenarios, the pitch deck (PDF, PPTX), the upload summary, the register of licences, the code audit, our review notes, and `web-suggested/` (the page with our clarity fixes, English).

## Checked here (fresh clone, 29.11 ~11:15)

| Check | Result |
|---|---|
| `node --test dimitar/web/tests/` | 97 pass, 0 fail |
| `node --test web-suggested/tests/` | 83 pass, 0 fail |
| `pytest dimitar/tests ivan/tests` | 258 pass, 3 skipped |
| `dimitar/web/index.html` opened from disk in headless Chromium (1600x900) | renders, no console error |
| `web-suggested/index.html` opened the same way | renders, no console error |
| Network references in `dimitar/web` (src/href/url/fetch/XHR, not counting vendor and data) | none |
| `data.js` size | 17,959,122 bytes (limit 20,000,000); results file 19,241,615 |
| `publish.py --first evros-2026` again | the same data; only the recorded size of `map.json` differs (1,373,935 against 1,379,211: line endings of Windows). Harmless, not committed |

## Not done by this branch

- Ivan's full version is not on GitHub; if it comes, our pieces go on top of it.
- Our clarity fixes are in `web-suggested/` only, not yet in `dimitar/web/` (wording about "at most" and "Best option", the "Unnamed road" cards).
- Nothing by a person: the page from disk on the projector, the 10-second test, the rehearsal.
- Open questions of the team: commit `88c00c0` (a path of Dimitar's computer, in `howto` there is also a `C:\Users\...` example), the public repository, `main` still empty, the upload.
- Gabrovo and Tsarevo have no euros (no traffic count); they stay labelled as what-if.

## Update 11:40: what was done in the branch, in order

| # | Item | Result |
|---|---|---|
| A1 | Calculator took the first date (audit 1) | Done. `ivan/calc/business-page.js`: the action is picked by the position of its row and shown with its date. Test on the real Evros file: "wait" on 19 Feb 10.76 EUR, on 24 Feb 188.27 EUR (20 trips a day, Soufli - Didymoteicho) |
| A2 | Step of unknown length was 0 days (audit 6) | Done. `ivan/calc/business.js`: not priced, "an unknown number of days", the result is null; test |
| A3 | "at most ... upper limit" and the order of options | Done in `dimitar/web/js/viewstate.js`: the three texts say "worst case, not a proven ceiling" (audit 3); the note under the options says that routes are chosen by time, so reopening can cost more on paper than waiting (audit 6). Tests. The words "Best option by the calculation" exist only in `web-suggested/`, not in the page |
| A4 | "Unnamed road section" cards | Done. The card says the flooded length and whether it is a bridge (from the results file); seen on the real 24 Feb data (56 cards). Test |
| A5 | Port of `web-suggested/` into `dimitar/web/` | **Not needed / not done.** Dimitar's page already has what the suggestions added: the "What this number rests on" block, Latin names, the grouping and the summary of "Check first", the "what-if" wording. The one-line answer is left out on purpose: the audit shows that it misleads. `web-suggested/` stays as a reference |
| A6 | Engine: "all unclear open" result per date, a tie-break of the main corridor | **Not done.** It is Ivan's code, it changes the results file (19.24 MB of 20 MB) and `data.js`, and needs his tests. For Ivan |
| A7 | Audit 15, 18, 19 | **Not done.** 15 is motion only ("do not announce a rolling number"); 18 is run time of the engine; 19 changes no euro (12 pieces; the audit ran it). For Ivan |
| A8 | Gabrovo T6c, Tsarevo T6a | **Already done by Dimitar** (the Gabrovo folder with the Galileo report on `footbridge-kadraviyat-most`, decision 028). The status "to do" in `docs/TASKS.md` is out of date |
| docs | README | A wrong row removed: the JRC flood hazard map is not used by Gabrovo (`docs/stack.md` says so); "upper limit" reworded; Gabrovo limits said |

Tests after the changes: page 97, calculator 12 (was 10), web-suggested 83, pytest 258 passed and 3 skipped. `dimitar/web/index.html#scenario=evros-2026&date=2026-02-24&tab=check` opened from disk in Chromium: no console error.

Still for people or the team: decision 5 of the audit (the bridge with 6.8 m of water, 9,106 EUR a day), commit 88c00c0, `main` and the public repository, the page on the projector without a network, the 10-second test, the traffic table of Egnatia, the rehearsal, the upload.
