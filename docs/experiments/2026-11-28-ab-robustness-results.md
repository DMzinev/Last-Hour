# A/B test: how robust is the choice between recovery options?

- Date: 28 Nov 2026, night
- Status: **preliminary.**
  - The code is throwaway experiment code (`experiments/ab-robustness/`), not the app.
  - Every parameter is Assumed. Every euro figure is for comparison between options only, not an estimate of losses.
  - The code is kept outside the repository (local folder `experiments/ab-robustness/`), like the review's own test scripts. Like the review's test numbers, these are preliminary.
  - Run by an AI assistant at a team member's request. The team member chose the test (decision robustness), allowed the downloads and chose not to include igraph.
- Scenarios: **Evros 2026**, **Tsarevo 2023** and **Gabrovo, hypothetical**.

## 1. Questions

1. **Monte Carlo draws.** Do 100, 250 or 1,000 draws recommend the same option as a reference run of 20,000 draws? How noisy are the P10 / P50 / P90 figures?
2. **Traffic formula.** Trips between settlements come from a gravity model, because there are no traffic counts (decision 004). Does the ranking of options change when trips fall with distance as 1/d, 1/d², or exp(-d/10 km)?

The decision rule follows decision 008: the option with the lowest indirect (detour) cost P50 wins; hospital access is only a flag.

## 2. Set-up

**Data (Observed unless stated otherwise):**

| | Evros 2026 | Tsarevo 2023 | Gabrovo, hypothetical |
|---|---|---|---|
| Study area | CEMS EMSR868 Orestiada AOI, Greek side + 5 km; 1,238 km² | Tsarevo municipality (OSM boundary) + 5 km; 1,114 km² | Gabrovo municipality (OSM boundary) + 5 km; 1,183 km² |
| Road network (OSM drive) | 5,503 nodes, 14,660 edges | 1,313 nodes, 3,481 edges | 4,666 nodes, 11,340 edges |
| Settlements (OSM places) | 68; 29 with a population tag; 53,793 people | 20; 18 with a population tag; 15,820 people | 211; **only 21 with a population tag**; 151,300 people (190 defaults by place type, Assumed: an overestimate) |
| Hospitals (OSM amenity=hospital) | 4: the General Hospital of Didymoteicho, a health centre, a local surgery and a military hospital | 4: one is a polyclinic, three have no name | 9: one is a historic partisan medical dugout |
| Hazard | CEMS observed flood, 19 Feb 2026 (Sentinel-1), Observed | All road crossings of rivers and streams treated as cut: **a worst case, Assumed** | JRC 100-year flood map (Modelled), 100 m grid |
| Cut sites (cut edges grouped within 50 m) | 12 | 28 | 4 |

**Method:**

1. Cut edges are grouped into sites. An edge is cut if it touches the hazard at all (no 20 m rule, no special handling of bridges).
2. The 6 sites with the largest detour-cost benefit of reopening each one alone are the ones the options act on; the others stay closed in every option.
3. Four recovery options, as test fixtures (Assumed), each with one crew:

   | Option | Order |
   |---|---|
   | O1 access first | By the benefit for hospital access |
   | O2 traffic first | By the detour-cost benefit of each site alone |
   | O3 temporary first | Two temporary bypasses (half speed) on the top access sites, then repairs in O1 order |
   | O4 nearest first | By distance from the largest settlement |

4. Each network state is evaluated once and cached (scipy shortest paths).
5. The Monte Carlo then only re-weights the cached states, with the same random draws for all options (common random numbers).
6. Money = avoidable detour cost over 120 days, above the end state.

**Parameters (Assumed; triangular min / most likely / max):**

| Parameter | Value |
|---|---|
| Value of time | 8 / 12 / 18 EUR per vehicle-hour |
| Cost per km | 0.20 / 0.30 / 0.45 EUR |
| Traffic factor | 0.5 / 1.0 / 1.5 |
| Repair per site | 10 / 21 / 45 days |
| Temporary bypass | 2 / 4 / 8 days |
| Trips between settlements | 0.3 per person per day |
| A trip that cannot be made | 3 hours |
| Hospital limit | 30 minutes |

## 3. Results

### Test 1: number of Monte Carlo draws (traffic formula 1/d²; 30 repeats per size)

| Scenario | Draws | Same best option as the reference | Same full ranking | CV of P10 | CV of P50 | CV of P90 | ms per run |
|---|---|---|---|---|---|---|---|
| Evros 2026 | 100 | 100 % | 100 % | 4.6 % | 3.6 % | 4.3 % | 0.19 |
| Evros 2026 | 250 | 100 % | 100 % | 2.9 % | 2.4 % | 2.6 % | 0.23 |
| Evros 2026 | 1,000 | 100 % | 100 % | 1.5 % | 1.1 % | 1.4 % | 0.43 |
| Tsarevo 2023 | 100 | 100 % | 100 % | 4.9 % | 3.0 % | 3.5 % | 0.19 |
| Tsarevo 2023 | 250 | 100 % | 100 % | 3.1 % | 2.5 % | 2.4 % | 0.22 |
| Tsarevo 2023 | 1,000 | 100 % | 100 % | 1.7 % | 1.0 % | 1.1 % | 0.44 |
| Gabrovo, hypothetical | 100 | 100 % | 97 % | 5.7 % | 4.3 % | 5.5 % | 0.16 |
| Gabrovo, hypothetical | 250 | 100 % | 100 % | 4.2 % | 3.0 % | 3.1 % | 0.29 |
| Gabrovo, hypothetical | 1,000 | 100 % | 100 % | 1.8 % | 1.5 % | 1.6 % | 0.38 |

CV = the spread of the figure across the 30 repeats (standard deviation / mean).

### Test 2: traffic formula (5,000 draws each)

| Scenario | Formula | Ranking (best first) | Best option: P10 / P50 / P90, EUR | Best option wins in |
|---|---|---|---|---|
| Evros 2026 | 1/d | O3 < O2 < O1 < O4 | 85 k / 125 k / 173 k | 100 % of draws |
| Evros 2026 | 1/d² | O3 < O2 < O1 < O4 | 66 k / 96 k / 133 k | 100 % |
| Evros 2026 | exp(-d/10 km) | O3 < O2 < O1 < O4 | 71 k / 105 k / 146 k | 100 % |
| Tsarevo 2023 | 1/d | O3 < O1 < O2 < O4 | 5.57 M / 8.36 M / 11.69 M | 94 % |
| Tsarevo 2023 | 1/d² | O3 < O1 < O2 < O4 | 4.97 M / 7.43 M / 10.36 M | 97 % |
| Tsarevo 2023 | exp(-d/10 km) | O3 < O1 < O2 < O4 | 5.80 M / 8.69 M / 12.15 M | 97 % |
| Gabrovo, hypothetical | 1/d | O3 < O1 < O2 < O4 | 0.94 M / 1.53 M / 2.39 M | 100 % |
| Gabrovo, hypothetical | 1/d² | O3 < O1 < O2 < O4 | 0.37 M / 0.59 M / 0.93 M | 100 % |
| Gabrovo, hypothetical | exp(-d/10 km) | O3 < O1 < O2 < O4 | 0.59 M / 0.95 M / 1.49 M | 100 % |

The ranking is identical for the three formulas in every scenario (Kendall tau = 1.00).

### Evros 2026, 19 Feb: which closures matter

| Site | Road | Cut edges | Detour cost recovered by reopening it alone |
|---|---|---|---|
| 0 | Agias Paraskevis street (secondary) | 2 edges, 1.4 km of edge length | 7,930 of 8,434 EUR per day (94 %) |
| 1 | EO51 Ardanio - Orestiada (trunk, with a bridge) | 14 edges, 15.2 km of edge length | 7,375 of 8,434 EUR per day (87 %) |
| Next 4 sites | - | - | 277 EUR per day or less each |

- The flood state costs about 8,400 EUR per day in detours (Assumed parameters). 2,128 people (OSM population) lose a hospital within 30 minutes, if all four OSM "hospitals" are counted.
- The two roads are **substitutes**: reopening either one recovers most of the loss. These are the same two roads south of Didymoteicho that the plan review found on 27-28 Nov (its section 9.3), found here independently with different code and data.
- "Edge length" is the length of each graph edge that touches the water, not the flooded length. The review measured about 500 m (EO51) and 157 m (Agias Paraskevis) under water.

## 4. What this shows

1. **250 draws are enough to choose; 1,000 to show.**
   - The recommended option never changed, even at 100 draws.
   - The noise in P50 is 2.4-3 % at 250 draws and 1-1.5 % at 1,000.
   - Once the network states are cached, the draws cost less than a millisecond, so the number of draws is not a constraint.
2. **The traffic formula does not change the choice, but it changes the euros a lot.**
   - The P50 of the best option moves by 30 % in Evros, 17 % in Tsarevo and 2.6x in Gabrovo between formulas.
   - So the euro figure needs a real anchor (decision 008: 1 h per scenario for a real traffic value), or it should be shown as a relative index.
   - This matches the plan review's preliminary Evros test: euros spread 3.1x, while the relative rise of network cost stays within 8.8-11 %.
3. **Ordering by the benefit of each crossing alone is not reliable.**
   - O2 (traffic first, by single-site benefit) came 3rd of 4 in Tsarevo and Gabrovo, and 2nd in Evros. It was never best.
   - In Evros the two key roads substitute for each other, so their single-site benefits cannot be added.
   - Crossings interact, so the order must be judged on the whole timeline. This supports replacing priority F with an exact best order.
4. **Temporary bypasses win.** O3 was best in every scenario and every formula, as in the worked example.
5. **OSM data need cleaning before any hospital flag is shown.**
   - In Evros only one of the four OSM "hospitals" is a general hospital.
   - Hospitals must be chosen by hand, and population needs a better source (GHS-POP was proposed in the plan review).

## 5. Limits

- **Evros:** repair days are invented. The review notes that the roads reopen when the water drains, so in Evros the options only test the method; they are not a real recovery question.
- **Tsarevo:** the hazard is a worst case (every river crossing in the municipality is cut). Real closure records are not yet collected.
- **Gabrovo:** the hazard uses a 100 m grid, which finds only 4 cut sites in the narrow Yantra valley.
- The four options are generic test fixtures, not the team's options.
- Sites not acted on stay closed for the whole horizon. The figures are avoidable costs above that end state.
- Graph edges are cut by plain intersection with the hazard, without the planned 20 m rule or bridge handling.
- The Evros graph stops at the study area, so some detours may be missing (the review warns of the same limit).
- No result here has been checked against the field.

## 6. How to run it again

From `experiments/ab-robustness/`:

```
python -I -X utf8 prep_data.py t1 g1 e1
python -I -X utf8 run_ab.py t1 g1 e1
python -I -X utf8 make_tables.py
```

The first step downloads OSM data through Overpass and is slow (about 10-30 minutes per scenario on 28 Nov 2026).
