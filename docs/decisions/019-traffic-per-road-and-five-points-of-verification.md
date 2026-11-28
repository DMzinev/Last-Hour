# 019. The method: traffic per road times its detour; verifiable at five points

- Date and time: 28 Nov 2026, afternoon
- Status: accepted. Ivan, in chat on 28 Nov 2026: "make a final decision and change the spec-driven development
  for verifiable input, data, methodology, processing and output". The choice and the wording are the
  reviewer's (an AI assistant); **Ivan has not yet read each point, and Dimitar has not seen it.** It replaces
  decision 004; point 8 of decision 014; points 17, 18 and 20 of decision 016; points 5, 10 and 11 of decision
  018 and the label "Fitted" of its point 12.
- Later the same day: the second choice of point 2, the published forest, was checked against our counts and
  is **not used for euros** (`docs/experiments/2026-11-28-forest-against-counts.md`; requirement D9). The order
  is now: a count on the road; a transport study of that road; otherwise "unknown".
- Later: decision 020 completes point 4 (a place cut off also shows the regional output exposed per day) and
  records the architecture choices.
- Context:
  - A mentor told the team twice on 28 Nov 2026: the general loss is very hard to estimate; the trip estimate
    between places (gravity model) has too few inputs here and becomes made up; the 1,000 repeats over assumed
    ranges are not a backed-up method; use a trained model; show input to output; find reference data.
  - The research is in `docs/spec/2026-11-28-method-basis-and-data.md`. It found that the old method is
    published step by step, but that its two unknowns rested on two counts and on assumptions.
  - It also found a way that needs no trip estimate: the daily traffic on the cut road itself, from a count or
    from a published random forest, times the detour.
  - No code exists yet, so changing the method costs documents only.
- Options:
  - Keep the gravity model, fitted to two counts.
    - Pro: one method for every road. Con: two unknowns from two counts; a trip rate, a decay and the hours for
      a trip that cannot be made are assumed; the mentor rejected it twice.
  - Train our own random forest or XGBoost model on European counts.
    - Pro: it is published and works in Europe (R² 0.85-0.86 in a 2026 study). Con: features for thousands of
      count points; not possible by Sunday.
  - Traffic per road: a count first, a published random forest second (chosen).
    - Pro: three factors that anyone can check; the range is the model's own measured error; nothing is
      trained by us. Con: it prices only roads that have traffic data; it cannot price trips that have no route.
- Decision:
  1. **No trip estimate between places.** The cost is computed per **corridor**: a road between two named
     places, with its daily traffic.
  2. **Traffic of a corridor, in this order.** A count on that road (Observed). Else the value and the 5 %-95 %
     range of the published random forest for that road (ETH Zürich, global series for extra-urban roads,
     2015, CC BY 4.0; Modelled), and only if that forest passed the check against our own counts. Else
     "unknown": the corridor is shown and gets no euros. Missing stays missing.
  3. **The cost of a state** = for each corridor: vehicles × people per car × extra hours × value of time, plus
     vehicles × extra km × cost per km. The detour is the fastest route between the two ends of the corridor
     with the closures applied.
  4. **A corridor with no route is counted, not priced:** vehicles a day with no route, and the people of the
     places cut off. No hours are assumed for them.
  5. **Options are ranked first by fewer vehicle-days with no route, then by lower detour cost.** Without this
     rule an option that leaves roads cut longer would look cheaper.
  6. **The range** comes from 1,000 repeats over ranges that have a source: the traffic (the count's months, or
     the forest's range), the value of time and the cost per km. The age of a count is stated with it, not
     scaled.
  7. **Four labels again:** Observed, Derived, Modelled, Assumed; the weakest input decides. Nothing is fitted.
  8. **Verifiable at five points,** each with a check that can fail (`docs/SPEC.md`, section 3.8): the input
     (provider, licence, address, date, checksum), the data (against an independent figure), the method (a
     published source per step), the processing (one command, the same output, the worked example by hand),
     the output (every euro can be recomputed with a calculator from the results file).
  9. **The worked example changes with points 4 and 5:** O3 costs 12,360 EUR with 500 trip-days with no route;
     O1 14,220 EUR with 1,500; O2 2,460 EUR with 3,000. The order stays O3, O1, O2.
  10. **Not built:** a model trained by us. It goes to the "Later" list with the European count data found.
- Sources: the road-user-cost formula for a detour (FHWA-HOP-12-005; Indiana design manual, chapter 81); the
  forest (van Strien and Grêt-Regamey 2024, Scientific Data 11:470; data DOI 10.3929/ethz-b-000666313, licence
  read from the repository record); cut links counted apart from cost (Jenelius, Petersen and Mattsson 2006);
  money values (EU handbook, tables 87 and 94, opened). Point 5 has no outside source: it is a stated rule.
- Reason: this is the version that can be explained in one sentence and checked with a calculator, and it
  needs the fewest numbers that nobody measured.
- Consequences:
  - Easier: the engine has no fitting step and no trip estimate; the residents view needs no traffic at all.
  - Harder: the headline "rise of total travel cost in the area" is gone; the screen shows two cost parts and a
    count where the sketches show three parts (task T5d to update); `counts.json` and `trips.json` become
    `traffic.json`, and each scenario folder gains `sources.json`.
  - Still Assumed, and said so: 20 km/h on a slow section; all counted vehicles taken as cars with 1.7 people;
    that every vehicle counted on a corridor passes the cut.
  - To check: whether the forest holds roads 51, I-5 and II-99 and whether our counts fall inside its range
    (question Q16). If not: counts only.
- Related files:
  - `docs/SPEC.md` (version 5), `docs/spec/2026-11-28-method-basis-and-data.md`
  - `docs/decisions/004-traffic-gravity-proxy.md`, `014-final-idea.md`, `016-rules-that-close-four-gaps.md`,
    `018-corrections-after-the-document-review.md`
  - `ivan/TASKS.md`, `docs/design/DESIGN.md`, `docs/stack.md`
