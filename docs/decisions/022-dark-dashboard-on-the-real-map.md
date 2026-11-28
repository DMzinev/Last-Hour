# 022. The screen is a dark dashboard with the real map first

- Date and time: 28 Nov 2026, evening
- Status: accepted by Ivan (three answers in chat on 28 Nov 2026, after he had seen the white screen on the
  canvas and asked "why is it white, why not a real map, why not an interactive dashboard"). **Dimitar, who
  builds the page, has not seen it.** It replaces the screen part of decision 010 ("Signpost": one blue sign on
  a white page) and the words "no background map" of decision 014, point 2, only in so far as the map is now a
  real one; no map tiles from the internet are used.
- Later the same evening: the sketch now draws the real observed flood extent of 19 and 24 Feb from the two
  Copernicus products that were already downloaded, and the 529 m of road 51 under it
  (`docs/experiments/2026-11-28-road-51-under-observed-water.md`).
- Context:
  - The first canvas followed decision 010: a white page, one blue sign with a schematic map of the worked
    example, the numbers as plain text. It rendered as designed.
  - Ivan found it too white, missed a real map, and wanted an interactive dashboard.
- Options for the look (as put to Ivan):
  - A blue dashboard: the whole screen as the road sign.
    - Pro: keeps the identity of decision 010. Con: the chart colours must be chosen again for a blue ground.
  - A dark neutral dashboard (chosen).
    - Pro: familiar to the users of a control room; the map and the yellow marks stand out. Con: it is the most
      common look of machine-made dashboards, and it drops the road-sign idea.
  - Keep white, with a bigger map.
    - Pro: the smallest change. Con: it does not answer "why is it white".
- Options for the map:
  - Real roads of the case from OpenStreetMap, drawn by us (chosen).
    - Pro: a real map with the network off. Con: the flood water can be drawn only when the Copernicus maps are
      processed (task T2a).
  - The same, with a street-map background from the internet when online.
    - Pro: more context. Con: it needs the network and the tile provider's terms.
  - Keep the schematic until the data folder exists.
- Decision:
  1. **A dark neutral screen.** Ground `#15171C`, panels `#1C1F26`, lines `#2C313B`, text `#E9ECF1`, secondary
     text `#9BA5B5`. Yellow `#FFD500` stays the colour of everything that needs attention: closed and unclear
     roads, "check first", the chosen date. The typeface, the labels on every number and the writing rules of
     `docs/design/DESIGN.md`, section 8, stay.
  2. **The map comes first** and takes about half of the screen. It shows the real roads, rivers and places of
     the case. The print view stays white, because it is paper.
  3. **Four interactive parts:** a timeline of the dates with a play button; pointing at a road, a counting
     station or a place shows what we know and how we know it; picking an option marks its road on the map;
     the map can be dragged and zoomed.
  4. **Nothing is invented to fill the map.** Water is drawn only from a Copernicus map. A mark placed by hand
     says so.
- Reason: Ivan's choice. The dark ground also makes the one colour that matters, yellow, carry the message.
- Consequences:
  - Easier: the map tool planned for the page (Leaflet) already gives dragging and zooming.
  - Harder: the page needs the timeline, the pointing and the option marks (tasks T5a and T5b grow); the
    stylesheet of task T5c is now dark; the two-part cost bars need colours checked on the dark ground, which
    has not been done.
  - The sketch `docs/design/canvas-v2/Dashboard.dc.html` shows Evros with real roads fetched on 28 Nov 2026
    (`docs/design/data/`), preliminary figures labelled as such, and no flood water yet.
  - The white artboard stays on the canvas as the earlier look.
- Related files:
  - `docs/design/DESIGN.md` (section 0), `docs/design/canvas-v2/`, `docs/design/data/`
  - `docs/SPEC.md` (S3, S6, S12-S15)
  - `docs/decisions/010-interface-design-system.md`, `014-final-idea.md`
