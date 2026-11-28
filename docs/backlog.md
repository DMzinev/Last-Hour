# Backlog: small findings and deferred items

One line each, with the date and the place. An item here never gets a task of its own (`docs/SPEC.md`, section 8.3).

- 2026-11-28, `docs/stack.md`: rows missing before first use: Leaflet, the Python libraries (road network, numbers, a reader for the flood and population grids, the test tool), Node.js, the road 51 counts (Egnatia Odos), the II-99 report, the Eurostat travel surveys.
- 2026-11-28, `docs/stack.md`, Geofabrik row: the extracts are `.pbf` files; check that the road-network library reads them before relying on this fallback.
- 2026-11-28, `docs/stack.md`, Copernicus EMS row: the fallback path `data/` predates the two work folders.
- 2026-11-28, `docs/SPEC.md` S3 and `README.md`: the map must show "© OpenStreetMap contributors" and the Copernicus credit; files derived from OpenStreetMap stay under ODbL, and the README says so.
- 2026-11-28, `docs/SPEC.md` D6: the "known figure" for the population check and the year of the grid layer are not named.
- 2026-11-28, `docs/SPEC.md` C10: the low limit has no value when no pair with a route has a detour.
- 2026-11-28, `docs/SPEC.md` 4.4: `importance` (high, medium, low) and "the same two roads lead" (C11) have no stated measure.
- 2026-11-28, `docs/SPEC.md` 4.6: `viewstate.js` must load as a plain script in the browser and in the Node.js test runner.
- 2026-11-28, `docs/spec/2026-11-28-final-idea.md`, section 0: "decision 17" to "decision 21" can be read as decision records 017-021; row 13 stands after row 16.
- 2026-11-28, final idea, section 3: "about 2,090 person-trips, about 1,200 cars" has no run recorded in the repository. Not for the pitch; the `fit` block of T4 replaces it.
- 2026-11-28, final idea, sections 3 and 6: the range 6,430-20,030 is 5th to 95th percentile and the page shows 10th to 90th; "11,650 per day" and "8,000 avoided" come from two different trials.
- 2026-11-28, final idea, section 2: value of time is in 2016 prices, cost per km from a 2012 report; the results file does not carry the price year. The handbook row is "trips over 32 km" and most trips here are shorter.
- 2026-11-28, `docs/decisions/001`: "notebook first, then an app" predates the page of decision 017.
- 2026-11-28, `docs/decisions/011`: its "not decided here" list is answered by decisions 013, 014 and 017.
- 2026-11-28, O6 ("pays for itself"): no baseline is defined. Against the state after the flood the detour cost is 0 (cut-off trips are counted, not priced), so every option would "avoid" a negative amount. Needs Ivan: a baseline option in `options.json`, or a sentence in vehicle-days.
- 2026-11-28, `ivan/calc/business-page.js`: with several dates `options` holds one row per option per date; the option list then repeats and the first date is taken. Filter by date when Evros arrives.
- 2026-11-28, T12, Gabrovo: closing Skobelevska gives a modelled detour of -10 EUR a day. Drivers take the fastest route (C3); the new one is slightly slower but shorter, and the km saved outweigh the minutes at our unit values (C8 allows fewer km). A route by generalised cost, or a floor at 0 with a note, would fix how it reads; needs Ivan.
- 2026-11-28, T12, Tsarevo: the modelled "likely" (107 EUR a day on 5 Sep) is above p90 (92). The likely and high mean trip lengths both give beta 0 (the area is too small), so the likely value is the top of its range. The page should say so, or the range convention changes.
- 2026-11-28, T12: the gravity line is null in the states and options of "check first" (Evros has ~1,300; routing all places for each took hours). Caching the open-network routes across states would cut the time if the line is wanted there.
- 2026-11-28, T12: production-constrained gravity keeps every trip inside the study area and leaves out trips inside one model zone of the source table; on I-5 it gives 993 vehicles a day against AECOM's 1,788. Read the modelled line as a floor.
