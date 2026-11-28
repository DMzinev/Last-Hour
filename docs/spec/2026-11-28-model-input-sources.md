# Where the inputs of the gravity model and the Monte Carlo come from

- Date: 28 Nov 2026
- Status: summary of the existing documents; no new decision. Not reviewed by the team.
- **Out of date in part (28 Nov 2026, afternoon):** traffic counts and sourced money values were found later
  the same day. See `docs/spec/2026-11-28-final-idea.md`, sections 2 and 4, and decision 014.
- Short answer: only the road network is real data (OpenStreetMap). Every other input to the gravity
  model and the Monte Carlo is an assumption, and the documents label it so.

## 1. Gravity model (trips between settlements)

Sources: `docs/decisions/004-traffic-gravity-proxy.md`; `docs/plan/2026-11-27-approved-plan.md`
(lines 110 and 163); `docs/stack.md` (line 26).

| Input | Source | Status |
|---|---|---|
| Population per settlement | OSM `population` tags. Candidate: JRC GHS-POP R2023A (100 m grid). Greek 2021 census (ELSTAT) only if found and verified | OSM tags are incomplete. GHS-POP is *planned, to verify* in `docs/stack.md`, and is itself a **modelled** dataset |
| Distance or travel time between settlements | Shortest paths on the OSM road graph (OSMnx and networkx) | Derived from real data |
| Trip rate | 0.3 vehicle trips per person per day (parameter register, refined proposal) | Assumed |
| Distance decay | 1/d, 1/d² or exp(-d/10 km), compared in `docs/experiments/2026-11-28-ab-robustness-results.md`. The earlier Gabrovo prototype used exponential decay of 0.05 per minute (band 0.02-0.10) | Assumed, not calibrated |
| Road-class factor | Named in the plan; no value given | Assumed |

**No calibration.** Calibration would tune the decay and the trip rate until the model's flows match
observed traffic counts. On 27 Nov 2026 no open counts were found for the study areas:

- Bulgaria, Road Infrastructure Agency: counters exist, no open dataset found.
- Greece, Egnatia Odos SA: publishes motorway data; nothing found for the Evros axis.
- UNECE E-Road Traffic Census 2020: the page blocks automated access; not checked.

Decision 008 later allowed up to 1 h per scenario to look for one real annual average daily traffic
value per main road. The documents do not record that this search has been done.

## 2. Monte Carlo

The Monte Carlo is not a data source. It carries the uncertainty of the inputs through to the result:
each draw takes one value per parameter from a triangular min-likely-max distribution and recomputes the
loss. The same draws are used for every option (common random numbers). The ranges come from the one
parameter register in `docs/spec/2026-11-28-technical-proposal-refined.md` (section 8):

| Parameter | Min | Likely | Max | Unit |
|---|---|---|---|---|
| Value of time | 8 | 12 | 18 | EUR per vehicle-hour |
| Cost per km | 0.20 | 0.30 | 0.45 | EUR/km |
| Traffic factor on the gravity proxy | 0.5 | 1.0 | 1.5 | - |
| Repair of a crossing | 10 | 21 | 45 | days |
| Temporary bypass | 2 | 4 | 8 | days |

The refined proposal calls these "starting points for the team to agree on, not findings".
`docs/log/2026-11-28-session-log.md` lists "sources for the value of time and the cost per km" as
**to verify**.

## 3. What this means for results and the pitch

- The euro figures show the **size of the loss under stated assumptions**. They are not estimates
  fitted to data.
- A Monte Carlo range shows how sensitive the result is to the chosen ranges; it does not make an
  assumed input more accurate.
- This is why decision 004 keeps money labelled Assumed, and why the A/B test asks whether the
  **ranking of options** holds, not whether the euro value is right.

## 4. Open gaps, smallest first

1. A cited source for the value of time and the cost per km. A juror is likely to ask where 12 EUR/h
   comes from. Places to look (not checked): national transport cost-benefit-analysis guidelines;
   the EU handbook on the external costs of transport.
2. One observed daily traffic count on a main road per scenario, to anchor the gravity proxy
   (decision 008, up to 1 h per scenario).
3. Confirm the population source (OSM tags or GHS-POP) and its licence in `docs/stack.md`.
