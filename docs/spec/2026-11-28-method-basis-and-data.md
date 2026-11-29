# Is the method backed up? Published basis, data found, and what machine learning would need

- Date: 28 Nov 2026, afternoon. Written after a mentor's feedback, at Ivan's request.
- Status: research brief, no decision. **Every source below is a search summary with its link: found by a web
  search and not opened in full, unless marked "opened".** A person opens the two or three that the pitch cites.
- The feedback, in short: the general loss of a flood is very hard to estimate; it needs many data layers; the
  trip estimate and the 1,000 repeats are not a backed-up method; use machine learning on raster data; show
  input to output with diagrams and tests; find reference data.

## 1. Short answer

1. **Right: the general loss is out of reach this weekend.** The published way to get it is an input-output
   model of the regional economy (ARIO, MRIA), which needs regional supply-and-use tables. We already cut the
   claim to "detour cost, one part of the indirect loss" (decisions 008 and 009, requirement H2).
2. **Right: data is our weak point.** The trips are estimated, not measured, so every euro is labelled Assumed.
3. **Not supported by what we found: that our method is made up.** Each step is a published, standard method
   (section 2). What is weak is the data behind it, not the method.
4. **Machine learning is backed up for two things.** For the loss of single companies it needs survey data
   that do not exist openly for Bulgaria or Greece (section 3). **For the traffic on each road it is published,
   Europe-wide and partly ready to use (section 8): this is the way around the gravity model.**
5. **Cheap to add now:** one diagram (section 5), a check against a count we did not fit to (section 4), and
   the references of section 2 in the pitch.

## 2. Each step and its published basis

| Our step | Published basis | Link |
|---|---|---|
| Cost of a closure = rise of generalised travel cost; trips with no route counted apart | Jenelius, Petersen and Mattsson (2006), Transportation Research Part A 40(7), 537-560: link importance from the rise of generalised travel cost, with "unsatisfied demand" for cut links | https://www.sciencedirect.com/science/article/abs/pii/S096585640500162X |
| Trips from population and travel time (gravity model) where no trip data exist | World Bank, "Understanding Transport Resilience: Assessment Approaches and Tools": a doubly constrained passenger gravity model tuned to gridded population; criticality as the % growth of total network travel time | https://documents1.worldbank.org/curated/en/099122325125513950/pdf/P509479-c78db540-2db9-4aa9-911d-fbc1c4ca3051.pdf |
| Extra road user cost after a link fails, as the measure | World Bank, "Lifelines" (2019) and "From a Rocky Road to Smooth Sailing" | https://documents1.worldbank.org/curated/en/111181560974989791/pdf/Lifelines-The-Resilient-Infrastructure-Opportunity.pdf |
| Water depth decides passability; 0.3 m limit | Pregnolato, Ford, Wilkinson and Dawson (2017), Transportation Research Part D 55, 67-81: a depth-disruption function; safe driving up to 30 cm. Its data points and code are open | https://eprints.ncl.ac.uk/239618 |
| Roads from OpenStreetMap over the European flood hazard map, section by section | van Ginkel, Dottori, Alfieri, Feyen and Koks (2021), NHESS 21, 1011-1027 (direct damage; open code OSdaMage) | https://nhess.copernicus.org/articles/21/1011/2021/ |
| Money values: value of time and vehicle running cost | European Commission, Guide to Cost-Benefit Analysis of Investment Projects (2014); EU handbook on the external costs of transport, tables 87 and 94 (**opened**) | https://ec.europa.eu/regional_policy/sources/studies/cba_guide.pdf |
| 1,000 repeats (Monte Carlo) for the range | The same guide: probabilistic risk analysis, section 2.9.3 and Annex VIII; its road case study runs 5,000 repeats with traffic as the random input | same |

Limit named in the first source itself: demand is held fixed, which is unrealistic for long closures. Ours too.

## 3. What machine learning would need

- **Where it is backed up.** Random forests and XGBoost are used for the damage and the business interruption
  of single companies, trained on surveys after a flood: Sieg et al. (2017, Water Resources Research);
  Sultana et al. (2018, 557 companies, flood of June 2013); Schoppa et al. (2020, 1,306 records); Guntu et al.
  (2026, flood of July 2021). The data are German surveys in the HOWAS21 database, with partial access.
- **What it needs:** thousands of observed losses, one row per company or building, with the water depth there.
- **What we have:** none for Bulgaria or Greece. No such open data set was found.
- **Consequence:** a model with nothing to learn from would be the black box the mentor warns about. It also
  answers another question (loss at a flooded site), not ours (cost of cut roads where it is dry).
- **Later:** company financial statements and surveys after an event are the labels such a model needs. That
  is the route to "lost working time and stopped business" (the "Later" list).

## 4. Data found, and what each can do

| Data | Provider | What it can do | Status |
|---|---|---|---|
| Traffic counts, road 52, Kastanies - Krios (station 34): 1,772 to 2,748 vehicles a day, 2015-16 | Egnatia Odos SA, same file as the two fitted stations | **A check we did not fit to:** compare our traffic there after fitting to stations 32 and 33 | **Opened.** In hand |
| E-Road traffic census 2020, Bulgaria: average daily traffic per E-road and 72 counting posts | UNECE | A count of 2020 for road I-5 through Gabrovo (E85), in place of the modelled figure of 2008 | The page refused our request; a person opens it. 2020 was a pandemic year |
| Day and night population grids, 2011, 1 km (ENACT-POP) | Joint Research Centre, in the Copernicus settlement layer | Where people are by day: a better target for trips than where they sleep | Open download |
| CORINE Land Cover 2018, 100 m | Copernicus Land Monitoring Service; free, full and open | Industrial and commercial areas as trip targets; one more Copernicus layer | Open download |
| Trip tables between 1,675 regions, by purpose, 2010 (ETISplus) | EU research project | Through traffic that our road graph misses; too coarse for villages | The download address may be dead |
| Modelled daily traffic on every road (OpenTransportMap) | Plan4all, ODbL | A second estimate to compare with; itself a model, not a count | Not confirmed alive |
| Gridded GDP, 1 km (Kummu et al. 2018; update 2025) | Aalto University | The value side of a later, wider loss estimate | Open |
| Regional supply-and-use tables, 270 regions | Thissen et al. | The input-output route to the general loss | Later |

## 5. Input to output

```mermaid
flowchart LR
  A[Copernicus flood map: water and depth per date] --> D[Metres of each road section under water]
  B[OpenStreetMap: roads, bridges, places] --> D
  D --> E[Status of each section: open, slow, closed, unclear]
  F[Field report with a Galileo position] --> E
  P[Population grid] --> G[Trips between places: gravity model]
  C[Traffic counts] --> G
  E --> H[Fastest routes before and after]
  G --> I[Lost time, extra km, trips that cannot be made]
  H --> I
  M[Value of time, cost per km, with ranges] --> J[1,000 repeats]
  I --> J
  J --> K[Detour cost per day: low, most likely, high]
  K --> L[Options compared; the crossing to check first]
```

Every box is a file or a requirement in our requirements; none is hidden.

## 6. Tests that make it checkable

| Test | Against | Where |
|---|---|---|
| Our flooded kilometres | The Copernicus service's own figures for 19 Feb | Requirement D3 |
| The arithmetic | The worked example, by hand | C7 |
| Our traffic at two stations | Counts used for fitting | C4 |
| **Our traffic at a third station** | **A count not used for fitting (road 52)** | **Proposed; needs Ivan's yes** |
| The product code | Two earlier trials | C11 |

## 8. The way around the gravity model: traffic per road from counts and a published random forest

Added after a second round of the mentor's feedback (the gravity model has too few inputs here) and a search
limited to Europe. Search summaries unless marked "opened".

**The idea.** Do not estimate trips between places at all. Take the daily traffic on the cut road itself, and
price its detour.

| Step | What | Published basis |
|---|---|---|
| 1. Traffic on a road, first choice | A count on that road (Observed) | Road 51 has two stations; road I-5 and road II-99 have figures |
| 2. Traffic on a road, second choice | A published random-forest estimate with its own range | Global series of traffic on extra-urban roads, Scientific Data 2024 (**opened** in its open-access copy): a quantile regression forest gives, per road section, the median daily traffic and a 5 %-95 % range for 2015; trained on 99,328 counted sections, Bulgaria among them (UNECE census 2015); 92 % of held-out counts fall inside its 90 % range; pseudo-R² 0.74. Data: ETH Zürich, DOI 10.3929/ethz-b-000666313 |
| 3. Cost of the closure | Vehicles × people per car × extra hours × value of time, plus vehicles × extra km × cost per km | The road user cost of a detour: FHWA, "Work Zone Road User Costs" (FHWA-HOP-12-005), section 2 (**opened**): the delay of a detour is the detour's travel time minus the normal one, times the vehicles, valued at the hourly value of a person's time times the people per vehicle; extra miles are priced at a flat rate per mile. The report states the time part as a formula and the distance part in words. Indiana design manual, chapter 81 (search summary): vehicle cost = unit cost × daily traffic × detour length |
| 4. Check | The forest's range against our own counts (road 51 stations 32 and 33, road 52 station 34, the Bulgarian figures) | Our counts, opened |

**Why this answers the feedback.** The method has three factors that anyone can check. The traffic is counted,
or comes from a peer-reviewed forest with a measured error, so the range is the model's own and not our guess.
No trip rate and no decay are assumed.

**That random forests and XGBoost work for this in Europe is also published:** Sheehan, Jephcote and Gulliver
(2026, Environment International): 4,744 open count sites in 7 European countries, 51 predictors (road type,
connectivity, population, drive time, land use), R² 0.85-0.86 for both. Its modelled traffic is on Zenodo
(record 17700124, **opened**): 453 MB, licence CC BY-NC 4.0 (**non-commercial**), coverage "the study areas";
Bulgaria and Greece not confirmed. A second Europe-wide forest (Atmospheric Environment 2024) has open code.

**Counts in Europe to train our own forest on, later:**

| Source | Size | Status |
|---|---|---|
| Great Britain, Department for Transport | 46,754 count points, CSV, 2000-2025 | Licence not confirmed in the search |
| Czechia, national traffic census 2020 | 6,465 sections, XLSX | Open pages |
| Poland, general traffic measurement 2020/21 | National and regional roads, XLS | Open pages |
| UNECE E-Road census 2015 | Shapefiles for nine countries, **Bulgaria among them** | The page refused our request; a person opens it |
| France, Switzerland, Germany, Netherlands | National count data | Listed in an open collection; licences not stated |

**What changes if this is taken.** Trips that cannot be made become "people cut off", without euros. The second
headline (rise of total travel cost in the area) needs all trips, so it goes or is replaced. Requirement C4
(fit to counts) becomes "count first, published forest second, checked against our counts".

**Go or no-go, first hour of the next session.** (1) Download the ETH data; read its licence and size. (2) Do
road 51, road I-5 and road II-99 have a value? (3) Do our counts fall inside its range? Three yeses: use it.
Otherwise: counts only, and roads without a count say "traffic unknown".

**The check was run on 28 Nov 2026: no-go for euros.** The forest holds our roads and is CC BY 4.0, but its
range for a single road spans a factor of 10 to 50 and its middle value was 2 to 7 times off on five of six
roads (`docs/experiments/2026-11-28-forest-against-counts.md`). So: counts, the Gabrovo study, and otherwise
"traffic unknown". Step 2 of the table above is not used.

**Not for this weekend:** training our own forest. It needs features for thousands of count points.

## 9. The indirect cost as a whole: what can be computed, and what cannot

Added after Ivan's point that the mentor questioned the whole estimate, businesses and infrastructure included,
and not only the traffic.

| Part of the cost of a flood | Published way | Data it needs | Do we have it? |
|---|---|---|---|
| Detour cost of traffic on cut roads (indirect) | Road user cost of a detour | Counts on the road; the road network; unit values | **Yes.** Computed (decision 019) |
| Places cut off: people and businesses with no route (indirect) | Economic output exposed: people × regional output per person per day | Population grid; Eurostat regional accounts | **Yes, as an upper bound.** Eurostat 2023 (**opened**, tables `nama_10r_3gva`, `nama_10r_3popgdp`, `nama_10r_3empers`): Evros 34.5 EUR per person per day (81.8 per employed person); Burgas 27.2 (52.6); Gabrovo 29.8 (53.3) |
| Business interruption at flooded sites (direct or indirect, by author) | Models trained on company surveys (section 3) | Where the companies are, their output, how long they stop | **No.** The route is company financial statements by address; not checked whether the Bulgarian register can be read in bulk |
| Supply-chain effects in other regions (indirect) | Input-output models: ARIO, MRIA | Regional supply-and-use tables; the direct loss | **No.** In published cases the indirect loss is from under 1 % to 64 % of the direct one, so no rule of thumb is safe |
| Damage to roads (direct, not indirect) | van Ginkel et al. 2021 (**opened**): flooded length × construction cost × a share that depends on depth and flow | Flooded metres per section and road type (we compute these); cost per km by road type | **Partly.** In the text: motorways cost 11.4 million EUR per km on EU average; clean-up is 1-4 % of that in slow water, repair 10-35 % in fast water; one check against a real flood (Deggendorf 2013: 3.4 million modelled, 3.8 million paid). The values for other road types are in tables we could not read. Bridges are excluded by the paper |

- The first two rows can be computed by Sunday with data that has a named provider. The second is an amount
  exposed, not a loss: it says what a day of full standstill would be worth, which is an upper bound.
- The same paper notes that the cost of disrupted transport can exceed the direct damage to the road, and
  leaves that cost to later work. That is the part we compute.
- The mentor's point stands for rows three and four: they cannot be estimated here without data nobody has
  published.

## 10. Where the evidence of this brief is kept

The Eurostat answers behind section 9 and the road sections behind section 8 are saved in
`docs/experiments/data/`, each with its address, date and checksum in `sources.json` there.

## 11. The `supplychain` module of CLIMADA: looked at, not used

Ivan asked for a look on 28 Nov 2026. Its tutorial and the two repository pages were **opened**.

| | |
|---|---|
| What it is | `climada_petals.engine.supplychain`, part of CLIMADA, the open climate-risk platform of ETH Zürich |
| What it computes | The indirect economic impact of a direct shock, through a table of who buys from whom between countries and sectors |
| Its steps | A direct impact (hazard × exposure × damage function) is turned into shocks per country and sector (`DirectShocksSet`); then a static model (`StaticIOModel`: Leontief on the demand side, Ghosh on the supply side) or a dynamic one (`BoARIOModel`, the ARIO model) spreads it |
| Tables it reads | WIOD16 (43 countries, 56 industries), EXIOBASE3 (44 countries, 163 industries), OECD23, EORA26, through the package `pymrio` |
| Resolution | **Countries and sectors.** It has no municipalities and no roads |
| Its own cautions | Results depend strongly on how the impact is spread over sectors; the Ghosh model "has been criticized for its lack of economic plausibility"; the dynamic model's defaults are not good in general, and a run takes 2 to 45 minutes |
| Licence | **GNU GPL version 3**, for CLIMADA petals and for `pymrio` |

**Why it is not in the proof of concept.**

- It answers the gap we named as "supply-chain effects in other regions", and it is the right tool for it. But
  it works at the level of a whole country and a sector, and our flood closes one road near one town.
- It needs a direct shock per sector as its input. We would have to choose how to spread our figure over
  sectors, and the tool itself says the result hangs on that choice.
- Its licence is the GPL. Requirement X3 allows only permissive licences, and the repository is MIT.
- Nothing is installed here, and the tables are large downloads.

**How we use it honestly.** In the pitch and the README it is the named next step for that gap: "our figures
for a business, or the output exposed, are the direct shock; CLIMADA's supply-chain module would spread it
through the economy". If the team later wants only the multiplier, a Leontief inverse can be computed from a
published national input-output table in a few lines of our own code, with no GPL library.

**Tried the same evening: the Leontief step with our own code.** Eurostat's symmetric input-output table
(`naio_10_cp1700`, domestic uses, million euro; **opened** and saved) gives, with a matrix inverse in numpy:

| Country, year | Lowest | Middle | Highest | Food products | Construction | Land transport | Accommodation and food services |
|---|---|---|---|---|---|---|---|
| Greece 2015 | 1.00 | 1.56 | 2.05 | 1.85 | 1.85 | 1.67 | 1.63 |
| Greece 2020 (a pandemic year) | 1.00 | 1.50 | 1.93 | 1.82 | 1.75 | 1.58 | 1.52 |
| Bulgaria 2010 (the only year with values) | 1.11 | 1.67 | 2.40 | 2.07 | 1.86 | 1.65 | 1.66 |

A multiplier of 1.67 means: one euro less of final demand for that product goes with 0.67 euro less output at
its suppliers inside the country. It is the same step as the static Leontief model of CLIMADA's module, on a
national table. Limits: it is static and looks only at suppliers, not at customers; it is a national average;
imports are left out; it assumes that nobody finds another supplier. Code:
`docs/experiments/code/leontief_multipliers.py`; data and checksums: `docs/experiments/data/`.

## 7. Not checked

No paper in section 2 or 3 was opened in full. Section 8: the ETH data set itself (licence, size, whether our
roads are in it, its 2026 correction); the licences of the national count data. Whether the ETISplus and OpenTransportMap downloads still work.
Whether the UNECE file has a counting post on road I-5 near Gabrovo. Licences of ENACT-POP and gridded GDP.
