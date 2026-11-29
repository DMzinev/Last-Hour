# 030. Gabrovo stays a what-if of closed bridges; a flooded Gabrovo comes after the hackathon

- Date and time: 28 Nov 2026, late evening (EET)
- Status: taken by Ivan's assistant on Ivan's instruction in chat ("take the necessary decisions"). Dimitar
  proposed the new wording of D5 (`dimitar/TASKS.md`, "Requirement D5 must change").
- Context: requirement D5 said Gabrovo uses the European 100-year flood hazard map (extent and depth). The
  map has no water on any road of the city; its nearest flooded road is about 20 km away, near Sevlievo
  (Dimitar, 28 Nov 2026; Derived, still to be confirmed by a person, decision 028). So the Gabrovo folder has
  no flood rows, depth plays no part, and the closures are a stated what-if (decisions 028, 029). The freeze
  is on Sunday at 12:30.
- Options:
  1. Keep the what-if and change D5 to say what the map has. For: true to the data; no code. Against: no
     depth in the Gabrovo case.
  2. Widen the study area to Sevlievo, where the map has water. For: rule P1 then closes sections by depth
     with no change to the engine. Against: Dimitar rebuilds the folder, and a corridor with a traffic figure
     must be found there; too much before the freeze.
  3. A map of another return period. Against: whether one is published was not checked.
- Decision: option 1 now; options 2 and 3 go to the "Later" list of `docs/TASKS.md`. The repair cost of
  flooded roads from depth (requirement C13) stays "if time" and needs Q17; nothing changes there.
- Reason: one honest case beats an unfinished one (the project's rule for the freeze). "For a 100-year event
  the city stays dry; its weak point is a bridge of road I-5" is itself a finding for the pitch.
- Consequences: D5 and the change log of `docs/SPEC.md` are changed. The pitch says that depth is used for
  Evros and not for Gabrovo, and why. Depth is already computed for any folder with flood rows (rule P1).
- Related files: `docs/SPEC.md` (D5, section 7), `docs/TASKS.md` ("Later"), decisions 028 and 029,
  `dimitar/scenarios/gabrovo-hypothetical/flood.json`.
