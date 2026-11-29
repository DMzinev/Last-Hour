# 029. Gabrovo: an option that closes the bridge of road I-5 on the priced corridor

- Date and time: 28 Nov 2026, evening (EET)
- Status: accepted by Ivan in chat on 28 Nov 2026 ("I add Hemus myself"). Dimitar has not seen it.
- Context: under decision 028 every option closes one of six bridges of the centre. The only corridor with a
  traffic figure, road I-5 Gabrovo - Shipka (Modelled, 1,788 vehicles a day), starts at 42.8714 N and runs
  south; the six bridges lie at 42.871-42.879 N, so its fastest route crosses none and every option costs
  0 euros. The route does cross the bridge of Hemus boulevard (road I-5, section `1700133142-2145359640-0`)
  and six bridge pieces near Shipka.
- Options:
  1. Add Hemus. For: a bridge of the priced road inside the city; 109 euros a day (96-130). Against: a file
     of Dimitar's is changed by Ivan's side.
  2. Also add a bridge near Shipka. For: it shows people cut off (1,267, Shipka). Against: possibly an edge
     of the study area, which may not hold the long way round (not checked).
  3. Leave the comparison at 0 until T12 (gravity). For: no change. Against: the case shows no number.
- Decision: option 1, written in the recipe `dimitar/data/recipes/gabrovo-hypothetical.json`, in the built
  `options.json` in the form of `options_file()`, and in Dimitar's test `test_gabrovo_folder.py`.
- Reason: the case needs one number with a source; Hemus is the one city bridge on the priced road.
- Consequences: the Gabrovo results rank Hemus last (detour cost 109 euros a day, Assumed: one day as unit).
  Dimitar's test is not run on this machine (no pytest, shapely). The notes of the folder still say "six
  bridges": Dimitar's to change.
- **Corrected by decision 032 (28 Nov 2026, 22:25):** 1,788 vehicles a day is the study's approach to Gabrovo
  from the north; the corridor Gabrovo - Shipka crosses the pass, 4,379 (4,379-4,723). The euro figures above
  were computed with 1,788; the current ones are in the results file.
- Related files: `dimitar/scenarios/gabrovo-hypothetical/options.json`, `ivan/results/gabrovo-hypothetical.json`,
  `docs/decisions/028-gabrovo-the-report-on-the-footbridge-one-bridge-at-a-time.md`.
