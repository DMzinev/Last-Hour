# 040. The engine computes the water of a what-if river rise from an elevation file (P4)

- Date and time: 29 Nov 2026, about 09:15 (EET), commit 63759f1
- Status: taken by Ivan. Quoted: "The engine needs to use it" (after he approved the download of the Copernicus
  DEM GLO-30 tiles and chose the premise "A ladder: +1, +2, +3 m"). The wording of the requirement and the
  choices below were made by a subagent and checked by tests; **Ivan has not read them. Dimitar has not seen
  them.** No scenario folder has an `elevation.json` yet, so no committed result uses this path.
- Context: decision 037 (first version) put the river-rise water into `flood.json` rows built outside the
  engine (`dimitar/data/river_rise.py`). Ivan asked for the engine itself to compute it from the heights, so
  that a person can change the rise and the engine recomputes the water.
- Options:
  1. Rows in `flood.json` for each rise (the first version of 037). For: no engine change. Against: the rise is
     fixed in the data; the engine cannot recompute it.
  2. **The engine reads `elevation.json` and the rise R stated in a date's `what_if` block** (Ivan's word).
     For: the water of any date is computed by the engine from open heights; rule P1 and everything after it
     stay unchanged. Against: a new input file and a new requirement.
- Decision: option 2, requirement P4 (`docs/SPEC.md` section 3.2; the file and the `what_if` block in 4.3).
  - `ivan/engine/elevation.py` (standard library only) turns, per road piece, a list of 5 m steps
    `[length_m, height_above_river_m, reached_at_rise_m]` and R into flood rows with the same fields as
    `flood.json`: `under_water_m`, `deep_m`, `depth_known_m`, evidence "modelled", `bridge_over_water`. A step
    is under water when it is reached at a rise below R; its depth is R minus its height above the river.
    `read_folder` adds the rows to the folder's flood rows, so rule P1, the states, the costs, the options and
    "check first" see them with no change.
  - Labels: on a what-if date the totals take the weakest input, with the premise (Assumed) and
    `elevation.json` (Modelled) among them. The source text says "the water of this date is a river rise of R m
    computed from elevation.json (Modelled); the rise is a premise (Assumed): <premise>".
  - Refused with the usual "The scenario folder does not fit together:" message: a rise with no
    `elevation.json`; a rise that is not a number, not above 0, or above `max_rise_m`; a date with both flood
    rows and a rise; a malformed step.
  - `contract_version` was not raised: `what_if` arrives as a field of a date, copied like the other date
    fields. Results without `elevation.json` are byte-identical to before (checked on four folders by the
    subagent; the last two small edits were not run again on all four, the report says so).
  - The page shows a date with the block as "What-if", with the sentence "the river stands R m above its usual
    level. Not a forecast, and not a flood that happened" (page lane of the same day; its files are not yet
    committed at the time of writing).
- What the checks on real events showed (a subagent, 29 Nov; model against model, scripts in a scratch folder,
  not in the repository):
  - **Evros (the elevation method against the published depth of the Copernicus rapid-mapping product, EMSR868
    "Estimated Flood Depth", itself modelled).** On the dates where the product gives the depth in full the
    method finds about half the deep road metres: 4,011 m against 8,482 m on 19 Feb (59 rows) and 3,167 m
    against 6,239 m on 26 Feb (50 rows). On cells it agrees on "0.3 m or more" for 64.4 to 67.5 % of the
    cells; guessing from the same proportions would agree about 52 %. In the product's deepest classes (2 to
    4 m and above 4 m) the method's median depth is 0 (the elevation model has no river bed under its water).
    On road 51 the method finds 20 m of deep water where the product has 620 m. **Consequence: the missing
    depth of Evros is NOT filled from the elevation model.** Where the product gives no depth, the metres stay
    unknown and rule P1 counts them with the deep ones (decision 033). Filling would have moved 9 sections
    from closed to slow (3 on 24 Feb, 6 on 27 Feb), most within 5 to 18.5 m of the 20 m line.
  - **Tsarevo (September 2023).** A rise of 2 m floods all three closures the folder could place, 0.3 m deep or
    more, and also 157 road pieces that no record names (18.3 km of road deep) and 22 of the 32 bridge pieces.
    The three recorded bridges come 4th, 16th and 22nd of 32 by how early they flood: no better than chance.
    At 1 m: 1 of 3 recorded closures, 76 unrecorded pieces; at 3 m: 3 of 3, 213 unrecorded pieces. The records
    never say which roads stayed open, so a false alarm cannot be counted. The honest sentence is "consistent
    with the records; not a validation, not a confirmation".
- Reason: Ivan's question is the indirect cost if a river rises. A static water level from open heights is the
  one method that needs no invented depth. The checks say how far it can be trusted.
- Consequences (what a presenter must say out loud):
  - A what-if date is a river standing R metres above its usual level over a level-pool ("bathtub") surface:
    not a forecast, not a return period, not an event. It does not describe a flash flood of small streams in
    steep catchments (Tsarevo).
  - The Copernicus DEM is a surface model: trees, buildings, embankments and bridge decks stand in it as high
    ground; the publisher states an absolute vertical accuracy under 4 m at 90 % (from the subagent's memory,
    to verify against the DEM documentation). A rise of 1 m is inside that noise. The picture shows which low
    stretches go under first, not the depth at one bridge.
  - 1,907 of the 8,711 steps of the Tsarevo file have a negative height above the river, so their computed
    depth exceeds R. Whether the engine clips them is open: (to be completed).
  - A step of a piece the tiles do not cover is absent from `elevation.json`, which looks the same as "not
    reached" (Tsarevo: 5 pieces partly covered; tiles N41 E027 and N42 E028 missing). Unknown, not dry.
  - Every bridge the water reaches is `unclear`, and an unclear section is counted as closed in the lead
    figure (rule P1). Most closures of a what-if date are bridges for that reason.
  - The engine's tests use hand-written step lists and a toy copy of the worked example, never real DEM
    output. The run time and file size of a what-if date on Evros are not measured.
  - On real scenarios (kind `real`) a what-if date still reads as `unclear` where only the model shows water;
    so depth never decides a status there. A change of rule P1 for what-if dates was proposed by the subagent
    (about 3 lines) and **not made**: it waits for Ivan.
- Related files: `ivan/engine/elevation.py`, `ivan/engine/run.py`, `ivan/tests/test_engine_elevation.py`,
  `docs/SPEC.md` (P4, 4.3, 4.4), `contracts/README.md`, `dimitar/data/elevation_file.py` (writes
  `elevation.json`), `dimitar/tests/test_elevation_file.py`. Commits: 63759f1 (engine), 42dfdc7 (data tools),
  2059041 (type-checker findings in the same files). Decisions 033, 037, 039.
