# The Evros numbers on the page: where they come from and how far they can be trusted

- Written: 28 Nov 2026, 22:35 EET, by Dimitar's assistant.
- Why: Dimitar looked at the page and wrote: "the numbers are not reflecting the accurate data, and where are you pulling the data from?"
- How: five independent auditors (assistant runs that changed no file and used no network), each with code of its own, not the engine's: one recomputed the routes and the cost, one the status of every road, one the zeros, one traced every input to its source, one compared the results file with today's folder. Then five skeptics, one per auditor, tried to refute every finding that says "wrong or misleading", each with code of its own again. **Of 37 such findings 34 stood, 2 fell and 1 could not be told (added at 22:36, when the last skeptic ended).** The two that fell are not used below: a reading of "junctions that lose every route" as stranded streets (most of them are joints inside the flooded stretches themselves), and one auditor's reason why every loss in "check first" is 0 (the true reason: the loss measures only a change of the chosen option, and the best option is the same under both answers in all 227 entries). The one that could not be told: whether a fresh results file breaks the 20 MB limit depends on how a megabyte is counted.
- The engine was also run again on today's folder (Ivan's own command, output outside the repository).
- Nobody of the team has read this yet. Nothing in `ivan/` was changed.

## 1. In short

1. **The arithmetic is right.** Four independent recomputations give the same figures as the results file, to the cent: 2,665 / 46,634 / 36,265 / 55,740 EUR per day for 19, 24, 26 and 27 Feb 2026; the twelve option costs; the status of every road section; 0 people cut off.
2. **The page shows exactly the engine's file,** and a fresh run of the engine on today's folder gives the same figures.
3. **But each figure is a worst case of three choices at once, and the page did not say so in sight.** Any one of them changes the figure by half or more:
   - every road whose status is "unclear" is counted as closed;
   - the traffic of the costly stretch is the count of another, busier stretch;
   - the middle of the range shown beside "at most" lies above the "at most" figure.
4. **Three inputs were never opened by Dimitar's side and one by nobody:** the traffic table of the road operator, the EU handbook, the Bulgarian transport report (opened on Ivan's side, no copy in the project); the paper named for the 0.3 m limit (opened by nobody).

## 2. The chain of the data

| Link | File | What it is |
|---|---|---|
| Flood water | four packages of the Copernicus Emergency Management Service, activation EMSR868, area Orestiada, in `dimitar/data/raw/cems/` (never committed) | The checksums of the four files equal those in `sources.json` (recomputed by an auditor) |
| Roads, bridges, places | OpenStreetMap, the answers kept in `dimitar/data/raw/cache/` | The folder checksum was recomputed and equals `sources.json` |
| The prepared data | `dimitar/scenarios/evros-2026/` | Built from the recipes in `dimitar/data/recipes/` |
| Unit values | `ivan/settings/greece.settings.json` | Every value is labelled Assumed |
| The calculation | `ivan/engine/` | Ivan's part |
| The results | `ivan/results/evros-2026.json`, written at 19:00 | The page's pack (`dimitar/web/data/data.js`) holds it without a difference |
| The page | `dimitar/web/` | Computes nothing |

How the 46,634 EUR of 24 Feb is made (corridor Soufli - Didymoteicho): 4,954 vehicles x 1.7 people x (28.76 minutes / 60) x 7.8 EUR = 31,491; 4,954 x 19.72 km x 0.155 EUR = 15,143.

## 3. What is right

| Checked | Result |
|---|---|
| Detour cost per day, four dates | Equal to the cent, by a route search and a cost formula written anew |
| Extra minutes and kilometres of both corridors, every date | Equal to the last printed digit |
| The twelve option costs | Equal |
| The status of every section (rule P1 applied to `flood.json`) | 15/5/58, 16/5/74, 11/3/54, 14/28/41 closed / slow / unclear: 0 differences |
| 0 people cut off, 0 vehicles with no route, 0 EUR of output exposed | True: every place keeps a route to Orestiada on every date, both ways |
| The region's output per person per day, 34.53 EUR | Recomputed from the two Eurostat figures |
| Flooded kilometres of 19 Feb against the service's own table | Equal (1.59 / 0.52 / 4.86 km against 1.6 / 0.5 / 4.6) |
| The results file against a fresh run on today's folder | Every figure the same; three texts differ (see 4.8) |

## 4. What misleads, the largest first

Figures marked "audit" were computed by the auditors' own scripts, not by the engine, and by two of them independently where it says so. They are not on the page.

| # | What the page shows | What is behind it | What it would be otherwise (audit) |
|---|---|---|---|
| 1 | One figure per date: at most 2,665 / 46,634 / 36,265 / 55,740 EUR a day | **Every "unclear" section is counted as closed** (rule P2). On 24 and 26 Feb every section that blocks the usual route has 0.0 m of water seen by the satellite: the water is in the service's flood model only, and one is a bridge. On 27 Feb the satellite did see water on four pieces of road 51 | With every unclear section open: **1,547 / 0 / 0 / 18,054** EUR a day (two auditors and the skeptic, each with own code). So 42 %, 100 %, 100 % and 68 % of the four figures rest on unclear sections |
| 2 | "At most 4,954 vehicles per day" on Soufli - Didymoteicho | No count exists on this stretch. The 4,954 is station 33's count of December 2015 for the next stretch north (Didymoteicho - Thourio), put here as an upper limit: the team's own step, supported by no outside source. The only count of the flood's month at this stretch is station 32 at its southern end: 2,137 a day (February 2016), left out because its source names no two ends | With 2,137: **1,150 / 20,116 / 15,644 / 24,044** EUR a day, 43 % of what is shown (one auditor) |
| 3 | "At most 46,634", and beside it "low to high: 39,730 to 57,900" | The engine draws the traffic between 4,954 and 5,889 in every repeat, so the middle of the range is above the figure called "at most"; 60 % of the 1,000 repeats lie above it (replayed with the engine's own seed) | A figure cannot be "at most X" with a range whose middle is above X |
| 4 | "0 minutes extra on the main corridor" | The engine calls "main" the corridor with the most traffic; both have 4,954, so the first row of `traffic.json` wins: the one with no detour. The corridor that carries the whole cost has +2.0 / +28.8 / +21.9 / +34.1 minutes | The page now lists every corridor (see 5) |
| 5 | "0 people cut off", alone | True. But 31 / 34 / 27 / 29 places keep a route to Orestiada that is longer; on 24 Feb ten of them by 30 minutes or more (the longest: Nei Psathades, +48.9) | The page now says so, without summing people (see 5) |
| 6 | 19 Feb: "Reopen the main road" 4,717 EUR, "Wait" 2,665 | The engine takes the fastest route by time. With road 51 reopened that route is 0.25 minutes quicker and 3.0 km longer, so the kilometre part rises by 2,322 EUR. Opening a road cannot make a real driver worse off | By the cheapest route in euros the reopened state costs 2,665, the same as waiting |
| 7 | "20 km/h on a slow section" | Applied to the whole road piece, also where 80 m of a 1,422 m piece are in water. The length is decided by where OpenStreetMap cuts the road | Applied to the metres in water only: 19 Feb 1,757 (-34 %), 27 Feb 47,089 (-16 %) |
| 8 | The hover text of the upper-limit corridor says "Observed" | The stored results file is from 19:00; today's folder labels the row Derived. By decision 024 a value that we placed on an uncounted stretch is Assumed | Corrected when the engine is run again; no figure changes |
| 9 | "Check first": the first entries | All 227 entries have a loss of 0, so the order is the order of `network.json`. In 13 the cost of the day differs between "open" and "closed": the bridge piece of road 51 `7678511009-7678511010-0` on 26 Feb, 36,265 against 5,675 | The page no longer calls the first one "the one to check first" (since 20:14) |
| 10 | Extra minutes of a detour | On the detour of 24 Feb 44.4 of 47.4 km run on pieces whose speed is Assumed (the mean of the tagged limits of that road type); the usual route has tagged limits on 25.5 of 27.7 km. Driving at the limit is itself an assumption | Not computed otherwise |

Also found: on 27 Feb our data hold 0.15 km less of seen water on the main road than the service's own table (cause not found); the seen water of 24 Feb contains 99.6 % of that of 19 Feb with the same metres on most pieces (whether it is a fresh look is to verify in the service's documents); the 20 m rule ("a section is touched when 20 m of it are in water") is an assumed input that the page's list of inputs does not show.

## 5. What was changed on the page (Dimitar's part, from the results file alone)

- **"What this number rests on", right under the lead number:** that "at most" means no count exists on the costly stretch; how many sections are unclear and counted as closed, and on how many of them the satellite saw no water (24 Feb: "74 sections ... On none of them did the satellite see water"); how many places keep a longer route and the longest delay with its place. The page counts rows and compares; it adds nothing up.
- **"The corridors behind this cost":** one row per corridor with its extra minutes, extra kilometres, lost time and extra-kilometre cost, as the file gives them ("Soufli to Didymoteicho: +28.8 minutes, +19.7 km").
- The fourth number reads "extra on the corridor the calculation calls main", no longer "on the main corridor" as a fact.
- 79 page tests pass (two new). Seen in the browser on 19 and 24 Feb.

## 6. What only the engine can change (for Ivan)

1. **Write the second result of rule P2 for each date: every unclear section open.** The page can then show "between 0 and at most 46,634" on 24 Feb. Today the file holds it only one section at a time.
2. For a corridor of kind `upper_limit`, do not draw the traffic above the limit; or call the figure "at most" only at the top of its range.
3. The main corridor: break the tie by the larger detour, or write the name of the corridor into the totals.
4. An option that only opens roads should not cost more than the state it starts from: route by cost, or cap it.
5. Say whether "slow" slows the whole piece or the metres in water.
6. Run the engine again on today's folder (the label of the upper-limit corridor). A fresh file is 20.1 million bytes on this computer (19.5 million with the committed file's line ends): at the limit of requirement X6.
7. Order "check first" by the difference between "if closed" and "if open" when every loss is 0.

## 7. What a person must do

1. **Open the road operator's table once** (`http://observatory.egnatia.gr/presentations/2016/EOAE_new_traffic_counts_2016.01-08_v01.pdf`), read stations 32 and 33 with their own eyes (4,954; 5,889; 2,137; the months; which stretch each station counts), save the file with its checksum. Until then the one number that multiplies every Evros euro is "as transcribed by an assistant".
2. Decide, both developers: may the stretch Soufli - Didymoteicho be priced at all under decision 024 ("the two ends of a corridor come from the count's own source, never from us")? If yes, the page says in sight that the count is borrowed. That sentence is on the page now.
3. Find a dated source on whether road 51 was in fact closed between Soufli and Didymoteicho on 24 to 27 Feb 2026 (a closure notice). None is in `records.json`.
4. Save the EU handbook's tables 87 and 94 and the Gabrovo - Shipka report's table 7.4, or their pages, with checksums; either open the paper named for 0.3 m or drop its name.

## 8. Where each input comes from

| Input | Value | Source as the files name it | Label | Opened by |
|---|---|---|---|---|
| Traffic, Didymoteicho - Thourio | 4,954 a day (December 2015); up to 5,889 | Egnatia Odos SA, monthly mean daily traffic at the new counting stations, 2016, station 33 | Observed (a first analysis, in the operator's words) | Ivan's side; not in the project; licence "to verify" |
| Traffic, Soufli - Didymoteicho | "at most 4,954" | The same count, placed on the neighbouring stretch | Derived in the folder; Assumed by decision 024 | - |
| Value of time | 7.8 EUR per person-hour (4.1 to 11.4) | EU handbook on the external costs of transport (2019), table 87, Greece, 2016 prices; the middle is our convention | Assumed | Ivan's side, "opened twice"; no copy |
| Cost per kilometre | 0.155 EUR (0.129 to 0.155) | Gabrovo - Shipka transport report (2012), table 7.4: a Bulgarian figure used for Greece | Assumed | Ivan's side; no copy |
| People per car | 1.7 | The same handbook, table 94, the EU average, applied to every counted vehicle | Assumed | Ivan's side |
| Speed on a slow section | 20 km/h | `docs/SPEC.md`, requirement P3 | Assumed | - |
| Depth that closes a road | 0.3 m | Requirement P3; a paper of 2017 "found through a search summary, not opened" | Assumed | nobody |
| Water seen | metres per road piece | Copernicus EMSR868, four products; raw files on this computer, checksums equal | Derived from Observed | Dimitar's side |
| Water depth, modelled water | metres per road piece | The service's flood model in the same packages | Modelled | Dimitar's side |
| Roads, speeds | 8,847 pieces; 7,239 of them with an assumed speed | OpenStreetMap, downloaded 28 Nov 2026 | Observed (the roads), Assumed (most speeds) | Dimitar's side |
| People of places | 72 places | 34 by OpenStreetMap tag, 38 from the population grid GHS-POP R2023A | Observed and Modelled; they overlap by 21 % | Dimitar's side |
| Output per person per day | 34.53 EUR | Eurostat, region EL511, 2023: 1,825.03 million EUR / 144.79 thousand people / 365 | Derived; both figures provisional | Ivan's side; recomputed |

## 9. Not checked

- The content of the outside documents (no network was used and no copy is in the project).
- The metres of `flood.json` piece by piece against the raw map layers (only their sums by road type).
- Which of the service's two depth sources is right on 24 and 27 Feb.
- The page as a person sees it when it is opened from disk.
- Whether a fresh results file of 20,105,569 bytes is over the limit of requirement X6: it is over 20 million bytes and under 20 x 1,024 x 1,024 (19.17 by that count); the specification does not say which is meant. On this computer the fresh file also has longer line ends than the committed one (19,481,558 bytes without them).
