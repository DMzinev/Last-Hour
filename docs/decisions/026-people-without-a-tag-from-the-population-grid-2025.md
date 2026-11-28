# 026. People of a place without a population tag: the European population grid, its estimate for 2025

- Date and time: 28 Nov 2026, 18:15 EET (written down at 18:50)
- Status: accepted by Dimitar in chat on 28 Nov 2026: asked whether to download the grid and which of its years to
  take, he chose "Yes, the estimate for 2025". **Ivan has not seen this record.** Its wording is the assistant's.
- Context:
  - Decision 024 (no made-up data) and task T2c of `docs/TASKS.md`: a place with no population tag in
    OpenStreetMap takes the number of the European population grid, or stays empty until the grid is in. No
    default by type of place.
  - 38 of the 72 places of the Evros folder have no usable population tag.
  - The grid is GHS-POP, release R2023A, of the Global Human Settlement Layer (European Commission, Joint Research
    Centre): cells of 100 m, estimates every five years. Its own document calls them residential population
    estimates derived from census data, so a number from it is Modelled.
- Options:
  1. The estimate for 2025 (tile R5_C21, 19.7 MB). For: the year nearest to the flood of February 2026. Against:
     it lies after the last census, so it is the maker's estimate forward in time.
  2. The estimate for 2020 (19.3 MB). For: nearer to the census the grid rests on. Against: six years before the
     flood.
  3. No download now: the 38 places stay unknown. For: nothing modelled enters. Against: "people cut off" cannot
     be counted on a date that cuts one of them off.
- Decision: option 1.
  - The tile `GHS_POP_E2025_GLOBE_R2023A_54009_100_V1_0_R5_C21.zip` was downloaded on 28 Nov 2026 at 18:16 and is
    kept in `dimitar/data/raw/ghsl/`, outside the repository. Its address, licence and checksum are in
    `sources.json` of the folder.
  - Each cell inside the study area goes to the place nearest to its middle. A place without a tag takes the
    people of its cells, labelled Modelled. A place with a tag keeps the tag (the wording of task T2c). A place
    whose cells hold nobody stays unknown.
- Reason: Dimitar chose the option that the assistant had marked as recommended, for the reason given there: the
  year nearest to the flood. He gave no further reason (to be completed).
- Consequences:
  - Easier: all 72 Evros places have a number (34 by tag, 49,979 people; 38 by the grid, 15,126 people); the
    engine no longer meets an unknown number of people there.
  - Harder: the two kinds of number overlap at the edge of towns, so the total of the places (65,105) is above
    the grid's own total for the area (53,928); one hamlet takes 4,436 people. Whether every place should take the
    grid, with the tag kept only as a comparison (the other reading of requirement D6), is open for both
    developers (`docs/reviews/2026-11-28-audit-of-1726-checked-and-risks.md`, risk 13).
  - The folder can be rebuilt only on a computer that has the tile. Without it the build does not stop: it leaves
    the 38 places unknown. Dimitar, in chat on 28 Nov 2026: a second copy of the raw files is not needed, and the
    build stays as it is.
  - To check: the Tsarevo folder has one place without a tag and no tile yet (R4_C21, 35.1 MB, not downloaded).
- Related files: `dimitar/data/people.py`, `dimitar/data/recipes/evros-2026.json` (block `places.grid`),
  `dimitar/data/recipes/evros-2026.agreement.json`, `dimitar/scenarios/evros-2026/places.json`, `docs/stack.md`,
  `docs/decisions/024-no-made-up-data.md`.
