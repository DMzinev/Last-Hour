# 023. A model where it fits, and a section for the business

- Date and time: 28 Nov 2026, 17:15
- Status: accepted by Ivan in chat on 28 Nov 2026 ("apply each model where it fits, since it is a proof of
  concept"; "make a section for the businesses where they input the necessary data"; "we need a working proof
  of concept"). **Dimitar has not seen it.** It reopens decision 019, point 2 (no trip estimate between
  places) and the sentence "the model is final" of decision 021, for roads with no count only. The wording of
  this record is the assistant's.
- Context: the engine prices a corridor only where a count or a study gives its traffic; every other corridor
  gets "unknown, no euros". Ivan asked which of gravity model, Monte Carlo, linear programming, random forest,
  XGBoost and decision tree suit the project as a whole, given that verifiable input data is thin.
- Options:
  1. Keep decision 021 as it is. For: every euro stays recomputable from a count. Against: most roads of a
     case show no figure at all.
  2. One method for the whole chain. Against: the chain is several different problems; no method on the list
     covers more than two of them.
  3. Each method on the link where it has data, labelled for what it is. For: the proof of concept shows a
     figure on more links. Against: a modelled figure must be defended in the pitch.
- Decision: option 3.

  | Link | Method | When |
  |---|---|---|
  | The range of every euro | Monte Carlo, 1,000 repeats | Built (task T3) |
  | Traffic on a road with no count | Gravity model, scaled so that it gives the count on the counted road; its distance parameter with a range from a published source. Label Modelled, shown as its own line, never added to the counted figure | When a real scenario folder exists; the worked example has nothing to fill |
  | "Check first" | A decision tree with two branches per unclear crossing (open, closed) and no probability: what the best plan under one answer costs under the other | Task T4 |
  | Is a road passable; a business with no figures | Random forest, XGBoost or a learned tree | Not this weekend: no set of past floods with known outcomes to learn from. Named on the roadmap slide with that data |
  | Supply chain; repair order with many sites or crews | Linear programming | Not this weekend: needs regional supply-and-use tables; six sites are solved by trying every order. Roadmap slide |

  The business section is a page of its own, `ivan/calc/business.html`, until the main page exists. It serves
  requirements B1 to B4 and becomes the "For a business" view there.
- Reason: Ivan's rule that the weekend delivers a proof of concept, and his rule that no value is invented:
  gravity gets its level from a count and its parameter from a source, and the decision tree needs no
  probability.
- Consequences: `docs/SPEC.md` changes when each part is built, not before (requirements C4 and O4, and the
  sentence on the model in section 1). The pitch names which figures are counted and which are modelled.
  A break-even probability for "check first" is not used: the options are ranked first by vehicle-days with
  no route, so any chance of "closed" decides the order and there is no single number.
- Related files: `ivan/calc/business.html`, `ivan/calc/business-page.js`, `ivan/calc/business.js`,
  `ivan/engine/run.py`, decisions 019 and 021.
