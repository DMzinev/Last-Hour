# Refinement: the plan review merged with decision 008 and the A/B test

- Date: 28 Nov 2026, night
- Status: **proposal for the team**, written by an AI assistant at a team member's request. Nothing here is approved, except what the outcome note below lists as decided.
- Main basis ("the review"): `docs/reviews/2026-11-27-plan-review-and-model-proposal.md`, prototype branch, commits `059f71a` and `ca7a7af`.
- Compared with:
  - decision 008 (indirect costs lead);
  - our refined proposal (`docs/spec/2026-11-28-technical-proposal-refined.md`);
  - the A/B robustness test (`experiments/ab-robustness/`, results in `docs/experiments/2026-11-28-ab-robustness-results.md`).
- Rule used here:
  1. Follow the review.
  2. Keep a point from our side only where it is a team decision or has evidence.
  3. Prefer changes that remove work, or that add function without adding complexity.
- Scenario names: **Evros 2026** (E1), **Tsarevo 2023** (T1), **Gabrovo, hypothetical** (G1).

> **Outcome, 28 Nov 2026 (decision 009).** Where this document differs, decision 009 applies.
>
> - **Decided in chat by a team member:**
>   - the teammate's plan is the base, kept small;
>   - floods and indirect costs only, with water depth (below 0.3 m slow, 0.3 m or more closed);
>   - no hospital access in the demo;
>   - NACH only if time;
>   - users: state institutions and private companies;
>   - the map for the qualitative picture; charts and tables for the numbers, broken down by cost type.
> - **Carried over from the teammate's plan, not discussed one by one:**
>   - F dropped, best order on the whole timeline;
>   - relative rise of network travel cost first, euros as a range;
>   - the paired comparison of options;
>   - three modes on one engine; a static page over precomputed results;
>   - date slider (Evros), template sentences, source on hover, export;
>   - the measured Galileo report, validation tables, property tests.
> - **Dropped from this document:**
>   - the hospital flag (sections 3 and 4);
>   - NACH in the core;
>   - "who bears the cost" (breakdown by settlement);
>   - "at risk next".
> - **Still open:**
>   - the lead case;
>   - cancelling the Tsarevo Sentinel-1 time box (decision 003 still has it);
>   - the population source (GHS-POP or OSM);
>   - the upload time (the review reads the deadline as 15:00; "13:30-14:30" is this document's suggestion).
> - **Proposal, not decided:** "cost of one more day" shown only as the importance class (high, medium, low) of each closure on the map (`docs/spec/2026-11-28-interface-concept.md`).

## 1. In one paragraph

The review and our A/B test reached three conclusions independently:

1. The losses of closed sections do not add up, so a per-section score (F) cannot pick the repair order.
2. The euro figure moves a lot with the traffic assumptions, while the ranking of options does not.
3. OSM hospitals and population need cleaning.

On that basis this document proposes:

- keep the team's key idea (indirect cost leads, decision 008), but say it first as a **relative increase of network travel cost** and as the **cost of one more day** per closure;
- replace F with the **exact best order** computed from cached states;
- give each scenario **its own mode**;
- build a **static page over precomputed results**.

Most of these changes remove work.

## 2. The same conclusion from two sides

| Conclusion | The review | Our A/B test and proposal | What follows |
|---|---|---|---|
| Losses of sections do not add up | Evros, 19 Feb: two roads south of Didymoteicho each add about 1 min alone, but together take Soufli from 20.5 to 46 min (9.3) | Our code found **the same two roads** (Agias Paraskevis street and EO51) independently: reopening either one recovers 87-94 % of the daily detour cost. The order "by benefit of each crossing alone" was never best (3rd of 4 in Tsarevo and Gabrovo, 2nd in Evros) | Drop F as a ranker. Find the best order on the whole timeline |
| Euros are unstable, rankings are stable | Evros: euros spread 3.1x (P5-P95); relative rise of network cost stays within 8.8-11 % (9.3) | Three traffic formulas: same ranking in all three scenarios; euros change by 30 % (Evros), 17 % (Tsarevo) and 2.6x (Gabrovo) | Lead with the relative index; euros as a labelled range |
| Each option's range misleads; the paired comparison does not | Finding 7: ranges overlap while the order never changes | With common draws the best option wins in 94-100 % of draws | Show "A beats B in N % of draws, by X-Y" |
| OSM needs cleaning | 17 OSM "hospitals" in old Gabrovo data; choose 2-4 by hand (6.1.4) | Gabrovo "hospitals" include a partisan medical dugout; Tsarevo has a polyclinic and three unnamed ones. Only 21 of 211 Gabrovo places have a population tag | Hand-picked hospitals; GHS-POP for population |
| Own Sentinel-1 map for Tsarevo is not worth 2 h | CEMS could not map it (8 Sep); GFM shows zero flooded pixels on 9 Sep 2023 (9.2) | The 9 Sep scene is 4 days after the flash flood | Cancel the spike; save 2 h |
| Compute is not the problem if states are cached | Finding 6: an uncapped "check first" multiplies evaluations | One network state takes 0.001 s (Tsarevo), 0.07 s (Evros) and 0.15 s (Gabrovo); Monte Carlo on cached states takes under 1 ms | Precompute everything; the page only switches between results |
| OSM "hospitals" in Evros | The review used one hospital: the General Hospital of Didymoteicho | Of the 4 OSM "hospitals" in our Evros area, only that one is a general hospital (the others: a health centre, a local surgery, a military hospital) | Choose hospitals by hand |

## 3. Conflicts and the proposed way through

| Topic | The review | Team decision | Proposed | To decide |
|---|---|---|---|---|
| What ranks the options | Person-days without a route to a hospital first, detour hours last (6.1.3) | **Decision 008:** indirect cost leads; hospital access is a secondary flag | Follow decision 008, using the review's own detour measures (6.1.6): relative rise of network travel cost first, detour hours per day second, euros as a range third. Hospital flag shown, not ranking | Confirm |
| F and NACH | Drop F; drop NACH with 2 developers (6.1.3, 7) | **Decision 008:** NACH in the core, inside F | Drop F (evidence in section 2). Keep NACH in the core with a new role: a structural map layer, a filter for "at risk next" and "check first" candidates, and the main output of Gabrovo's "prepare" mode. No weights, no normalisation | Confirm the new role of NACH |
| Full loop in all three scenarios | With 2 developers: Evros full, Tsarevo and Gabrovo light (7) | **Decision 003:** all three with the full loop | Three modes on one engine (section 5): each scenario runs the steps its data support. Less work than three repair-order loops | Confirm the modes |
| Lead case in the demo | Open; suggests Evros as a 1-minute proof and Gabrovo for the local story (9.5) | Open | Agree with the review. Under decision 008, Evros is the only case with a measured effect on real satellite data | Choose |
| New code only | Decision 001 is stricter than the rule it quotes (15) | Decision 001 | Keep decision 001. It is the team's choice and avoids ownership questions | No change |
| Monte Carlo draws | 10,000 draws | - | Any number works: 250 fix the choice, 1,000 give about 1 % noise, and the cost is milliseconds. Use 1,000 with a fixed seed | None |

## 4. The model: the review's section 6.1, item by item

| # | Review item | Keep or change | Note |
|---|---|---|---|
| 1 | Section state with levels of evidence; the unit is a whole section | **Keep** | Label the CEMS layers correctly: `observedEventA` = Observed, `modelledEventA` = Modelled. Cut rule: at least 20 m of the section under water, which is 2 Sentinel-1 pixels (as in the review's test). Bridges and embankments above the water are "unclear" |
| 2 | Depth instead of yes/no | **Simplify** | Two classes only, where depth exists (JRC for Gabrovo, CEMS depth raster for Evros): below 0.3 m passable at low speed (Assumed 20 km/h), 0.3 m or more closed. No continuous curve. Pregnolato et al. 2017 to verify |
| 3 | Objective without weights (hospital first) | **Change** (decision 008) | Rank by detour cost. Show: relative rise of network travel cost (%), detour hours per day, euros (P10-P90). Mark dominated options. Hospital flag: people newly over 30 min and people cut off |
| 4 | Hospitals by hand; GHS-POP; "newly over the threshold" | **Keep** | Our data prep found the same OSM problems |
| 5 | One cut from isolation (`networkx.bridges`) | **Keep and widen** | "At risk next" = sections near the water edge or in the modelled layer whose loss cuts people off **or adds the most detour cost**. Same loop as "check first" |
| 6 | Detour cost; relative index leads; impossible trips apart; border nodes | **Keep, and add one output** | **Cost of one more day** per closure = cost of the state minus cost of the same state with that closure open. It is the original question of the technical solution ("what do we lose if this road stays closed 24 hours more?") and needs no new computation |
| 7 | Exact best order by dynamic programming over subsets | **Keep** | It replaces F. Hand-written options are shown as their distance to the best. In Evros, closures reopen on the dates of the map series. Test: on the worked example the program must return "temporary X1, then X2, then repair X1" (30,360 EUR) |
| 8 | "Check first" as regret, per crew minute | **Keep** | Compute both branches for each unclear crossing in advance |
| 9 | Two kinds of uncertainty kept apart | **Keep** | Paired draws, as in the A/B test. Show "A beats B in N % of draws" and the P10-P90 of the difference |
| + | NACH (decision 008) | **New role** | Computed once per network with momepy on the dual graph (formula to check against Hillier, Yang and Turner 2012). Shown as a layer; used to pick candidates; core of Gabrovo's "prepare" mode |

## 5. Three modes on one engine (refines decision 003)

| Scenario | Mode | The one question | Actions | What is real | Main outputs |
|---|---|---|---|---|---|
| **Evros 2026** | Verify and reopen | Which closure costs the most per day, what to verify first, and what to keep passable? | Verify; keep a bypass passable; reopen when the water drains (dates from the 19, 24, 26 and 27 Feb maps) | CEMS observed water on 4 dates | Cost of one more day, check first, at risk next, date slider |
| **Tsarevo 2023** | Repair order | In which order should the destroyed bridges be restored? | Repair; temporary bridge | Closure records from RIA, the municipality and the media; the EMSR693 text: "The main road Tsarevo - Sinemoretz is closed" | Best order, paired comparison, distance of hand-written options |
| **Gabrovo, hypothetical** | Prepare | Which links are weak today, and what would one flood cost per day? | Prepare; pre-position | A measured Galileo report on a real Yantra bridge; JRC depth (Modelled) | Single points of failure, NACH layer, cost of one more day under the hypothetical flood |

**Why this is less work, not more:**

- Evros needs no invented repair days: the water's own dates reopen the roads.
- Gabrovo needs no option comparison.
- Only Tsarevo needs the repair-order search, and its options are few.

## 6. Extensions that add function without adding complexity

| Extension | What the duty officer gets | Why it is cheap |
|---|---|---|
| Cost of one more day, per closure | The original question, answered on the map | The difference of two cached states |
| Who bears the cost | The detour cost split by settlement, as map colour and a sentence ("Settlement X bears N % of the daily cost") | Row sums of the matrix the model already computes |
| At risk next | What to protect before the water rises, e.g. the 157 m bypass street in Evros | The same loop as "check first" |
| Date slider (Evros) | "The next hour" on a real timeline | One evaluation per map date |
| Paired comparison sentence | "Option A beats B in N % of draws, by X-Y EUR" | The Monte Carlo already uses common draws |
| Template sentences | Readable by a non-technical officer in ten seconds | String templates over the results file |
| Source on hover; labels everywhere | Trust | The fields are already in the data contract |
| One-page brief, GeoJSON and GPX export | Something to hand over | Static files written from the results |
| Measured Galileo report | Real use of a space signal | A phone app (GPSTest or GnssLogger, to verify) and one CSV row |
| Validation tables | Credibility | CEMS road-km statistics are in the package; check the 19 Feb "at risk" list against the 24 Feb map |
| Property tests and the worked example | Errors caught early | A few checks: an added closure never lowers the loss; no hand-written option beats the best order |

**Not worth it this weekend, because each adds complexity:**

- continuous depth curves;
- our own Sentinel-1 maps (Tsarevo is empty; Evros has CEMS);
- a live server;
- more indirect-cost categories (decision 008);
- text from a language model;
- scheduling more than one crew.

## 7. Practical fixes to do first (from the review; all cheap)

1. **Submission by 15:00.** The review read the Rules of Contest (3.2.2) as "by 15:00 on the last day". The plan's 15:00-15:30 upload would be late. Upload between 13:30 and 14:30.
2. **Secrets before Saturday's work:**
   - add a `.gitignore` before anyone creates a CDSE OAuth client;
   - never commit secrets;
   - add a README;
   - merge `prototype` into `main` before the repository goes public (the jury would open an empty `main`).
3. **Questions for the organisers:** deadline and channel, pitch length (3 minutes per the review), live demo or video, pre-existing or public code, AI-use disclosure.
4. **Cancel the Tsarevo Sentinel-1 spike** (section 2): 2 h saved.
5. **Write "RIA"** (Road Infrastructure Agency), not "API".
6. **Make plan revision 4 from the agreed points and have the team approve it.** The file is called "approved", but revisions 2 and 3 were never reviewed.

## 8. Who does what, with 2 developers (a suggestion)

| Person | Work, in order |
|---|---|
| Developer 1 (engine) | Loader and cut rule → state evaluator with cache → cost of one more day → best order → check first → paired Monte Carlo → results file per scenario |
| Developer 2 (data and page) | Evros scenario folder first (hand-picked hospitals, GHS-POP) → NACH layer → static page with the four blocks of the review (what we know, check first, options, how sure we are) → sentences and export |
| Non-developers | Tsarevo closure records with sources; the measured Galileo report on a Yantra bridge; 1 h per scenario looking for a real traffic value (decision 008); validation tables; pitch and submission |

**First milestone, Saturday 10:00:** the 19 Feb Evros map over the road network, with the cost of one more day for the two roads south of Didymoteicho. This reproduces the review's preliminary test in the team's own code.

## 9. Decisions needed, with a recommendation

1. **Headline:** relative rise of network travel cost and cost of one more day; euros as a range. *Recommended.* It confirms decision 008 and review item 6.1.6.
2. **F and NACH:** F is replaced by the exact best order; NACH stays as a layer and a filter. *Recommended.* It changes point 5 of decision 008.
3. **Three modes** (section 5). *Recommended.* It refines decision 003.
4. **Lead case:** Evros as a one-minute proof, Gabrovo for the local story, Tsarevo for the repair order. *Recommended.*
5. **Data:** hand-picked hospitals and GHS-POP (access to verify). *Recommended.*
6. **Cancel the Tsarevo Sentinel-1 spike.** *Recommended.*
7. **Upload by 14:30.** *Recommended.*
8. **Static page over precomputed results.** *Recommended.*

## 10. Sources

- The review, prototype branch: `docs/reviews/2026-11-27-plan-review-and-model-proposal.md` (its own sources are listed in its section 8).
- A/B robustness results: `docs/experiments/2026-11-28-ab-robustness-results.md`.
- Decision 008: `docs/decisions/008-indirect-costs-lead.md`.
- Worked example: `docs/spec/2026-11-28-technical-proposal-refined.md`, section 6.
