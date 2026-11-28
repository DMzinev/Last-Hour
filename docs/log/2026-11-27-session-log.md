# Session log: 27 Nov 2026, evening (planning, before hacking)

A record of the planning session with the AI assistant: what was asked, what was checked, and what was decided.

## 1. Done (checked)

| What | How it was checked |
|---|---|
| Repository `DMzinev/Last-Hour` exists: private, MIT licence, `main` with one initial commit (`3cace84`, the licence) | Repository page on github.com |
| Branch `prototype` created from `main` | Branches page lists `main` and `prototype` |
| Review of github.com/cassinihackathons against our plan | `docs/reviews/2026-11-27-cassinihackathons-review.md` |
| Decisions 003-007 written after a team member confirmed them in chat | `docs/decisions/` |
| Plan revision 3 | `docs/plan/2026-11-27-approved-plan.md` |
| `CLAUDE.md` updated; decision 002 marked as partly replaced | Files in this folder |

The GitHub command-line tool (`gh`) is not installed on this computer. The repository work was done in the browser.

## 2. Questions a team member asked, and the answers

1. **Create a repository "last hour".** GitHub does not allow spaces in names. The repository is `DMzinev/Last-Hour`.
2. **Create a branch `prototype` from `main`.** Done (section 1).
3. **"We will not use any of the code, only the documentation."** This agrees with decision 001. Decision 007 records that `docs/` and `howto/` go to `prototype`.
4. **Review github.com/cassinihackathons against our idea and plan.**
   - It is the organisers' archive of earlier hackathon code: 50 repositories, created 2021-2023, nothing from 2024-2026 (Observed, GitHub API).
   - Nothing there covers floods on a road network, hospital access or option comparison.
   - Our plan is realistic for 4 people with a trimmed scope. See the review.
5. **Where does the traffic data come from?** There are no open traffic counts for the study areas. Decision 004: a gravity-model proxy, labelled Assumed. Sources looked at:
   - Bulgaria: the Road Infrastructure Agency (API) has counters and a traffic control system. The State Agency for Road Safety report lists them as API data sources. No open dataset was found.
   - Greece: Egnatia Odos SA publishes traffic data for the motorway and vertical axes. Vertical Axis 80 Ardanio-Ormenio is in the Evros area. No figures for the axis were found.
   - Greek National Access Point (data.nap.gov.gr): has Egnatia Odos real-time datasets. Traffic counts not checked.
   - UNECE E-Road Traffic Census 2020: the page blocks automated access. Not checked.
6. **The link to mobile cells.** No earlier plan or document mentions mobile cells. Options were shown (operator data, OpenCelliD cell sites, BG-ALERT). Decision 005: no mobile cells.
7. **Three scenarios: Tsarevo 2023, Evros/Maritsa 2026, a hypothetical Gabrovo.** Decision 003: all three, each with the full loop; T1 and G1 become light if we are behind at Sat 15:00.
8. **What is the "Sentinel-1 template from CDSE"?**
   - It is the organisers' example notebook `intdev-humaid-examples/Water_Quality_Visualization.ipynb`. It shows how to call CDSE from Python: `sentinelhub` package, OAuth client, Process API, evalscript.
   - The example is Sentinel-2 water quality. We reuse only its pattern and write new code: a Sentinel-1 VV threshold with before/after change detection.
   - Decision 006 adopts it as the template, next to openEO.
9. **Can we make our own Sentinel-1 flood map for Tsarevo with the template?**
   - Yes. A same-orbit pair exists (below).
   - The "after" scene is about 4 days after the flash flood, so the map may show little.
   - Decision 003: a 2-hour time box, then the fallback.

## 3. Data checked in the CDSE STAC catalogue (Observed, 27 Nov 2026)

**Sentinel-1 GRD over Orestiada, Feb 2026:** 18 scenes. The pairs chosen:

| Use | Before | After |
|---|---|---|
| First CEMS product | 7 Feb 2026 16:07 UTC, S1C, ascending | 19 Feb 2026 16:07 UTC, S1C, ascending |
| CEMS monitoring 2 | 12 Feb 2026 04:22 UTC, S1A, descending | 24 Feb 2026 04:22 UTC, S1A, descending |

**Sentinel-1 GRD over Tsarevo, 20 Aug - 20 Sep 2023:**

| Date (UTC) | Satellite | Orbit state | Relative orbit |
|---|---|---|---|
| 22 Aug 04:14 | S1A | descending | 36 |
| 23 Aug 16:00 | S1A | ascending | 58 |
| **28 Aug 16:08** | S1A | ascending | **131 (before)** |
| 3 Sep 04:14 | S1A | descending | 36 |
| 4 Sep 16:00 | S1A | ascending | 58 |
| **9 Sep 16:08** | S1A | ascending | **131 (after)** |
| 15 Sep 04:14 | S1A | descending | 36 |
| 16 Sep 16:00 | S1A | ascending | 58 |

There is no Sentinel-1 scene between 5 and 8 Sep 2023 over Tsarevo.

**Sentinel-2 L2A over Tsarevo, 4-14 Sep 2023:**

| Date | Cloud cover |
|---|---|
| 4 Sep | 80.6 % |
| 9 Sep | 14.7 % and 17.9 % (two tiles) |
| 14 Sep | 28.2 % |

The cloud cover is for the whole tile, not only the study area.

## 4. New risks and unknowns

- The T1 Sentinel-1 map may show no flood (the water has probably drained by 9 Sep).
- The T1 closure records must be found and sourced by hand.
- The JRC map may be too coarse for the Yantra valley in Gabrovo.
- Three scenarios with the full loop leave about 1 hour of buffer.
- To verify:
  - the Tsarevo flood date (5 Sep 2023);
  - the Sentinel Hub free-tier processing quota;
  - the JRC map version and resolution.

## 5. Decisions

- `docs/decisions/003-three-scenarios-full-loop.md`
- `docs/decisions/004-traffic-gravity-proxy.md`
- `docs/decisions/005-no-mobile-cells.md`
- `docs/decisions/006-plan-changes-after-archive-review.md`
- `docs/decisions/007-repository-last-hour.md`

## 6. Next 3 steps

1. Add the team members as collaborators to `DMzinev/Last-Hour`. After a separate confirmation, copy `docs/` and `howto/` into `prototype`.
2. Ask the organisers the two open questions (Rules of Contest, OSNMA receivers). Assign tracks A-D and the Tsarevo closure list.
3. Each data person creates a CDSE account and an OAuth client. Download the EMSR868 packages.

## 7. Sources

- GitHub organisation: https://github.com/cassinihackathons (API: https://api.github.com/orgs/cassinihackathons/repos)
- Organisers' CDSE example: https://github.com/cassinihackathons/intdev-humaid-examples
- CDSE STAC catalogue: https://stac.dataspace.copernicus.eu/v1
- Egnatia Odos, Vertical Axis 80 Ardanio-Ormenio: https://egnatia.eu/?p=9727
- Greek NAP, Egnatia Odos dataset: https://data.nap.gov.gr/dataset/egnatia-odos-rtti-vms-igoumenitsa-arachthos
- State Agency for Road Safety report (API data sources): https://www.sars.gov.bg/wp-content/uploads/2025/09/Doklad-BDP_obsht.pdf
- UNECE road traffic volumes (presentation): https://archive.unescwa.org/sites/www.unescwa.org/files/u1442/2_unece_road_traffic_volumes_and_sdgs-alexander_blackburn.pdf
- OpenCelliD: https://wiki.openstreetmap.org/wiki/OpenCellID

## 8. Addendum, 28 Nov 2026

- **After this log was written:** `docs/` and `howto/` were pushed to `prototype` on 27 Nov 2026 at 23:33 (commit `be925ec`). This was step 1 of section 6, done with git from a temporary copy of the repository.
- **Wording:** on 28 Nov "the team" was changed to "a team member" where one person confirmed something in chat. This applies to this log and to the status lines of decisions 003-007.
- **What came next:** decisions 008 and 009 and the work of 28 Nov are in `docs/log/2026-11-28-session-log.md`.
