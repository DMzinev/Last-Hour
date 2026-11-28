# 036. The repair cost of flooded roads is given as a ceiling, with the article's high-flow curve

- Date and time: 29 Nov 2026, 00:40 (EET)
- Status: built on Ivan's word in chat ("We need to do C13 as well"). The method below was chosen by Ivan's
  assistant. **Ivan has not read the wording. Dimitar has not seen it.** A person has not yet looked at the
  tables with the paper open (requirement V3).
- Context: requirement C13 ("if time") asks for the repair cost of flooded roads: flooded metres per road type
  x the cost per km x the share for that depth, with the values of van Ginkel et al. (2021). Question Q17 asked
  who reads those tables. They were read on 28 Nov from the publisher's text of the article and its supplement
  (`docs/experiments/2026-11-28-van-ginkel-road-damage-tables.md`). Our flood data does not hold a depth per
  metre: per section and date it holds the metres below 0.3 m, the metres at 0.3 m or more, and the metres of
  unknown depth. The article gives its curves as a few points (0, 50, 100, 200, 600 cm) and does not say how
  to read between them.
- Options:
  1. Leave C13 unbuilt. Against: Ivan asked for it.
  2. An estimate: read a share between the points and take the middle of the cost range. Against: a depth we
     do not have and a rule the article does not give; an invented value (decision 024).
  3. A ceiling from the points alone: a damage curve does not fall with depth, so the shallow metres are at
     most the share at 50 cm, and the deep metres and those of unknown depth at most the share at 600 cm; at
     the top of the cost range.
- Decision: option 3.
  - Per date and road type (the article's six; its mapping of OpenStreetMap road types): the flooded metres by
    depth class, the cost per km, the damage per km at most, and the euros at most. Bridges are left out, as
    in the article; a section that holds a bridge is left out whole. The totals stand per date.
  - **The headline figure uses the article's high-flow curve.** The first build took the low-flow curve, on
    the assistant's reading that the article "assumes slow water" for river floods. The independent check
    read the article again: it spans the slow water of a river flood with two curves, a low-flow and a
    high-flow one, and its own central figure is their average. So the low-flow curve is the bottom of that
    span, and only the high-flow curve bounds it. The file keeps the low-flow figure beside it and says what
    it is. A test holds the headline at or above the article's own figures for every road type and depth.
  - For motorway and trunk roads the larger of the article's two road designs is taken, because our network
    does not say whether a road has lighting.
  - Not applied, and said in the block's notes: the article's scaling to a country by its real GDP per head
    (the figure is in 2015 euros at the average price level of the former EU-28); the number of lanes (the
    article's default per road type). The article warns that a flash flood can pass even its high-flow curve.
  - The label is the weaker of the flood data's label and Modelled. The block is `null` where a folder has no
    flood rows (Tsarevo, Gabrovo). `contract_version` 6. Nothing else in the results file changes.
- Reason: a figure that can be defended line by line against the paper, and that says it is a ceiling,
  rather than an estimate built on a depth we do not have.
- Consequences: Evros, at most (millions of euros; in brackets the low-flow curve): 19 Feb 2.65 (1.06);
  24 Feb 4.25 (1.82); 26 Feb 2.68 (1.36); 27 Feb 3.01 (1.20). It is **direct damage, shown apart and never
  added to the detour cost**, and it is a ceiling: in the pitch it is "at most", never "the damage". **The
  page does not show it** (`docs/backlog.md`, for Dimitar). Every value of the code was compared with the
  article's text by a second agent, and the article's own Table 1 is reproduced by a test.
- Related files: `ivan/engine/repair.py`, `ivan/tests/test_engine_repair.py`, `ivan/engine/run.py`,
  `docs/SPEC.md` (C13, Q17, sections 4.4 and 7), the four results files, decisions 020 and 024.
