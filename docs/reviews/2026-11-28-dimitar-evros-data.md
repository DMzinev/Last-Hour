# Review of slice D1: the Evros 2026 data

- Date and time: 28 Nov 2026, 16:36 EET.
- What was reviewed: steps 2, 3, 4 and 6 of `docs/plan/2026-11-28-dimitar-evros-data.md`: the data code in `dimitar/data/`, its tests in `dimitar/tests/`, and the folder `dimitar/scenarios/evros-2026/`.
- Who: three independent readers (AI assistants, each with its own angle: the engine's author as reader of the folder, the measurements against the raw map packages, the code and its tests), then one fixer and one verifier. Dimitar's assistant then repeated the checks below with its own script. No person has read the code yet.
- Grades as in `docs/SPEC.md`, section 8: A = wrong result or broken agreement, fix now; B = fix in this slice if cheap; C = note.

## 1. Result

| Check of the plan (section 6) | Result |
|---|---|
| 1. The tests pass, none skipped | **Passed.** 77 passed (`python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider`) |
| 2. The folder check prints no error | **Passed.** No error, three warnings (section 4 below) |
| 3. Flooded kilometres of 19 Feb within 0.5 km of the service's figures; the difference and its cause written here | **Passed.** Section 2 below |
| 4. Both counting stations inside the area, on road 51 | **Passed**, with the place of each station "to verify" by a person |
| 5. No file over 5 MB; no raw download in the folder | **Passed.** Eight `.json` files, 4.0 MB together; the largest is `network.json`, 2.7 MB |
| 6. Every number has a label and a source; no zero stands for "unknown" | **Passed**, with one caveat: section 4, point 1 |
| 7. Dimitar has looked at roads, bridges and water on a picture | **Needs a person.** Not done |

## 2. Requirement D3: our flooded kilometres against the service's, 19 Feb 2026

Ours: the sum of `under_water_m` of `flood.json` (seen and modelled water) by OpenStreetMap road type. The service's: the table "Consequences within the AOI" on the map sheet inside the product package of activation EMSR868, area Orestiada. Which OpenStreetMap types match which class of the service is our assumption.

| Road group | Ours, km | The service, km | Difference, km |
|---|---|---|---|
| Main road (type trunk; the service's "Highways") | 1.59 | 1.6 | -0.01 |
| Secondary road | 0.52 | 0.5 | +0.02 |
| Local road (types tertiary and residential) | 4.86 | 4.6 | +0.26 |

- Label: Modelled (the weakest input is the service's modelled water).
- **Cause of the +0.26 km (Derived, measured from the OpenStreetMap download):** one piece, `4225119297-8038502583-0` (4,323.9 m), joins a stretch tagged tertiary and a stretch tagged unclassified. A piece of several types carries the most important one, so its 0.34 km of flooded unclassified road is counted as local road. Counted by the type of each stretch, local roads have 4.52 km in water, 0.08 km below the service's 4.6. What is left is not explained: the service counts its own road data, we count OpenStreetMap.
- All flooded road lies inside the service's mapped area on all four dates, so the wider study area (extended south to Soufli) changes none of these figures.
- People inside the mapped area: ours 49,151 in 50 places (6,150 of them assumed defaults) against the service's about 46,000: +6.9 %.
- Requirement D3 asks that Ivan accepts the difference before task T4. Asked in `dimitar/TASKS.md`.

## 3. Findings and what was done

| Grade | Finding | Done |
|---|---|---|
| A | Both counts were marked `fit`, but they are figures of different months (February 2016 and December 2015), so their ratio is not the ratio of decision 018 | Station 32 is the only `fit`. Station 33 is `check_range` with its range 4,954 to 5,889 |
| A | Station 32 ("at the Soufli bypass") stood on a 119 m street in the middle of Soufli | It now stands on the nearest piece of road 51 of type trunk at least 100 m long (`1506375646-2416892860-0`, 1,475.8 m). A person must confirm the place |
| A | On 24 and 27 Feb `deep_m` came from a depth picture that contradicts the package's own areas of depth classes: the main road south of Didymoteicho read "not deep" on 24 Feb | The classes are now read too. A metre is deep when the picture or a class of 0.50 m or more says so. Which source is right is not established (section 4, point 2) |
| A | `deep_m` is a number although the depth of a part of the water is unknown | A new field `depth_known_m`; a warning in the folder check; one sentence asked from Ivan for rule P1 |
| B | The seen-water field was named `observed_m`; the operating order says `observed_water_m` | Renamed everywhere in the data code, the tests and the folder |
| B | 27 pairs of junctions are joined by two pieces, and 4 pieces are loops; a road graph keyed by two junctions would lose a road | Said in the notes of `scenario.json`, in a warning of the folder check and to Ivan |
| B | The cause of the +0.26 km was "not established" | Measured; section 2 above |
| B | Road types without any tagged speed got 61.5 km/h, so living streets were faster than residential streets | Such a type takes the assumed value of a similar type (recipe, `roads.speed_like`). Dimitar said yes in chat at 16:57; the label stays Assumed |
| B | A population tag such as "4258 (2021)" would be read as a wrong number | Only a plain whole number is read; anything else gets the labelled default |
| B | A map package whose seen water names no image outline would be read without a word | The build now stops with a clear message |
| B | The main town was picked as the largest place, assumed defaults included | The recipe names it (Orestiada) |

Grade C, noted and not acted on: the sampling step of 5 m against depth cells of about 27 m moves two minor road pieces across the 20 m limit; six deliberate breaks of the code were not caught by the hand-made tests; the 0.5 km tolerance is wide for the secondary roads; an option whose road is not found is written empty without a word; line endings differ between operating systems; a package named `_v2` needs a code change; 9 of 72 places have no English name in OpenStreetMap; 66 of the 218 seen-water areas of 24 Feb are identical to areas of 19 Feb (to verify).

## 4. Open, each needs a person

1. **Ivan: how rule P1 reads a row with depth known for a part of the water.** 19 rows on 24 Feb and 15 on 27 Feb have `deep_m` below 20 m and 20 m or more of water without a known depth; 3 and 9 of them are neither a bridge nor model-only water. Proposal: `under_water_m - depth_known_m >= 20` reads as "no depth is known".
2. **Which depth source is right on 24 and 27 Feb.** The picture and the classes disagree on 2.54 km and 1.12 km of road. On those dates the picture's smallest value is 0.15 m and it has no value for much of the model-only water. The service's documents were not read. In the package of 27 Feb the classes and the modelled water are those of 26 Feb.
3. **The place of both counting stations**, and the monthly figures of May to August 2016.
4. **On 26 Feb the main road has 2.51 km in modelled water and none in seen water**, although the image covers it. The reason is not known.
5. **People:** 38 of 72 places carry an assumed default (9,510 of 59,489 people). The European population grid is step S8 of the operating order.
6. **Nobody has looked at a picture** of roads, bridges and water (check 7).
7. The outline of the study area was built from a file that is not in the repository; the outline itself is in `dimitar/data/recipes/evros-2026.area.geojson`, and the build reads that.
