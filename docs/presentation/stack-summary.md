# Last Hour: space data and tools, for the submission

Written on 29 Nov 2026 by Dimitar's assistant with the team's command `/hk-stack-summary`, from `docs/stack.md` and the code. Before it is pasted into the form: the register still has rows marked "to verify" (owners, and the terms of Eurostat, of the Egnatia Odos counts and of two reports); see `docs/reviews/2026-11-29-stack-check-and-licences.md`.

Brought in line with Ivan's build `b4df351` (the final version, his push of 12:55) on 29 Nov 2026, 13:05: three more uses of Copernicus data, two for the hypothetical Gabrovo case and one as evidence.

## Space data, information, services and signals

- **Copernicus Emergency Management Service, rapid mapping, activation EMSR868 (Evros, Greece, area Orestiada):** the four map products of 19, 24, 26 and 27 February 2026. We lay their flood outlines and depth over the roads to find which road sections are under water on each date. This is the input of every Evros result.
- **Galileo:** one field report from a bridge over the Yantra in Gabrovo, measured with an Android phone on 28 Nov 2026. The phone used 6 Galileo satellites among 29 at 14:07 (with GPS, GLONASS and BeiDou; the screen of the fix itself showed 5 of 26); the phone reports an error of 3.6 m. The report shows where the person who checked a crossing stood.
- **Global Human Settlement Layer, GHS-POP R2023A (European Commission, Joint Research Centre):** the population grid gives the people of the places that have no population figure in OpenStreetMap.
- **Copernicus Emergency Management Service, European flood hazard maps (the 10-, 100- and 500-year flood):** the first part of the hypothetical Gabrovo case: where a flood of that size would stand and which roads it would cut. A hazard map, not an event.
- **Copernicus DEM (GLO-30):** the second part of the Gabrovo case: the water and its depth from a stated river rise of 1, 2 and 3 m. An illustration, not validated. Also the relief on the maps of the pitch slides.
- **Copernicus Global Flood Monitoring (Sentinel-1):** shown on the page as evidence of how much road the satellite judged dry or wet on a date. It changes no figure.

## Measured vs. modelled

- **Measured (Observed):** the water that the satellite saw on each of the four dates (Sentinel-1 on 19 and 24 Feb; TerraSAR-X and ICEYE on 26 and 27 Feb, through the service's products); the phone's position fix; the roads, bridges and places of OpenStreetMap; the traffic counts of the road operator (December 2015 and 2016).
- **Modelled:** the water depth and the water that the service's flood model adds to what the satellite saw; the population grid (an estimate for 2025). The Gabrovo scenario is hypothetical: no flood has happened there. Its water comes from the flood hazard maps and from a stated river rise over the elevation model, and its traffic figure from a study of 2012 (modelled by the study).
- **Not real, and said so:** the field report is one real measurement on a footbridge; it is joined to no road and changes no cost. We do not check that a satellite signal is genuine (no OSNMA). No other field report exists.
- **Assumed:** the value of travel time, the people per car and the cost per kilometre (from published reports), the depth from which a road counts as closed (0.3 m) and the speed on a flooded but passable section (20 km/h). Every Evros figure is an upper case, marked "at most": each unclear road counts as closed, and the traffic count is that of the next stretch of the same road.

## APIs, SDKs, frameworks and libraries

- Python 3: the calculation uses the standard library only.
- Data work: OSMnx 2.2.0, geopandas 1.2.0, shapely 2.2.0, pyproj 3.8.0, pyogrio 0.13.0, rasterio 1.5.2, numpy 2.5.4, pandas 3.1.1, scipy 1.18.1, networkx 3.7; requests and pillow in two data tools; tests with pytest 9.2.0.
- The page: plain HTML, CSS and JavaScript with Leaflet 1.9.4 (stored in the repository); no framework, no build step, no server. Node.js 24 for the tests only.
- Services: the public interface of Copernicus EMS rapid mapping (downloads of the map packages); the Overpass interface of OpenStreetMap; Eurostat's open interface (two regional tables).
- AI: parts of the code and the text were produced with Claude Code and reviewed by the team.
