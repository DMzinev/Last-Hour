# 037. Gabrovo: a what-if flood from a river rise of 1, 2 and 3 m (the second what-if, after the published map)

- Date and time: 29 Nov 2026, morning (EET); corrected the same day after the published map was found
  (decision 039) and after the engine got its elevation path (decision 040)
- Status: asked for by Ivan in chat ("we need the depth of water so that if it floods we can estimate the
  indirect cost, as a what-if"). Ivan approved the download of the Copernicus DEM GLO-30 tiles (five tiles in
  the end, kept outside the repository) and chose the premise: a ladder of three river rises, +1 m, +2 m and
  +3 m. Then: "The engine needs to use it" (decision 040). Ivan chose the order "Both, published map first":
  this ladder is the **second** what-if of the Gabrovo folder, after the 10-, 100- and 500-year floods of the
  published Copernicus map (decision 039). The Gabrovo folder is **not installed yet** in
  `dimitar/scenarios/`. **Dimitar has not seen this record.**
- Context: decision 030 kept Gabrovo a what-if of closed bridges with no flood rows, on the premise that the
  European 100-year map has no water on any road of the city. That premise is true of the older map only
  (decision 039 says what no longer holds). Whatever the published map shows, it gives a modelled flood of a
  stated yearly probability; Ivan also wants to ask "what if the river stands R metres higher", and to change
  R. This decision keeps the what-if date of closed bridges as it was and adds the dates of a river rise.
- Options:
  1. Wait for a published map. Done: it was found (decision 039) and is used first. It does not answer the
     question with a rise R of the user's choice.
  2. An assumed depth on chosen roads with no method. Against: an invented value (decision 024).
  3. This model: a river rise over open ground heights, with a method anyone can run again. For: real, open
     inputs; the limits can be stated. Against: a what-if, not an event; coarse (below).
- Decision: option 3, **computed by the engine from `elevation.json`** (requirement P4, decision 040), not
  written as rows into `flood.json`. The data build writes `elevation.json` with
  `dimitar/data/elevation_file.py`; the dates of the ladder carry `what_if: {river_rise_m: 1 | 2 | 3, ...}` in
  `scenario.json`. The first version of this decision (rows of three dates made by `dimitar/data/river_rise.py`)
  stays in the repository as the first version of the same model; it is not the path the engine uses.
  The method (stated by the team on 29 Nov 2026):
  1. River cells: the cells of the Copernicus DEM GLO-30 (1 arc-second) in the window that hold a point of the
     Yantra line of OpenStreetMap (`map.json`, "rivers") walked every 10 m. Only the Yantra rises; its
     tributaries are not in the file and are not modelled.
  2. A river cell's level: the lowest height of its 3 x 3 cells.
  3. Every cell's height above the river: its height minus the level of the nearest river cell (straight
     line). No flow routing.
  4. Depth at a rise R: R minus that height where above 0; otherwise dry.
  5. Only water joined to a wet river cell through wet cells (8 neighbours) is kept. In `elevation.json` this is
     stored as the smallest rise at which a step is reached ("reached at").
  6. Road pieces walked every 5 m; the engine adds up the metres under water and the deep metres (0.3 m or
     more) per section.
  The window is the box of all road pieces widened by 0.01 degrees. It reaches north of 43 N, so the build
  reads two tiles, N42 E025 and N43 E025, stacked; the first statement of the method named one tile. A road
  piece the tiles do not cover is unknown, not dry.
  In the folder the rows are labelled Modelled, evidence "modelled", and a bridge piece in the water has
  `bridge_over_water` true, as in the Evros folder; rule P1 then reads it as unclear, because the surface model
  cannot tell a bridge deck from the water under it.
- Two versions of the method were written apart and compared (SUBAGENT reconcile, 29 Nov): the per-piece
  results are identical at every rise. Pieces with water, metres under water, of which 0.3 m deep or more:
  +1 m: 72, 2,211.4 m, 1,703.5 m; +2 m: 147, 5,687.2 m, 4,645.9 m; +3 m: 226, 11,665.5 m, 9,652.4 m. At +1 m all
  the flooded road metres lie within one cell of the drawn river; at +3 m, 81 % still do. 271 of 1,783 river
  cells have a level higher than the cell 300 m upstream, by up to 10.8 m (that is the surface model's noise).
  These figures come from the data-side tool; the engine's own figures for the dates are (to be completed)
  once the folder is installed.
- What its checks on real events showed (decision 040; model against model, not a validation): on Evros the
  elevation method found about half the deep road metres that the Copernicus rapid-mapping product gives, so it
  does not fill any missing depth there. On Tsarevo a rise of 2 m floods the three recorded closures, and also
  157 road pieces that no record names: consistent with the records, not a validation.
- Reason: Ivan's question is the indirect cost if the Yantra floods. Of the options only this one gives a
  depth on the roads from open data without inventing it, with a rise the user can change.
- Consequences (what a presenter must say out loud):
  - It is a what-if of the river standing R metres above its usual surface, not a forecast and not a return
    period. 30 m cells with a vertical error of a few metres (the publisher states an absolute accuracy under
    4 m at 90 %: to verify against the DEM documentation), so a rise of 1 m is inside the noise of the ground
    heights; the picture shows which low stretches go under first, not the depth at one bridge. Buildings and
    trees stand in the surface as high ground; a bridge deck is not told from the water under it; tributaries,
    sewers, levees and walls are not in it. It is **not validated**.
  - It does not contradict the published map (decision 039): the map is a modelled event of a stated
    probability; a rise of R m has no probability attached. The two are shown as two separate groups of dates.
  - Every bridge piece the water reaches is unclear, and an unclear section is counted as closed in the lead
    figure. The figures of the rise dates are (to be completed) after the folder is installed.
  - The options apply to every date, so the existing options are costed on the rise dates too. "Every bridge
    open" is renamed "No bridge closed by an option" (on a rise date it is the "wait" of Evros). No measure,
    duration or cost was added.
  - The repair-cost ceiling of decision 036 is computed for the rise dates too.
  - Tests that pin the folder as it was must change when it is installed: `dimitar/tests/test_gabrovo_folder.py`
    (no flood rows, one date) and the checksums of `dimitar/tests/test_map_extras.py`.
  - Licence: the Copernicus DEM attribution line and the address of the download are to verify (row in
    `docs/stack.md`). The tiles are kept outside the repository.
- Related files: `ivan/engine/elevation.py`, `dimitar/data/elevation_file.py`, `dimitar/data/river_rise.py`
  (first version), `dimitar/tests/test_river_rise.py`, `dimitar/tests/test_elevation_file.py`,
  `dimitar/scenarios/gabrovo-hypothetical/` (`elevation.json`, `scenario.json`, `options.json`, `map.json`,
  `sources.json`, once installed), `ivan/engine/status.py` (rule P1), `docs/SPEC.md` (P4). Commits: 63759f1,
  42dfdc7. Decisions 024, 030, 036, 039, 040.
