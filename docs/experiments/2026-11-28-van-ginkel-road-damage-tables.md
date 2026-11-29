# The tables of van Ginkel et al. (2021) that requirement C13 needs (question Q17)

- Date: 28 Nov 2026, late evening. Read by a research agent of Ivan's assistant from the publisher's files, as
  text taken out of the PDF by a program. **Not yet read by a person with the paper open** (requirement V3):
  the caveats at the end say what to check by eye. **Since 29 Nov 2026 the engine uses these tables**
  (`ivan/engine/repair.py`, decision 036); a second agent compared every value of the code with the same
  text. The comments of the code name lines of `paper.txt` and `si.txt`: those are the article and its
  supplement as text taken out of the publisher's PDFs with `pdftotext -layout`; they are not in the
  repository.
- How it is used (decision 036): our flood data holds depth classes (below 0.3 m; 0.3 m or deeper; unknown),
  not depths, so the curves give a ceiling and not an estimate: shallow metres take the share at 50 cm, the
  others the share at 600 cm, at the top of the cost range; nothing is interpolated. The article's scaling to
  a country by its GDP per head is not applied. The page has no place that shows the figure yet.

## The paper

van Ginkel, K. C. H., Dottori, F., Alfieri, L., Feyen, L., and Koks, E. E. (2021). Flood risk assessment of the European road network. Natural Hazards and Earth System Sciences, 21, 1011-1027. DOI: https://doi.org/10.5194/nhess-21-1011-2021. Supplement: https://doi.org/10.5194/nhess-21-1011-2021-supplement (a zip holding "Supplementary information.pdf" and a shapefile). Licence, from page 1011 of the PDF, verbatim: "© Author(s) 2021. This work is distributed under the Creative Commons Attribution 4.0 License." The figure captions add that the road geometries and maps are "© OpenStreetMap contributors 2019. Distributed under a Creative Commons BY-SA License."

Opened: https://nhess.copernicus.org/articles/21/1011/2021/nhess-21-1011-2021.pdf; https://nhess.copernicus.org/articles/21/1011/2021/nhess-21-1011-2021-supplement.pdf (returned an HTML page, not a PDF); https://nhess.copernicus.org/articles/21/1011/2021/; https://nhess.copernicus.org/articles/21/1011/2021/nhess-21-1011-2021-supplement.zip (Supplementary information.pdf read from it)

## Cost per km by road type

PAPER, Table 1, p. 1016, verbatim caption: "Road construction costs and maximum damage per road type, differentiated between low flow (low-flow velocities) and high flow (high-flow velocities). The values present the average for the former EU-28, in millions of euros (year 2015) per kilometre."
Columns: Road type | Lanes (–) | Construction cost range (millions of euros per kilometre) | Max damage (low flow) (–) | Max damage (high flow) (–) [relative to construction costs] | Max damage (low flow) (millions of euros per kilometre) | Max damage (high flow) (millions of euros per kilometre) [absolute values] | Huizinga max damage a,d (millions of euros per kilometre) | Applicable damage curves d
Motorway | 2×2 | 3.5–35 | 20 % (ac)b / 4 % (si)b | 22 % (ac)b / 35 % (si)b | 3.9–7.0 (ac)c / 0.1–0.8 (si)c | 4.2–7.7 (ac)c / 1.2–6.7 (si)c | 0.90 | C1, C2 / C3, C4
Trunk | 2×2 | 2.5–7.5 | 20 % (ac)b / 4 % (si)b | 22 % (ac)b / 35 % (si)b | 1.0-1.5 (ac)c / 0.10–0.20 (si)c | 1.1-1.7 (ac)c / 0.88–1.75 (si)c | 0.60 | C1, C2 / C3, C4
Primary | 2×1 | 1.0–3.0 | 5% | 35 % | 0.050–0.150 | 0.350–1.050 | 0.25 | C5, C6
Secondary | 2×1 | 0.50–1.5 | 5% | 35 % | 0.025–0.075 | 0.175–0.525 | 0.225 | C5, C6
Tertiary | 2×1 | 0.20–0.60 | 5% | 35 % | 0.010–0.030 | 0.070–0.210 | 0.175 | C5, C6
Other | 1 | 0.10–0.30 | 5% | 35 % | 0.005–0.015 | 0.035–0.105 | 0.075 | C5, C6
Notes: "a Huizinga max damage costs (euros per kilometre) are obtained by multiplying the costs per square metre with typical road widths per road type (Table S4). b "ac" refers to a sophisticated road with accessories such as street lighting and electronic signalling; "si" refers to a simple road without accessories. c For accessories roads: 50 %–100 % of the construction cost range; for simple roads: 0 %–50 % of the construction cost range. d Huizinga max damage is to be combined with the Huizinga damage function, not C1–C6."
Text on p. 1015: "All costs mentioned in this and the following subsections are linearly scaled using national real GDP per capita (Eurostat, 2019) to represent the average 2015 price levels in euros (EUR) of the former EU-28. The model inverses this operation when doing the damage calculation to tailor the damage to the local context." and "For roads with more (less) than the default number of lanes, we added (subtracted) 25 % of costs for each lane, based on Table S5."

SUPPLEMENT, Table S11, p. 13 of Supplementary information.pdf, verbatim: "Minimum and maximum construction costs per road type (price level: average of the former EU-28, in 2015-euro per km)"
Road type | Default number of lanes | Minimum construction costs | Maximum construction costs
Motorway* | 1*2 | €1,750,000 | €17,500,000
Trunk* | 1*2 | €1,250,000 | €3,750,000
Primary | 2*1 | €1,000,000 | €3,000,000
Secondary | 2*1 | €500,000 | €1,500,000
Tertiary | 2*1 | €200,000 | €600,000
Other | 1*1 | €100,000 | €300,000
"* In OpenStreetMap, a 2*2 motorway or trunk road is mapped as 2 individual unidirectional lines, so that the costs of a 2*2 motorway are 3.5 million – 35 million euro per km."
Table S12, p. 13, "Factors for correcting constructing costs deviating from the default number of lanes per road type" (columns are 1 to 6 lanes):
Motorway 0.75 1 1.25 1.5 1.75 2; Trunk 0.75 1 1.25 1.5 1.75 2; Primary 0.75 1 1.25 1.5 1.75 2; Secondary 0.75 1 1.25 1.5 1.75 2; Tertiary 0.75 1 1.5 1.75 2 2.25; Other 1 1.25 1.5 1.75 2 2.25.

## Damage as a share of the cost, by water depth

PAPER, Table 2, p. 1018, "Damage curves as a percentage of road construction costs." The ordinary roads ("Other roads (no embankment)": primary, secondary, tertiary, other) use Curve 5 (low flow) and Curve 6 (high flow):
Curve 5, low flow, depth (cm) : damage (%): 0:0, 50:1.5, 100:2.5, 200:3.5, 600:5
Curve 6, high flow, depth (cm) : damage (%): 0:0, 50:12, 100:20, 200:28, 600:35
For reference, the motorway and trunk curves in the same table, depth points 0/50/100/150/200/600 cm: C1 (sophisticated, low) 0/1/3/7.5/10/20; C2 (sophisticated, high) 0/2/6/10/12/22; C3 (simple, low) 0/0.2/0.4/2.5/3/4; C4 (simple, high) 0/1.5/4/20/25/35.
SUPPLEMENT, Table S13, p. 13, "Damage as fraction of the construction costs", gives the same values as fractions: C5 0:0, 50:0.015, 100:0.025, 200:0.035, 600:0.05; C6 0:0, 50:0.12, 100:0.2, 200:0.28, 600:0.35. Table footnote: "* Curves for roads with sophisticated accessories should be combined with average to maximum construction cost estimates, curves for simple roads should be combined with minimum to average maximum construction cost estimates."
Which curve goes with which road, p. 1016: "motorways and trunk roads are distinguished from other roads ... The other road categories (primary, secondary, tertiary, and other roads) are usually not built on top of embankments, and their curves (C5 and C6) therefore do not have such a concave section." "low-flow conditions (C1, C3, and C5) are distinguished from high-flow conditions (C2, C4, and C6)." p. 1017: "Motorways and trunk roads with street lighting tags in OSM are assumed to have sophisticated road accessories; damage curves C1 and C2 are applied ... with a construction cost sample from 50 % to 100 % of the range ... in the deterministic sample, the 75th percentile is used for each segment. For motorway and trunk roads without street lighting tags, simple road designs are assumed; damage curves C3 and C4 are applied ... the 25th percentile in the deterministic sample. For all other road types, for each road segment a random choice is made from the entire construction cost range in the probabilistic approach and 50 % in the deterministic sample. ... In the deterministic sample, the average of the minimum and maximum flow curves is taken." Their floods are assumed to be low-flow (p. 1016: "Therefore, we assume that the predicted floods have relatively low-flow velocities.").

## How OpenStreetMap road types map to the rows

SUPPLEMENT, section S4, Table S3, p. 5 of Supplementary information.pdf, "OpenStreetMap 'highway' key value mapped to the road types used in this study", verbatim:
Motorway: Motorway, motorway_link, motorway_junction
Trunk: Trunk, trunk_link
Primary: Primary, primary_link
Secondary: Secondary, secondary_link
Tertiary: Tertiary, tertiary_link
Other: Unclassified, residential, living_street, service, pedestrian, bus_guideway, escape, raceway, road, cycleway, construction, bus_stop, crossing, mini_roundabout, passing_place, rest_area, turning_circle, traffic_island, yes, emergency_bay
Track: Track, unsurfaced, corridor, trail, footway, path
None: None, bridleway, steps, proposed, elevator, emergency_access_point, give_way, speed_camera, street_lamp, services, stop, traffic_signals, turning_circle, toll_gantry, stop, disused, dummy, planned, razed, abandoned (and all other unknown tags)
Text before it: "Keys not included in the list are mapped as 'none'. For 'track' and 'none', no damage is calculated."
Bridges, paper p. 1015: "For road–water intersections tagged as bridges, no damage to the road is calculated." Scope, p. 1015: the curves include "clean-up costs, resurfacing of top and deeper asphalt layers, repairs of road embankments, and where applicable also the repair of electronic signalling and lighting. It includes neither structural damage to bridges and tunnels nor emergency response costs such as the placement of sand bags or signposting of traffic diversions."

## Caveats, as the reader wrote them

1. Everything above was read from text pulled out of the publisher PDFs with pdftotext -layout. The table cells were rejoined by column alignment. Table 1's "(ac)/(si)" split rows and the "Other roads" depth column of Table 2/S13 should be checked once against the PDF by eye. Paper pages are the journal's printed numbers. Supplement page numbers come from the page footers in the extracted text.
2. Ordinary roads have no 150 cm point (C5/C6 jump from 100 cm to 200 cm and then to 600 cm). Shares between the points are not tabulated. The paper does not say in the text how to interpolate between the points, and I did not read section S8 Step 4's formula, which seems to be an image (it did not extract). Figures S3, S4 and Fig. 4 show the curves only as pictures, and I took no values from them.
3. A small inconsistency inside the source: the Table S10 narrative for Curve 6 says shallow water "[0-50 cm]" gives "(11% of road construction costs)", but Tables 2 and S13 give 12 % (0.12) at 50 cm. The tables were used above.
4. Price level: 2015 euros, average of the former EU-28. The paper scales by national real GDP per capita, so applying it to Bulgaria (or anywhere) needs that correction (Sect. S6/S8). I did not read the GDP figures. Costs are per km of OSM line: a motorway or trunk carriageway is one line per direction (Table S11: 1.75–17.5 M EUR per km per line). Primary through other roads are per km of a two-way line at the default lanes. The lane factors are in Table S12.
5. The deterministic choice the paper makes for ordinary roads is the 50 % point of the cost range with the mean of the C5 and C6 curves. That choice belongs to the paper, not to our project, and the team still has to pick its own flow assumption.
6. Licence: CC BY 4.0 for the article. Reusing the numbers needs attribution to van Ginkel et al. (2021). I did not check whether the supplement carries a separate licence; its title page was not read.
7. The downloaded files are in /tmp/claude-1000/-home-barduche23-CASSINI-Hackathon-Last-Hour-prototype/76bbfbe4-da7d-4005-9696-08b72f30edeb/scratchpad/dl/paper.pdf and /tmp/claude-1000/-home-barduche23-CASSINI-Hackathon-Last-Hour-prototype/76bbfbe4-da7d-4005-9696-08b72f30edeb/scratchpad/supp/ (Supplementary information.pdf, si.txt). I changed no repository file.
