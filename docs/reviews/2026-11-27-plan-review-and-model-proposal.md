# Review of the plan and decisions 001-007, with a model and app proposal

- Date: 27 Nov 2026, late evening
- Status: **proposal, not yet discussed or approved by the team.** Nothing here has been built or run.
- Review type: EXTERNAL (a fresh AI session that did not write the plan), requested by a team member.
- Reviewed: `docs/plan/2026-11-27-approved-plan.md` (revision 3), `docs/decisions/001` to `007`,
  `docs/log/2026-11-27-session-log.md`, `docs/reviews/2026-11-27-cassinihackathons-review.md`.
- Team size used here: 4 members, 2 of them developers.
- Items marked "(to verify)" come from the reviewer's general knowledge and were not checked.

## 1. What was checked and holds

| Claim in the plan | Check (27 Nov 2026) | Result |
|---|---|---|
| Library versions and licences (section 3) | PyPI JSON API | All match. osmnx 2.2.0, networkx 3.7 and momepy 1.0.0 need Python 3.12 or newer: check the Python version of the CDSE Jupyter service |
| EMSR868 Orestiada products | CEMS Rapid Mapping public API | 19, 24 and 26 Feb 2026 products are downloadable; monitoring 1 (ICEYE, 22 Feb) was not produced |
| "Monitoring 4: date to be read from the package" | Same API | ICEYE, 27 Feb 2026 13:43 UTC |
| EMSR693 Tsarevo has no delineation | Same API | Correct. Status: "Not produced because of remote sensing limitations" (COSMO-SkyMed, 8 Sep 2023 03:57 UTC) |
| Repository is private; no secrets in the branch | GitHub (anonymous request returns 404); text scan of the branch | Correct. No keys, e-mail addresses or personal data found |

## 2. New facts found during the review

**The EMSR868 package is three layers, not one.** The 19 Feb Orestiada package
(`EMSR868_AOI01_DEL_PRODUCT_v1.zip`) contains:

| Layer | What it is | Polygons |
|---|---|---|
| `observedEventA` | Water extracted from Sentinel-1 ("Semi-automatic extraction") | 175 |
| `modelledEventA` | Water added by CEMS modelling ("Modelling") | 651 |
| `floodDepthA` | Modelled depth in 5 classes (below 0.50, 0.50-1.00, 1.00-2.00, 2.00-4.00, above 4.00 m), plus a raster | 1,943 |

The plan labels "CEMS delineations" as Observed. Only the first layer is observed. There is no
transportation layer in the package, so a comparison with CEMS is possible only against its summary statistics.

**CEMS exposure statistics, Orestiada AOI** (flooded area and affected roads):

| Product | Flooded area, ha | Highways, km | Local roads, km | Secondary roads, km | Cart tracks, km |
|---|---|---|---|---|---|
| 19 Feb (Sentinel-1) | 4,869.3 | 1.6 | 4.6 | 0.5 | 147.5 |
| 24 Feb (Sentinel-1) | 5,910.7 | 2.5 | 5.0 | 0.6 | 197.7 |
| 26 Feb (TerraSAR-X) | 4,986.5 | 2.5 | 2.8 | 0.2 | 173.3 |
| 27 Feb (ICEYE) | 5,148.7 | 3.4 | 3.1 | 0.8 | 185.1 |

Estimated population of the AOI: 46,000. Affected residential area on 19 Feb: 2.0 ha.

**EMSR693 activation text** states: "The main road Tsarevo - Sinemoretz is closed." This is one sourced
closure for the Tsarevo scenario.

## 3. Findings: critical

1. **Capacity.** The plan has three code tracks for three people (data, model, app), 21-28 h in total. Two
   developers have 36-38 h by the plan's own figure (18-19 h each, decision 001). Setup, integration and final
   checks take 9-14 h of that, which leaves 22-29 h. It fits on paper with no reserve, before mentor sessions
   and the pitch workshop. Track C (app and Galileo loop, 6-8 h) has no owner. All seven steps are P1, while
   the team guide asks for P1 to be at most 60% of the time. The existing review has a variant for 3 people
   and none for 2 developers.
2. **Evros has no damage data.** EMSR868 has delineation products only, no grading. The water does not recede
   during the week (table above), so roads reopen when the water drains, not when a crew finishes. Repair days
   and costs in E1 are entirely assumed, and the switching values are computed on them.
3. **Evros may show very little.** On 19 Feb about 6.7 km of drivable roads are affected; the other 147.5 km
   are cart tracks, which the OSMnx `drive` network leaves out. Whether any settlement loses hospital access
   is unknown until the overlay is run. The note on the earlier Gabrovo prototype says only a small share of
   people were affected in hospital access.
4. **"Best option" is not defined.** "Check first" and the switching value both depend on an ordering of
   options that is written nowhere (hospital flag, money, or F).
5. **F has no role.** The options panel (step 3, action 5) does not show it. F still divides by cost times
   duration, while the plan says there are no repair costs.

## 4. Findings: significant

6. **Compute time.** Decision 006 rejects the compute limits, but step 2 keeps "under 30 s". The earlier
   Gabrovo run gave 187 cut sections. An uncapped "check first" is sections x 2 x options x days of network
   evaluations.
7. **The ranges will mislead.** The traffic factor multiplies every option equally, so the ranges overlap
   while the order never changes, and no switching value exists for traffic. `brentq` is not needed: money is
   linear in the parameters, and repair days are integers.
8. **The gravity model has no scale.** Without a constant for total trips the euro figure is arbitrary by
   orders of magnitude. The "road-class factor" has no definition in an origin-destination model.
9. **Disconnected pairs in B** give an infinite cost. The plan does not say what happens to them.
10. **Graph boundary.** A clipped graph produces false isolation when the detour leaves the study area.
    Orestiada is next to the Turkish border, so the nearest hospital on the graph may be in Edirne (to verify).
    The earlier Gabrovo data had 17 OSM "hospitals".
11. **Bridges.** "Buffer to decide" is not a rule. A flood polygon under a bridge would cut the most important
    links.
12. **Tsarevo, own Sentinel-1 map.** CEMS could not map the flood with COSMO-SkyMed on 8 Sep. A Sentinel-1
    scene from 9 Sep is almost certain to be empty, so the 2-hour time box is likely wasted.
13. **Tsarevo, other points.** Real closure records must not receive invented Galileo fields; leave them empty.
    The 30-minute threshold is probably exceeded for everyone before the flood, because the regional hospital
    is in Burgas (to verify).
14. **Deadline.** The plan uploads at 15:00-15:30 with a "hard deadline 16:00"; the team's presentation
    document says submission by 15:00. The list of questions for the organisers has two items. Missing: exact
    deadline, submission channel, pitch length, live demo or video, pre-existing code, AI-use disclosure. The
    OSNMA question is moot, since OSNMA is out of scope.
15. **Decision 001.** The rule it quotes allows code that is "publicly available", and `resilience-live` is
    public and MIT. The decision is stricter than the rule and was taken before the organisers answered.

## 5. Findings: repository and documents

- `main` holds only the licence, and step 6 has no merge from `prototype`. The jury would open an empty repository.
- There is no `.gitignore`, `README.md`, `docs/stack.md` or `docs/plan/00-goal.md`. CDSE OAuth secrets arrive
  on Saturday and the history becomes public on Sunday.
- The plan refers to six files under `context/` and to `CLAUDE.md`; none of them is in the repository.
- The plan is named "approved", but states that revisions 2 and 3 were not reviewed by the team. The existing
  review was written against revision 2, before decision 003 tripled the scenarios.
- "API" stands for the Road Infrastructure Agency (АПИ) and reads as a software interface. Use "RIA".
- Decision 003 gives +4-6 h in one place and +3-5 h in another, and counts track A only.

## 6. Proposal: one engine, three modes

The plan asks the same question (repair order) in three scenarios, but the data support three different questions.

| Scenario | Question the data support | Actions |
|---|---|---|
| E1 Evros | The water is still there: what to verify, and where to position in advance | Verify, pre-position, reopen as water drains |
| T1 Tsarevo | Bridges are destroyed: in which order to restore them | Repair, temporary bridge |
| G1 Gabrovo | What would happen: which links are weak today | Prepare |

### 6.1 Model

1. **Section state with levels of evidence.** In the observed water: "probable cut". Only in the modelled
   water: "possible". A bridge or embankment above the water: "unclear", sent to the field check. The
   flooded-length threshold is tied to the Sentinel-1 resolution, not to an arbitrary buffer. The unit of
   action is a whole section of one road, not a single graph edge: a corridor opens only when all of it is passable.
2. **Depth instead of yes/no.** Passability follows a depth-speed function (Pregnolato et al., 2017): cars
   stop at about 0.3 m. The lowest CEMS class is "below 0.50 m", so check the depth raster for E1. The JRC map
   for G1 gives depth in metres.
3. **Objective without weights.** Order the options by person-days without a route to a hospital, then
   person-days over the threshold, then hours of detour. Show which option is dominated. This removes F,
   the normalisation and the rank reversal.
4. **Hospital access.** Population from the JRC GHS-POP grid (100 m, a Copernicus product; access to verify).
   Hospitals chosen by hand, 2-4 per scenario. People with no route before the flood are excluded as a data
   error. Count "newly over the threshold", not "over the threshold".
5. **One cut from isolation.** For each state, find the edges whose single loss cuts people off from every
   hospital (`networkx.bridges`) and the number of people behind each. Crossed with the water's edge and the
   modelled layer, this gives "at risk next". It needs no traffic and no costs.
6. **Detour cost.** Routes are chosen by travel time, so the euro figure is linear in the value of time, the
   cost per km and the traffic volume. The lead number is the relative increase of total travel cost in the
   network, because the gravity constant cancels. Hours of detour per day come second; euros third, with one
   recorded assumption for trips per person. Disconnected pairs are counted separately as trips made
   impossible. Border crossings enter as external nodes for transit.
7. **Options and the best order.** Benefits do not add up: two detours substitute for each other, and a
   corridor gives nothing until it is whole. For up to 8-10 actions, find the exact best order by dynamic
   programming over subsets (256 states for 8). Hand-written options are shown as the distance to it. In E1
   each closure also has its own reopening date from the observed maps.
8. **"Check first" as regret, without probabilities.** For each unclear crossing: the loss if we bet on its
   wrong state, divided by the crew's travel minutes to it. Zero means the check does not change the decision.
9. **Two kinds of uncertainty, kept apart.** Parameters (value of time, speeds, days) are drawn identically
   for all options; show "A wins in N% of the draws" and the range of the difference. The state of the
   crossings is handled by item 8.

### 6.2 Validation

- **Overlay:** our km by road class against the CEMS statistics for 19 Feb (1.6 / 4.6 / 0.5 km).
- **Forecast:** sections marked "at risk" on 19 Feb against those flooded on 24 Feb, when the water grows from
  4,869 to 5,911 ha. Satellite data on both ends.
- **Closures:** reported closures for Evros and Tsarevo against the ones we flag. Research work for the two
  non-developers.
- **Property tests:** an added closure never lowers the loss; no hand-written option beats the best order.

### 6.3 Galileo

- **A measured report instead of a simulated one:** a team member walks to a real bridge on the Yantra and
  records a position with an app that shows the Galileo satellites used in the fix (GPSTest or GnssLogger,
  to verify on our phones). The position is measured, the flood stays hypothetical, and it is labelled so.
- **Use the accuracy:** a report confirms a crossing only if its accuracy is less than half the distance to
  the nearest other candidate.
- **Interference:** with an interference flag, confirmation needs a second independent report.

### 6.4 App

- **A static page over precomputed results.** Item 8 computes both branches for every crossing anyway, so the
  "confirmed closed / open" button only switches the branch. No server, and nothing is computed live in front
  of the jury.
- **Layout follows the loop:** what we know, check first, option comparison, robustness of the decision.
- **Map:** section status (with a line pattern, not colour alone), added minutes to hospital per settlement,
  sections at risk, and a slider over the product dates.
- **Sentences, not only numbers:** "If this bridge is closed, village X loses access and the best plan changes
  from A to B." Built from templates, with no language model.
- **Source of every number on hover:** source, method, assumptions. The "hypothetical scenario" banner stays on G1.
- **Export:** a one-page brief for the duty officer, GeoJSON and GPX.

## 7. What the team has to decide

These proposals touch recorded decisions and need new records if accepted:

- The three modes refine decision 003.
- Removing F and the new objective change section 3 of the plan.
- GHS-POP is a new dataset for `docs/stack.md`.
- The static page answers open question 3 of the plan.
- With 2 developers: E1 with the full loop, T1 and G1 light from the start; NACH, our own Sentinel-1 maps
  and F dropped.

**First test, about 45 minutes:** overlay the 19 Feb product on the road network and see whether any
settlement loses or lengthens its route to a hospital. If none does, items 5 and 8 carry the demo, and the
comparison of repairs moves entirely to Tsarevo.

## 8. Sources

- CEMS Rapid Mapping public API: `https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/?code=EMSR868` (also `EMSR693`, `EMSR758`)
- EMSR868 Orestiada package, 19 Feb 2026: `https://rapidmapping.emergency.copernicus.eu/backend/EMSR868/AOI01/DEL_PRODUCT/EMSR868_AOI01_DEL_PRODUCT_v1.zip`
- PyPI JSON API: `https://pypi.org/pypi/<package>/json`
- Pregnolato, Ford, Wilkinson and Dawson (2017), "The impact of flooding on road transport: A depth-disruption
  function", Transportation Research Part D (to verify before citing in the pitch)
