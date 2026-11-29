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
