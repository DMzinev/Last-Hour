# Journal: review, research and tests, 27 Nov 23:35 - 28 Nov 01:25 EET

A record of one working session with an AI assistant, at the request of a team member: what happened, what
changed, how it was done, why, and with what result. The session did not write the plan it reviewed
(review type: EXTERNAL).

**Read this first.** No project code was written. The test numbers below are **preliminary**: they come from
one-off scripts kept outside the repository, with assumed parameters. The team must reproduce them with its
own code before using them. Details and tables are in
`docs/reviews/2026-11-27-plan-review-and-model-proposal.md` (sections 1-8, and the addendum in section 9).

## 1. What happened, in order

| № | What happened | How | Why | Result |
|---|---|---|---|---|
| 1 | Read the plan (revision 3), decisions 001-007, the session log and the archive review | Cloned the branch `prototype` | The team member asked for errors, gaps and omissions | 5 critical and 10 significant findings, plus repository gaps |
| 2 | Checked the facts the plan depends on | PyPI JSON API; CEMS Rapid Mapping public API; a text scan of the branch | A plan is only as good as its facts | Library versions and licences correct; EMSR868 products downloadable; EMSR693 has no flood map; no secrets in the branch |
| 3 | Team size corrected: 4 members, 2 of them developers | Stated by the team member | The first capacity estimate assumed 2 people in total | Code work fits on paper (21-28 h needed, 22-29 h available) with no reserve; one code track has no owner |
| 4 | Explained what F is and proposed to drop it | From the plan, section 3 | It is not shown on the decision screen and divides by repair costs that do not exist | Recorded as a proposal |
| 5 | Proposed a model and an app without counting coding hours | Analysis of the plan and of the data | Requested as a target design | "One engine, three modes"; objective without weights; "check first" as regret; a static page |
| 6 | Opened the EMSR868 package of 19 Feb | Downloaded and listed it | To know what the main input really contains | Three layers: observed water, modelled water, modelled depth. The plan treated them as one "Observed" layer |
| 7 | Wrote the review file and pushed it | Commit `059f71a`, 27 Nov 23:58 | To keep the findings with the code | `docs/reviews/2026-11-27-plan-review-and-model-proposal.md` |
| 8 | Researched the contest and the available data | Official pages, the Rules of Contest (17 pages read), the `cassinihackathons` archive, the GFM catalogue, Eurostat | To see what is realistic and what can win | Deadline 15:00; three award criteria; Challenge 2 text; GFM, Eurostat and GHS-POP usable |
| 9 | Recommended GFM as the main flood input | Area counts in a rectangle around the AOI | GFM gives a map for every Sentinel-1 pass | **Later withdrawn** (entry 11) |
| 10 | Verified the open points | Exact AOI polygon instead of a rectangle; GHS-POP listing; organisers' pages | The team member asked for the unverified items to be checked | GHS-POP downloadable; venue is TU Gabrovo; value of time only partly found |
| 11 | Ran the access test for Evros | OSM roads, settlements and hospital; flood layers overlaid on the roads; shortest paths before and after | The plan's lead criterion is hospital access, and nobody had checked whether the event affects it | GFM: no effect. CEMS: nobody cut off, but 16 settlements delayed on 19 Feb |
| 12 | Ran the gravity model and the Monte Carlo | 49 settlements with a population tag, 10,000 draws, seed 42 | The team member asked whether these calculations should be applied | About EUR 11,650 per day (6,430-20,030); a relative rise of 8.8-11% |
| 13 | Traced which closures cause the delay | Closed the flooded roads one at a time on the shortest route | The Monte Carlo showed that road EO51 alone explains only 1.2% of the cost | Two roads together cause it (section 3) |
| 14 | The team member asked why the work went so deep into Greece | - | The plan puts Evros first, and the tests followed it without asking | The lead scenario is recorded as an open question |
| 15 | The team member clarified that "our tools" are the generally available ones | - | An earlier answer listed what was missing on one laptop | Corrected in the review addendum |
| 16 | Wrote the addendum and pushed it | Commit `ca7a7af`, 28 Nov 01:08 | To record what was learned after the review file | Section 9 of the review file |
| 17 | Wrote a plain-language summary in Bulgarian for the team | A .docx kept outside the repository | Requested for people who do not read the technical files | Not in the repository |

## 2. What changed in the repository

| File | Change | Commit |
|---|---|---|
| `docs/reviews/2026-11-27-plan-review-and-model-proposal.md` | New: findings and the model/app proposal | `059f71a` |
| Same file | Addendum (section 9): checked facts, test results, corrections, open questions, UI brief, pitch skeleton | `ca7a7af` |
| `docs/log/2026-11-28-review-session-journal.md` | New: this journal | this commit |

Not changed: the plan, decisions 001-007, `howto/`, the branch `main`. No code was added.

## 3. What changed in our understanding (corrections made during the session)

| First statement | Corrected to | Why it was wrong |
|---|---|---|
| "You are 2 people; the plan needs 35-48 person-hours" | 4 members, 2 developers; code work fits with no reserve | The team size was misread |
| "Evros may show very little" | With the CEMS layers, 16 settlements are delayed on 19 Feb; nobody is cut off | It was untested until entry 11 |
| "Use GFM as the main flood input" | CEMS stays the main input; GFM is a supplementary layer | Inside the exact AOI polygon GFM shows 2,104 ha against 4,869 ha in the CEMS statistics, and cannot judge 1,435 of 2,245 km of roads |
| "GFM shows 1,370 ha on 18 Feb and 6,019 ha on 19 Feb" | 504 ha and 2,104 ha inside the AOI polygon | The first count used a rectangle that also covers Turkey and Bulgaria |
| "One section of EO51 decides the loss" | EO51 and a 157 m secondary street together decide it; each alone adds about 1 minute | The first reading assumed that the largest flooded road was the cause |
| "These packages are missing on this machine" | The team's tools are the generally available ones | One laptop is not the project's toolset |

One test was not completed: the GFM run for 24 Feb used a frame that covers 5% of the AOI.

## 4. Results

**Contest facts (checked):**

- Submission **by 15:00** on Sunday, marked as completed on the platform (Rules of Contest, 3.2.2). The plan's
  upload window of 15:00-15:30 would be late.
- Award criteria, 0-5 each: relevance to the theme and challenge; innovativeness and value; quality of the
  team. A tie is decided by relevance (4.5).
- Challenge 2 is framed around basic services, routes for goods and people using Galileo, and the resilience
  of civilian infrastructure.

**Evros, 19 Feb 2026 (preliminary):**

| Measure | Value |
|---|---|
| Settlements cut off from the hospital | 0 |
| Settlements with a longer route (CEMS observed layer) | 16, with 5,658 people by OSM tags; 10 more have no tag |
| Soufli to the hospital | 20.5 min normally, 46 min with both roads closed |
| Detour cost per day, P5 / P50 / P95 | EUR 6,430 / 11,650 / 20,030 |
| Person-hours of detour per day, P5 / P50 / P95 | 410 / 730 / 1,200 |
| Rise of total travel cost in the network, P5 / P50 / P95 | 8.8% / 9.8% / 11.0% |
| Share of the cost caused by EO51 alone | 1.2% |
| 24 Feb, CEMS observed layer | The secondary street is dry and the delay disappears |

**What the results mean for the model:**

- Losses do not add up per road section, so a per-section score (F) would miss the case that matters.
- The euro figure spreads 3.1 times between P5 and P95, while the relative index stays within 8.8-11%. Lead
  with the index and the hours; show euros as a range.
- The number of trips per person drives the euro result (rank correlation 0.79), so that assumption needs a source.
- The observed and the modelled CEMS layers disagree on the key roads, which is a real case for "check first".

**Limits:** the graph stops before Alexandroupoli; population tags cover 49 of 97 settlements; speeds and all
cost parameters are assumed; nothing is confirmed in the field; Tsarevo and Gabrovo were not tested.

## 5. Open questions

1. Which case leads the demo and the pitch: Gabrovo, Tsarevo or Evros?
2. Where does the "fresh code" rule come from, and does it apply to the 12th edition?
3. Pitch and submission language.
4. Sources for the value of time and the cost per km.
5. Do the local agenda times differ from the 15:00 in the Rules?

## 6. Next 3 steps

1. Choose the lead case, then write plan revision 4 with the 15:00 deadline corrected.
2. Build the simplified UI as a static HTML page (brief in section 9.6 of the review file).
3. Reproduce the Evros test in project code, with the graph extended to Alexandroupoli and population from GHS-POP.

## 7. Sources

- Rules of Contest, after Corrigendum 1: `https://www.cassini.eu/hackathons/sites/default/files/2024-09/Rules%20of%20Contest%20-%20Cassini%20Hackathons%20Prize%20after%20Corrigendum%201.pdf`
- 12th edition page and tools page: `https://www.cassini.eu/hackathons/`, `https://www.cassini.eu/hackathons/tools`
- CEMS Rapid Mapping public API: `https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/?code=EMSR868`
- GFM catalogue: `https://stac.eodc.eu/api/v1` (collection `GFM`)
- GHS-POP: `https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/`
- Eurostat tables `nama_10r_3gva` and `nama_10r_3empers`
- OpenStreetMap through the Overpass API (© OpenStreetMap contributors, ODbL)
