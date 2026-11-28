# Interface concept: the picture on the map, the numbers in charts and tables

- Date: 28 Nov 2026, night
- Status: **draft proposal, not approved**, written by an AI assistant at a team member's request.
- **Decided by the team member in chat (decision 009):**
  - the users: state institutions and private companies;
  - the map for the qualitative picture;
  - charts and tables for the numbers, broken down by cost type;
  - simple enough for any professional user.
- **Taken from the teammate's UI brief** (`docs/reviews/2026-11-27-plan-review-and-model-proposal.md`, sections 6.4 and 9.6): one screen, line patterns not colour alone, labels and sources on hover, the "hypothetical scenario" banner, the date slider, a static page, export.
- **Added by decision 011 (28 Nov 2026):** the "check first" block and the Galileo field report are on the main screen. They are not drawn in the layout below; see `docs/plan/2026-11-28-plan-revision-4.md`, sections 3 and 4.
- **Everything else is this document's proposal:** the layout, the importance classes, the two headline numbers, the chart and table design, and the examples of users.

## 1. Principle

- **Users:** professional organisations - state institutions (for example civil protection, the road agency, municipalities) and private companies (for example transport and logistics firms, insurers). The examples are to confirm with the team.
- **One screen.** A professional who has never seen the app understands it in ten seconds.
- **The map shows the picture (qualitative). Charts and tables show the numbers (quantitative).** No numbers on the map; no map in the tables.
- **Few controls:** scenario, date (Evros only), recovery option.
- **Plain words everywhere.** Every number has its label (Observed, Derived, Modelled, Assumed) and its source on hover.

## 2. Layout

```
+-----------------------------------------------+-------------------------------+
| Scenario: [Evros 2026 v]   Date: |--o----| 19 Feb   "Real event" / "Hypothetical scenario" |
+-----------------------------------------------+-------------------------------+
|                                               |  HEADLINE                     |
|                  MAP                          |  Network travel cost: +X %    |
|            (qualitative)                      |  Indirect cost per day:       |
|                                               |  A-B EUR (most likely C)      |
|                                               +-------------------------------+
|                                               |  CHART: cost by type,         |
|                                               |  per recovery option          |
|                                               +-------------------------------+
|                                               |  TABLE: cost by type          |
|                                               |  [Export CSV]                 |
+-----------------------------------------------+-------------------------------+
| One sentence: "Closing EO51 and Agias Paraskevis together adds most of today's cost." |
+---------------------------------------------------------------------------------+
```

The sentence in the last row only shows the form: its content is produced from the results.

## 3. The map (qualitative)

| Layer | What it shows | How it is drawn |
|---|---|---|
| Water | Where the water is, in two depth classes: **shallow** (below 0.3 m, passable slowly) and **deep** (0.3 m or more, closed) | Two shades of blue; label "Observed extent, Modelled depth" (Evros) or "Modelled" (Gabrovo) |
| Roads | Each section: **open**, **slow**, **closed**, **unclear** (for example a bridge over the water) | Line pattern **and** colour (solid, dashed, crossed, dotted), so it also works in black and white |
| Importance of closures | Which closures matter most: **high**, **medium**, **low** | Line width by class. The class comes from the cost of one more day of that closure. The numbers are broken down by cost type, not by closure, so the class is all the map shows |
| Settlements | Names only | Small labels |
| Banner | "Real event" (Evros 2026, Tsarevo 2023) or "Hypothetical scenario" (Gabrovo) | Always visible |

**Hover on a road section:** status, depth class, source and label. **No euro figures on the map.**

## 4. The numbers (quantitative), broken down by cost type

**The three cost types** (decision 009). All are Assumed unless the traffic is calibrated (decision 008):

| Cost type | What it is | How it is computed |
|---|---|---|
| **Lost time** | Extra hours on longer or slower routes | extra vehicle-hours × value of time |
| **Extra kilometres** | Extra distance driven on detours | extra vehicle-km × cost per km |
| **Trips that cannot be made** | Trips with no route left | number of such trips × fixed hours per trip × value of time |

**Headline (two numbers):**

1. Rise of total travel cost in the network, in %. It does not depend on the unknown total number of trips (review 6.1.6).
2. Indirect cost per day in EUR, as a range: "between A and B, most likely C".

**Chart: cost by type, per recovery option.**

- A stacked bar for each option (2-4 options): lost time, extra km, trips that cannot be made.
- A whisker on the total for P10-P90.
- Under the chart, one sentence: "Option A beats B in N % of draws."

**Table: cost by type.**

| Cost type | Per day now (P10 / P50 / P90) | Option A, total | Option B, total | Label |
|---|---|---|---|---|
| Lost time | ... | ... | ... | Assumed |
| Extra kilometres | ... | ... | ... | Assumed |
| Trips that cannot be made | ... | ... | ... | Assumed |
| **Total** | ... | ... | ... | Assumed |

- **Export:** the table as CSV, and a one-page brief for printing (review 6.4).
- **Not on the screen:** hospital access, NACH (unless there is time), other hazards, other cost categories.

## 5. What the engine must give the screen

One results file per scenario (`results/<scenario>.json`), precomputed (static page, review 6.4):

| Block | Fields |
|---|---|
| Per road section | status, depth class, importance class (from the cost of one more day), source, label |
| Per state (date or step) | lost time, extra km, trips that cannot be made: P10 / P50 / P90 each; rise of network travel cost in % |
| Per option | totals by cost type (P10 / P50 / P90); share of draws in which it beats each other option |
| Per number | label and source |

**Note for the engine:** the A/B test code counts trips that cannot be made as extra hours. The app must keep them as a separate cost type.

## 6. How to check the design before building it

1. Draw the screen on paper with the numbers of the worked example (`docs/spec/2026-11-28-technical-proposal-refined.md`, section 6).
2. Show it to one person outside the team for ten seconds. Ask: "What does this flood cost per day, and where?"
3. If they cannot answer, simplify before writing code.
