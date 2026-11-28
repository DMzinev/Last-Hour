# The outside assessment of 20:38, checked against the files

- Written: 28 Nov 2026, 20:45 EET, by Dimitar's assistant.
- What was checked: a report that Dimitar pasted into the chat at about 20:42, made by another assistant tool that read the working folder and changed nothing. It has three parts: an analysis of the state at 20:38, a plan of four checks that Dimitar can run himself, and an order of work until 23:00.
- How: each number of the report that could be checked was counted again from the files, and the first of its four checks was run as written. Where a claim could not be checked here, the table says so.
- Related: `docs/reviews/2026-11-28-audit-of-1726-checked-and-risks.md` (the same kind of check of an earlier report, with 15 risks).

## 1. In short

1. **Every number of the report that was counted again is right.** Nothing in it had to be corrected.
2. **One finding is new and matters: the people of Gabrovo.** The places of the Gabrovo folder hold 131,826 people; the population grid holds 78,446 in the same study area. It is the same fault as in Evros (risk 13 of the earlier file), and larger.
3. **One claim is good news that we could not confirm ourselves:** the report says the page and the calculator open straight from disk with no error and no request to the internet. That is requirement S1, which nobody of the team has seen yet.
4. **Its first check passes here:** 291 tests, no error of the folder check, no file of 20 MB or more.

## 2. The claims

| Claim of the report | Checked here | Result |
|---|---|---|
| 291 tests pass: 170 data, 40 engine, 9 calculator, 72 page | Run at 20:43 | **Right.** 170, 40, 9 and 72 pass; none skipped |
| The repository is at `1828eb6`; `.gitignore` stops the 13 paths | Pushed and tried by us at 20:24 and 20:31 | **Right** |
| `data.js` is 16.49 MiB, the Evros results file 18.35 MiB, both under 20 MB | Sizes read | **Right, with a note.** 17,289,600 and 19,241,615 bytes. Counted in millions of bytes the results file is 19.24 MB: 0.76 MB under the limit of requirement X6. A further run of the engine on a larger folder may pass it |
| Evros, cost now: at most 2,665, 46,634, 36,265 and 55,740 EUR a day on the four dates | Read from `ivan/results/evros-2026.json` | **Right** |
| Evros, best option: 19 Feb "keep the bypass" 1,119; 24 Feb "reopen the main road" 4,717; 26 Feb the same, 1,119; 27 Feb the same, 4,717 | The options of each date, by the engine's rank | **Right** |
| `extra_minutes_main_corridor` is 0 on all four dates | Read | **Right** (already in "Needs from the other" since 20:14) |
| 13 of the 227 "check first" entries change the cost | Counted by us at 20:29 | **Right** |
| Evros people: 65,105 in the places against 53,928 in the grid (+21 %) | Counted | **Right** (20.7 %) |
| The folder check warns on 19 rows of 24 Feb and 15 rows of 27 Feb | Run | **Right** |
| **Gabrovo people: 131,826 in the places against 78,446 in the grid (+68 %)** | Counted from `places.json` and `scenario.json` | **Right, and new.** 21 places by OpenStreetMap tag hold 93,220; 189 places from the grid hold 38,606; 1 is unknown. The grid gives the cells of the 21 tagged places 39,847 people: their tags say 2.3 times as many |
| Gabrovo: one corridor, 1,788 to 2,215 vehicles a day; all seven options cost 0 with trial settings; no results file | Read; known since 19:32 | **Right** |
| Tsarevo: one place without a number of people; the engine stops | Folder check run; known | **Right** |
| The hand calculation of 24 Feb: 4,954 x 1.7 x (28.763 / 60) x 7.8 = 31,491 and 4,954 x 19.72 x 0.155 = 15,143; together 46,634 | The corridor of the results file: 28.763 extra minutes, 19.72 extra km, 31,490.94 and 15,142.63 EUR | **Right.** A person can repeat it on a calculator: this is the check that requirement C10 asks for |
| The page and the calculator open from disk in Chrome with 0 errors, 0 requests to the internet, no sideways scroll at 1440 and 412 px | **Not checked here.** The assistant's built-in browser cannot open a page from disk | **Reported, not seen by us.** A person should still do it once (the report's own third check) |
| The first tab holds 1,538 characters where the page held 16,314 | Not counted again | Plausible: we measured 7.5 screens before and 1.2 for the tab "Now" |

## 3. What is new for the work

1. **The people of Gabrovo (new).** If the engine runs on the Gabrovo folder and a what-if cuts a place off, "people cut off" would be read from numbers that sum to 68 % more than the grid has. No number on the page is affected today: Gabrovo has no results file and shows no people cut off. The decision is the one already open for Evros (requirement D6): the grid for every place, with the tag kept beside it as a comparison; one switch in the data code and a rebuild of both folders. It needs both developers.
2. **The Tsarevo place without people** could take its number from the grid tile that is on the computer since 19:16 (tile R4_C21). Not done: the recipe's texts are checked word by word by a test.
3. **The size of the Evros results file** is close to the limit (see the table).

## 4. The report's plan of four checks

- **Check 1 (tests, folder checks, sizes): run here at 20:43; it passes.** Its size line lists files above 19 x 1,048,576 bytes, which is a little under 20 million bytes; nothing is listed either way.
- **Checks 2 to 4 are for a person:** a look at the map with one's own eyes (the water and the yellow roads at Didymoteicho), the page opened from disk with the network off, six clicks, a print preview, ten seconds with a person outside the team, the repository cloned fresh and its README followed, `main` moved forward, the repository made public.
- **Its order for tonight** puts the jury's material first once the page is pushed: a two-minute backup video, the deck, the two-page summary. This is risk 4 of the earlier file, still open: nothing the jury reads exists.
- One of its lines says "push cleanly". The push of the simpler page is Dimitar's own decision, asked in chat at 20:38; nothing was pushed because of the report.

## 5. What was not checked

- The claim about opening from disk (see the table).
- The answers it proposes to five questions of a jury: they agree with the files as far as their numbers go (2,665 against 4,717 on 19 Feb; the saving on 24 to 27 Feb); "up to 51,000 EUR a day" is 55,740 less 4,717 on 27 Feb, which is 51,023. Its figures for the route on 19 Feb (2.00 and 1.75 minutes, 0.62 and 3.64 km) were not counted again.
