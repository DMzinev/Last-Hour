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
4. **Machine learning is backed up for another question** (damage and business interruption of single
   companies) and needs survey data that do not exist openly for Bulgaria or Greece (section 3).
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

Every box is a file or a requirement in `docs/SPEC.md`; none is hidden.

## 6. Tests that make it checkable

| Test | Against | Where |
|---|---|---|
| Our flooded kilometres | The Copernicus service's own figures for 19 Feb | Requirement D3 |
| The arithmetic | The worked example, by hand | C7 |
| Our traffic at two stations | Counts used for fitting | C4 |
| **Our traffic at a third station** | **A count not used for fitting (road 52)** | **Proposed; needs Ivan's yes** |
| The product code | Two earlier trials | C11 |

## 7. Not checked

No paper in section 2 or 3 was opened in full. Whether the ETISplus and OpenTransportMap downloads still work.
Whether the UNECE file has a counting post on road I-5 near Gabrovo. Licences of ENACT-POP and gridded GDP.
