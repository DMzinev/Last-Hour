# The Next Hour: the final idea in one file

- Date and time: 28 Nov 2026, 12:36 EET. Version 8, 12:49 (the gap rules of section 8b are now decisions 17-21; earlier versions were written between 11:50 and 12:35 the same day). Since version 5 it widens the users and replaces the business model after a mentor's feedback (decision 015).
- Status: **the decisions of section 0 are taken by a team member** (instruction in chat on 28 Nov 2026: "take
  the best decisions"). They are recorded in `docs/decisions/014-final-idea.md`, `015-three-audiences-two-ways-to-pay.md` and
  `016-rules-that-close-four-gaps.md`. The other developer has not
  yet seen them. Decision 7 changes how decision 003 is applied and waits for that developer's yes.
- Corrected on 28 Nov 2026, 13:31, after the document review (decision record 018): section 0, row 8;
  section 2, the labels of the sourced inputs; section 4, the road 51 counts; section 8b, gaps 1 and 3.
- **Replaced in part by decision record 019 (28 Nov 2026):** the trip estimate between places (gravity model), its
  fit to the counts and the hours for a trip that cannot be made no longer describe the method. This concerns
  section 0, rows 8, 17, 18 and 20, and sections 2, 4 (the use of the counts) and 8b. The cases, the sources
  and the business model stand. Decision record 020 adds the output exposed in places cut off and names the
  two parts that are not computed.
- Why one more file: the specification says what to build. It does not hold the business model, a checked list
  of the space data, or the two models written out once. This file adds those three. Everything else points to
  `docs/SPEC.md`, `docs/TASKS.md` and decisions 001-013.
- Built from: all files under `docs/`, the team's two August documents, the 28 Nov summary, the two trial runs,
  and the public sources of section 9.
- Labels: **Observed**, **Derived**, **Modelled**, **Assumed**, as in the specification. **Checked** means the
  page or file was opened and read on 28 Nov 2026 in this session. **Search summary** means found by a web
  search and not opened.

## 0. Decisions

| # | Decision | Reason | Answers |
|---|---|---|---|
| 1 | The teammate takes the data and the page; the other developer takes the calculation. **Replaced by decision record 017, which names the people: Ivan the engine and the look, Dimitar the data and the page** | Each already did that part in the trials | Q1 |
| 2 | Yes to the "Signpost" look, one screen with a print view, and Leaflet for the map. **No background map tiles:** roads are drawn from our own file | Tiles need the internet, and requirement S1 says the page opens with the network off | Q2, point G |
| 3 | Count **person-trips**. Value of time per person-hour from the EU handbook, by country. Cost per km per vehicle, divided by 1.7 people per car (section 2) | The two registers in the repository disagree because one is per person (4 / 8 / 14) and one per vehicle (8 / 12 / 18). Sourced figures exist per person | Q3 |
| 4 | Code goes on `prototype`: calculation in `src/`, page in `web/`. **Replaced by decision record 017: the branch `build`, with the folders `ivan/` and `dimitar/`** | The two developers never edit the same files | Q6 |
| 5 | The pitch is in English; questions are answered in the language they are asked in | Demo Day, the screen and the repository are in English. To confirm with the organisers | Q7 |
| 6 | The 0.3 m threshold and 20 km/h stay Assumed and are said so | It blocks nothing; a person who does not write code reads the study | Q8 |
| 7 | **Decide the 15:00 cut now:** Evros 2026 in full. Tsarevo 2023 and Gabrovo light from the start: the map and one comparison. Two cheap items stay: the Tsarevo closure list and the one measured Galileo position | There is no code yet. The worked example cannot pass by 15:00 (tasks T1 and T3 take 195 minutes), so the cut rule fires anyway | Decision 003; TASKS "cut first" |
| 8 | **The trip rate `r` is fitted to real traffic in all three cases** (section 4): Evros to the counts on road 51 at the Soufli bypass and north of Didymoteicho; Tsarevo to the count on road II-99; Gabrovo to the traffic on road I-5. Each fitted road is labelled with its source and year. **Corrected by decision record 018:** the Tsarevo count is an upper limit, not a fit; each value is labelled by what was done (requirement C4) | Counts for all three were found and read. This is the real anchor that decision 008 asked for | N1, requirement C4 |
| 9 | Tsarevo uses the closure records of section 3 | Five are read and sourced; requirement D4 asks for three | Q4, T6a |
| 10 | For a destroyed bridge, permanent repair is counted in **months**, not days | The Tsarevo - Ahtopol bridge: the temporary bridge was still in use six months later (section 3). The 10-45 days of the trial were too short | Parameter register |
| 11 | GFM is one sentence and one date in the pitch. It is not an input of the calculation | It saw less than half the water and cannot judge 64 % of the roads | Stack row "GFM" |
| 12 | **Three audiences, one map** (section 6): people, institutions, companies. Each gets a view of the same results; no audience gets its own calculation | A mentor's feedback on 28 Nov: the use case and the user base were too narrow. This replaces "one main user" of decision 013 for the business model; the decision screen stays as it is | Decision 013; the business model |
| 14 | **Two ways to pay, by how the client uses it.** Once: a price per job (a study or an event report). All year: a yearly plan. People use it free. The start is paid by prizes and grants | The mentor's feedback was that a subscription alone is not effective. A small municipality can award one job directly; a road agency or a carrier that needs every event wants it running all year | The business model |
| 15 | **Two small additions, nothing else:** a "For residents" view of the same page, and one more export, a closures file that a municipality can pass to navigation apps. Both are cut first if we are late | They open the tool to ordinary people without a new feature: both only show or export what the calculation already has | SPEC S-rows (new, "Should" and "If time") |
| 16 | Against a "five in one" competitor we do not add functions. We stay the one layer the others lack, the cost of the closures and what to check first, and we feed the products people already use | Flood maps, navigation and warnings exist and are free. The cost of cut roads and the "check first" list were not found in any of them | The pitch |
| 13 | We say "detour cost, one part of the indirect loss" every time, and never "the loss" | Requirement H2. No field check stands behind the euros | The pitch |
| 17 | The fall of trips with travel time (`β`) and the trip rate (`r`) are **fitted to the two counts on road 51**: `β` from their ratio, `r` from their level (section 8b) | Two unknowns, two counts. It turns two assumptions into fitted values | Requirement C4 |
| 18 | A trip that cannot be made is counted at between the longest detour of any pair that still has a route, and 8 hours | The old 1 / 3 / 6 hours had no reason behind them | Q3; the parameter register |
| 19 | The trial figures are shown only until the product code repeats them. Task T4 is done when the cost of 19 Feb falls inside the trial's range and the same two roads lead | Two separate trials already agree; the product code is the third check | TASKS, T4 |
| 20 | The age of the counts is one more uncertain input in the 1,000 repeats. Gabrovo takes the report's own forecast for 2026; Evros and Tsarevo scale by the change of population | The counts are 10 to 18 years old, and the range must say so | Requirement C5 |
| 21 | **The price rule:** a job costs three days of the avoided detour cost it finds, never above the direct-award limit; the yearly plan costs two jobs | It gives an amount from our own output: about 24,000 EUR per job for an area like Evros (a hypothesis, from preliminary figures) | The business model |

## 1. The idea

A flood closes roads. People and goods then drive longer routes, or cannot travel at all. This costs money
every day, also in places that stay dry. The app takes a satellite flood map, finds the closed road sections,
and says what the closures cost per day, as a range and split into lost time, extra kilometres and trips that
cannot be made. It compares two or three actions and names the one uncertain crossing whose check in the field
changes the decision most. A position from a Galileo-enabled phone ties that check to a place.

**One map, three questions.** A resident or a driver asks: can I get there, and how much longer does it take?
An institution asks: what does this cost per day, and what do we check or reopen first? A company asks: what
does this closure cost my routes? All three answers come from the same calculation.

The method does not depend on the cause. Challenge 2 is written around war and instability; a flood is our
example because open satellite maps of it exist. Any event that cuts roads fits the same steps.

## 2. The two models

**Model 1: how many trips (gravity model).** There are no traffic counts on most roads, so trips between two
places are estimated from their population and the travel time between them:

`trips(i,j) = r × P_total × [ P_i × P_j × exp(-β × t_ij) ] / sum over all pairs of the same term`

- `P` is population, `t_ij` the travel time before the flood, `β` how fast trips fall with travel time,
  `r` the trips between places per person per day.
- The total number of trips is fixed by `r`, so the estimate has a scale. Trips are computed once, on the
  network before the flood; people are assumed not to change their destination.

**Model 2: what one trip costs (generalised travel cost on the fastest route).**

`cost of a state = sum over pairs of trips(i,j) × ( value of time × extra hours + cost per km × extra km )`
`+ trips that cannot be made × hours counted per such trip × value of time`

- Extra time and extra distance are measured on the same route, the fastest one (requirement C3).
- A pair with no route left is never given an infinite cost: it is counted as trips that cannot be made.
- Second headline: the rise of total travel cost in %. The trip rate cancels out of it, so it is far more
  stable than the euros.

**Uncertainty (Monte Carlo).** Not a third model and not a data source. The calculation is repeated 1,000
times with one value drawn for each uncertain input, the same draws for every option. It gives the
low / most likely / high figures and "option A is cheaper than B in N % of the repeats".

**Input values.**

| Input | Low / likely / high | Label and source |
|---|---|---|
| Value of time, Greece (Evros) | 4.1 / 7.8 / 11.4 EUR per person-hour | Low and high: EU handbook, table 87, trips over 32 km, "personal" and "commuting-business" (Checked). Likely: the midpoint, **Assumed**. 2016 prices, not updated |
| Value of time, Bulgaria (Tsarevo, Gabrovo) | 3.0 / 5.8 / 8.5 EUR per person-hour | The same table and rule (Checked). The Gabrovo - Shipka report uses 4.4 and 11.9, which agrees |
| People per car | 1.7 | EU handbook, table 94, EU average (Checked) |
| Cost per km, per car | 0.13 / 0.16 / 0.30 EUR | Low and likely: fuel plus other running costs for 2015 and 2020 in the Gabrovo - Shipka report, table 7.4 (Checked). High: a case study in the Commission's 2014 guide to cost-benefit analysis (search summary) |
| Trips between places per person per day (`r`) | 0.15 / 0.30 / 0.60 | **Assumed.** **The limit below is withdrawn by decision record 018, point 10:** re-opened on 28 Nov, the Eurostat figure covers urban trips only (under 100 km inside one urban area), so it does not bound trips between places. Earlier text: Eurostat's travel surveys give 5.6 km travelled per person per day in Greece, the lowest of 13 countries (Checked). So in Evros `r` times the average trip length of the model may not exceed 5.6 km; a draw above it is cut back. No such figure exists for Bulgaria. It drives the euros most (rank correlation 0.79 in the trial) |
| `β`, per minute | Starting range 0.02 / 0.05 / 0.10 | **Fitted** to the ratio of the two counts on road 51 (decision 17). Until the code runs, the starting range is Assumed. Studies of commuting find 0.07-0.12 per minute, and lower values for longer trips (search summary) |
| Hours counted for a trip that cannot be made | Low: the longest detour of any pair that still has a route. High: 8. Most likely: the middle | Low limit **Derived** from the network; high limit a stated convention, one working day (decision 18). These trips are also shown as a number per day (requirement C2) |
| Speed on a "slow" section; depth threshold | 20 km/h; 0.3 m | **Assumed** (after Pregnolato et al. 2017, not read by us) |

No input is left as a free guess. `r` and `β` are fitted to counted traffic (decision 17). The hours for a trip
that cannot be made have limits with a reason (decision 18). The age of the counts is carried as its own
uncertain input (decision 20). What stays a convention is said so: the 8 hours, the middle values, and the
20 % either way on the population scaling.

Added by decision record 018 (points 10-12):

- Labels of the sourced inputs, by the definitions of the specification. Value of time, low and high:
  Modelled (the handbook's method, not a measurement in our areas). People per car: Assumed (the EU average,
  taken for our areas). Cost per km: low and likely Modelled (a report's projection), high Assumed (its source
  was not opened).
- "Fitted" is a label of its own, and a computed number carries the label of its weakest input. Every euro
  figure has Assumed inputs, so every euro figure is labelled Assumed.
- The fit uses all counted vehicles, each taken as a car with 1.7 people (Assumed). The limit of 5.6 km per
  person per day is withdrawn (see the table above).
- Re-opened on 28 Nov and confirmed: table 87 of the handbook (inter-urban trips by car, 2016 euros per
  person-hour: Greece 4.1 personal and 11.4 commuting-business; Bulgaria 3.0 and 8.5) and table 94 (1.7
  people per car, EU28).

The worked example of the specification (30,360 / 68,220 / 110,460 EUR) keeps its own toy values. It tests the
arithmetic, not these inputs.

## 3. What the three cases rest on

| | Evros 2026 (leads) | Tsarevo 2023 | Gabrovo (hypothetical) |
|---|---|---|---|
| Flood | Real. CEMS activation EMSR868, area Orestiada | Real, 5 Sep 2023. CEMS activation EMSR693 | Has not happened. European 100-year hazard map |
| Water map | Four dates: 19 Feb (Sentinel-1), 24 Feb (Sentinel-1), 26 Feb (TerraSAR-X), 27 Feb (ICEYE). Seen water: Observed. Depth: Modelled | None. CEMS: "not produced because of remote sensing limitations". GFM, 9 Sep 2023: zero flooded pixels | Modelled, 100 m grid |
| Closures | Derived from the map | Records, each with a source (below) | Derived from the map: only 4 sites in the trial |
| Traffic | **Observed:** counts of 2016 on road 51 (section 4) | **Observed:** counts of 2014 on road II-99, the next section to the north | Modelled, fitted to counts: road I-5, 2008 (section 4) |
| Question | The water is still there: what does it cost per day, what to keep passable, what to check first? | A bridge is gone: in which order to restore? | Which links are weak today? |
| Field report | Simulated, labelled | Replay of records; Galileo fields empty | **One position measured by phone on a Yantra bridge** |

**Evros, what the trials found (preliminary, Assumed inputs, to be reproduced by the new code):**

- Two roads south of Didymoteicho carry almost all of the cost: the main road EO51 (about 500 m under water,
  with a bridge) and Agias Paraskevis street (157 m), its bypass. Each alone adds about one minute. Together:
  Soufli to Didymoteicho goes from 20.5 to 46 minutes. Two separate trials with different code found the same
  two roads; reopening either one recovers 87-94 % of the daily cost.
- Detour cost on 19 Feb: 6,430 / 11,650 / 20,030 EUR per day (5th / 50th / 95th percentile). The second trial
  gave about 8,400. Rise of total travel cost: 8.8-11 %.
- The order of options did not change with three different trip formulas, in any case. The euros did: by
  30 % (Evros), 17 % (Tsarevo) and 2.6 times (Gabrovo). The choice is robust; the euro figure is not.
- First comparison with real traffic: the trial put about 2,090 person-trips a day on the affected routes,
  which is about 1,200 cars at 1.7 people per car. The counting station on road 51 at the Soufli bypass
  recorded 2,137 vehicles a day in February 2016. Same size; the trial is lower, as expected from a road graph
  that stops before Alexandroupoli and so misses the through traffic. A rough check, not a fit.
- On 24 Feb the bypass street is dry and the delay is gone, while EO51 is still under water on the map. This
  is the "check first" story: is the EO51 bridge really impassable?
- Timeline (CEMS record, Checked): event 18 Feb 22:00; satellite pass 19 Feb 16:07; activation 20 Feb 08:51;
  first map expected 21 Feb 18:20. GFM maps the same pass with no request, but saw 2,104 ha against 4,869 ha
  in the CEMS figures, and its mask covers 1,435 of 2,245 km of roads.
- Limits: the road graph stops before Alexandroupoli; nothing is confirmed in the field. The second mapped
  area of EMSR868, Feres, has four products of its own and would extend the case south. Not this weekend.

**Tsarevo, closure records:**

| Record | Source | Status |
|---|---|---|
| "The main road Tsarevo - Sinemoretz is closed" | CEMS activation text, EMSR693 | Checked |
| The main road Primorsko - Tsarevo is closed. The crisis staff stops traffic from the Karaagach police post, on the Sinemorets - Ahtopol road and inside Tsarevo | Darik, 5 Sep 2023, 13:28 | Checked |
| Kosti, Sinemorets, Ahtopol, Fazanovo and Varvara blocked by rivers; Brodilovo by a landslide; the bridge to Pontona beach broke | Darik, same article | Checked |
| The Ahtopol - Sinemorets road is the only one still closed, says the municipality | Radio Free Europe, 6 Sep 2023 | Checked |
| The bridge between Tsarevo and the Vasiliko quarter collapsed. On the Tsarevo - Ahtopol road a bypass and a temporary bridge are in use; the new bridge is due in mid-April 2024. Bridges over the Karaagach river and near Izgrev were reinforced | bTV, 2 Mar 2024 | Checked |
| Road III-9901 closed at km 18; the ring-road bridge towards Ahtopol destroyed; times of each report | Dnevnik, 5 Sep 2023 | Search summary; the site refused our request |

The bTV record is the first real duration in the project: about seven months from the flood to a new bridge,
with a temporary bridge in between whose opening date we did not find.

## 4. Data: what exists, what we use

**Copernicus.**

| Source | What it gives | Status | This weekend |
|---|---|---|---|
| CEMS Rapid Mapping, public API and product packages | Flood extent, modelled extent, depth classes, road-km statistics | Checked: the API answers; packages for 19 and 24 Feb are downloaded | **Main input, Evros** |
| GFM (Global Flood Monitoring), open catalogue | A flood map from every Sentinel-1 pass, with a mask of where it cannot judge | Checked: answers with no login. Its licence field reads "other": terms to verify | One sentence and one date |
| European population grid (GHS-POP, release R2023A, 100 m) | People per 100 m square | Search summary: free, the source must be named. The world file is 4.9 GB: look for a download by tile | **Population, all cases** |
| European flood hazard map, 100-year | Modelled extent and depth | CC BY 4.0, 163.5 MB (checked earlier by the team) | Gabrovo |
| CEMS flood forecasts (EFAS, GloFAS) | River flow forecasts | Search summary: past data open with a free account; live European forecasts held back 30 days | **Later:** "the next hour" as a forecast |
| Sentinel-1 and Sentinel-2 images | Images | - | Not used (decision 011) |

**Galileo.** Section 5.

**Other.**

| Source | What it gives | Status | This weekend |
|---|---|---|---|
| OpenStreetMap | Roads, bridges, places | Evros extract downloaded | **Road network, all cases** |
| EU "Handbook on the external costs of transport" (2019) | Value of time by country; people per car | Checked: tables 87 and 94 | **Money values** |
| "Gabrovo - Shipka Highway Project, Cost Benefit Analysis" (AECOM, May 2012, written for an EU funding application) | Daily traffic on road I-5 through Gabrovo: **1,788 to 9,205 vehicles per day by section in 2008**; 2,215 to 11,914 forecast for 2020 without the project. Car running cost per km | Checked: tables 5.1 and 7.4. The flows come from a traffic model fitted to counts on 114 road sections, so the label is Modelled | **Gabrovo:** our trip estimate on I-5 must fall in this range, or `r` is adjusted and the road is labelled as fitted to this source |
| Bulgarian Road Infrastructure Agency, `traffic.api.bg` | Live road state, closures, average speeds from cameras and counting stations; free for third parties | Checked: the page is live and the news report says so. Its data address refused a scripted request (HTTP 403). We did not try to get around it | A person reads the Tsarevo roads in the browser, 30 minutes. Ask the agency for access after the weekend |
| Bulgarian Road Infrastructure Agency, automatic counters (news report of 28 Aug 2014) | **Road II-99, Chernomorets - Primorsko: 10,000 to 15,000 vehicles per day.** 120 counters on second- and third-class roads | Checked. Observed. It is the section north of Primorsko - Tsarevo, so it is an upper limit for our section; the season is not stated | **Tsarevo:** the model's traffic on II-99 north of Tsarevo may not exceed it |
| Egnatia Odos SA, "Monthly mean daily traffic at the new counting stations", 2016 | **Road 51, station 32, Soufli bypass:** 2,009 (Jan), 2,137 (Feb), 2,405 (Mar) up to 3,591 (Aug) vehicles per day. **Road 51, station 33, Didymoteicho - Thourio:** 4,954 (Dec 2015) to 5,889 (Jul 2016). Road 52, Kastanies - Krios: 1,772 to 2,748. Shares by vehicle type are given | Checked. Observed. The operator calls the figures a first analysis, and notes that farmers' protests affected some stations in February | **Evros:** `β` from the ratio of the two stations, `r` from the February level at station 32. Re-read on 28 Nov in the review: station 33 has figures for Dec 2015 and May to Aug 2016 only, so there is no February pair and no yearly level; of the 2,137 vehicles of February at station 32, 1,678 are in vehicle class 2 (the table has no legend). Requirement C4 says how the counts are used |

## 5. Galileo: what we build and what we say

| | Status | Our use |
|---|---|---|
| A phone position that shows which satellites it used | Works today on Android phones. Checked on 28 Nov in the review: since Android 7.0 the phone reports, for each satellite, its system (Galileo among them) and whether it was used in the position fix (developer documentation of `GnssStatus`) | **Built:** one measured report on a Yantra bridge (task T6d). Fields: position, accuracy in metres, satellite systems used, number of Galileo satellites, time |
| Accuracy rule | Ours | **Built:** a report confirms a crossing only if its accuracy is below half the distance to the next candidate crossing |
| Interference flag | Ours | **Built** as a rule: with the flag, a second report is needed |
| Signal authentication (OSNMA) | Checked (EU space agency, 27 Jul 2026): initial service since 24 Jul 2025; used in professional receivers; new EU trucks and buses must carry it in their tachographs since Dec 2025. Phones are not mentioned | **No claim.** Later: authenticated reports. The tachograph rule means carriers' vehicles already have such a receiver |
| High Accuracy Service | Checked (Galileo service centre): operational | **No claim.** Later |
| Emergency Warning Satellite Service | Checked: under development. Search summary: first service expected in 2027 | Later: "road closed, use this detour" sent to phones with no mobile network |

One sentence for the pitch: "Copernicus tells us where the water is; Galileo tells us where the person who
checked the bridge was standing." Galileo gives no road or damage data, and we do not say it does.

## 6. Business model

**The feedback (a mentor, 28 Nov 2026).** The use case and the user base were too narrow. A competing team with
five functions in one could push us aside. A subscription alone is not an effective plan. Decisions 12 and 14-16
answer it without adding functions.

**Three audiences, one map.**

| Who | Their question | What they get | Do they pay |
|---|---|---|---|
| **People:** residents, drivers, small shops | Can I get there, and how much longer? | The "For residents" view: closed, slow and unclear roads; "from this place: +N minutes to the main town", or "no route". No euros, no account. The same closures inside the navigation app they already use | No |
| **Institutions:** civil protection, the road agency, a municipality | What does this cost per day, and what do we check or reopen first? | The decision view of the specification: cost as a range in three parts, options, "check first" | Per job, or a yearly plan |
| **Companies:** carriers, employers, insurers | What does this closure cost my routes, my staff, my policies? | The exported table and map file for one event | Per event, or a yearly plan |

**People also give something back.** A resident at a crossing can send a report from a phone: open or closed,
with the position. This is the field report of the specification (requirement O5), with the same accuracy rule.
So people are users and a source, and this is where Galileo meets them.

**How people are reached without building an app.** Waze for Cities is free for its partners, which are
official sources such as a municipality or a road agency. The partner registers a closures file, and what it
reports there also appears on Google Maps (Checked on Google's pages). The file may be in Waze's own format or
in DATEX II, the format road agencies already use (Checked). Our list of closed sections becomes that file.
The municipality publishes it; we only make it.

**Two ways to pay.** The client chooses by how it uses the tool.

| | Per job | Yearly plan |
|---|---|---|
| For whom | A body that needs it once: a municipality before the flood season, or after one flood | A body that needs it all year: a road agency, the civil protection of a region, a carrier with daily routes, an insurer |
| What it gets | One preparedness study for its area, or one report for one event | Every event in its area as the satellite maps arrive; the preparedness scenarios kept current; the closures file kept live; the trip estimate fitted again each year |
| Why it is realistic | In Bulgaria a service up to about EUR 25,565 without VAT can be awarded directly (Checked on a procurement-law site; the law's text is to check) | The directive asks for a risk assessment "whenever necessary and at least every four years" (Checked), so the need repeats. One flood-forecast company sells yearly plans priced by the number of sites and regions (search summary of its own page) |
| How one leads to the other | The first purchase | A client that bought one job and wants it for every event moves to the plan |

**Where the money comes from, in order of time.**

| Source | What is paid for | Why it is realistic |
|---|---|---|
| Prizes and equity-free grants, first year | Building the product | The hackathon prize. CASSINI Challenges: EUR 100,000 per winner, twelve winners in 2026, judged on commercial readiness (Checked). CASSINI Business Accelerator: a EUR 75,000 voucher with no share taken, after a six-month programme, for EU-registered companies with proven sales; two intakes a year, applications closed at the moment (Checked) |
| A grant-paid pilot | The trip estimate fitted to one authority's own counts; the event page for its floods | The 2026 civil-protection call paid up to 90 % and at most EUR 1 million per project; private bodies may be partners; 14 of 92 proposals were funded in 2025 (Checked in the call document) |
| **Per job, institutions** | A preparedness study for one area ("which links are weak today"), or a report for one flood | In Bulgaria a service under about EUR 25,565 without VAT can be awarded directly, with no tender (Checked on a procurement-law site, which gives up to EUR 25,564.59; the official text of the law is still to check). One study fits under that limit |
| **Per event, companies** | The closures and detour cost of one event, as a file | Insurers already sell flood cover for "denial of access". One such product pays when water reaches an agreed depth at the client's site (Checked). We found none that is triggered by the road closure itself, and one market analysis notes that water near a site says nothing about how long access is cut (search summaries). Our output is exactly that missing record |
| A sponsor | The free public page for one region | One flood-forecast company reaches British councils through the councils' insurer, at no cost to the council (search summary) |

**Prices.** People: free. Per job: one price per study or report, under the direct-award limit. Yearly plan:
one price per area per year. The amounts follow one rule, from the tool's own output (section 8b): a job costs three days of the avoided
detour cost it finds, never above the direct-award limit; the yearly plan costs two jobs. For an area like
Evros that is about 24,000 EUR per job (a hypothesis from preliminary figures, to test with the mentors).

**Why a "five in one" competitor does not push us aside.**

- Flood maps (Copernicus, Google Flood Hub), navigation (Waze, Google Maps) and warnings already exist and are
  free. A team that rebuilds all five competes with them.
- We build the one part that we did not find anywhere: the daily cost of the cut roads, and which crossing to
  check first. Then we hand our closures to the navigation apps and our table to the institutions' own tools.
- The same calculation works for any event that cuts roads: floods now; landslides, fires, snow and damage
  from conflict later. Copernicus maps those events too. That is the wider use case, with no new function.

**Why now.**

- The EU directive on the resilience of critical entities (2022/2557) names, under transport by road, **road
  authorities responsible for traffic management control** and operators of intelligent transport systems
  (its annex). Countries had to finish their risk assessments by 17 Jan 2026 (article 5) and name their
  critical entities by 17 Jul 2026 (article 6); each named entity then writes its own risk assessment within
  nine months of being told (article 12). Checked in the text of the directive.
- The European Environment Agency counts about EUR 920 billion of losses from weather extremes in the EU for
  1980-2025, in 2025 prices; 44 % from floods; less than a fifth insured; in Bulgaria less than 2 % (Checked).
- Since 29 Oct 2026 the Bulgarian road agency publishes live traffic data free of charge (Checked).

**What it costs us.** Data: zero. Computing: seconds per network state. The cost is people, and one fitting of
the trip estimate per region.

**The value argument, with our own numbers.** "Keeping the 157 m bypass street passable avoids about 8,000 EUR
of detour cost per day" (preliminary, Assumed inputs).

**Risks, said openly.** The euros are not validated. Public buyers are slow, grant calls come once a year, and
about one proposal in seven was funded in 2025. Only a public body can register a closures file with the
navigation apps, so the route to people depends on one municipality saying yes. CEMS maps exist only when an
authority asks for them. The app supports a decision; it is not an official damage assessment.

**Next steps after the weekend.** One municipality as the first partner, for the closures file and one study.
Fit the trip estimate to real counts in one Bulgarian region. Then the forecast mode and other causes of cut
roads.

## 7. What is built by Sunday

1. The results file and its example (task T1), today.
2. Evros 2026 in full: data for 19 and 24 Feb, the two models, the options, "check first", the page with the
   date slider.
3. Tsarevo 2023 and Gabrovo, light: the map and one comparison each; "Hypothetical scenario" on every Gabrovo
   view; the measured Galileo position; the check of the trip estimate against I-5.
4. The tests of the specification: the worked example; one more closed road never lowers the cost; the three
   parts add up to the total.
5. Should: the "For residents" view of the page (a switch that hides the euros and shows, for a chosen
   place, the extra minutes to the main town or "no route"). It needs one added block in the results file:
   per place, the extra minutes and whether a route exists.
6. If time: the closures file for navigation apps, next to the table export.
7. Never cut: the real Evros case, the labels, the banner, the three parts of the cost, the upload by 14:30.

## 8. What still needs a person

| What | Who | Minutes |
|---|---|---|
| The other developer's yes or no to decision 7, and a look at decisions 1, 2 and 4 | The other developer | 10 |
| Open the Dnevnik article in a browser (the site refuses automated requests, and we did not go around that); place the five checked Tsarevo records on the map (T6a) | A person who does not write code | 30 |
| Optional: read today's state of the Tsarevo roads on `traffic.api.bg` | A person who does not write code | 30 |
| Measure one position on a Yantra bridge with GPSTest or GnssLogger (T6d) | Anyone with an Android phone | 20 |
| Ask the organisers: pitch language; whether code written before the event is allowed | The coordinator | 5 |
| Bring decision 014 into `docs/SPEC.md` (requirements C4, D4, O1; questions Q1-Q8) and `docs/TASKS.md` | The manager of the specification | 15 |

## 8b. Closing the four remaining gaps with our own methods

Each gap is closed with something we already have: the two models, the counts of section 4, and the "pays for
itself" sentence. No new function. They are decided as decisions 17-21 of section 0 (decision record 016);
what each produces is labelled as said below.

**Gap 1: two inputs were assumed.**

- *How fast trips fall with travel time (`β`).* We have two counted points on road 51. The ratio of traffic
  between them does not depend on the trip rate, only on `β`. So the calculation tries values of `β` until the
  model's ratio between the two stations matches the counted one (1.6 to 2.0 in the months that both stations
  report: May to August 2016, not February), and then sets the trip rate `r` from the level. Two unknowns, two counts. After that both carry the
  label "fitted to two counts of 2016" and are no longer Assumed. Gabrovo can do the same step with the several
  sections of road I-5. Tsarevo has one count, so it reuses the Evros `β` and says so.
- *Hours counted for a trip that cannot be made.* The 1 / 3 / 6 hours are replaced by limits that have a
  reason. Low: the longest detour that any pair with a route still suffers in that state, because a person
  with no route loses at least as much as the worst-off person who has one. High: 8 hours, one working day.
  Most likely: the middle. The low limit comes from the network; the high one is a stated convention. The
  number of such trips per day stays next to the euros.

**Gap 2: the Evros figures came from trial scripts.**

- They are already repeated once: two trials with different code and data, run separately, found the same two
  roads and a daily cost of the same size (about 11,650 and about 8,400 EUR). The pitch may say exactly that.
- The product code must repeat it before any figure is shown. Added to the "done when" of task T4: with the
  trial's inputs, the cost of 19 Feb falls inside the trial's range (6,430 to 20,030 EUR per day) and the same
  two roads lead. From then on only the new code's numbers are shown.

**Gap 3: the counts are 10 to 18 years old.**

- Use the count of the right month. The flood was in February, and the Soufli station has February 2016.
- Carry the age as one more uncertain input, "change of traffic since the count year", drawn in the 1,000
  repeats, so that the range openly includes it.
  - Gabrovo: the report's own forecast without the project gives 2,215 to 11,914 vehicles per day for 2020
    and 2,378 to 12,433 for 2030. A straight line between them gives about 2,310 to 12,230 for 2026
    (Modelled, from the source).
  - Evros and Tsarevo: the count is scaled by the change of population in the area between the 2015 and 2025
    layers of the population grid (Modelled: the grid is a modelled product, see `docs/stack.md`; corrected
    from "Derived" by decision record 018), with 20 % either way (Assumed).
- After the weekend: ask both road operators for current counts. The Bulgarian agency's page has been live
  since Oct 2026, and the Greek stations have been running since 2016.

**Gap 4: there were no price amounts.** The price comes from what the tool itself shows (requirement O6).

- Per job: three days of the avoided detour cost that the study finds for that area, and never above the
  direct-award limit. Evros example: about 8,000 EUR avoided per day, times 3, is about 24,000 EUR, under the
  limit of 25,565. The client sees the sentence "this study pays for itself in three days".
- Yearly plan: the price of two jobs for the same area. A client that expects more than two events or studies
  a year pays less with the plan.
- Both are price hypotheses from our own preliminary figures, labelled Assumed, to test with the business
  mentors.

## 9. Sources

Checked on 28 Nov 2026:

- CEMS Rapid Mapping API: `https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/?code=EMSR868` (also `EMSR693`)
- GFM catalogue: `https://stac.eodc.eu/api/v1/collections/GFM`
- EU handbook, tables 87 and 94: `https://cedelft.eu/wp-content/uploads/sites/2/2021/03/CE_Delft_4K83_Handbook_on_the_external_costs_of_transport_Final.pdf`
- Gabrovo - Shipka report, tables 5.1 and 7.4: `https://forthenature.org/files/modules/8665/Gabrovo_-_Shipka_CBA_Report_120510.pdf`
- Bulgarian traffic page: `https://traffic.api.bg/`; the news report: `https://www.bta.bg/en/news/bulgaria/1235796-bulgaria-launches-real-time-road-traffic-information-platform`
- OSNMA: `https://www.euspa.europa.eu/newsroom-events/news/celebrating-one-year-galileo-osnma-milestone-trusted-positioning`
- Galileo services: `https://www.gsc-europa.eu/galileo/services`
- Losses from weather extremes: `https://www.eea.europa.eu/en/analysis/indicators/economic-losses-from-climate-related`
- Traffic counts, Evros: `http://observatory.egnatia.gr/presentations/2016/EOAE_new_traffic_counts_2016.01-08_v01.pdf`
- Traffic counts, road II-99: `https://news.bg/economics/api-predstavi-sistema-za-avtomatichno-prebroyavane-na-trafika.html`
- Tsarevo: `https://darik.bg/apokaliptichno-kamping-arap`; `https://bulgaria.rferl.org/a/dvama-muzhe-zaginali-pri-navodneniata-carevo/32580506.html`; `https://btvnovinite.bg/bulgaria/polovin-godina-sled-potopa-v-carevo-lipsva-ekspertiza-za-sastojanieto-na-ruhnalija-most.html`

- Directive 2022/2557, articles 4, 5, 6, 12, 26 and the annex, read in a cross-referenced copy of the text: `https://homepages.ucl.ac.uk/~ucqnmve/laws/cerd.html` (official: `https://eur-lex.europa.eu/eli/dir/2022/2557/oj/eng`)
- Grant call of 2026: `https://ec.europa.eu/info/funding-tenders/opportunities/docs/2021-2027/ucpm/wp-call/2026/call-fiche_ucpm-2026-kapp-pvpp_en.pdf`
- Eurostat travel surveys: `https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Passenger_mobility_statistics`

- Closures file for navigation apps: `https://developers.google.com/waze/data-feed/overview`; `https://cities.google/faqs`
- Direct award of small public contracts in Bulgaria (a law site, not the official text): `https://www.topzop.bg/blog/chlen-20-al-4-ot-zop`
- CASSINI Challenges 2026: `https://www.euspa.europa.eu/newsroom-events/news/meet-2026-cassini-challenges-winners`
- Flood cover for denial of access: `https://www.insurancejournal.com/news/national/2024/04/15/769898.htm`
- CASSINI Business Accelerator: `https://www.cassini.eu/accelerator/`

Search summaries, not opened:

- Insurance for loss of access: `https://www.wtwco.com/en-gb/insights/2026/06/how-to-build-the-case-for-parametric-insurance-when-traditional-coverage-falls-short`; `https://newspaceeconomy.ca/2026/05/11/satellite-services-for-parametric-insurance-market-analysis-2026/`

- Grant call for national authorities: `https://ec.europa.eu/info/funding-tenders/opportunities/docs/2021-2027/ucpm/wp-call/2025/call-fiche_ucpm-2025-track1_en.pdf`
- Studies of the fall of trips with travel time: `https://cep.lse.ac.uk/pubs/download/sercdp0188.pdf`; `https://journals.open.tudelft.nl/ejtir/article/download/3139/3325/8596`
- Commission guide to cost-benefit analysis (2014): `https://ec.europa.eu/regional_policy/sources/studies/cba_guide.pdf`
- Population grid: `https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133256/JRC133256_01.pdf`
- Flood forecast data: `https://european-flood.emergency.copernicus.eu/data-download`
- Tsarevo: `https://www.dnevnik.bg/bulgaria/2023/09/05/4525374_jujnoto_chernomorie_bedstva_osnovni_putishta_sa/`
- Other products: `https://www.floodmapp.com/post/the-100-billion-flood-risk-blind-spot`; `https://previsico.com/answers`; `https://www.zurich.co.uk/municipal/resources/previsico`; `https://talks.osgeo.org/foss4g-uk-2025/talk/FPW8XL/`

Inside the repository: `docs/SPEC.md`, `docs/TASKS.md`, `docs/plan/2026-11-28-plan-revision-4.md`, decisions
001-014, `docs/reviews/`, `docs/experiments/2026-11-28-ab-robustness-results.md`,
`docs/spec/2026-11-28-model-input-sources.md`.
