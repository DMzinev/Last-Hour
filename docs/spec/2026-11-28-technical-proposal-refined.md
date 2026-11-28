# "The Next Hour" - refined technical proposal (before coding)

- Date: 28 Nov 2026, early morning
- Status: **draft for the team.** Not yet reviewed. Revised the same morning after decision 008: indirect costs lead, hospital access is secondary, NACH is back in the core.
- **Later the same night, decision 009 replaced parts of this file.**
  - The team follows the teammate's plan (`docs/reviews/2026-11-27-plan-review-and-model-proposal.md`).
  - No hospital access in the demo; NACH only if time; priority F dropped.
  - Water depth decides passability (below 0.3 m slow, 0.3 m or more closed).
  - The numbers are broken down by cost type.
  - Sections 1-4 and 8 below still mention the hospital flag, NACH and F: read them with decision 009.
  - The glossary, the worked example (section 6), the data contract and the practices (section 9) still apply.
- Based on:
  - the team's technical solution "Следващият час" (`context/tehnichesko-reshenie.docx`, 11 Aug 2026);
  - decisions 001-007;
  - the approved plan (revision 3; this file does not change it).
- Author: an AI assistant, at a team member's request. The glossary, the worked example (all numbers Assumed), the data contract and the practices are proposals, not team decisions.
- Purpose: settle the idea **before** anyone writes code, so the team does not go round in circles later.
  - Sections 1-8: the cleaned-up method.
  - Section 9: the practices to run first, about 90 minutes in total.

Scenario names used here:

| Name | Code in older files | Type |
|---|---|---|
| **Evros 2026** | E1 | Real flood, Greece; CEMS satellite maps |
| **Tsarevo 2023** | T1 | Real flood, Bulgaria; no CEMS map |
| **Gabrovo (hypothetical)** | G1 | Modelled 100-year flood (JRC) |

## 1. The idea in three sentences

1. **User:** the duty officer of civil protection or the road agency, in the first days after a flood.
2. **Question:** "What will this flood cost us indirectly - outside the flooded area - if a road stays cut another day, and which recovery order costs the least?"
3. **What they see:** one screen.
   - A map of cut and probable cut crossings, coloured by indirect cost per day.
   - A "check first" list.
   - 2-4 recovery options, each with:
     - the indirect cost as a range in EUR;
     - how wrong one assumption must be to change the choice;
     - a hospital-access flag (secondary information).

## 2. What changes compared with the original proposal

| Topic | Original proposal (Aug 2026) | Refined | Why |
|---|---|---|---|
| Lead criterion | Three indicators combined into priority F | **Indirect cost in EUR leads** (detour cost, indicator B). Hospital access is a secondary flag. NACH is in the core, inside priority F | The team's key idea is indirect loss estimation (decision 008) |
| Two rankers | Priority F per site **and** option comparison | **F (B, C and NACH) proposes a default repair order. The option timeline, ranked by indirect cost, decides** | Two competing rankings confuse the user and the team |
| Traffic | Proxy (population, road class) | Proxy, **calibrated with a real traffic value on the main roads if one is found in 1 h** per scenario | Money is the key result, so it needs a real anchor (decision 008) |
| "What to check first" | Future development (section 3.8) | **Core feature**, the innovation | It is the link to the field and to Galileo |
| Galileo | Crew positions, possibly simulated | Field report with GNSS metadata, an interference flag and a GPX detour, as a **labelled replay** | Honest and buildable; no OSNMA claim |
| Services | Hospitals, fire stations, schools, pharmacies, as criterion C | **Hospitals only, as a secondary flag** in the demo | Indirect costs lead; access to services is a next feature |
| Indirect cost categories | Detours, lost working time, stopped production | **Detours only** in the demo (time, km, trips that cannot be made) | The only category with data behind it; the others need assumed shares and wages |
| Stock depletion | Second time phase | A parameter with a range, off by default | No inventory data |
| Currency | Leva | **EUR** (Bulgaria uses the euro since 1 Jan 2026) | Current currency |
| Data status labels | confirmed / probable / assumed | **Observed, Derived, Modelled, Assumed** for numbers; **open, probable cut, confirmed cut, temporary** for crossings | The same labels everywhere |
| Validation | "A past flood", not chosen | Evros 2026: own Sentinel-1 map vs CEMS map. Tsarevo 2023: derived probable crossings vs real closure records | Both are real checks we can run |
| Cases | One case, to be chosen | Three scenarios, one pipeline (decision 003) | Story: why (Tsarevo), how (Evros), what next (Gabrovo) |
| Tools | cityseer, pandana, r5py, igraph | OSMnx, geopandas, networkx or scipy, numpy, momepy (NACH); cityseer (AGPL) and igraph (GPL) avoided | Permissive licences; no Java |

## 3. Glossary (use these words, and only these)

| Word | Meaning |
|---|---|
| **Edge** | One road segment between two junctions in the OSM graph |
| **Crossing** (site) | A group of cut edges next to each other (within 50 m) that a crew repairs as one job. The unit of all decisions |
| **Crossing status** | `open`, `probable cut` (from a hazard map), `confirmed cut` (from a field report or a record), `temporary` (bypass at reduced speed) |
| **State** | The set of crossing statuses on one day. Each state is computed once and cached |
| **Action** | One job by one crew: `repair` or `temporary` on one crossing, with a duration range |
| **Option** | An ordered list of actions, for example "temporary on X1, then repair X2, then repair X1" |
| **Timeline** | The sequence of states an option goes through, day by day, up to the horizon |
| **Indirect cost** (indicator B) | **The key result.** Extra generalised travel cost per day, EUR: trips × (value of time × extra hours + cost per km × extra km), plus trips that cannot be made at a fixed value. Always a range; labelled Assumed unless the traffic is calibrated |
| **NACH** (indicator A) | Normalised angular choice on the dual graph (space syntax): how much a road segment carries the simplest routes of the whole network. Used in priority F, not in money |
| **Priority F** | (w_B·B̂ + w_C·Ĉ + w_A·Â) / (cost × duration), with adjustable weights. It proposes the default repair order; it does not decide |
| **Hospital flag** (indicator C, secondary) | People who reached a hospital within 30 min before the flood and cannot now. Summed over days: **person-days**. Shown next to each option; never turned into money; does not rank |
| **Check first** | A probable crossing whose real status changes which option is best |
| **Switching value** | The value of one assumption at which the best option changes |
| **Scenario** | A folder of data in the agreed format (section 7). The code knows nothing else about it |

## 4. The method, step by step

| Step | Input | Output | Label of the output |
|---|---|---|---|
| 1. Hazard | CEMS delineation (Evros 2026); own Sentinel-1 map or river crossings (Tsarevo 2023); JRC 100-year map (Gabrovo) | Flood polygons per date, or river lines | Observed / Derived / Modelled |
| 2. Cut status | Hazard + road graph + field reports | Crossings with a status | Derived; `confirmed` from a report or record |
| 3. Baseline | Road graph, settlements, hospitals | Travel times and distances before the flood | Derived (OSM) |
| 3b. NACH | Road graph (dual, angular) | NACH per segment; priority F per crossing | Derived (OSM) |
| 4. State evaluation | One state | Per day: extra vehicle-hours and km (per traffic formula), people without timely hospital | Derived + Assumed traffic (Observed where calibrated) |
| 5. Options | 2-4 options (user input, plus a default order from F) | Timelines; indirect cost P10 / P50 / P90; hospital person-days | Assumed ranges |
| 6. Check first | Probable crossings + options | Crossings whose status changes the best option | Derived |
| 7. Field report | Report form or replay | New `confirmed` status; recompute from step 4 | Simulated replay (Evros, Gabrovo); real records (Tsarevo) |
| 8. Decision screen | All of the above | Ranked options, flags, switching values | Mixed, each number labelled |

**Decision rule (one rule, written down before coding):**

1. Prefer the option with the lowest indirect cost P50.
2. Show its P10-P90 range, the runner-up and the switching value.
3. Show the hospital flag next to each option. If the recommended option leaves clearly more people without timely hospital access than the runner-up, say so in one line. It does not change the ranking.
4. The app recommends; the officer decides.

**No double counting:**

- Money in the demo is only the extra travel cost (B).
- A trip that cannot be made is valued once, at a fixed number of hours (Assumed).
- Hospital access is never added to money.

## 5. Scenarios

| | Evros 2026 | Tsarevo 2023 | Gabrovo (hypothetical) |
|---|---|---|---|
| Hazard | CEMS EMSR868 Orestiada: 19 Feb (Sentinel-1), 24 Feb (Sentinel-1), 26 Feb (TerraSAR-X), 27 Feb (ICEYE) | Own Sentinel-1 map, 28 Aug / 9 Sep 2023 (2 h time box); fallback: OSM river crossings | JRC 100-year flood map (CC BY 4.0) |
| Field reports | Simulated replay | Real closure records (API, municipality, media), each with a source | Simulated replay |
| Validation | Own Sentinel-1 map vs CEMS map (overlap, IoU) | Probable crossings vs real closures (how many real closures we flagged) | None: hypothetical |
| Screen label | "Real event" | "Real event" | "Hypothetical scenario" on every view |

The data for all three is being prepared now for the A/B test (`experiments/ab-robustness/`).

## 6. Worked example by hand (the first test)

A toy network that everyone on the team can check on paper. **All numbers are Assumed and illustrative.** When coding starts, this becomes the first unit test: the code must give exactly these numbers.

**Network:**

- Town A has the hospital. Village B has 400 people; village C has 300.
- A-B direct over crossing **X1**: 15 min, 12 km.
- A-C direct over crossing **X2**: 20 min, 15 km.
- B-C: 15 min, 10 km (no crossing).

**Trips per day:** A-B 300, A-C 200, B-C 50.

**Parameters:**

- value of time 12 EUR per vehicle-hour; cost 0.30 EUR/km;
- a trip that cannot be made counts as 3 h;
- a temporary bypass runs at half speed;
- hospital limit: more than 30 min means "not timely".

**States, per day:**

| State | A-B trips | A-C trips | Money per day | People without timely hospital |
|---|---|---|---|---|
| X1 and X2 cut | cannot be made | cannot be made | 500 × 3 h × 12 = **18,000 EUR** | B and C cut off: **700** |
| X1 open, X2 cut | normal | via B: +10 min, +7 km → 200 × (2 + 2.1) | **820 EUR** | C at 30 min (timely): **0** |
| X1 cut, X2 open | via C: +20 min, +13 km → 300 × (4 + 3.9) | normal | **2,370 EUR** | B at 35 min: **400** |
| X1 temporary, X2 cut | +15 min → 300 × 3 = 900 | via B: +25 min, +7 km → 200 × (5 + 2.1) = 1,420 | **2,320 EUR** | C at 45 min: **300** |
| X1 temporary, X2 open | +15 min → 900 | normal | **900 EUR** | **0** |

**Options (one crew; repair X1 6 days, repair X2 3 days, temporary X1 1 day):**

| Option | Timeline | Money | Person-days without timely hospital |
|---|---|---|---|
| O1 X2 first | 3 days both cut (54,000) + 6 days X1 cut (14,220) | **68,220 EUR** | 2,100 + 2,400 = **4,500** |
| O2 X1 first | 6 days both cut (108,000) + 3 days X2 cut (2,460) | **110,460 EUR** | **4,200** |
| O3 temporary X1, then X2, then repair X1 | 1 day both cut (18,000) + 3 days X1 temp, X2 cut (6,960) + 6 days X1 temp (5,400) | **30,360 EUR** | 700 + 900 = **1,600** |

**What the example shows:**

- Ranked by indirect cost: **O3 (30,360) < O1 (68,220) < O2 (110,460)**. O3 is recommended.
- O1 is cheaper than O2 but leaves more people without timely hospital access (4,500 vs 4,200 person-days). The hospital flag shows this without changing the ranking.
- O3 also has the best hospital flag: temporary measures matter.
- **Switching value:** O1 beats O2 on money only while repair of X1 takes more than **3.3 days**. Solve 54,000 + 2,370·d = 18,000·d + 2,460, which gives d = 3.30.
- **Check first:** if X2 were in fact undamaged, "X2 first" would make no sense. The status of X2 changes the decision, so X2 is a "check first" crossing.

## 7. Data contract: one scenario folder

Agree on this format first. Then the data, model and app people can work in parallel; the app person starts on fake data in the same format.

```
data/<scenario>/
  scenario.json        name, type (real | hypothetical), dates, hospital limit (min), CRS, sources
  network.graphml      OSM drive network, UTM 35N; edge fields: length (m), travel_time (s), highway, bridge
  settlements.geojson  name, population, pop_label (Observed | Assumed)
  hospitals.geojson    name
  hazard_<date>.geojson  geometry, label (Observed | Derived | Modelled), source, acquisition_time
  field_reports.csv    time, crossing_id, status, source, gnss_constellations, galileo_used,
                       osnma_status, position_accuracy_m, label (real record | simulated)
  options.csv          option, step, crossing_id, action (repair | temporary), days_min, days_likely, days_max, crew
```

**Output of the model, read by the app:** `results/<scenario>.json`.

- Per option: money P10 / P50 / P90, person-days, flags, switching values.
- The "check first" list.
- Every number with its label.

## 8. Contract between the tracks

| Part | Takes | Gives | Track |
|---|---|---|---|
| Scenario loader | A scenario folder | Graph, settlements, hospitals, hazard, reports | Data |
| Cut status | Hazard, graph, field reports | Crossings with a status and a label | Data |
| Traffic calibration | Real traffic value on a main road, if found | Scaling of the proxy on that road, labelled Observed | Data |
| NACH and priority F | Graph (dual, angular), B and C per crossing | NACH per segment; F per crossing; default repair order | Model |
| State evaluator | A state | Per-day extra hours, extra km, people without timely hospital (cached) | Model |
| Options and Monte Carlo | `options.csv`, evaluator, parameters | Timelines, ranges, ranking, switching values | Model |
| Check first | Probable crossings, options | Ranked list | Model |
| Field report and GPX | Report form or replay | Rows for `field_reports.csv`; GPX detour | App and Galileo |
| Decision screen | `results/<scenario>.json`, layers | Map, list, options panel | App and Galileo |

**One parameter register** (all Assumed; one table, one file later, no numbers hidden in the code):

| Parameter | Min | Likely | Max | Unit |
|---|---|---|---|---|
| Value of time | 8 | 12 | 18 | EUR per vehicle-hour |
| Cost per km | 0.20 | 0.30 | 0.45 | EUR/km |
| Traffic factor on the proxy | 0.5 | 1.0 | 1.5 | - |
| Trips between settlements | | 0.3 | | vehicle trips per person per day |
| Repair of a crossing | 10 | 21 | 45 | days |
| Temporary bypass | 2 | 4 | 8 | days |
| Value of a trip that cannot be made | | 3 | | hours |
| Hospital limit | | 30 | | minutes |
| Horizon | | 120 | | days |

These are the values used in the A/B test. They are starting points for the team to agree on, not findings.

## 9. Practices to run before coding (about 90 minutes)

| # | Practice | What the team does | Output | Time |
|---|---|---|---|---|
| 1 | **Demo script first** ("working backwards") | Write the 3-minute demo, screen by screen, in the order of the pitch. Any feature not in the script is not built | `docs/presentation/demo-script.md` | 20 min |
| 2 | **One glossary** | Read section 3 aloud; fix any word the team uses differently | Section 3 agreed | 10 min |
| 3 | **Worked example by hand** ("specification by example") | Each person checks one row of section 6. Disagreements show misunderstandings now, not at 3 a.m. | Section 6 agreed; it is the first test | 15 min |
| 4 | **Data contract first** | Agree on section 7. The data person makes one tiny fake scenario in this format in 30 min, so the app and model people can start at once | Fake scenario folder | 15 min (+30 min by one person) |
| 5 | **Parameter register** | Agree on the table in section 8, or change it once, now | One table | 10 min |
| 6 | **Pre-mortem** | "It is Sunday 16:00 and we failed. Why?" Each person writes 3 reasons; fix the top 3 in the plan | 3 changes or confirmations | 15 min |
| 7 | **Walking skeleton** (first coding task) | The thinnest end-to-end path on Evros 2026: one date, two options, no Monte Carlo, a plain map. Everything else is added to a running whole | Running skeleton by Sat 10:00 | first coding block |
| 8 | **Spikes with a time box** | Unknowns are tried in a fixed time and then decided: Tsarevo Sentinel-1 map (2 h), CDSE login, JRC resolution in Gabrovo | Keep or fall back, recorded in `docs/decisions/` | as in the plan |
| 9 | **Parking lot** | New ideas during the weekend go to a list, not into the code | `docs/log/parking-lot.md` | ongoing |
| 10 | **Feature freeze** | No new features after Sat 21:00; only fixes and the demo | - | - |

**Rules that stop going round in circles:**

- **One question, one owner, one time box.** If it is not settled in its time box, take the simpler option and record it.
- **Decisions in writing** (`/hk-decision`). Do not reopen one unless new facts appear.
- **The worked example is the referee.** When two people disagree about a formula, the toy network decides.
- **Contract before code.** A track may change its own inside freely, but not the folder format or the outputs, without telling the others.

## 10. Open points to settle in the 90 minutes

1. The decision rule in section 4: lowest indirect cost P50, hospital flag shown but not ranking. Is this right for the user?
2. The parameter values in section 8, and who spends the 1 h per scenario looking for real traffic values on the main roads.
3. The NACH formula: check it against Hillier, Yang and Turner (2012) before coding. Agree on the weights w_B, w_C, w_A in F.
4. Who owns each track, the Tsarevo closure list, and the demo script.
5. The default options for each scenario: the team writes 2-4 per scenario in `options.csv` form. The A/B test uses four generic ones: access first, traffic first, temporary first, nearest first.
6. How many Monte Carlo draws, and which traffic formula. **Waiting for the A/B test results** (`experiments/ab-robustness/`).

## 11. What we will not claim

- An instant damage assessment: image availability and processing time are separate.
- Validated euro losses: there are no traffic counts and no repair costs.
- Authenticated Galileo positions (OSNMA).
- That the Gabrovo scenario happened: it is hypothetical.
