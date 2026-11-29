# The data work: how a scenario folder is built, and what to do when a server does not answer

Written on 28 Nov 2026, 19:40 EET. Everything here was run on that day; where something was not tried, it says so.

## 1. What builds what

| Step | Command, from the repository folder | Time |
|---|---|---|
| Build a scenario folder from its recipe | `python -X utf8 dimitar/data/build_scenario.py dimitar/data/recipes/<scenario>.json` | 3 to 25 s |
| Build into another folder, to compare with the stored one | the same, with a folder as the second argument | the same |
| Add the background of the map to `map.json` of a built folder (section 4) | `python -X utf8 dimitar/data/map_extras.py dimitar/scenarios/<scenario>` | 1 to 3 s |
| Check a folder against the agreement | `python -I -X utf8 dimitar/data/check_folder.py dimitar/scenarios/<scenario>` | 1 s |
| Can it be built with no request to a map server? | `python -X utf8 dimitar/data/check_cache.py dimitar/data/recipes/<scenario>.json` | 5 to 20 s |
| The tests of the data work | `python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider` | 5 s |
| Run the engine on a folder | `python -X utf8 -m ivan.engine.run dimitar/scenarios/<scenario> --settings <settings file>` | 1 s to 2 min |
| Pack results and folders for the page | `python -X utf8 dimitar/publish.py --first <scenario>` | 5 s |

Scenarios: `evros-2026`, `tsarevo-2023`, `gabrovo-hypothetical`. Each has two recipe files: `<scenario>.json` (the area, the roads, the places, the water, the options, the records) and `<scenario>.agreement.json` (the traffic of each corridor, the origin of every raw input, the region).

## 2. What a build needs on the computer

A finished folder needs nothing: the engine, the page and the tests read the small files that are in the repository. **Building a folder anew** needs the raw downloads, which are kept outside the repository in `dimitar/data/raw/` (the repository ignores `*.zip`, `*.tif` and every folder named `cache`):

| Raw input | Where | Size | Used by |
|---|---|---|---|
| Four flood map packages of the Copernicus emergency service (EMSR868, area Orestiada) | `raw/cems/` | 38.6 MB | Evros |
| Answers of OpenStreetMap's query service: roads, places | `raw/cache/` | 28.5 MB | Evros, Tsarevo |
| The same for Gabrovo, and the bridge for people on foot (way 438820741) | `raw/gabrovo/cache/` | 26 files | Gabrovo |
| Population grid GHS-POP R2023A, estimate for 2025: tile R5_C21 | `raw/ghsl/` | 19.7 MB | Evros |
| The same, tile R4_C21 | `raw/ghsl/` | 35.1 MB | Gabrovo |

The address, the licence and the checksum of each are in `sources.json` of the scenario folder, so the same file can be fetched again and compared.

**Known gap, left as it is by Dimitar's word (28 Nov 2026):** when the population tile is not on the computer, the build does not stop; it leaves the places without a population tag unknown and writes a different folder. A missing flood package does stop the build.

## 3. When the map server does not answer

**What happened.** On 28 Nov 2026, shortly before 19:20, the download of a new Gabrovo area waited five minutes and failed: the main server of OpenStreetMap's query service, `overpass-api.de`, was found by name but did not accept a connection (a status request timed out after 25 seconds, three times in a row; at 19:25 its port did not open in 8 seconds). Other servers opened at 19:25 (`nominatim.openstreetmap.org`, `download.geofabrik.de`, `overpass.private.coffee`), so it was neither our code nor the network of the room.

**What was done instead.** The road library keeps every answer it gets in the cache folder of the recipe, under a name made from the request. The same outline and the same settings make the same request and find the kept answer; then no server is asked. The team had downloaded the Gabrovo roads and places at 01:06 on the same day. The Gabrovo recipe was given exactly that outline, and the folder was built from the kept answers in 9 seconds.

**How to do it again, in this order:**

1. Run `check_cache.py` on the recipe. It sends nothing. "in the cache" for roads and for places means the build needs no server.
2. If an answer is missing, look for an earlier download of the same area on the computer (on 28 Nov 2026: `data/raw/osm-cache/` and `experiments/ab-robustness/data/cache/`, with the outline in `experiments/ab-robustness/data/g1/area.geojson`). Copy the answers into the cache folder of the recipe and give the recipe the same outline: its `area.built_from` can name a file and a part of it. Run `check_cache.py` again.
3. Keep `requests_timeout = 300` and the largest query area as `roads.use_cache()` sets them: both are part of the request, and another value does not find the kept answers.
4. A single way (a footbridge, for example) can be read from a kept answer without the library: `roads.way_from_saved_answer(file, way number)`.
5. For an area that was never downloaded there are two ways left, **neither tried by us**: another server of the same service (the library's setting `overpass_url`; on 28 Nov `overpass.private.coffee` accepted connections but its status request timed out), or the extract of the whole country from `download.geofabrik.de` (about 170 MB for Bulgaria, 328 MB for Greece), which needs other tools to read and a yes before the download.

**What it costs.** The kept answers are the map of the hour they were downloaded: a road changed since is not in them. `sources.json` says the day of the download, and its checksum identifies our copy. The Gabrovo area is larger than the city needs (it reaches from Sevlievo to Shipka), because it is the outline of the earlier download.

## 4. The background of the map (added on 29 Nov 2026)

`python -X utf8 dimitar/data/map_extras.py dimitar/scenarios/<scenario>` adds keys to `map.json` of a folder that is already built. It finds the recipe by the name of the folder and reads its block `map_extras`. It asks no server.

**Run it after every build of a folder, before `publish.py`:** `build_scenario.py` writes `map.json` without these keys.

| New key of `map.json` | What it holds | From |
|---|---|---|
| `road_classes` | road type: the ids of the drawn sections of that type (each section once) | `network.json`, `road_type` |
| `road_refs`, `road_refs_original` | road number in Latin letters: section ids; and the number as the file writes it, where it differs ("51" for "ΕΟ51") | `network.json`, `ref` |
| `bridges` | the drawn sections that are bridges | `network.json`, `bridge` |
| `place_info` | name, local name and kind of every place of the map | `places.json` |
| `road_labels` | one point about every 10 km of a road number of 1 km or more, each on a drawn section of that number | the lines of `map.json`, the lengths of `network.json` |
| `rivers` | rivers and streams, grouped by name and kind, cut to the box of the map, simplified to about 10 m | saved answers of OpenStreetMap in `raw/cache/` and `raw/gabrovo/cache/` |
| `border` | the state border inside the box | the saved outlines of Greece and Bulgaria in `raw/cache/` |
| `backdrop_note` | what is drawn, what is not, source and licence | the recipe |
| `backdrop_note_long` | only where the recipe has it (Evros, since 29 Nov 2026): the full note, when `backdrop_note` is a short line for the page | the recipe |
| `settled` | closed rings of longitude and latitude: the outer lines of the areas where a 100 m cell of the population grid holds at least 5 people; touching cells are one area, areas under 20,000 m2 are left out, outlines simplified by 40 m, cut to the box | the tile of the population grid in `raw/ghsl/` (Evros: R5_C21; Gabrovo and Tsarevo: R4_C21); the three values are in the block `map_extras.settled` of the recipe |
| `settled_note` | one sentence: what `settled` is (a model, the threshold is the team's own choice for drawing, not a map of buildings); its numbers come from the recipe and the tile | written by the step |

What it does not do:

- It never touches another file of the folder, and the keys `map.json` already had keep their text byte for byte; the step checks this before it writes and stops if it cannot keep it.
- It draws only what is on the computer. Evros: no river at all (none was ever downloaded), only the state border. Gabrovo: the river Yantra only. Tsarevo: rivers and streams of the first trials' download, which ends at 42.2819 N (the map goes to 42.29996 N), and the border only where it runs in the Rezovska river. `backdrop_note` says this on the page.
- `settled` is a drawing only: no number of people is taken from it, gaps inside an area are not drawn, and a part that hangs on an area by a corner is a ring of its own (so a ring can be one cell). Without the tile the step stops. The Tsarevo folder reads the tile for this drawing alone, and its `sources.json` does not name it.
- The saved answers it reads are not named in `sources.json` of the folders (that file was not changed). The step prints the size and the checksum of each answer it read.

Tests: `dimitar/tests/test_map_extras.py`. Its checksums of `map.json` "as it was before the step" must be renewed when a folder is built anew with other lines.
