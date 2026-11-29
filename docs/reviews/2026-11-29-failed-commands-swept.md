# Every failed command and background task of the session, swept (29 Nov 2026, 01:15)

- **Why:** Dimitar's word at 01:08: "for all background tasks and commands that failed and exited with code 1: fix them, so that we do not leave them like that and perhaps not finish the app".
- **How:** the record of the whole working session (28 Nov 19:47 to 29 Nov 01:08) was searched by a script for every command that ended with an error and for every background task; each was put in one of three groups; then every check was run again, fresh.
- **Result:** 32 commands ended with an error; 17 notices of background tasks. **Nothing of them was left broken.** One real defect of the data code was found on the way and fixed.

## 1. The 32 commands

| Group | How many | What they were | State now |
|---|---|---|---|
| A test failed while a change was half made | 19 | A page test that named old words or an old form, run between two edits of the same change | All fixed in the same change. Fresh run: 96 page tests pass |
| My own mistake in a command, the work itself went through | 8 | A wrong path, a quoting mistake, a script started from the wrong folder, the browser pane not yet open | Each was redone at once. Nothing depends on them |
| A push or a check that said "error" though it succeeded | 5 | The last line of the command was a search that found nothing (which the shell reports as code 1), or Ivan's tests were started on a folder in place of a file | Checked against GitHub: every push is there |

- The first of the 32 (28 Nov, 19:49) was a check of two candidate colour sets for the bars: set A passed every check and is the one in the stylesheet; set B failed and was not used.
- `node --test ivan/tests/` "fails" because it is given a folder: Ivan's own command, `node --test ivan/tests/business.test.js`, passes (9 tests).

## 2. The background tasks

- Two were stopped when the session was restarted on 28 Nov at about 22:27 (the audit of the Evros numbers and the review of the evening's page changes). Both were started again from where they stood and ended; their results are in `docs/reviews/`.
- All others ended: three readers of the bug hunt, a rerun of Ivan's engine, the critique by outside rule sets, the three readers before the refined page, the data step of the road map, the built-up areas, a check of the population grid.

## 3. Every check, run again at 01:15

| Check | Result |
|---|---|
| Page tests (`node --test dimitar/web/tests/`) | 96 pass |
| Data tests (`python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider`) | 217 pass (216 before the fix of section 4) |
| Ivan's tests | 40 and 9 pass |
| The check of the three scenario folders | no error; the known warnings (3, 2, 3) |
| The map step and the packer run again | the same files, byte for byte; `data.js` 17,959,122 bytes |
| The working folder against the pushed side branch | no tracked file differs |
| The page in the browser: 4 scenarios, every date, every tab, an answer and a chip | no empty part, no "undefined", no error, no refused promise; every request goes to the local server, none outside |

## 4. One real defect found and fixed

- `dimitar/data/people.py` read a window of the population grid that could stop one column or one row short on the east or south side (the start and the length were rounded separately, and the map library ignores the rounding it was asked for). For Gabrovo one column of twelve cells was not read.
- **No stored number changes:** the twelve cells hold no people; the recomputation with a surely covering window gives the same number for every place of Evros and of Gabrovo (checked by a second reader). So no folder was rebuilt and Ivan's results still match.
- Fixed: `covering_window()` rounds the start down and the end up; one new test.

## 5. What is still open, and why it is not fixed here

1. **A commit in the history of `build` (`88c00c0`) holds six lines with the full path of the working folder on Dimitar's computer.** The file is corrected at the head. Taking it out of the history needs a forced push, which is forbidden without his word. The repository is private.
2. **The query servers of OpenStreetMap do not answer** (tried on 28 Nov at 19:20 and 23:43, on 29 Nov at 00:48 and 01:12). So: no river for Evros, no forest, no lake on the map. Nothing in our code is at fault.
3. **The page was never opened from disk by a person** (requirement S1). The assistant's browser shows a file from disk only as a still picture, so it cannot run the page that way. Tried again at 01:13.
4. **The print view was not tried** with the new colours and the new controls.
5. Step 3 of the motion plan (charts) waits for Dimitar's yes or no to one library.
6. Jury material (deck, two-page summary, demo script, video) does not exist.