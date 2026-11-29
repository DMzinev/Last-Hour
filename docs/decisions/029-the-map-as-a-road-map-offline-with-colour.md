# 029. The map of the page is drawn as a road map, offline, from the data on hand, with colour beyond the ten tokens

- Date and time: 28 Nov 2026, 23:38 EET to 29 Nov 2026, 00:48 EET (written down on 29 Nov at 00:55)
- Status: accepted by Dimitar in chat, in three steps. **Ivan has not seen this record.** Its wording is the assistant's.
  - 23:38: "visualise the map nicer, like Google Maps".
  - About 23:45: asked how, with three ways, he chose "offline, from our own data".
  - 00:13 and 00:45: "modern, dynamic; when you zoom and change the tab the zoom stays"; "places like terrain in green and towns as on Google Maps, water in blue ... make everything modern as a user interface, even if it goes outside the specification".
- Context:
  - Requirement S3 of `docs/SPEC.md` (Ivan's file): "No numbers on the map. No background map from the internet". Decision 022: a dark dashboard on ten colour tokens, no map tiles from the internet. Requirement S1: the page opens from disk with the network off.
  - The map showed roads as lines of one width, place names all in one size, water as hatching, and nothing else. A person who does not know the area could not read it as a map; zoomed out, the names covered it.
  - The tiles of Google Maps cannot be used outside their own paid interface.
- Options:
  1. A background of map tiles from the internet when there is a network. For: closest to the maps people know, fastest. Against: breaks S3 and decision 022, adds an outside service, and the demo then depends on the network of the hall.
  2. Draw a road map offline from the data on hand. For: keeps S1 and "no tiles"; every line has a named source. Against: only what is on disk can be drawn (no river for Evros, no forest anywhere), and it takes a data step.
  3. Both, the tiles behind a switch. For: the best of both. Against: the most work, and still breaks S3 and 022.
- Decision: option 2, and with it:
  - A data step of its own, `dimitar/data/map_extras.py`, adds keys to `map.json` only: the class and number of each drawn road, the kind and name of each place, rivers and the state border from OpenStreetMap answers already on disk, points for road numbers, and the outlines of built-up areas made from the population grid (a model; the legend says so).
  - The page draws main roads wider than streets with a casing, rivers, the border, road numbers, a scale bar and the credit of OpenStreetMap; names in Latin letters beside Greek and Cyrillic ones; place names by kind, fewer when far.
  - **Two colours are added to the ten of decision 022:** `--land` (a dark green, the ground of the map) and `--urban` (a slate, a built-up area). Flood water is drawn as blue colour under its hatch. Yellow stays the colour of attention only.
  - The user's own zoom stays over a tab, a date, an option and an answer; the wheel zooms; short motion answers the user's actions and is off where the system asks for less motion.
- Reason: the page is shown to a jury and to people who do not know the area; a map they can read at a glance serves them more than the letter of two rules written before the map existed in this form. The offline way keeps the one rule that protects the demo (it opens with the network off).
- Consequences:
  - Against the letter of S3 the map now carries a scale bar and road numbers; they are not results. Against decision 022 the stylesheet has twelve colour tokens. Both are Ivan's documents: he is told in `docs/TASKS.md` (message, points 12 and 13) and may say no.
  - What is not on disk is not drawn, and the legend says what is missing: no river for Evros (only the state border), only the Yantra for Gabrovo, no sea or lake for Tsarevo, no forest anywhere. The query servers of OpenStreetMap did not answer on 28 Nov at 19:20 and 23:43 nor on 29 Nov at 00:48; with them a later download could add rivers and woods.
  - The built-up areas are a model with a threshold the team chose for drawing (people per 100 m cell of the grid); they are not a map of buildings.
  - `dimitar/data/build_scenario.py` does not call the new step: after a rebuild of a folder, run `map_extras.py` again and repack.
  - To check: the print view with the two new colours (they are mapped to white and light grey on paper; not printed by anyone yet); the look on a projector.
