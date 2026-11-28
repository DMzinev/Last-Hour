# 027. A business's figures are used for the computation only, never stored

- Date and time: 28 Nov 2026, evening
- Status: accepted by Ivan in chat on 28 Nov 2026: "The data of the business inputs is relatively sensitive -
  so no need to store them - only for the compute." **Dimitar has not seen it.** The wording is the assistant's.
- Context: requirement B4 already keeps nothing after the page is closed. B6 (an evidence file with the
  business's figures, saved on its computer) and B7 (an event ledger built from such files) would store them.
  Neither was built.
- Options:
  1. Keep B6 and B7. For: an insurer or a municipality could collect evidence. Against: the figures (gross
     profit, trips) leave the page in a file that can be passed on.
  2. Cut B6 and B7. For: nothing sensitive exists after the computation. Against: no evidence file; the
     verification levels of B5 apply only on screen.
- Decision: option 2.
- Reason: Ivan's ruling; the figures are sensitive.
- Consequences: `docs/SPEC.md`: B6 and B7 cut, the line "the evidence file of one business" leaves section 3.10.
  `ivan/calc/` keeps no storage, no network call and no download; a person can check with a search for
  `localStorage`, `fetch` and `download`.
- Related files: `docs/SPEC.md`, `ivan/calc/business.js`, `ivan/calc/business-page.js`.
