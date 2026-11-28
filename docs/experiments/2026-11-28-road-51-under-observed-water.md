# Road 51 under the observed flood water: a first overlay

- Date: 28 Nov 2026, evening. Run by an AI assistant for the proof of concept.
- Question: do the Copernicus flood maps, laid over the road from OpenStreetMap, show road 51 under water, and
  where?
- **Answer: yes. 529 m of the road line lie under the observed water, at Didymoteicho, on 19 Feb and again on
  24 Feb 2026.** The first trial had measured "about 500 m" there with other code.

## 1. The data

| | |
|---|---|
| Flood | Copernicus Emergency Management Service, activation EMSR868, area Orestiada: the layer `observedEventA` of the delineation product (19 Feb 2026) and of the second monitoring product (24 Feb 2026). 175 and 218 polygons, coordinates in longitude and latitude |
| Where it was | The two product packages downloaded for the earlier trials (`local-work/data/emsr868_del` and `emsr868_m2`). Only downloaded data are reused; no trial code |
| Road | OpenStreetMap, fetched through the Overpass API on 28 Nov 2026: the ways with reference ΕΟ51, Α21 or E 85 |

## 2. What was done

The road line was sampled every 10 m. A sample counts as under water if it lies inside one of the observed
polygons and not in one of its holes.

## 3. The result

| Date | Road 51 under observed water | Of that on bridges | Places |
|---|---|---|---|
| 19 Feb 2026 | 529 m | 13 m | Two, close together: about 110 m near 41.3371 N, 26.5060 E and about 370 m near 41.3452 N, 26.5110 E |
| 24 Feb 2026 | 529 m | 13 m | The same two places |

## 4. Limits

- The sum is the length of the mapped road line. Where the two carriageways are mapped apart, both count.
- "Under water" here means inside the observed extent. The depth was not used, so this does not yet say
  whether the road is closed or only slow (rule P1 of the specification needs the depth layer).
- The same figure on both dates means that the same stretches lie inside the water on both maps; it does not
  mean that the water did not change elsewhere.
- Only road 51 was overlaid. The bypass street in Didymoteicho, which the trial found dry on 24 Feb, is not a
  main road and was not in the fetched set.
- The service's own figures for flooded roads (1.6 / 4.6 / 0.5 km by road type) cover all roads of the area
  and cannot be compared with one road.
- The code is `docs/design/code/overlay_road_on_flood.py`; the drawing paths it makes are in
  `docs/design/data/evros-flood-sketch.json`.
