# 006. Plan changes after the review of github.com/cassinihackathons

- Date and time: 27 Nov 2026, evening
- Status: accepted (confirmed in chat by a team member on 27 Nov 2026). On 28 Nov 2026 decision 008 put NACH back in the core scope; decision 009 then returned it to "only if time", so change 1 below applies again. **Change 4 (own Sentinel-1 maps from the CDSE template) no longer applies: plan revision 4, approved by decision 011, lists our own Sentinel-1 flood maps under what is not built.**
- Context:
  - We reviewed the organisers' archive of earlier hackathon code (`docs/reviews/2026-11-27-cassinihackathons-review.md`).
  - The review proposed five changes to the plan. The team accepted three.
- Options:
  1. Move NACH (indicator A) out of P1.
  2. Limit compute: "check first" on at most 10 crossings; Monte Carlo only on the final comparison.
  3. Add a README task to step 6.
  4. Use the organisers' CDSE Sentinel Hub example as a template for our own Sentinel-1 maps.
  5. Decide the visibility of the repository (handled in decision 007).
- Decision:
  - **Accepted: 1, 3 and 4.**
    - NACH moves to "if time". F then uses B and C only, and we say so.
    - Step 6 gets a README task: what is Observed, Derived, Modelled, Assumed and simulated, and how to run the demo in one command.
    - The template is `intdev-humaid-examples/Water_Quality_Visualization.ipynb`.
      - We follow its pattern: `sentinelhub` package, CDSE OAuth client, Process API, evalscript.
      - Our code is new. The evalscript is a Sentinel-1 VV threshold with before/after change detection. The threshold is Assumed and calibrated against the CEMS map.
      - openEO stays as the alternative.
      - Scene pairs, checked in the CDSE STAC catalogue on 27 Nov 2026:
        - Evros: 7/19 Feb 2026, Sentinel-1C, ascending, 16:07 UTC (19 Feb matches the first CEMS product);
        - Evros: 12/24 Feb 2026, Sentinel-1A, descending, 04:22 UTC (24 Feb matches CEMS monitoring 2);
        - Tsarevo: 28 Aug / 9 Sep 2023, Sentinel-1A, relative orbit 131, ascending, 16:08 UTC.
  - **Not accepted: 2.** The compute limits are not part of the plan. Runtime is still measured as in step 2.
- Reason: each accepted change saves time or adds a visible strength. The team did not want fixed compute limits.
- Consequences:
  - The cut order changes (see the plan, revision 3).
  - Our own Sentinel-1 map needs a CDSE login and an OAuth client. A person creates them, not the AI.
  - The Sentinel Hub processing quota for the free tier is to verify.
- Related files:
  - `docs/reviews/2026-11-27-cassinihackathons-review.md`
  - `docs/plan/2026-11-27-approved-plan.md` (revision 3)
