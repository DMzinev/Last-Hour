# 032. Gabrovo: the traffic figure of road I-5 is the pass, 4,379 a day, not 1,788

- Date and time: 28 Nov 2026, 22:25 (EET)
- Status: taken by Ivan's assistant on Ivan's instruction in chat ("fix issues as you go"), after a review
  found it and a second reviewer confirmed it. **Ivan has not read the wording. Dimitar has not seen it**, and
  three files of his folder are changed. **A person still has to look at table 5.1 with the report open.**
- Context: the one corridor of the Gabrovo scenario with a traffic figure is road I-5, Gabrovo - Shipka. The
  folder held 1,788 vehicles a day (1,788-2,215), taken from the note
  `docs/experiments/2026-11-28-forest-against-counts.md`, whose own source line said "the study was not opened
  by the data work: to verify". Two reviewers each downloaded the study (AECOM, "Gabrovo - Shipka Highway
  Project, Cost Benefit Analysis", May 2012; the address is in `docs/stack.md`) and read table 5.1 in its
  text: the links 10657 to 10611 carry 1,788 in 2008, the links 10612 to 10641 carry 4,631, the links 10641
  to 10645 carry 4,379. The study's text gives growth of "18 % approaching Gabrovo and 4 % on the pass"
  from 2008 to 2015; in the table 1,788 grows by 18.9 % and 4,379 by 3.9 %, and the same holds for its 2020,
  2030 and 2040 figures. So 1,788 is the approach to Gabrovo from the north, 4,631 is the centre (the note
  called it "north of Gabrovo"), and 4,379 is the pass, which every vehicle from Gabrovo to Shipka crosses.
  The corridor of the folder runs 35.2 km south from the city, 33.6 km of it on road I-5: it crosses the pass.
- Options:
  1. Keep 1,788 and mark the stretch "not confirmed" on the page. For: no file of Dimitar's changes.
     Against: the number is known to belong to another stretch; the closing case of the demo would show it.
  2. Take the pass links: 4,379 (2008), with 4,723 (the study's forecast for 2020 without the project) as the
     high end, as before. For: the stretch the corridor really crosses. Against: read from the text of the
     file by a program, not yet by a person; three files of Dimitar's folder change.
  3. Take the centre links, 4,631. Against: they include local traffic that turns off before the pass.
- Decision: option 2. Changed: `dimitar/data/recipes/gabrovo-hypothetical.agreement.json` and the built
  `dimitar/scenarios/gabrovo-hypothetical/traffic.json` (value, range, the three notes), the assertion in
  `dimitar/tests/test_gabrovo_folder.py`, the two rows of the experiment note, and a line in decision 029.
  In the same change the label of the one date of the scenario, which named the state with every bridge open
  "A day with one bridge of the centre closed", reads "What-if: every bridge open; each option closes one
  bridge" (recipe and `scenario.json`).
- Reason: a number on the wrong stretch is worse than a number that still waits for a person's look
  (requirement H7: rough but real data is allowed with its label). The label stays Modelled: the study's
  flows come from a traffic model fitted to counts.
- Consequences: the counted figures of Gabrovo rise by 4,379 / 1,788 (the Hemus option from 109 to about
  266 euros a day; the exact figures are in `ivan/results/gabrovo-hypothetical.json`). The gravity estimate
  is unchanged (993 vehicles a day); it now stands at 23 % of the study's figure, where it stood at 56 %.
  The comparison with the published forest changes too: its 5,400 is about 1.2 times the study's figure, not
  2.4 to 3 times. Dimitar's test was changed and **not run** (no pytest on this machine).
- Related files: the files named above; `ivan/results/gabrovo-hypothetical.json`; decisions 028, 029, 030;
  `docs/reviews/2026-11-28-ivan-side-review.md`.
