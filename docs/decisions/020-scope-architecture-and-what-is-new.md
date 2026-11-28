# 020. After the mentor's feedback: the scope, the architecture and what is new, in one record

- Date and time: 28 Nov 2026, late afternoon
- Status: accepted. Ivan, in chat on 28 Nov 2026: "agreed, if it agrees with the rest of it"; "mark the
  decisions and choices we made so far"; "we made architectural decisions as well"; "update all of the spec";
  "it needs to be innovative, for the CASSINI hackathon". The wording is the reviewer's (an AI assistant);
  **Ivan has not yet read each point and Dimitar has not seen it.** It widens point 2 of decision 008 and point
  2 of decision 009, and completes point 4 of decision 019.
- Later: decision 021 narrows gap 4 (a business that enters its own figures gets its own answer) and makes one
  exception to choice 18 (the business calculator).
- Context:
  - A mentor said on 28 Nov 2026 that the indirect cost of a flood as a whole is very hard to compute,
    especially for businesses and for damage to infrastructure, and that a method must not be a black box.
  - Decision 019 answered only the traffic part. Ivan pointed out that the mentor meant the whole.
  - The research and the checks of the day are in `docs/spec/2026-11-28-method-basis-and-data.md` and
    `docs/experiments/2026-11-28-forest-against-counts.md`.
- Options:
  - Claim the whole indirect loss.
    - Pro: the biggest number. Con: two of its parts cannot be computed with any data that exists openly.
  - Keep detour cost only.
    - Pro: smallest. Con: a place that is fully cut off shows zero euros, and the mentor's point stays open.
  - Three computed parts and two named gaps (chosen).
    - Pro: every number has a provider and can be recomputed; the gaps are said, with the data that would close
      them. Con: one more number on the screen; the road repair part depends on tables nobody has read yet.

## A. Scope: what is computed, and what is not

| # | Choice | Evidence |
|---|---|---|
| 1 | **Detour cost** of the traffic on cut roads: Must | Decision 019; road-user-cost formula (FHWA; Indiana design manual) |
| 2 | **Output exposed in places cut off**: people cut off × the region's output per person per day. Should. It is an upper bound, what a day of full standstill would be worth; never called a loss and never added to the detour cost | Eurostat regional accounts 2023, opened: Evros 34.5 EUR per person per day, Burgas 27.2, Gabrovo 29.8 |
| 3 | **Repair cost of flooded roads** (direct, not indirect): If time, and only after a person reads the unit values | van Ginkel et al. 2021, opened: motorways 11.4 million EUR per km; 1-4 % in slow water, 10-35 % in fast water; one real case within 12 %. Values for other road types: in its tables, not read. Bridges excluded |
| 4 | **Named gap: business interruption at flooded sites.** Not computed | Trained models exist only on German company surveys; the data that would close it: company statements by address |
| 5 | **Named gap: supply-chain effects in other regions.** Not computed | In published cases from under 1 % to 64 % of the direct loss; needs regional input-output tables |

## B. Method and data

| # | Choice | Evidence |
|---|---|---|
| 6 | Traffic per road times its detour; no trip estimate between places | Decision 019 |
| 7 | Traffic comes from a count on the road, else from a transport study of that road, else "unknown". A count on a neighbouring section is an upper limit | Decision 019; the counts and the Gabrovo - Shipka study, opened |
| 8 | The ready-made random forest for traffic is **not used for euros** | Our check: inside its range in five of six cases, but the range spans a factor of 10 to 50 and the middle value is 2 to 7 times off on five of six roads |
| 9 | A model trained by us (random forest or XGBoost on European counts) goes to the "Later" list | A 2026 study reaches R² 0.85-0.86 this way; it needs features for thousands of count points |
| 10 | Four labels; the weakest input decides | Decisions 018 and 019 |
| 11 | Copernicus is the flood input; Galileo ties a field report to a place; one report is really measured | Requirement X7; Copernicus terms and Android documentation, opened |

## C. Architecture

| # | Choice | Why |
|---|---|---|
| 12 | Three parts (data, engine, page) joined by two file agreements, each with an example | Two people build at the same time; each part is tested alone (decision 017) |
| 13 | A scenario is a folder of data. Rules go by the scenario's kind, never by its name; options, traffic and sources are files | The same code runs on every case and on the worked example (D1) |
| 14 | The unit of computation is the corridor | Each euro is a product of four numbers that the results file holds, so a person can recompute it (C10) |
| 15 | The engine is a chain of steps from files to files: one command per scenario, the same output for the same input | The processing can be repeated and checked (V4) |
| 16 | No trained model and no trip estimate inside the pipeline | Choice 8; nothing in the chain is a black box |
| 17 | The origin of every raw file travels with the data: `sources.json` in the scenario folder, copied into the results file | The input can be fetched again and compared by checksum (V1) |
| 18 | The page computes nothing. Both results of "check first" are prepared by the engine; the button only switches | One place for every sum (S1, S5) |
| 19 | The page is three layers in plain script files, with no framework and no build step; data reach it as script files; the map tool is one plain script; no background map; the typeface is in the repository | It must open from disk with the network off (S1). To check in the first ten minutes of task T5a |
| 20 | The look and the behaviour meet at class names | Two people never edit the same file (`docs/design/DESIGN.md`, section 7) |
| 21 | A cost and an exposure are never added | They are different quantities (requirement H5) |
| 22 | Verifiable at five points: input, data, method, processing, output | `docs/SPEC.md`, section 3.8 |

## D. What is new, for the pitch

1. **The cost that flood tools leave out.** A flood map says where the water is. We say what the cut roads cost
   per day in the places that stay dry. The road-damage study we opened leaves exactly this to later work.
2. **"Check first".** The app names the one uncertain crossing whose check in the field changes the decision
   most, and a Galileo position shows where the check was made.
3. **Every euro can be recomputed with a calculator.** Counted traffic, a measured detour, published unit
   values: no hidden model.
4. **We tested a ready-made trained model against measured traffic and show why we do not use it.**
5. **We say what we cannot compute,** and which data would make it possible.

Points 1 and 2 rest on what we searched and did not find; they are not a proof that nobody does it.

- Reason: it answers the mentor as a whole, with two more numbers that have a provider, and it does not claim
  what cannot be checked.
- Consequences:
  - Easier: Tsarevo, where villages were cut off, shows a figure and not only counts.
  - Harder: one more value per scenario (the region's output per person per day); the screen gains a line;
    the sketches of task T5d need it.
  - The worked example gains a toy value of 30 EUR per person per day (Assumed): 700 people cut off while
    both crossings are closed, so the output exposed is 21,000 EUR for O3, 63,000 for O1 and 126,000 for O2.
  - To check: who reads the unit values for ordinary roads (question Q17).
- Related files:
  - `docs/SPEC.md` (version 6)
  - `docs/spec/2026-11-28-method-basis-and-data.md`, `docs/experiments/2026-11-28-forest-against-counts.md`
  - `docs/decisions/008-indirect-costs-lead.md`, `009-focus-and-interface.md`, `017-roles-two-contracts-three-layer-page.md`, `019-traffic-per-road-and-five-points-of-verification.md`
