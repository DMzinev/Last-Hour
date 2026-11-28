# Review: the data in the form of specification version 5 and later (tasks T1a, T2a-T2d, T6b)

- When: 28 Nov 2026, 18:00-18:30 EET, written up at 18:40.
- Who: three independent readers started by Dimitar's assistant, none of which wrote the work (the rules and the code; every number against its source; the two commits). Each serious finding was then given to a fourth reader whose job was to refute it. 14 readers in all. No person has read the findings yet.
- What was reviewed: `dimitar/data/agreement_files.py`, the changes in `build_scenario.py` and `check_folder.py`, the two recipes `dimitar/data/recipes/*.agreement.json`, the folders `dimitar/scenarios/evros-2026/` and `tsarevo-2023/`, `contracts/worked-example/`, the tests, and the two commits as they stood at 18:00 (`17fb714`, `c4be152`; never pushed, replaced at 18:13).
- Grades as in `docs/SPEC.md`, section 8.3: A = a wrong number, lost data or a crash in normal use; B = the same with unusual input; C = wording or design.
- Result: **11 findings confirmed, none refuted.** Three were graded A after the second reading. No open A is left on the data side; two A findings wait for the engine (Ivan).

## 1. Confirmed findings

| # | Grade | Finding | State at 18:40 |
|---|---|---|---|
| 1 | A | The engine of branch `build` (decision 024) refused the Evros folder: 38 numbers of people and the corridor of counting station 32 were labelled Assumed | **Fixed** (tasks T2c and T2d, commits `5d63e0a`, `288c7b1`): no number of people is assumed; station 32 is out of `traffic.json`; the folder check reports such a number as an error. **Its consequence stays open:** with the one corridor left, the Evros detour cost is 0 euros on all four dates (section 3) |
| 2 | B | The field `holds_on` in the worked example's record made the engine's output differ from Ivan's kept example file | **Fixed:** the field is out of `contracts/worked-example/records.json`; real folders keep it |
| 3 | B | A corridor is two place points; nothing checks that the road it is named for lies on the route between them. The Tsarevo corridor "for the destroyed bridge" does not cross that bridge | **Said** in the row's note (commit `6ee90ff`). **Open:** a warning in the folder check when a corridor's fastest route does not use the section of the record it names; and Dimitar's choice of other ends for that corridor |
| 4 | B | `check_folder.py` let through traffic rows that the writer refuses and the engine would price; its new section had no test | **Fixed** (`6ee90ff`): the five labels of the specification, the kind must be known and must fit the value, a range may not start at zero; four new tests |
| 5 | A | The engine's command wrote no results file for either folder after the engine changed at 18:03 (an option step without days; a state with no priced corridor) | **Evros: fixed on the data side** (each step has `days` 1, the unit of a per-day comparison). **Tsarevo: open, for Ivan:** the engine stops on a folder whose traffic is unknown |
| 6 | B | Road II-99 near Tsarevo: 2014 was given as the year of the count; it is the year of a news report on test counts with no period stated | **Fixed** (`6ee90ff`): the row is not a corridor any more, and the texts say what the report is |
| 7 | B | `sources.json` said the addresses of both traffic sources were "to verify", while both are written in the project | **Fixed** (`6ee90ff`): both addresses, with where they were taken from |
| 8 | C | What the sources say about their own reliability was not carried: both Eurostat figures of Evros are flagged provisional; the road operator calls its counts a first analysis and warns about February 2016 | **Fixed** (`6ee90ff`): all three are said in the folder |
| 9 | A | The engine's result for Tsarevo says nobody is cut off on 5 Sep 2023; the folder's own check says 480 people are (Sinemorets 410, Rezovo 70) | **Open, for Ivan first:** the engine lays every record on every date; it must obey `holds_on`. Then the recipe gets `"in_records_file": "all"` and the folder is rebuilt |
| 10 | B | The corridor that carries the destroyed bridge shows a detour of exactly zero | **Said** in the row's note (`6ee90ff`). Same open choice as finding 3 |
| 11 | C | The checksum of the OpenStreetMap input is of the whole shared download folder, so the next download changes it for every scenario | **Open:** give each scenario its own cache folder before the Gabrovo folder is built |

## 2. Smaller findings (grade C), not fixed

- The checksum of our own facts file depends on line endings: on a Windows checkout it is not the one `sources.json` states. Proposed: a `.gitattributes` file with `*.json -text`.
- The build writes nine files before it checks the checksums: a build that stops leaves a folder of two builds. Proposed: compute first, write last.
- Counts that are left out are named only in the recipe (`not_included`), not in the folder. Proposed: copy the block into `scenario.json`.
- `vehicle_classes` is empty although the operator's table gives classes; nobody has read them into the folder.
- A row without any number carries the label Observed (the label of its two ends). Waits for Ivan's word on the label of an empty value.
- `.gitignore` does not name `dimitar/data/raw/`, `dimitar/engine/`, `dimitar/results/`, `handoff/` or `CLAUDE.md`; they stay out of the repository only because nobody copies them in. Proposed: four lines in `.gitignore`, after Dimitar's yes (the file is shared).
- The folder check is silent about a raw input that has no date, no checksum and no licence (the Egnatia Odos count file, the one input behind every euro of Evros). Proposed: a warning, and ask Ivan for the file.

## 3. What the review showed that is not a defect of the code

**The Evros detour cost is 0 euros on all four dates.** Measured by the reviewers on the pushed folder and by the assistant on the working folder, with trial settings (so only "zero or not" can be read):

- The corridor that decision 024 allows (station 33, road 51 between Didymoteicho and Thourio) has 0.0 extra minutes on every date and in all 1,347 states.
- Every detour minute sat on the corridor of station 32 (1.6, 28.8, 21.9 and 33.6 extra minutes on 19, 24, 26 and 27 Feb), whose two ends were our own choice and which task T2d therefore leaves out.
- The road piece where station 32 was placed is not even on the fastest Soufli - Didymoteicho route of the network.

Proposed, for both developers: either a source that names the stretch that station 32 counts, or the Evros case is shown as "no counted corridor is touched by the water" with the map, the cut roads and the people, and no euro figure. No value may be filled in.

## 4. Checked and found right

- Every checksum of both `sources.json` files equals a fresh computation from the raw files; the two Eurostat files give the checksums that Ivan recorded.
- Both regions recompute from the two Eurostat tables: 1,825.03 / 144.79 / 365 = 34.53 (Evros) and 3,791.8 / 381.52 / 365 = 27.23 (Burgas), year 2023, current prices in million euros.
- The counts of road 51 agree with the final idea and with the forest check; the place ids in `traffic.json` are the places named.
- A rebuild from the committed code, recipes and raw files gives the committed folders byte for byte.
- No key, token, personal address or home-folder path is in the commits; no file over 5 MB; nothing of `handoff/`, `experiments/`, `dimitar/engine/` or `dimitar/data/raw/`.

## 5. Not checked

- Nothing on the internet was opened: the counts are checked against the teammate's written reading, not against the operator's file.
- The content of the 58 Tsarevo facts against their pages, and the place of the Tsarevo records on bridge pieces ("to confirm by a person").
- The engine with real settings: no settings file for Greece or Bulgaria exists.
- The population grid step (task T2c, second half) was written after this review and has only its own two tests.
- The page (`dimitar/web`): reviewed apart.
