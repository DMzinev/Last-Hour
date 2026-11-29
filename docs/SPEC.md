# Specification: what the app must do, how it is built, and who builds what

- Version 8, 28 Nov 2026, evening: a proof of concept for the indirect cost of a flood (decisions 019-021). **Living document.**
- Managed by the AI assistant of the team's working folder (decision 012). Versions 2 to 6 were written at Ivan's request in chat on 28 Nov 2026. **Dimitar has not read them; Ivan answered yes for him (section 6, Q10).**
- **Source of truth for the scope, the method and the architecture: decisions 019, 020 and 021, and sections 3 and 4 of this file.** For the cases and the business model: `docs/spec/2026-11-28-final-idea.md` (version 8); its sections 2, 4 and 8b on the trip estimate are replaced by decision 019. The published basis of each step and the data found: `docs/spec/2026-11-28-method-basis-and-data.md`. Roles and folders: decision 017.
- Written in plain words. Short technical names are explained in section 2.

## 0. How we work with this file

1. **This file says what the app must do** (section 3), **how it is cut into parts and who owns each part** (section 4), and **how a part gets from a task to finished work** (section 8). Each requirement has a number and a check.
2. **The task boards say who does what now:** `ivan/TASKS.md`, `dimitar/TASKS.md`, and `docs/TASKS.md` for the tasks both share. Each task names the requirements it serves.
3. **Code is written only for a task.** A task is done only when its check passes.
4. **A new idea during work goes to the "Later" list** in `docs/TASKS.md`. It does not go into the code.
5. **To change a requirement:** change it here first and add a line to the change log (section 7). If the change touches a recorded decision, write the decision record first.
6. **Something has no answer:** it becomes a numbered question in section 6. Nobody guesses.
7. **Each person writes only in their own folder** (section 4.2). To change a file you do not own, ask its owner.
8. **Plan revision 4** keeps the timeline. Later changes are made here, not in the plan.

## 1. The idea, so that we do not lose it

- A flood closes roads. People and goods then drive longer routes, or cannot travel at all. This costs money every day, also in places that stay dry.
- The app takes a satellite flood map, finds the closed road sections, and says what the closures cost per day: as a range, split into lost time and extra kilometres. Where a place is cut off altogether it says how many people that is and how much of the region's output a day of standstill would be worth. It compares two or three actions and names **the one uncertain crossing to check first** in the field.
- **Satellite flood maps** from the European Union's Copernicus programme say where the water is. A position from **Galileo**, the European Union's satellite navigation system, shows where the person who checked the crossing was standing. Galileo gives no road or damage data.
- **One map, three questions** (decision 015). A resident asks: can I get there, and how much longer does it take? An institution asks: what does this cost per day, and what do we check or reopen first? A company asks: what does this closure cost my routes? All three answers come from the same calculation.
- **Three cases:** Evros 2026 (a real flood in Greece, with satellite maps) is built in full and leads the demo. Tsarevo 2023 (a real flood in Bulgaria) and Gabrovo (a flood that has not happened) are light: the map and one comparison each (decision 014, point 7).
- **Three computed parts, one part from the business itself, and two named gaps** (decisions 020 and 021). Computed: the detour cost; the output exposed in places cut off (an upper bound); and, if time, the repair cost of flooded roads. From the business itself: a company types in its own figures and gets its own detour cost and days at risk. Not computed, and said so: businesses that enter nothing, and supply-chain effects in other regions.
- **What is new.** (1) The cost that flood maps leave out: what cut roads cost per day where it stays dry. (2) "Check first": the one crossing whose check in the field changes the decision most, with a Galileo position to show where the check was made. (3) Every euro can be recomputed with a calculator; there is no hidden model. (4) A business brings its own figures and gets its own cost, and nothing it types leaves its computer. (5) We tested a ready-made trained traffic model against counts and show why we do not use it. **The model is final: no machine learning** (decision 021). A trip estimate between places is used only as its own line, labelled Modelled, for the roads that no count reaches (decision 023, requirement C4).
- **This weekend it is a proof of concept.** It shows, on one real flood, that the chain works: flood map, cut roads, detour cost on a counted road, people cut off, a business's own figure. Where a check of section 3.8 cannot run yet, the page and the pitch say "not verified", and nothing is presented as more than it is.

## 2. Words we use

| Word | Meaning |
|---|---|
| Detour cost | The cost of longer routes: the lost time and the extra kilometres of the traffic on a road that is cut. We always say "detour cost, one part of the indirect loss", never "the loss": vehicles with no route are counted, not priced; lost working time and stopped business are not counted |
| Section | A stretch of one road that is opened or closed as a whole |
| Status of a section | `open`, `slow`, `closed`, `unclear`, `confirmed_open`, `confirmed_closed` |
| Scenario | One case with its data: Evros 2026, Tsarevo 2023, Gabrovo (hypothetical), and the worked example |
| State | Which sections are closed or slow on one day |
| Option | A set of actions that is compared with other sets, for example "keep the bypass street passable" |
| Corridor | A road between two named places, with its daily traffic. The cost is computed corridor by corridor (decision 019). A car carries 1.7 people |
| Traffic of a corridor | Vehicles per day on it. First choice: a count on that road (Observed). Second: the value of a transport study of that road (Modelled). Otherwise "unknown", and the corridor gets no euros |
| People cut off | The people of the places that have no route to the main town in a state |
| Output exposed | People cut off × the region's output per person per day, from Eurostat's regional accounts. An upper bound: what a day of full standstill would be worth. Never called a loss, and never added to the detour cost (decision 020) |
| Business calculator | The one place where the page does arithmetic: a business types its own figures and sees its own detour cost and its days at risk (section 3.9) |
| Value of time | How many euros one hour of one person's travel is worth |
| Range: low / most likely / high | The calculation is repeated 1,000 times with different values of the uncertain inputs. "Low" is the result that 1 in 10 repeats falls below; "high" is the one that 1 in 10 exceeds. In the files: `p10`, `p50`, `p90`, and `likely`: the figure computed from the most likely inputs, the one a person recomputes by hand (Ivan, 28 Nov 2026). With real ranges `p50` differs from it |
| Labels | Every number says how we know it. **Observed:** seen or measured. **Derived:** computed from observed data. **Modelled:** produced by someone's computer model. **Declared:** typed in by the user from their own records (the business calculator only). **Assumed:** our own assumption. A number computed from several inputs carries the label of its weakest input, in that order (decisions 018, 019 and 021) |
| Engine | The calculation: it reads a scenario folder and writes a results file. Ivan's part |
| Scenario folder | The prepared data of one scenario, `dimitar/scenarios/<scenario>/`. Written by the data work, read by the engine |
| Results file | `ivan/results/<scenario>.json`. Written by the engine, read by the page |
| Map file | The shapes that the page draws: roads, water, place names. Written by the data work, read by the page only |
| Model, view state, views | The three layers of the page (section 4.5). Developers call this pattern MVVM |
| Field report | A message from a person at a crossing: open or closed, with the position |
| Slice | A piece of one person's work, made of one or more tasks, that ends in something a person can try (section 8) |

## 3. Requirements

Priority: **Must** (no demo without it), **Should**, **If time**. "Source" names a plan section, a decision record (dec.) or a numbered decision of the final idea (FI).

### 3.1 Data

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| D1 | Treat a scenario as a folder of data. No code is written for one scenario only | The same code runs on all scenario folders, the worked example included | Must | Plan 5 |
| D2 | Take roads, bridges and place names from OpenStreetMap and cut the roads into sections | Sections and bridges are drawn on a map and looked at by a person | Must | Plan 2 |
| D3 | Evros 2026: use the Copernicus emergency maps of 19, 24, 26 and 27 Feb 2026. The water seen by the satellite is Observed; the depth is Modelled | For 19 Feb our flooded kilometres by road type are compared with the service's own figures (1.6 / 4.6 / 0.5 km). The difference and its cause are written down, and Ivan reads them; for the proof of concept this does not block task T4 | Must for 19 and 24 Feb; Should for the rest | Plan 3 |
| D4 | Tsarevo 2023: use the closure records that were opened and read, each with its source. There is no flood map | At least 3 closures with a source are in the scenario folder | Should | FI 9 |
| D5 | Gabrovo: check the European flood hazard map and report what it has (Modelled). Where it has no water, draw none; the closures are a stated what-if, labelled Assumed | "Hypothetical scenario" is shown on every view | Should | Plan 3; dec. 030 |
| D6 | Take the number of people from the European population grid. If that fails, from OpenStreetMap | The total is compared with a known figure for the area | Must | Dec. 011 |
| D7 | Keep the traffic of each corridor in the scenario folder: vehicles per day with low and high, year, month, vehicle classes where given, label, provider and source | Evros: road 51 (two stations) and road 52. Tsarevo: road II-99. Gabrovo: road I-5 | Must for Evros; Should for the others | Dec. 019 |
| D8 | Write a missing value as "unknown", never as zero | A search of the scenario folder by a person | Must | Working rules |
| D9 | Do not price a road from the published random forest (ETH Zürich, 2015, CC BY 4.0). It was checked against our counts on 28 Nov 2026: its 5 %-95 % range spans a factor of 10 to 50 for a single road, and its middle value was 2 to 7 times off on five of six roads. It may appear only as background, labelled Modelled | The comparison is in `docs/experiments/2026-11-28-forest-against-counts.md` | Must | Dec. 019; the check |
| D10 | Take the region's output per person per day from Eurostat's regional accounts (gross value added and population of the NUTS 3 region; the year is stated). For 2023: Evros 34.5 euros, Burgas 27.2, Gabrovo 29.8 | The scenario folder holds the value with its two source figures; a person recomputes it | Should | Dec. 020 |
| D11 | Show the published forest's value and range beside the traffic of each corridor as background, labelled Modelled and "not used for the cost" (D9) | The value is in the results file and on the page for one corridor | If time | Dec. 020 |

### 3.2 Which roads are passable

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| P1 | Decide the status of a section in this order: (1) a field report or a closure record decides; (2) a bridge over the water is `unclear` when 20 m or more of water are at it (on the road or, in a flood map, the river under it: `river_cell_m`), or when the water covers all of it (to within 0.5 m), or when its length is not known; a bridge that the water only touches for less than 20 m at one end follows the rules below, as any other road does (decision 045); water that only the model shows in a scenario of kind `real` is `unclear`; (3) at least 20 m under water 0.3 m deep or more: `closed`; also `closed` if at least 20 m are under water and no depth is known, where the metres of unknown depth (water with no depth in the map package) count with the deep ones, never as shallow (decision 033); (4) at least 20 m under water, but less than 20 m of it that deep: `slow`; otherwise `open` | A small test with one section for each rule | Must | Plan 2 |
| P2 | Compute an `unclear` section both ways, open and closed. Show the "closed" result until a report arrives, and say so | Both results are in the results file | Must | Plan 2 |
| P3 | Use 20 km/h on a `slow` section and 0.3 m as the depth limit. Both stay Assumed and are said so | Each value is one setting, with its label | Must | FI 6 |
| P4 | For a what-if date (a date of `scenario.json` with `what_if.river_rise_m`), compute the water and its depth from `elevation.json` (heights of the Copernicus DEM GLO-30 above the nearest river, Modelled) and the stated river rise R (a premise, Assumed): a step is under water when it is reached at a rise below R, its depth is R minus its height above the river. These metres become the flood rows of the date (evidence `modelled`; a bridge reached by the water is a bridge over the water), and rule P1 and everything after it is unchanged. Every figure of the date takes the weaker of the two labels (H1) and its source names the rise. Refuse a rise without `elevation.json`, a rise not above 0 or above the file's `max_rise_m`, and a date with both flood rows and a rise | `ivan/tests/test_engine_elevation.py`: a step reached at exactly R is dry, a depth of exactly the limit is deep, a rise that closes X1 gives the state of a flood row that closes X1, a higher rise never opens what a lower rise closed, each refusal. A folder without `elevation.json` gives the same results file as before | Should | Owner's instruction, 29 Nov 2026 |
| P5 | For a date that names its water products (a date of `scenario.json` with `water`, section 4.3), read them in the engine itself: cut every road piece that has a line in `map.json` into steps of at most 5 m (`ivan/sources/steps.py`), read each product into a layer with its reader (`ivan/sources/cems_rapid_mapping.py`, `ivan/sources/gfm.py`), and turn the layers into the date's flood rows by the rules of the data build (`ivan/sources/combine.py`). Rule P1 and everything after it is unchanged. The label of the date's `sections` rows and of its `road_repair` entry is the weakest of its products' labels (a CEMS package: Modelled, as `flood.json` today; GFM: Observed) and of `flood.json`'s own label, whose `depth_limit_m` the rows still use, so it is never stronger than today's; their source, and the source of each state's totals, names every product and says, per product, how many metres of road it saw as water, as no water, could not judge, or said nothing about. A step a product cannot judge or does not cover is unknown, never dry; a piece without a line has no reading. Refuse: a date with both products and `flood.json` rows; a date with products and a what-if river rise; an unknown source; an entry of the wrong form; a file not under the data folder (`--data`), or not found there; products without `--data`; products when a reader's library is not installed (the message names it and says that `flood.json` rows need none); a section of several pieces with one line in `map.json`. The calculation core imports with the standard library only | `ivan/tests/test_sources_wiring.py`: products give the same results as a folder whose `flood.json` holds the same rows (every number), the source names the product, each refusal, `import ivan.engine.run` loads none of the readers' libraries. A folder without `water` gives the same results file as before | Should | Owner's instruction, 29 Nov 2026: "Use the Copernicus GFM and EMS for the other scenarios as well. As a native part of the engine" |
| P5a | A product entry may say `"use": "evidence"` (section 4.3): it is read and measured per road section but never becomes a flood row, so it changes no status and no figure; the engine writes what it showed in the date's `water_evidence` and the rows' `evidence_note` (section 4.4). Road that no product used as water could judge stays open (a piece with no row is open: "no evidence of water", not "judged dry"), and the date's `water_evidence` says how many kilometres | `ivan/tests/test_engine_evidence.py`: an evidence pass changes no status, total or option; its sentences and notes; "cannot judge" in kilometres and never dry; the same-image sentence only when stated; no id in a sentence; road no water product could judge stays open and is stated. A folder without evidence gives the same results file as before | Should | Owner's ruling, 29 Nov 2026 (decisions 1 and 3): "Reason about it and go with your suggestions about the decisions" |

### 3.3 The cost

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| C1 | Keep the two parts of the cost apart: lost time and extra kilometres. Vehicles with no route and people cut off are counts, not euros | The two parts add up to the total (automatic test) | Must | Dec. 009, 019 |
| C2 | Report, for every state, the vehicles a day that have no route, the people cut off, and the output exposed (C12). A corridor with no route is never given an endless cost, and no hours are assumed for it. Where people are cut off and no counted corridor is cut, the vehicles with no route are unknown (`null`), not 0 (decision 033) | The numbers are in the results file | Must | Dec. 019, 020, 033 |
| C3 | Measure the extra time and the extra distance of a corridor on the same route: the fastest one between its two ends, with the closures applied | A test on a small network | Must | Plan 2 |
| C4 | Take the traffic of a corridor in this order: a count on that road (Observed); else the value of a transport study of that road (Modelled; Gabrovo: the Gabrovo - Shipka report); else "unknown", and then the corridor gets no euros. **Beside these, a gravity estimate (decision 023)**: every place sends trips at the trip rate per resident, shared among the other places by their people and the road distance, with the distance parameter fitted to the published mean trip length; Modelled, its own line, never added to the counted figures and never used for the ranking (O1). Where a corridor has a count or a study, the estimate's flow on it is written beside it as a check. A count on a neighbouring section of the same road is only an upper limit, shown as "at most" (Tsarevo: road II-99). Each counted vehicle is taken as a car with the people-per-car setting (Assumed, said on the page) | The results file names, for every corridor, which of these was used, with provider and year; the gravity line stands apart, labelled Modelled | Must | Dec. 019, 023 |
| C5 | Give every money figure as a range from 1,000 repeats, the same for all options. Only inputs whose range has a source are varied: the traffic, the value of time, the cost per km | Two runs give the same numbers | Must | Dec. 019 |
| C6 | Show three headline numbers. The people cut off lead when there are any; otherwise the detour cost leads: detour cost per day in euros; people cut off, with the vehicles a day that have no route and the output exposed; extra minutes on the main corridor (the counted corridor with the most vehicles a day; of equal ones, in each state the one with no route or else with the most extra minutes) | All three are in the results file | Must | Dec. 019, 020, 031 |
| C7 | Pass the worked example with its own toy values. O3: 12,360 euros of detour cost, 500 trip-days with no route, 700 person-days cut off, 21,000 euros of output exposed. O1: 14,220; 1,500; 2,100; 63,000. O2: 2,460; 3,000; 4,200; 126,000. The order is O3, O1, O2 | An automatic test | Must | Dec. 019, 020 |
| C8 | Never count fewer lost hours, or fewer vehicles with no route, when one more road is closed. The extra kilometres may fall, because the route is the fastest one (C3) and a slower road can be shorter | An automatic test with fixed inputs | Must | Dec. 018, 019 |
| C9 | Value of time per person-hour by country; cost per km per car; 1.7 people per car | The settings file holds each value with label and source | Must | FI 3 |
| C10 | Let every euro be recomputed by hand: the results file holds, for each corridor and state, the vehicles, the extra minutes, the extra kilometres and the unit values that give it | A person recomputes one corridor with a calculator and gets the same most likely figure | Should | Dec. 019 |
| C11 | Compare the result for 19 Feb with the two earlier trials (6,430 to 20,030 euros per day; about 8,400) and write the difference and its reason down | The comparison is in the log | Should | FI 19; dec. 019 |
| C12 | Compute the output exposed of a state: people cut off × the region's output per person per day (D10). Label it an upper bound; never add it to the detour cost | The results file holds the people, the value per person and the product | Should | Dec. 020 |
| C13 | Estimate the repair cost of flooded roads: flooded metres per road type × the cost per km × the share for that depth, with the values of van Ginkel et al. (2021). Direct damage, shown apart; no bridges. Built as a ceiling ("at most"), because the flood data holds depth classes and not depths (decision 036) | One section recomputed by hand | If time; built 29 Nov | Dec. 020, 036 |

### 3.4 Options and "check first"

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| O1 | Compare options, ranked first by fewer vehicle-days with no route and then by lower detour cost. Evros, in full: wait for the water to drain; keep the bypass street passable; reopen the main road if its bridge is found passable. Tsarevo and Gabrovo: one comparison each | The options are in the results file of each scenario | Must for Evros; Should for the others | Plan 3; FI 7 |
| O2 | Find the best order of repairs by trying all orders (up to 6 sites; one crew; at most one temporary bridge, Assumed). A destroyed bridge takes months, not days. The repairs and their days come from an optional `repairs.json` of the scenario folder; no folder of today holds one, because no source gives the days of more than one site (decision 035) | No hand-written order is cheaper than the best order | Should | Plan 3; FI 10; Dec. 035 |
| O3 | Say how sure the choice is: "Option A ranks ahead of option B in N % of the repeats", by the ranking of O1 | The sentence is in the results file | Must | Plan 2 |
| O4 | For each `unclear` section, say what we lose if we act on its wrong status. The largest loss is "check first". Under the answer "confirmed closed" no option opens that section in its first step: a road found closed is not open before any time has passed (decision 033) | For Evros, the main road with the bridge appears in the list | Must | Plan 3 |
| O5 | Mark each field report as measured, replayed from a record, or simulated. Accept a report only if its position error is below half the distance to the nearest other candidate crossing. If the phone reports signal interference, ask for a second report | A small test for each rule | Must | Plan 3 |
| O6 | Add one sentence per option: "This action avoids X-Y euros per day, so a measure that costs less than K × X pays for itself in K days". The comparison is with no action: the roads stay as on the date (decision 034) | The sentence is on the screen | Should | Plan 2; Dec. 034 |

### 3.5 The screen

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| S1 | Be one page that opens without internet and without a server. It only shows the results file; it computes nothing, except the business calculator (section 3.9) | Opened from disk with the network off | Must | Plan 1 |
| S2 | Use English on the screen | Read by a person | Must | Dec. 013 |
| S3 | Show the picture on the map: water in two depth classes; sections by status, with a line pattern and a colour; the more important closures drawn wider. No numbers on the map. No background map from the internet: the roads are drawn from our own map file | Readable when printed in black and white; drawn with the network off | Must | Dec. 009; FI 2 |
| S4 | Show the numbers in one chart and one table, split into lost time and extra kilometres, for each option. The vehicles with no route, the people cut off and the output exposed stand next to them as their own lines and are never added in | The table matches the results file | Must | Dec. 009, 019, 020 |
| S5 | Show a "check first" block with a button "confirmed open / confirmed closed" that switches between the two prepared results | Pressing the button changes the numbers | Must | Dec. 011 |
| S6 | Have a scenario selector, a timeline of the dates with a play button (Evros has four dates), and a banner: "Real event" or "Hypothetical scenario" | Looked at for each scenario | Must | Plan 3 |
| S7 | Show the label and the source of a number when the pointer is over it | Tried on five numbers | Must | Working rules |
| S8 | Be understood in ten seconds by a person outside the team: "What does this flood cost per day, and where?" | Tried with one such person | Must | Interface concept 6 |
| S9 | Export the table as a file for spreadsheets and offer a one-page print view | Both tried | Should | Plan 5 |
| S10 | Have three readers on the same page, chosen by one switch: "For decisions", "For residents" and "For a business" (section 3.9). The "For residents" view: no euros; for a chosen place, the extra minutes to the main town, or "no route" | Tried for two places | Should; cut first | FI 15 |
| S11 | Export the closed sections as a closures file that a municipality can pass to navigation apps | The file opens and lists the closed sections | If time; cut first | FI 15 |
| S12 | Follow the look of `docs/design/DESIGN.md`: a dark dashboard with the map first (decision 022), and a white print view | Compared with the sketches by the designer | Must | Dec. 010, 022 |
| S13 | Show, when a road, a counting station or a place is pointed at or chosen from a list, what we know about it and how we know it: status, flooded metres, the count, label and source | Tried on one road, one station and one place, also with the keyboard | Should | Dec. 022 |
| S14 | Mark on the map the road that the chosen option reopens | Tried for two options | Should | Dec. 022 |
| S15 | Let the map be dragged and zoomed, and draw the real roads, rivers and places of the case. Water is drawn only from a Copernicus map; a mark placed by hand says so | Tried; the legend names every mark | Must | Dec. 022 |

### 3.6 Honesty

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| H1 | Carry one of the five labels of section 2 on every number; a computed number carries the label of its weakest input | A search of the results file finds no number without a label | Must | Working rules |
| H2 | Say on every screen and in the pitch: "detour cost, one part of the indirect loss" | Read by a person | Must | FI 13 |
| H3 | Leave the Galileo fields empty for reports replayed from records. Claim nothing about checking that a satellite signal is genuine, and nothing about the high-accuracy service | Read by a person | Must | Final idea 5 |
| H4 | Show a figure from the earlier trials only until the engine has produced its own (C11). After that, only the engine's numbers | Read by a person before the pitch | Must | FI 19 |
| H5 | Call the output exposed "an upper bound: what a day of full standstill would be worth". Never call it a loss | Read by a person | Must | Dec. 020 |
| H6 | Name in the pitch and in the README the two parts we do not compute (businesses that enter no figures of their own; supply-chain effects) and the data that would close each | Read by a person | Must | Dec. 020, 021 |
| H7 | Hold no made-up data, in any scenario. Rough but real data is allowed with its label; a value with nothing behind it is null, never a default. Only the worked example, a test fixture, holds toy values | The engine refuses a scenario folder with a number of people or vehicles labelled Assumed (automatic test) | Must | Dec. 024 |

### 3.7 Delivery

| # | We must | Check | Priority | Source |
|---|---|---|---|---|
| X1 | Freeze both agreements of section 4 (the scenario folder and the results file) before the two developers start. After that, fields are only added | Both example sets exist and both developers have read them | Must | Plan 4; dec. 017 |
| X2 | Write all code new. From the earlier trials only the downloaded data may be used | A person looks at the first commit of each code file | Must | Dec. 001, 011 |
| X3 | Use only libraries with permissive licences, and record each new library or data source in `docs/stack.md` before it is used | `docs/stack.md` has a row for each | Must | Working rules |
| X4 | Have a README, the code in the main branch, and the repository public before the upload. Upload by 14:30 on Sunday; the deadline is 15:00 | Checked on Sunday at 13:00 | Must | Plan 6 |
| X5 | Lead the demo with Evros 2026 and close with Gabrovo | The demo script | Must | Dec. 013 |
| X6 | Keep raw downloads out of the repository. Only the small prepared files of a scenario folder are committed | No file over 20 MB; no archive or image file of raw data. **Not held for two files, by the owner's word of 29 Nov 2026** ("Size limit for the 20 MB does not matter"): `ivan/results/gabrovo-hypothetical.json` (26.8 MB, seven dates) and the packed `dimitar/web/data/data.js` (43.7 MB). Still held: no raw download, archive or image of raw data is in the repository | Must | Plan 5 |
| X7 | Use both European space programmes in what is delivered, and say exactly how. Copernicus: a flood map of the Copernicus emergency service is the flood input of at least one real scenario. Galileo: at least one field report whose position was measured with a phone that used Galileo satellites, with the Galileo fields filled. Every other report stays marked replayed or simulated (O5, H3). Where the report carries the phone's satellite table (`sky`), the engine says in plain words what the Galileo satellites added: how many of the satellites used were Galileo, and the horizontal dilution of precision of the satellites used with and without them, computed from the table's whole-degree angles beside the phone's own figure; and, always with it, what that figure does not show (geometry, not metres; the frequencies; no check that a signal was genuine; no high-accuracy service; a table cut off or of another moment than the fix). This changes no verdict and no status | One results file holds a report of kind `measured` with a number of Galileo satellites above zero, and its `galileo_sentence` and `galileo_limits` (text, or both null where there is no table or fewer than four satellites remain without Galileo); the flood input of the lead scenario names its Copernicus product; the page and the summary carry both credits | Must | Dec. 018; the contest's rule on the use of space data |

### 3.8 Verifiable at five points

Decisions 019 and 020. Each point has a check that can fail. **For the proof of concept these checks are goals, not gates** (Ivan, 28 Nov 2026: "it is a proof of concept; it does not need to be fully verifiable"). The demo may show a figure that has not passed its check, as long as the screen calls it "preliminary" or "illustrative". Only V4 and the honesty rules of section 3.6 are Must.

| # | What must be verifiable | Check | Priority |
|---|---|---|---|
| V1 | **The input.** Every raw file has a provider, an address, a licence, the date of download and a checksum, so that anyone can fetch the same file | `sources.json` is complete for the scenario; one file is downloaded again by a person and its checksum matches | Should |
| V2 | **The data.** Each prepared layer is compared with a figure we did not produce: flooded kilometres with the Copernicus service's own (D3); people with a known total (D6); a ready-made traffic model with our counts (D9; done, and the model was rejected) | The three comparisons are written in the scenario folder, with the difference | Should |
| V3 | **The method.** Every step has a published source, and the ones cited in the pitch were opened by a person | The table of `docs/spec/2026-11-28-method-basis-and-data.md`, sections 2, 8 and 9, marks each source as opened or not | Should |
| V4 | **The processing.** One command per scenario; the same input gives the same output; the arithmetic is checked on the worked example by hand | C5, C7, C8 | Must |
| V5 | **The output.** Every number has its label, its source and the factors it was computed from | C10, H1 | Should |

### 3.9 The business's own figures

Decision 021, and `docs/spec/2026-11-28-verifiable-indirect-cost-system.md` for the reasons and the diagrams. The calculator is the one place where the page does arithmetic. It follows the insurers' worksheet for one business: extra cost of working, and gross profit at risk.

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| B1 | Let a business enter: its place; its own vehicle trips per day and the corridor they use; its gross profit per day (turnover minus the costs that stop when it stops, from its income statement); optionally its days of stock and its own cost per vehicle-hour and per km. Each field says where the number comes from, for example "gross profit of last year from your income statement, divided by the days you work" | The form has these fields and hints | Should | Dec. 021 |
| B2 | Compute for the chosen option: the detour cost of the business's own trips on the days with a route; the days its place has no road; the days at risk (those days minus the days of stock, never below zero); the amount at risk (days at risk × its figure per day). On a day with no road its trips are not priced | An automatic test on the worked example: a business in Village C with 20 trips a day to Town A, 1,000 euros a day and 2 days of stock gets, under O3, 426 euros and 0 days at risk; under O1, 0 euros and 1 day (1,000 euros); under O2, 246 euros and 4 days (4,000 euros) | Should | Dec. 021 |
| B3 | Show every result line with its two factors and their labels: "your figure" (Declared) and "our detour" | A person recomputes one line with a calculator | Should | Dec. 021 |
| B4 | Send nothing the business types anywhere, and keep nothing after the page is closed. A missing figure gives "not entered", never zero | It works with the network off; after a reload the form is empty | Should | Dec. 021 |
| B5 | Show next to every figure the business entered how far it was verified: Declared (typed), Documented (the document and page are named and the file's checksum is recorded), Confirmed (signed off by a named third party). Never show a higher level than was reached | Tried with one figure at each level | Should | The verifiable-system note, 4.3 |
| B6 | ~~Save an evidence file of the business's figures~~ **Cut** (Ivan, 28 Nov 2026): a business's figures are sensitive. They are used for the computation only and never stored, saved or sent (B4) | - | Cut | Dec. 027 |
| B7 | ~~Load several evidence files into an event ledger~~ **Cut** with B6 | - | Cut | Dec. 027 |
| B8 | Add one line to the business's result: the ripple at its suppliers = its turnover lost on the days at risk × (the output multiplier of its sector − 1), from the national input-output table of Eurostat. Label it Modelled and say what it leaves out: customers, imports, other suppliers | One line recomputed by hand from the multiplier table | If time | The research brief, section 11 |

### 3.10 The proof of concept: what must run on Sunday

In this order. Each line is cut only after every line below it.

| # | What a person can see | Needs |
|---|---|---|
| 1 | The worked example on the page: map, two cost parts, people cut off, options, "check first" | T1a, T1b, T3, T5a |
| 2 | The business calculator on the worked example, with its lines and levels | T10 (done), the form |
| 3 | Evros, 19 Feb 2026: the Copernicus flood map, the cut roads, the detour cost on road 51 from its counts | T2a, T4 |
| 4 | Evros, 24 Feb, with "check first" on the main-road bridge | T2b |
| 6 | Gabrovo with the one measured Galileo report | T6c, T6d |
| 7 | Tsarevo: people cut off and the order of repairs | T6b |

## 4. How it is built, and who owns what

### 4.1 Three parts, two agreements

```
 DATA (Dimitar)                  ENGINE (Ivan)                    PAGE (Dimitar builds it; the look is Ivan's)
 dimitar/data/          A        ivan/engine/            B        dimitar/web/
 writes ──────────────────────►  reads A, writes ──────────────►  model ► view state ► views
 dimitar/scenarios/<scenario>/   ivan/results/<scenario>.json                             ▲
      │                                                              ▲                    │
      └───────────────── map file (shapes only) ─────────────────────┘     ivan/design/ (stylesheet)
```

- **A, the scenario folder,** and **B, the results file,** are the two agreements. Each side is built and tested against the worked example in `contracts/`, without waiting for the other side.
- Data and engine are a chain of steps: each reads files and writes files, in one direction. The three layers of section 4.5 apply to the page only.
- The engine never reads the shapes of the map. The page never reads a scenario folder, except its map file.

### 4.2 The branch, the two work folders and their owners

**All code is written on the branch `build`, in two work folders** (decision 017). Each person writes only inside their own folder and may read everything. So the two can work at the same time and never edit the same file.

| Folder | What it holds | Who writes |
|---|---|---|
| `ivan/engine/`, `ivan/tests/` | The calculation, its settings file, its tests | Ivan |
| `ivan/results/` | The results files that the engine writes | Ivan |
| `ivan/design/` | The look: the "Signpost" stylesheet, the typeface, and a specimen page that shows each element with its class name | Ivan |
| `ivan/calc/` | The business calculator: one function in a plain script that the page loads, and its tests in `ivan/tests/` | Ivan |
| `ivan/TASKS.md` | Ivan's tasks and their status | Ivan |
| `dimitar/data/`, `dimitar/tests/` | The code that prepares the data, its tests | Dimitar |
| `dimitar/scenarios/` | The scenario folders | Dimitar |
| `dimitar/web/`, `dimitar/publish.py` | The page: structure and behaviour; the tool that packs data for the page | Dimitar |
| `dimitar/TASKS.md` | Dimitar's tasks and their status | Dimitar |
| `contracts/` | The two examples of the agreements, written from the worked example. Frozen after task T1c | The example of A by Dimitar, the example of B by Ivan; the reader of each approves it |
| `docs/`, `README.md` | Shared documents. `docs/design/` is Ivan's | Both; one editor at a time (section 8.5) |

The folders carry names of people, not of jobs, because each person has two jobs. They may be renamed after the weekend.

### 4.3 Agreement A: the scenario folder `dimitar/scenarios/<scenario>/`

| File | What it holds | Read by |
|---|---|---|
| `scenario.json` | id, name, kind (`real` or `hypothetical`), banner text, country, dates, the main town; the region (NUTS 3 code) with its output per person per day, the year and the two Eurostat figures behind it | Engine |
| `network.json` | Junctions: id and position. Road pieces: id, from, to, length in metres, speed in km/h, section id, road type, bridge yes or no, name | Engine |
| `places.json` | id, name, nearest junction, number of people; label and source | Engine |
| `flood.json` | Per date and section: metres under water; metres under water 0.3 m deep or more, or "unknown" where there is no depth; evidence (`observed` or `modelled`); whether a bridge of the section lies over the water | Engine |
| `options.json` | The options to compare (requirement O1): id, name, and the steps in order. Each step names the sections whose status it sets (`open`, `slow`, `closed`) and, where the option is a sequence of repairs, how many days it lasts, with label and source | Engine |
| `records.json` | Closure records and field reports: section id, position (latitude and longitude), open or closed, kind (`measured`, `replay_of_record`, `simulated`), source, time, position error in metres, interference flag (`true`, `false`, or `null` for not reported: a report with `null` is judged on its position and its verdict's reason says "interference not reported"), Galileo fields (satellite systems used, number of Galileo satellites; empty for records); optionally `sky`, the phone's satellite table that the Galileo sentence rests on: time, complete (`true` or `false`), satellites (system, id, used, elevation_deg, azimuth_deg, frequency), receiver_hdop (or `null`), label and source | Engine |
| `traffic.json` | One row per corridor: id, the two places at its ends, vehicles per day (value, low, high), vehicle classes where given, year, month, label, provider, source, and what the value is: a count on the road, a transport study of the road, or only an upper limit from a neighbouring section. In the worked example the rows are its three trip flows | Engine |
| `sources.json` | For every raw input of the folder: provider, address, licence, date of download and a checksum of the downloaded file | Engine, copied into the results file |
| `map.json` | The line of each section by id; the water areas per date in two depth classes; the positions of place names, by place id | Page; the engine reads its lines only for a date that names water products (P5) |
| `repairs.json` (optional) | The repair actions to order (requirement O2): id, name, section, the status after it (`open` or `slow`), days, temporary yes or no; label and source. Without the file nothing is ordered | Engine |
| `elevation.json` (optional) | Per road piece, the height of each step of about 5 m above the nearest river and the river rise at which water joined to the river reaches it (requirement P4). Read only for a date that states a river rise; without the file such a date is refused | Engine |

- The data work reports what was measured: metres under water. **The engine alone decides the status** (rule P1), so the rule lives in one place.
- **`elevation.json`** (requirement P4), in this form:
  ```
  {
    "label": "Modelled",
    "source": "<text: the Copernicus DEM GLO-30 tiles, the river lines, the tool that made the file>",
    "what": "<text: what the two heights mean and what the method leaves out>",
    "step_m": 5,
    "max_rise_m": 5,
    "pieces": {
      "<road piece id>": [[length_m, height_above_river_m, reached_at_rise_m], ...]
    }
  }
  ```
  One entry per step of about 5 m along a road piece, in order along the piece; only steps with `reached_at_rise_m` at or below `max_rise_m` are listed, so a piece that no rise up to `max_rise_m` reaches is not in the file at all. `height_above_river_m`: the ground height of the step's cell minus the level of the nearest river cell (it can be below 0). `reached_at_rise_m`: the smallest river rise at which water joined to the river reaches the step (never below `height_above_river_m`). For a river rise of R metres the step is under water exactly when `reached_at_rise_m` < R, and its depth is then R - `height_above_river_m`. The heights are of a surface model (buildings, trees and bridge decks included), so a bridge deck cannot be told from the water under it: a bridge piece the water reaches is a bridge over the water (rule P1: `unclear`).
- **A what-if date** of `scenario.json` may state a river rise: `"what_if": { "river_rise_m": 2.0, "label": "Assumed", "source": "<text: the premise of the what-if>" }`. The engine then computes that date's flood rows from `elevation.json` (requirement P4); `flood.json` must have no rows for the date, and the rise must be above 0 and at most `max_rise_m`. The block may say `"kind": "river-rise"`, which is the same as no `kind`. With `"kind": "flood-map"` (`{"kind": "flood-map", "return_period_years": 100, "premise": "<text>", "label", "source"}`) the date is a what-if whose water is a published flood map: it takes its water from the rows of `flood.json` like any date, carries **no** `river_rise_m` and needs no `elevation.json`; the block states the premise, and its label joins the weakest-input rule (H1) as a river rise's does. Refused: a `kind` that is neither, a `flood-map` block with `river_rise_m`, a `river-rise` block without one.
- **`date_groups`** (optional, top level of `scenario.json`): a list of `{"id", "name", "tag"}` (`tag` optional) by which the page groups the dates; a date may name its group in `"group"` and carry a short label in `"short"`. The engine copies all three as they are.
- **A date that names its water products** (requirement P5) carries, in `scenario.json`, a list `water` of products, each with its `source`:
  ```
  "water": [
    {"source": "cems_rapid_mapping", "package": "emsr868_del/pkg.zip"},
    {"source": "gfm", "flood": ["gfm_tif/ENSEMBLE_FLOOD_<time>_VV_EU020M_<tile>.tif", ...],
                     "exclusion": ["gfm_tif/ENSEMBLE_EXCLAYER_<time>_VV_EU020M_<tile>.tif", ...]}
  ]
  ```
  `cems_rapid_mapping`: one rapid-mapping package of the Copernicus Emergency Management Service, the zip as the service delivers it or a folder of its files. `gfm`: ONE Sentinel-1 pass of the Copernicus Global Flood Monitoring, its ENSEMBLE_FLOOD files (the adjacent slices) and the exclusion layers that exist for them (ENSEMBLE_EXCLAYER, or EXCLUSION_LAYER in the archive); `exclusion` may be empty, and then a GFM 0 is unknown, not dry. A date may name several products, a second pass of GFM included; a step is wet when any product says water there (`ivan/sources/combine.py`). Every path is relative to the **data folder**, the folder that the command's `--data <folder>` names (`python3 -m ivan.engine.run <scenario folder> --settings <file> --data <data folder>`); it holds downloaded products, never code, and is not part of the repository. `flood.json` must have no rows for such a date and the date must have no `what_if`. The engine needs `map.json` for the lines of the pieces, and the readers need numpy, rasterio, pyproj, shapely and geopandas; a folder without `water` needs neither. The date's `water` block is copied into `scenario.dates` of the results like every other field of a date.
- **How a product is used.** An entry may say `"use"`: `"water"` (the default, all of the above) or `"evidence"`. An evidence entry is read with its reader and measured per road section (metres seen as water, judged dry, not judged, not covered) and is **never** turned into rows: it changes no status and no figure (owner's decision 1, 29 Nov 2026). It may stand beside `flood.json` rows of the same date (the refusal of rows and products holds only for products used as water), not on a what-if date (refused: a what-if date is a premise, not an event, so no satellite pass saw its water). Two optional keys: `"pass"`, how a sentence names the pass (`"24 Feb 2026, 04:22 UTC"`; without it, "the ... pass of this date"), and `"same_image_as"`, text or `null`: the product of that date made from the same satellite image, a fact the data side writes and the engine repeats, never finds out. Example: `{"source": "gfm", "use": "evidence", "pass": "24 Feb 2026, 04:22 UTC", "same_image_as": "the Copernicus rapid-mapping product of this date", "flood": [...], "exclusion": [...]}`. Any other value of `use` is refused.
- "Unknown" is written as an empty value (`null`), never as 0 (requirement D8).

### 4.4 Agreement B: the results file `ivan/results/<scenario>.json`

| Block | What it holds |
|---|---|
| `contract_version` | A number that rises when a field is added |
| `scenario` | id, name, kind, banner text, dates, sources. Each date is copied from `scenario.json`, its `what_if` block included (P4); for a what-if date the label of every state's totals, of its `sections` rows and of its `road_repair` entry is the weakest of its inputs, the premise among them, and their source says "the water of this date is a river rise of R m computed from elevation.json" (for a `flood-map` what-if: "the water of this date is that of flood.json", with its premise). `date_groups`: the folder's own list, copied as it is; absent when the folder has none |
| `inputs` | Each uncertain input: low / most likely / high, label, source |
| `sources` | The `sources.json` of the scenario folder, unchanged |
| `traffic` | Per corridor: the vehicles per day used, low and high, label, provider and year, and which kind of value it is (C4); `range_note`, the folder's note on that count as `traffic.json` gives it (for Tsarevo, why the road gets no euros), or `null`; for a counted corridor the gravity estimate's flow on it as a check; the `gravity` block: trip rate, fitted distance parameter, mean trip length reached; if time, the forest's value and range as background (D11) |
| `sections` (per date) | One row per date and section: date, id, name, depth class, flooded metres, bridge, importance (`high`, `medium`, `low`: from the vehicles with no route, the detour cost and the people cut off that return when this section alone is reopened, held in `returns_if_reopened`; the classes are by rank and hold no threshold: `high` is the largest return of the date, `medium` any other return above zero, `low` a section whose reopening alone returns nothing, decision 034), label, source. `over_channel`: `true` when the section's flood row says it is a bridge over water whose only water is the river in its channel (`bridge_over_water` true, `under_water_m` 0, `river_cell_m` above 0), `false` otherwise; absent on a date where no flood row has `river_cell_m` |
| `states` (per date or step) | Per corridor: vehicles per day, extra minutes, extra km, lost time and extra km in euros (`likely`, `p10`, `p50`, `p90` each), or "no route". Totals: detour cost per day; vehicles a day with no route; people cut off; output exposed, with the value per person behind it; the main corridor of the state and its extra minutes (`main_corridor`, `extra_minutes_main_corridor`; C6); and `modelled`: the same detour cost and vehicles with no route from the gravity corridors alone (C4), `null` in the states and options of `check_first`. Per section: id, status, evidence (`field`, `record`, `observed`, `modelled`); per place: id, route yes or no, extra minutes to the main town. The state of a date also repeats each section's and place's description from `sections` and `places`, so that the page draws from it alone. A state used only to cost an option under a "check first" answer has no sections and places (`null`): the map never draws it, and the file stays under 20 MB (X6) |
| `places` | id, name, number of people, label, source; written once. Per date the route and the extra minutes to the main town are in the state of the date. It serves the "For residents" view (S10) |
| `options` | id, name, actions; per date where the scenario has dates, over the steps where the option is a sequence of repairs: the date; lost time and extra km in euros (`likely`, `p10`, `p50`, `p90`), vehicle-days with no route, person-days cut off, output exposed, rank (by `likely`, within its date); share of repeats in which it ranks ahead of each other option; euros avoided per day against no action (the roads as on the date), given only when the option leaves the same vehicles with no route; the "pays for itself" sentence, which says so when no euros are given (decision 034); `starts_from_note`: for an option that starts from every road open (`steps_start_from: "all_open"`), one sentence that names the sections of the date that are not open and that none of its steps sets, because they are not in its figures; `null` otherwise, also in the options of `check_first` (review of 29 Nov 2026); `same_as`: the id of the first option of the same list (the date's options, or one answer of `check_first`), in the order of the file, whose detour cost, lost time and extra km (`likely`, `p10`, `p90` each), vehicle-days with no route, person-days cut off, output exposed and days are all written the same as this option's (at the precision of the file; a figure that is `null` in both counts as the same, `null` in one only as different); `null` when it equals none or is itself the first of its kind |
| `check_first` (per date) | section id, loss if wrong, the result if open and the result if closed, each in the form of an entry of `states` and of `options`; one sentence; `if_closed_minus_if_open` (vehicles a day with no route, people cut off, detour cost per day) and `answer_changes_the_result`. Sorted by the larger loss; entries with the same loss by how much the answer moves those figures (decision 031). With no option listed, or none that can be ranked, the loss if wrong is `null` and the sentence says "not computed" |
| `field_reports` | As in `records.json`, with the engine's verdict (accepted, or second report needed) and its reason. Only an accepted report decides its section (P1). `galileo_sentence` and `galileo_limits`: text or `null`, what the Galileo satellites added to the fix and what the figure does not show; where the record's own `galileo_satellites` differs from the table's count, the sentence says in one clause which table it counts and where the record's number comes from. For the page's card (`ivan/engine/field_report.py`, `report_fields`): `place`, the heading: the network's name of the section, else the record's `what` up to its first ": ", else `null` (no name is made up); `hdop_used` and `hdop_without_galileo`, two decimals or `null`; `counts`: `{"used", "galileo_used", "in_view", "galileo_in_view"}` from the rows of `sky`, or `null` without a sky. Derived from the Observed table |
| `repair_order` (per date; `null` without `repairs.json`) | The repairs as read; how many orders were tried; the best order in the form of an entry of `options`, with its steps; the listed options that rank ahead of it, if any; one sentence (O2) |
| `road_repair` (`null` where the folder has no flood rows) | Per date and road type: the sections, the flooded metres by depth class (shallow, deep, of unknown depth), the cost per km (low and high), the damage per km at most, the curves used, the euros at most (the article's high-flow curve) and at its low-flow curve; the totals; what was left out (bridges); the notes that say its limits; label and source (C13, decision 036) |
| `water_evidence` (in a date of `scenario.dates`; absent when there is nothing to say) | `{"sentences": [text], "label", "source"}` (P5a). Plain sentences, each complete in itself: per evidence product, the road sections it saw water on (at least 20 m) that the calculation counts as open, by road name with a count, at most five names and then "and N more road sections", and that they are not in the figures; the kilometres it could not judge of the kilometres of road with a line on the map; the same-image sentence when the folder states `same_image_as`. For a date read from products used as water: the kilometres no product could judge (and of road with no line on the map), which count as open because nothing shows water on them. Label: the weakest of the readers' labels and Derived (the engine counts the metres). Beside the sentences, where an evidence pass was read, the figures they speak of: `road_km` `{"total", "seen_dry", "seen_wet", "not_judged"}`, km with one decimal (`total`: road with a line on the map; `not_judged`: could not judge plus not covered); with several passes also `passes`: `[{"name", "road_km"}]`, the name as the sentences write it, and `road_km` is that of the first pass |
| `evidence_note` (in a `sections` row and in the date's own state; only on a date with an evidence product) | One plain sentence per section, or `null` when no evidence product has a verdict on it: the metres it saw as water, judged dry and could not judge, and that it does not change the status. A section an evidence product saw water on (at least 20 m) is listed on its date even when open, so that the page can show where; that changes no status and no figure |
| `state_all_unclear_open` (in a date of `scenario.dates`; absent when the date has no unclear section) | The id of the state of the date with every unclear section found open: the other end of the date's figures, which the date itself gives with them counted as closed. Not drawn: unless another row draws the same state, it holds totals and corridors only. Assumed, as every state. First written by gpenchev (branch `finish-plan`, 29 Nov 2026) |
| `from_name`, `to_name`, `road` (in a `traffic` row of a counted road; each absent where the folder does not give it) | The names of the two ends of the counted road and its number, as `traffic.json` gives them. The ends are junctions, which are no places of the list |
| `lead_in_doubt` (in the `totals` of a date's own state only; absent when the date has no unclear section, nobody is in doubt, or the people cut off are unknown) | `{"people_firm", "people_in_doubt", "places": [{"name", "people"}], "more_places", "unclear_sections", "reason", "label", "source"}` (`ivan/engine/in_doubt.py`). An unclear section counts as closed until a report arrives (P2): `people_firm` are the people cut off even with every unclear section of the date open and all else as it is, counted by the same `state_cost`; `people_in_doubt` the rest. The two add up to the date's `people_cut_off`, so the page draws a two-part bar without subtracting. `places`: the places cut off only through unclear sections, largest first, at most five; `more_places` the count of the others. `reason`: one plain line of at most 110 characters; it names a count of sections ("only while 2 bridges stay unchecked") only where the date has at most 100 unclear sections (about 0.4 s for 40 on Gabrovo), each counted one opens alone returns somebody, and opening them together returns everyone in doubt; otherwise "only while unchecked road sections count as closed". Label: the weakest of the totals' label and Derived |
| `locator` (in a `sections` row) | For a section with no name: "near <the nearest place of places.json, in a straight line from the middle of the section>", with ", road <ref>" or ", <road type> road" where the network gives one (`ivan/engine/in_doubt.py`, `locators`). `null` for a section with a name and where no place lies within 10 km (Assumed limit). Derived from the network's coordinates |
| Every number | label and source. The `label` and `source` of an object cover every number inside it that has no label of its own |

- Every sum, rank and sentence is made by the engine. A value the engine could not compute is `null`, and the page shows "not computed".
- The engine is started with one command per scenario folder and gives the same file for the same inputs (the 1,000 repeats use a fixed starting number). The command also names the settings file. The worked example has its own, `contracts/worked-example.settings.json`, with its toy values (C7).
- The routes are searched once per state; the 1,000 repeats only redo the arithmetic. Target: a full Evros run in under five minutes on a laptop (Assumed target). If it is slower, use fewer places before anything else.

### 4.5 The page in three layers

| Layer | File | What it does | What it must not do |
|---|---|---|---|
| Model | `dimitar/web/js/model.js` | Holds the results file and the map file exactly as loaded | Change them |
| View state | `dimitar/web/js/viewstate.js` | Remembers the choices: scenario, date, option, audience (`decision` or `residents`), the answer to "check first", the chosen place. From the model and the choices it prepares what the screen shows: banner, lead number and its sentence, option rows, table rows, the line style of each section, the label and source of each number | Touch the screen or the map tool. Add up money: the one exception is the business calculator, which it calls from `ivan/calc/business.js` and does not rewrite |
| Views | `dimitar/web/js/views/` (map, headline, chart, table, check first, residents, export) | Draw what the view state prepared, with the class names of `ivan/design/`. Pass every click back to the view state | Arithmetic; reading the results file directly |

- After each choice the view state prepares the screen again and every view redraws. No part of the page keeps its own copy of a choice.
- **Opening from disk.** A browser does not let a page opened from disk read data files or load scripts that import each other (known behaviour of Chrome; to check in the first ten minutes of task T5a). So the layers are plain script files loaded in order from `index.html`, and `dimitar/publish.py` copies each results file and map file into `dimitar/web/data/` as a script file. The `.json` file stays the agreement; the script file is packaging.
- The map tool (Leaflet) is stored in `dimitar/web/vendor/` as one plain script, not as scripts that import each other; the stylesheet and the typeface in `ivan/design/`, which the page links by a path inside the repository. Nothing is loaded from the internet. The ten-minute check of task T5a also covers the stylesheet and the typeface, because they sit in another folder: if the browser refuses them from disk, `dimitar/publish.py` copies them into `dimitar/web/`.
- **Look and behaviour meet at the class names.** `ivan/design/specimen.html` shows every element of `docs/design/DESIGN.md`, section 7, with its class name. The views use these names and add no colours or sizes of their own.

### 4.6 Tests per part

| Part | Tested through | With what |
|---|---|---|
| Data | The scenario folder it writes: D3 (flooded km against the service's figures), D6 (people against a known total) | Python's own `unittest`; nothing to install |
| Engine | The status of a section (P1) and the cost of one state: C1-C4, C8, C12, in `ivan/tests/test_engine_core.py`. The whole run: `contracts/worked-example/` gives `contracts/worked-example.results.json`. The business calculator: B2, in `ivan/tests/business.test.js` | Python's own `unittest`; the test runner built into Node.js |
| View state | The example results file goes in; the prepared screen comes out. No browser needed | The test runner built into Node.js; nothing to install |
| Views | A person, in a browser with the network off: S1, S3, S7, S8 | - |

Libraries expected, each needing its row in `docs/stack.md` before first use: a road-network library and a number library for Python (the team guide prefers OSMnx and networkx), a reader for the flood and population grids, Leaflet, the Python test tool. No library for machine learning: no model is trained or run (decision 020).

### 4.7 Limits of this structure

- Redrawing every view by hand after each choice is fine for one screen. With several screens, a library that redraws by itself would pay off.
- Files as agreements suit results that are computed once. A user who uploads a new flood map needs a server: the roadmap, not this weekend.
- One results file per scenario holds all dates. With many dates it would be split per date.

### 4.8 The architecture choices, and why

Decision 020, part C. Each line is a choice that the code must keep.

| Choice | Why |
|---|---|
| Three parts joined by two file agreements, each with an example | Two people build at the same time; each part is tested alone |
| A scenario is a folder of data; rules go by its kind, never by its name | The same code runs on every case and on the worked example (D1) |
| The unit of computation is the corridor | Each euro is a product of four numbers that the results file holds (C10) |
| The engine is a chain of steps from files to files: one command, the same output for the same input | The processing can be repeated and checked (V4) |
| No trained model and no trip estimate inside the calculation | The ready-made one failed our check (D9); nothing in the chain is a black box |
| The origin of every raw file travels with the data, from `sources.json` into the results file | The input can be fetched again and compared (V1) |
| The page computes nothing, with one exception: the business calculator, a single function that the owner of the engine writes and tests. Both results of "check first" are prepared by the engine | One owner for every sum (S1, S5, section 3.9) |
| Plain script files in three layers, no framework, no build step; data as script files; no background map; the typeface in the repository | The page must open from disk with the network off (S1) |
| The look and the behaviour meet at class names | Two people never edit the same file |
| A cost and an exposure are never added | They are different quantities (H5) |

## 5. What we do not build

- Access to hospitals. A score for the importance of a road from the shape of the network. Direct damage to buildings and to bridges. Other hazards. Data from mobile phone networks.
- An estimate for businesses that enter no figures of their own, and supply-chain effects in other regions. They are the two named gaps (requirement H6): the first needs company statements by address, the second regional input-output tables. A business that types in its own figures gets its own answer (section 3.9). For the second gap a ready-made tool exists and is named in the pitch, not used: the `supplychain` module of CLIMADA (`docs/spec/2026-11-28-method-basis-and-data.md`, section 11).
- A trip estimate between all places (gravity model): decision 019. A trained model inside the calculation: the ready-made traffic forest was tested and is not used (D9); a model trained by us is on the "Later" list.
- Our own flood maps from satellite images. The Copernicus global flood monitoring maps as an input: one sentence in the pitch (FI 11). Flood forecasts.
- A server that computes while the user waits. Text written by a language model.
- Planning for more than one repair crew.
- New functions to match a competitor: we stay the one layer the others lack (FI 16). Prices and the business model are in the final idea, section 6, not in the app.

Ideas that are kept for later are in the "Later" list of `docs/TASKS.md`.

## 6. Open questions

Answered by decisions 014 and 017, and removed from this list: Q1 (roles), Q2 (the look), Q3 (money values), Q4 (the Tsarevo closures; the flood was on 5 Sep 2023), Q6 (branch `prototype`), Q7 (English, to confirm), Q8 (the two values stay Assumed).

Raised by the document review of 28 Nov 2026 and answered by decision 018, points 10-12: Q13 (the limit of 5.6 km per person per day is withdrawn: its source covers urban trips only), Q14 (the fit uses all counted vehicles and says so; which months a ratio comes from is said with the count), Q15 (five labels; the weakest input decides). Ivan left the choice to the reviewer in chat, on the test "most realistic to develop and back up"; the reasons are in decision 018. Later the same day decision 019 removed the fit and the fifth label, so Q14 and Q15 no longer apply.

Q10 (yes to seven points of decisions 011-018): Ivan answered yes on Dimitar's behalf in chat on 28 Nov 2026 ("take my word as Dimitar's"). Dimitar has not confirmed it himself; if he objects, the point returns to this list.

Q16 (does the published forest pass the check against our counts?): answered by the check of 28 Nov 2026. It holds our roads and its licence is open, but it is not used for euros (requirement D9).

| # | Question, in plain words | Suggestion | Who answers | It blocks |
|---|---|---|---|---|
| Q5 | Who measures a position on a Yantra bridge in Gabrovo, and with which phone app? | Anyone with an Android phone; GPSTest or GnssLogger. The person stands on a bridge that carries a road of the Gabrovo network; a footbridge is not a section. About 20 minutes | The team | T6d |
| Q9 | How many hours can each developer work today and on Sunday morning? | - | Both developers | The risk estimate only |
| Q11 | What do the organisers say about the pitch language, and about code written before the event? | Ask at the next mentor slot | The coordinator | The pitch |
| Q12 | Who opens the Dnevnik article in a browser and places the five Tsarevo records on the map? | A person who does not write code | The team | T6a |
| Q17 | Who reads, in the tables of van Ginkel et al. (2021), the cost per km and the damage shares for ordinary roads (requirement C13)? | **Read on 28 Nov 2026 by the assistant** from the publisher's text of the article and its supplement, and each value checked a second time against that text (`docs/experiments/2026-11-28-van-ginkel-road-damage-tables.md`, decision 036). A person with the paper open still has to look once | The team | - |

## 7. Change log

| When | What changed | Why |
|---|---|---|
| 28 Nov 2026, 11:20 | Version 1 | Built from plan revision 4 and decisions 011-013 |
| 28 Nov 2026, 13:05 | Version 2. New: section 4 (parts, owners, both agreements, the three-layer page, tests); D7, D8, C9-C11, S10-S12, H4, X6; blocks `contract_version`, `inputs`, `fit`, `places`. Changed: C4 (fitted to counts, no longer only Assumed), C5 (age of the counts), O1 and O2 (Tsarevo and Gabrovo light), P3, S3 (no background map), H2 (wording), X1 (two agreements). "Indirect cost" is now "detour cost". Questions Q1-Q4 and Q6-Q8 closed; Q10-Q12 opened | The final idea (decisions 014-016) and decision 017 |
| 28 Nov 2026, 13:15 | Version 3. Section 4.2: the branch `build` and the two work folders; all paths of section 4 follow. The task board is split in three. New section 8: slices, plans, the one review, working in parallel, the first prompts. Q10 widened | Ivan's instruction in chat; decision 017 |
| 28 Nov 2026, after the review | Version 4. Agreement A gains `options.json` and `trips.json`, a bridge field in `flood.json`, the position in `records.json`, vehicle classes in `counts.json`; a settings file per run. Agreement B: `options` and `check_first` per date. Changed: D3 (accepted before T4), P1 (kind `real`, not "Evros"), C4 (written for any scenario; labelled by what was done; the 5.6 km limit withdrawn), C8 (lost hours, not total cost), C11 (names the trial's inputs). Section 4.5: Leaflet as one plain script; the stylesheet and typeface in the disk check. The labels: "Fitted" is a fifth label, and a computed number takes the label of its weakest input (section 2, H1). New: X7 (Copernicus and Galileo are used, with a check). Q10 answered by Ivan for Dimitar. The design follows in task T5d (`docs/design/DESIGN.md`, section 7). Q10 widened; Q13-Q15 raised and answered | The document review of 28 Nov 2026; decision 018 |
| 28 Nov 2026, afternoon | Version 5. The method: traffic per road times its detour, no trip estimate between places. Changed: section 2 (corridor, traffic of a corridor, four labels), D7, C1-C11, O1 (ranking), S4, H1; `counts.json` and `trips.json` become `traffic.json`; new `sources.json`; blocks `traffic` and `sources`. New: D9, section 3.8 (V1-V5), Q16. Gone: the fit, the hours for a trip that cannot be made, the headline "rise of total travel cost" | A mentor's feedback; decision 019 |
| 28 Nov 2026, later | D9 and C4 after the forest was checked against our counts: it is not used for euros. A count on a neighbouring section gives an upper limit. Q16 closed | `docs/experiments/2026-11-28-forest-against-counts.md` |
| 28 Nov 2026, late afternoon | Version 6. The whole file read again and brought in step. New: the two section 1 bullets (three computed parts and two named gaps; what is new); "people cut off" and "output exposed" in section 2; D10, C12, C13, H5, H6; block `road_repair`; section 4.8 (architecture choices); Q17. Changed: C2, C4, C6, C7, S4, H4, V2, V3; `scenario.json`, `traffic.json`, `traffic`, `sections`, `states`, `options`; sections 4.6 and 5; the header | Ivan: the mentor meant the whole indirect cost, and the architecture choices must be marked. Decision 020 |
| 28 Nov 2026, evening | While writing the example of agreement B (task T1b): D11 (the forest as background, if time); O3 and `options` say "ranks ahead", because options are ranked first by vehicle-days with no route; `sections` importance counts those vehicles too; an object's label and source cover its numbers | Task T1b |
| 28 Nov 2026, evening | Version 7. New: section 3.9 (B1-B4), the label "Declared", the folder `ivan/calc/`. Changed: section 1, S1, H1, H6, sections 4.5, 4.8 and 5 (one exception to "the page computes nothing"). The model is final: no machine learning, no trip estimate | Ivan: let the business put in its own data. Decision 021 |
| 28 Nov 2026, evening | B1 asks for gross profit per day; new B5 (level of verification), B6 (evidence file), B7 (event ledger, if time) | The original idea compared with today's evidence: `docs/spec/2026-11-28-verifiable-indirect-cost-system.md` |
| 28 Nov 2026, evening | Version 8. Section 1 says it is a proof of concept; new section 3.10 (what must run on Sunday, in cut order); C6 (which number leads); S10 (three readers on one switch) | Ivan: "proof of concept for indirect costs based on floods; we begin the development" |
| 28 Nov 2026, evening | S6 (a timeline with a play button), S12 (a dark dashboard with the map first), new S13-S15 (pointing at the map, the option on the map, dragging and zooming a real map) | Ivan's three answers after seeing the white screen. Decision 022 |
| 28 Nov 2026, evening | Section 3.8: the checks are goals, not gates; V1, V2, V3, V5 and C10 are Should; D3 no longer blocks T4 | Ivan: a proof of concept does not need to be fully verifiable |
| 28 Nov 2026, evening | New B8 (if time): the ripple at a business's suppliers, from Leontief multipliers computed by us on Eurostat's input-output tables. CLIMADA's supply-chain module stays the named reference | Ivan: "can we use it in some way?" |
| 28 Nov 2026, evening | New H7: no made-up data, proof of concept included; the engine refuses it | Ivan; decision 024 |
| 28 Nov 2026, evening | Agreement B: `sections` and `places` written once (per date), each state holds only statuses and routes; B6 and B7 cut (business figures are never stored); C4's upper limit is marked `at_most` | The Evros file was 150 MB; Ivan: business figures are sensitive. Decision 027 |
| 28 Nov 2026, late evening | D5: Gabrovo reports what the hazard map has and draws no water where it has none; the closures are a stated what-if. A flooded Gabrovo with depth goes to the "Later" list | The 100-year map has no water on any road of the city (Dimitar). Decision 030 |
| 28 Nov 2026, late evening | C4 and section 1: a gravity estimate as its own Modelled line, never added to the counted figures; the results file gets `gravity` and a `modelled` line per state and option (task T12) | Most corridors had no figure; Ivan approved the plan. Trip rate and mean trip length from the Gabrovo - Shipka report (AECOM 2012, table 4.1, p. 120) and Eurostat. Decision 023 |
| 28 Nov 2026, 21:10 | C6 and agreement B (`contract_version` 3): a state names its main corridor; a "check first" entry says what its answer changes, and entries with the same loss are ordered by it; a state's name is at most 120 characters | On Evros every loss was 0 and the main corridor's minutes read 0 beside the largest cost (found by Dimitar on the page). Decision 031 |
| 28 Nov 2026, 22:50 | After the one review of Ivan's side: P1 (metres of unknown depth are never shallow), C2 (vehicles with no route are unknown where people are cut off and no count covers them), O4 (a section found closed stays closed in an option's first step; the sentence names options, says "at most", and says so when the answer changes nothing). Gabrovo's traffic figure is the pass, 4,379 | The review found that the "if closed" answer reopened the bridge just found closed (the real cause of every Evros loss being 0), that 34 Evros rows with water of unknown depth read slow, that Tsarevo showed 0 vehicles beside 480 people cut off, and that 1,788 is another stretch of road I-5. Decisions 032, 033; `docs/reviews/2026-11-28-ivan-side-review.md` |
| 28 Nov 2026, 23:25 | O6 and agreement B (`contract_version` 4): each option says what it avoids per day against no action, or why no euros are given; each section holds what returns when it alone is reopened, and its importance by rank, with no class limit | Both were "not computed": O6 had no baseline and the importance had no limit with a source. The page already reads both fields. Decision 034 |
| 28 Nov 2026, 23:55 | O2 and both agreements (`contract_version` 5): an optional `repairs.json` in the scenario folder; the block `repair_order` in the results file, `null` without it | O2 was not built. No folder holds repair days for more than one site and none may be invented (decision 024), so the order is computed only where the folder gives the repairs. Decision 035 |
| 29 Nov 2026, 00:40 | C13 and agreement B (`contract_version` 6): the block `road_repair` holds a ceiling for the repair cost of the flooded roads per date and road type; Q17 answered | Ivan: "we need to do C13 as well". The values are those of van Ginkel et al. (2021); the result is "at most", never an estimate, because the flood data holds depth classes and not depths. Decision 036 |

## 8. How a part gets built: slices, plans, one review

**The team guide is the frame:** `howto/kak-rabotim-na-hakatona.qmd` (in Bulgarian) and its commands in `howto/commands/hk-*.md`. Its core rule stands: **the AI writes fast; a person is responsible; nothing is done until a person has tried it.** Its five steps (goal, plan without code, check of the plan, build one step, verify) each need a person's go. This section says how the two developers apply those steps side by side. Ivan's assistant follows three written working methods for them (`slice-workflow`, `write-plan`, `review-slice`); Dimitar's assistant uses the guide's commands. Both leave the same files in the same places.

### 8.1 Sizes

| Size | When | Plan | Review |
|---|---|---|---|
| **S** | One area, undone with one git command, about 150 changed lines or fewer | A checklist of at most five lines in the chat, approved by the person | The task's tests pass; the person reads the changes |
| **M** | A feature of several tasks, or numbers that reach the pitch | A plan file | One review of the whole slice |

A slice is sized by what breaks, and for whom, if it is wrong. It is not sized by how long it takes. Most fixes are S.

### 8.2 The steps

| Step | What happens | What it leaves | Ivan's assistant | Dimitar's assistant |
|---|---|---|---|---|
| 1. Choose | Take the next slice of your task board whose "needs first" is done | "Now" in your `TASKS.md` | `slice-workflow` | The person states the goal (step 1 of the guide) |
| 2. Plan, no code | Size S: the checklist. Size M: a plan file with the goal in one sentence; the questions asked once, at the start, with the answers; for each task the files, what it reads and writes (names and types), what must be true afterwards, the tests by name with what each one proves, and the command that shows it is done; 3-7 checks for the whole slice; what is left out. **A plan holds no code.** It says what to build and how to know it is right | `docs/plan/<date>-<person>-<slice>.md` | `write-plan` | `/hk-plan` |
| 3. Check the plan | Size M only, ten minutes. Does every requirement of the slice have a task? Do the names match the two agreements? Is every claim about data or a library checked, not guessed? What is cut if we fall 30 % behind? The person reads the plan and writes "approved" | "approved" in the chat | The self-check of `write-plan` | `/hk-risk`, `/hk-review-plan` |
| 4. Build one task | The failing test first, then the code, only in your own folder. One commit per task. A surprise that the plan did not foresee: stop and ask. If the plan was wrong, correct its text in the same commit | Code, tests, a commit | The session, task by task | `/hk-execute <plan> <n>` |
| 5. Verify the task | Run the task's tests and show the output. A check that could not run is reported as "not run", never as passed | The output in the chat | The task's tests | `/hk-verify <plan> <n>` |
| 6. Review the slice, once | Size M only, in a new session, so that the work is not judged by the session that wrote it. Run the checks of the plan; read the changed logic; run all tests once. Then a person tries the result by hand | `docs/reviews/<date>-<slice>.md`, one page | `review-slice` | `/hk-verify` for the whole slice, in a new session |
| 7. Close | Status in your `TASKS.md`; one line in `docs/log/<date>-<person>.md`; a decision record if a choice was made; a row in `docs/stack.md` for each new library or data source | The updated files | - | `/hk-decision`, `/hk-stack-add`; `/hk-report` at a checkpoint |

### 8.3 The one review

Each finding first says in one line **how it happens in normal use**. Then it gets a grade:

| Grade | What it is | What happens |
|---|---|---|
| **A** | A wrong number, lost data or a crash on a path that normal use reaches | Fixed before the slice is accepted |
| **B** | The same, but it needs unusual input that a user could plausibly give | Fixed now if the fix is about 50 lines or fewer; otherwise it becomes a task |
| **C** | Wording, style, a nicer design, an input nobody would give | One line in `docs/backlog.md`. It never gets a task of its own |

- **One round.** A fix is reviewed again only if the review found an A. A second round of fixes needs a person's word.
- A slice with no open A is accepted. The review also says plainly what is fine and what it did not check.

### 8.4 The slices of this weekend

| Slice | Tasks | Who | Size | Plan | Review |
|---|---|---|---|---|---|
| 0. The two agreements | T1a, T1b, T1c | Both | S | Checklist | Each reads the other's example and says yes |
| I1. The look | T5c | Ivan | S | Checklist | Looked at with the network off |
| I2. The engine | T3, T4 | Ivan | M: its numbers reach the pitch | One plan | One review after T4 |
| I3. The two light cases | T6e | Ivan | S | Checklist | The task's check |
| D1. The Evros data | T2a, T2b | Dimitar | M: every number downstream rests on it | One plan | One review: flooded kilometres against the service's figures |
| D2. The page | T5a, T5b | Dimitar | M | One plan | One review after T5b, and the ten-second test with a person outside the team |
| D3. Data of the two light cases | T6b, T6c | Dimitar | S | Checklist | The engine reads both folders |
| D4. Residents view and exports | T8, T9 | Dimitar | S | Checklist | Each tried once |
| Joint | T7a, T7b, T7c | Both | - | `docs/TASKS.md` | The demo, with the network off |

### 8.5 Working side by side

- **Write only in your own folder; read anywhere.** Until the other person's part is ready, work against the worked example in `contracts/`.
- **Shared files** (`contracts/`, `docs/SPEC.md`, `docs/TASKS.md`, `docs/stack.md`, `README.md`): say it in the team chat, pull, edit, commit and push at once. One editor at a time.
- **`git pull --rebase` before every push.** Small commits. Never a forced push.
- **You need something from the other person:** write it under "Needs from the other" in your own `TASKS.md`. Each person reads the other's list when starting a task.
- **A new decision record** takes the next free number after a pull. If two records get the same number, the later one is renumbered.

### 8.6 The first prompts

Before the first session, each person fetches the branch: `git fetch`, then `git switch build`.

| Who | First prompt |
|---|---|
| Ivan | `Read docs/SPEC.md and ivan/TASKS.md and continue with task T1b.` |
| Dimitar | `Read docs/SPEC.md and dimitar/TASKS.md and continue with task T1a.` |

Every later session starts with the same line and the next task. A prompt carries no facts: the facts are in the files it names, so the prompt cannot go out of date.
