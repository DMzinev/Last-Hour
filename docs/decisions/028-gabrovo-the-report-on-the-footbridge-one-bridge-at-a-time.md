# 028. Gabrovo: the measured report stands on the footbridge; the what-if closes one bridge at a time

- Date and time: 28 Nov 2026, 19:13 EET (written down at 19:32)
- Status: accepted by Dimitar in chat on 28 Nov 2026, as his answers to four questions of the assistant.
  **Ivan has not seen this record,** and point 1 goes against question Q5 of `docs/SPEC.md`. Its wording is the
  assistant's.
- Context:
  - Ivan's message of the evening (`docs/TASKS.md`) puts task T6c first: the Gabrovo folder with the measured
    Galileo report, the only place where Galileo enters a result (requirement X7, Must). He left two things to
    the team: the section of the report, and its status.
  - The one measured position (28 Nov 2026, 14:07:01, error 3.6 m, 5 Galileo satellites) was taken on "Къдравият
    мост", a bridge for people on foot. The engine takes a report only on a section of the network, and question
    Q5 of the specification says that a footbridge is not a section. The nearest road bridge is 277 m away.
  - No flood map puts water on the roads of the city, so whatever closes in this scenario is a stated what-if.
- Options:
  1. The section of the report: (a) a second measurement on a road bridge (about 420 m away); for: no rule is
     bent; against: someone must go and measure again. (b) Keep the report off the network; for: nothing is
     bent; against: requirement X7 stays unmet. (c) Use the footbridge as if it were a road bridge; for: the
     measurement that exists is used; against: it is not a road for cars.
  2. What the scenario compares: one bridge closed at a time, for six road bridges of the centre; only the
     bridge of the report, open against closed; or no comparison.
  3. The status of the report: open (what the person saw), no status, or closed (as a part of the what-if).
  4. People of places without a population tag: download the grid tile R4_C21 (35.1 MB), or leave them unknown.
- Decision:
  1. **Option (c), in Dimitar's words: "use the footbridge as if it were a road bridge".** As built: the
     footbridge is in `network.json` as one section of its own with its true type (`pedestrian`), **joined to no
     road**, so that the report has a section and no car is routed over it. It changes no route and no cost. The
     notes of the folder say what it is. Joining it to the streets was not done: it would give cars a crossing
     that does not exist and change the cost of closing the bridges next to it.
  2. **One bridge at a time:** seven options, "every bridge open" and one for each of Otets Paisiy, Dr Nikola
     Vasiliadi, Yuriy Venelin, Skobelevska, Aprilovska and Sazaklyatie. Each step is costed for one day, the
     unit of the comparison.
  3. **Status open:** the bridge was passable when the person stood on it.
  4. **Download the tile.** Done at 19:16; the file is kept outside the repository.
- Reason: Dimitar chose each answer in the chat; for points 2, 3 and 4 he took the option marked as recommended.
  He gave no further reason (to be completed).
- Consequences:
  - Easier: requirement X7 has a results file to point to. With trial settings the engine accepts the report
    ("Position error 3.6 m is below half the 278 m to the nearest other candidate crossing") and the section
    reads `confirmed_open`.
  - Harder: the report says nothing about a road. A juror who asks "which road did you check?" gets "a
    footbridge". A second measurement on a road bridge would remove the question.
  - The comparison is empty for now: with the engine all seven options cost 0 and share rank 1, because the one
    corridor with a traffic figure (road I-5, Gabrovo - Shipka) crosses none of the six bridges.
  - To check: Ivan's yes or no to the footbridge as a section; whether the study names the two ends of the
    stretch "road I-5 north of Gabrovo"; a settings file for Bulgaria.
- Related files: `dimitar/data/recipes/gabrovo-hypothetical.json`, `gabrovo-hypothetical.agreement.json`,
  `gabrovo-measurement.json`, `dimitar/scenarios/gabrovo-hypothetical/`, `dimitar/data/roads.py`,
  `dimitar/tests/test_gabrovo_folder.py`, `docs/experiments/2026-11-28-galileo-report-yantra-bridge.md`,
  `docs/decisions/026-people-without-a-tag-from-the-population-grid-2025.md`.
