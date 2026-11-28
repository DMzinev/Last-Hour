# Plan for slice D1: the Evros 2026 data (tasks T2a and T2b)

- Date and time: 28 Nov 2026, 14:37 EET
- Status: **in execution since 28 Nov 2026, 15:18.** Written with `/hk-plan` by Dimitar's assistant. Dimitar said in chat at 15:17 to continue with the plan; the word "одобрявам" was not used. **It holds no code.**
- Branch: Dimitar's work goes to the branch `build-dimitar` (made from `build` on 28 Nov 2026, 15:18, at Dimitar's request) and is merged into `build` when a task is done and checked.
- Three corrections from the plan review (`/hk-review-plan`, in chat, 14:37), applied here as the steps are reached: (1) step 2 is done as two commits, roads first, then places; (2) the extra field of `flood.json` (section 5, choice 2) is asked of Ivan before step 3; (3) raw downloads live in `dimitar/data/raw/`, which the repository's ignore file already keeps out (archives, pictures and the folder `cache`).
- Slice: D1 of `docs/SPEC.md`, section 8.4. Size M: every number downstream rests on these data.
- Serves: requirements D1-D3, D6-D8, and what Ivan's task T4 needs first.
- Owner: Dimitar. Everything is written inside `dimitar/`.

## 1. Understanding

**Goal in one sentence:** write the scenario folder `dimitar/scenarios/evros-2026/` in the form of agreement A, so that Ivan's engine can read the Evros flood of 19 Feb 2026 (then 24, 26 and 27 Feb) without asking anything.

- The data work only **measures**: where the roads are, how many metres of each lie under water and how deep, how many people live where, what traffic was counted. It does not decide which road is closed: that is the engine's rule (`docs/SPEC.md`, section 4.3).
- The same code must be able to prepare another scenario. What is special to Evros (the area, the dates, the map packages, the counts, the options) goes into one small recipe file, not into the code (requirement D1).

## 2. Questions asked once, with the answers

Asked in chat on 28 Nov 2026, 14:30; answered by Dimitar.

| # | Question | Answer |
|---|---|---|
| 1 | The study area ends just north of Soufli, where one of the two counting stations stands. Extend it south? | **Yes, to Soufli.** About 10 km further south. It needs a new download of roads and places from OpenStreetMap (a few megabytes) |
| 2 | Where does the number of people come from? | **Try the European population grid for 20 minutes.** The assistant first checks the size of the file and asks before downloading. If it is not done in 20 minutes: OpenStreetMap, and this is written down |
| 3 | May the new data code build on the data step of today's first demo? | **Yes, on the parts that were checked today** (roads laid over the water agreed with the map service's own figures). They are moved into `dimitar/data/` and reworked to the agreement |

## 3. What was checked today, and what was not

A plan may not rest on a guess (`docs/SPEC.md`, section 8.2, step 3).

**Checked on 28 Nov 2026** (in the first demo, `experiments/first-demo/`, local):

- The four map packages of the Copernicus emergency service for Orestiada (19, 24, 26 and 27 Feb 2026) are on disk. Each holds the water the satellite saw, the water its model added, a depth picture, and the outline of the satellite image.
- OpenStreetMap roads can be cut at junctions and at the ends of bridges with one setting of the road library: 7,910 pieces and 116 bridges in the old area, in 15 seconds.
- **Our flooded kilometres agree with the service's figures when seen and modelled water are counted together:** main road 1.59 km against 1.6; secondary 0.52 against 0.5; local 4.86 against 4.6 (19 Feb). The other three dates agree within 0.5 km.
- A depth pixel is about 30 m wide and spills over the edge of the water. Depth must be counted only inside the water outline.
- OpenStreetMap gives a number of people for 29 of the 68 places.

**Seen today and not explained:**

- On 24 and 27 Feb many depth values are exactly 0.15 m. A real depth, or a filler value of the service? (step 6)
- On 26 Feb the satellite shows no water on the main road, while the model does. The image may not cover the road. (step 6)

**Not checked yet:**

- The download for the wider area; whether Soufli and its bypass are then inside.
- The size, the terms and the form of the European population grid.
- Where exactly the two counting stations stand on road 51.
- The monthly figures of both stations for May to August 2016, which decision 018 names for the ratio. Our documents hold only the February figure of station 32 (2,137) and the range of station 33 (4,954 to 5,889).

## 4. Steps

Each step ends with tests that pass and one commit. The command that shows a step is done is always:
`python -I -X utf8 -m pytest dimitar/tests -q`

| # | Step | Files written | Reads | Writes | True afterwards | Minutes | Priority |
|---|---|---|---|---|---|---|---|
| 1 | The check of a scenario folder. **Done 15:19** | `dimitar/data/check_folder.py`, `dimitar/tests/test_check_folder.py` (no shared helper file was needed) | A scenario folder | A list of problems in plain words | The worked example in `contracts/` passes the check; fourteen spoiled copies of it each give the right complaint | 15 | P1 |
| 2 | Roads and places | `dimitar/data/recipes/evros-2026.json`, `dimitar/data/roads.py`, `dimitar/data/people.py`, `dimitar/data/build_scenario.py`, tests | The recipe; OpenStreetMap | `network.json`, `places.json` | The area reaches Soufli. Each bridge is its own piece. Every place sits on a junction. Places without a number of people have a labelled assumed one, never zero | 25 | P1 |
| 3 | The water of 19 Feb | `dimitar/data/water.py`, tests | The map package of 19 Feb; `network.json` | `flood.json` (rows of 19 Feb), the water outlines for `map.json` | The flooded kilometres are compared with the service's figures and the difference is written down | 20 | P1 |
| 4 | The rest of the folder | The recipe; `build_scenario.py` | Steps 2 and 3 | `scenario.json`, `counts.json`, `options.json`, `records.json`, `map.json` | The folder passes the check of step 1. The two counts name pieces of road 51. The three options name their pieces. **The folder is handed to Ivan with the note on the difference (requirement D3)** | 20 | P1 |
| 5 | People from the European population grid | `dimitar/data/people.py`, tests | The grid file for the area | `places.json` again | People per place come from the grid, labelled Modelled; the total inside the mapped area is compared with the service's own estimate (46,000). **Time box: 20 minutes; download only after Dimitar's yes** | 20 | P2 |
| 6 | The other dates (task T2b) | The recipe; tests | The packages of 24, 26 and 27 Feb | `flood.json` and `map.json` with all dates | The bypass street is dry in seen water on 24 Feb. A piece outside the satellite image has "unknown" for seen water, not zero. The 0.15 m question has an answer or a written "to verify" | 20 for 24 Feb; 20 for the rest | P1 for 24 Feb; P2 for 26 and 27 Feb |
| 7 | The one review of the slice | `docs/reviews/2026-11-28-dimitar-evros-data.md` | Everything above | One page | A new session runs the checks of section 6 and all tests; Dimitar looks at roads, bridges and water on a map | 15 | P1 |

Sum: 155 minutes. The task board gives T2a 80 and T2b 40, together 120. The plan is 35 minutes over; section 7 says what is cut.

### The tests, by name, and what each proves

| Test | Proves |
|---|---|
| `test_the_worked_example_passes_the_check` | The check accepts a folder that is known to be right |
| `test_each_spoiled_folder_gets_its_complaint` | A missing file, an unknown piece, a place off the network, more water than road, a record with position fields, a zero where "unknown" belongs: each is found |
| `test_a_bridge_becomes_its_own_piece` | A long road with a bridge in it is not one piece (on a hand-made road of three parts) |
| `test_pieces_have_length_speed_and_two_junctions` | No piece without a length, a speed or an end |
| `test_metres_under_water_on_a_hand_made_case` | A 100 m road through a 40 m wide square of water gives 40 m |
| `test_depth_counts_only_inside_the_water_outline` | A deep pixel that spills over the edge adds nothing |
| `test_no_depth_gives_unknown_not_zero` | Requirement D8 |
| `test_a_place_without_a_number_is_labelled_assumed` | No silent default |
| `test_flooded_km_against_the_service_figures` | Requirement D3: main road, secondary and local kilometres of 19 Feb each within 0.5 km of 1.6 / 0.5 / 4.6 (needs the real folder; skipped where it is absent) |
| `test_people_against_the_service_estimate` | Requirement D6: the people inside the mapped area against 46,000; the difference is printed (needs the real folder) |
| `test_both_counts_stand_on_road_51` | Requirement D7 |
| `test_the_evros_folder_passes_the_check` | The folder is in the agreed form |

## 5. Choices of this plan that Ivan must see

These are not in the specification. Each is a proposal until Ivan says yes in task T1c or after it.

| # | Choice | Why |
|---|---|---|
| 1 | **One piece of road is one section.** A bridge is a section of its own | Today's test: a 1.6 km stretch of the main road with 1.2 km under deep water became "unclear" as a whole, only because a bridge lay somewhere on it |
| 2 | `flood.json` gives metres in seen water and metres in any water (seen or modelled) as two numbers, and `evidence` says which kind the piece mostly lies in | Rule P1 treats water that only the model shows differently; one number cannot carry that. **This adds one field to agreement A** |
| 3 | `map.json` holds the lines of the main road types and of every piece that touches water on any date, not of all 8,000 pieces | The page stays light, and the file stays small (requirement X6) |
| 4 | `records.json` is empty for Evros at first | The engine computes an unclear section both ways by itself; a simulated report is added only when the page needs one |
| 5 | The options are written by road: "keep the bypass street passable" sets the pieces of Agias Paraskevis street to open; "reopen the main road" sets the flooded pieces of road 51, its bridge included, to open; "wait" sets nothing | Requirement O1 |
| 6 | The place of each counting station is the piece of road 51 nearest to the described spot (the Soufli bypass; between Didymoteicho and Thourio), labelled Derived, "to verify" | The source gives no coordinates that we have read |

## 6. Checks for the whole slice

1. `python -I -X utf8 -m pytest dimitar/tests -q` passes, and nothing is skipped on this machine.
2. `python -I -X utf8 dimitar/data/check_folder.py dimitar/scenarios/evros-2026` prints no error.
3. The flooded kilometres of 19 Feb are within 0.5 km of the service's figures, and the difference and its cause are in the review file.
4. Both counting stations are inside the area, on road 51.
5. No file in `dimitar/scenarios/evros-2026/` is over 5 MB; no raw download is in the folder.
6. Every number in the folder has a label and a source; a search finds no zero that stands for "unknown".
7. Dimitar has looked at one picture of roads, bridges and water around Didymoteicho.

## 7. Priority, and what is cut if we fall behind

- **P1 (no demo without it):** steps 1-4, 24 Feb of step 6, step 7.
- **P2:** step 5 (the population grid), 26 and 27 Feb.
- If 30 % behind: cut step 5 first (OpenStreetMap numbers stay, labelled), then 26 and 27 Feb. Never cut: 19 Feb, the comparison with the service's figures, the labels.

## 8. Out of scope

- Deciding which road is closed; any cost; any option's result. That is the engine.
- The page, and the tool that packs data for it (slice D2).
- Tsarevo and Gabrovo (slice D3).
- The second mapped area of the Evros flood (Feres). Our own flood maps. Trips given directly (`trips.json` is for the worked example only).

## 9. Open questions

| # | Question | Who | Blocks |
|---|---|---|---|
| 1 | Does Ivan agree with the six choices of section 5, above all with one more field in `flood.json`? | Ivan | Step 3 |
| 2 | Which monthly figures of the two stations go into `counts.json`? The table for May to August 2016 is not in our documents | Ivan, who opened the source; or the assistant opens it | Step 4 (the folder can be handed over with February only, marked) |
| 3 | May the assistant download the population grid for the area, once its size is known? | Dimitar | Step 5 |
| 4 | Rows for `docs/stack.md` before first use: the road library (OSMnx), the map-shape libraries (geopandas, shapely, pyproj, pyogrio), the picture library for the depth (rasterio), numpy, and the test tool (pytest). Each needs Dimitar's "да" | Dimitar | Step 2 |

## 10. Risk (`/hk-risk`)

Scores: 1 low, 3 high.

| Step | Unknowns | Dependencies | Size | Cost of failure | Sum |
|---|---|---|---|---|---|
| 1 The folder check | 1 | 1 | 1 | 1 | 4 |
| 2 Roads and places | 2 | 2 | 2 | 3 | 9 |
| 3 The water of 19 Feb | 1 | 1 | 2 | 3 | 7 |
| 4 The rest of the folder | 3 | 3 | 2 | 2 | 10 |
| 5 The population grid | 3 | 3 | 2 | 1 | 9 |
| 6 The other dates | 2 | 1 | 2 | 2 | 7 |
| 7 The review | 1 | 2 | 1 | 2 | 6 |

- **Total:** 52 of 84. Planned work: 155 minutes.
- **Share of the remaining time:** not computed. The remaining hours were not stated (question Q9 of the specification is still open). Against the task board's own boxes the slice takes 120 of Dimitar's 475 minutes, about a quarter.
- **No step is above 50 % of the time or above 60 minutes.** Steps 4 and 5 have three unknowns each.

| Risk | Early sign | Fallback |
|---|---|---|
| Step 4 waits for Ivan: the extra field of `flood.json`, the monthly counts, the station places | No answer when step 3 is done | Hand the folder over with what is known, each gap marked "to verify"; Ivan's task T3 needs only the worked example |
| The wider area changes the checked numbers, or the download is slow | Step 2 runs over 10 minutes; the flooded kilometres no longer agree | The flooded kilometres are counted inside the service's mapped area only, as today; if the download fails, the old area with one count, written down |
| The population grid eats the time | No usable number after 20 minutes | Stop. OpenStreetMap numbers stay, labelled Observed and Assumed |
