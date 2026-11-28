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
- 2026-11-28, review, `ivan/engine/run.py:_Run.state`: A state or option total is a partial sum when one corridor's traffic is unknown, and the file does not say so. Owner: ivan.
- 2026-11-28, review, `docs/stack.md:10-12, 22-34, 79-88`: docs/stack.md is stale: used sources marked 'planned', two used sources have no row, header says libraries are not yet listed. Owner: shared-docs.
- 2026-11-28, review, `ivan/settings/greece.settings.json, ivan/settings/bulgaria.settings.json`: Value of time 'most likely' is not the midpoint its source names (7.8 for 7.75 in Greece, 5.8 for 5.75 in Bulgaria). Owner: ivan.
- 2026-11-28, review, `docs/decisions/023-a-model-where-it-fits-and-the-business-section.md:24`: Decision 023 and task T12 promise a gravity line scaled to the counted road; the code is unscaled and no record says so. Owner: ivan.
- 2026-11-28, review, `ivan/engine/run.py:241-251`: Turning the gravity estimate on changes the counted p10-p90 (shared random stream). Owner: ivan.
- 2026-11-28, review, `ivan/settings/greece.settings.json:42,49`: Greek trip rate and mean trip length are labelled Modelled although they are a Bulgarian transfer. Owner: ivan.
- 2026-11-28, review, `dimitar/web/js/viewstate.js:1248`: Headline 'extra minutes on the main corridor' shows four decimals ('28.7632 minutes'); gravity traffic rows show '0.0233 vehicles per day'. Owner: dimitar.
- 2026-11-28, review, `ivan/engine/run.py:_state_name`: Raw ids on the page: state names, check-first names and Tsarevo report cards use OSM section ids; the counted corridors of Gabrovo and Tsarevo show node ids. Owner: ivan.
- 2026-11-28, review, `ivan/results/tsarevo-2023.json field_reports`: the Tsarevo closure reports have no label, so the page shows "not given" (the gravity rows' missing source, found with it, is fixed). Owner: ivan.
- 2026-11-28, review, `ivan/engine/run.py`: For tied options the O3 sentence reads 'ranks ahead ... in 0 % of the repeats'. Owner: ivan.
- 2026-11-28, review, `ivan/design/signpost.css:441-530 vs dimitar/web/css/page.css:275, 806, 994, 1131`: signpost.css and page.css define the same class and token names with different meanings. Owner: ivan.
- 2026-11-28, review, `README.md:18, 32`: README test and timing lines are slightly off. Owner: shared-docs.
- 2026-11-28, review, `dimitar/web/js/views/map.js:114`: The map on the page hides the Leaflet attribution control and carries no on-map credit. Owner: dimitar.
- 2026-11-28, review, `ivan/engine/cost.py:_fastest_from`: on Evros 19 Feb "Reopen the main road" costs more than "Wait", because the cost is measured on the fastest route (requirement C3, a Must) and that route is longer in kilometres. Routing by total cost would end it but changes C3 and C8: needs Ivan. Until then the option's sentence says why (decision 033).
- 2026-11-28, review, `ivan/engine/run.py:options`: an option that starts from `all_open` loses a "check first" answer after its first step; no scenario has such an entry today.
- 2026-11-28, check of the fixes, `ivan/engine/run.py:_Run.state`: the state cache keys on the statuses only, so a section's evidence follows whichever context made the state first (one display field on Evros).
