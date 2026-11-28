# 009. Focus on flood indirect costs with water depth; a map for the picture, charts and tables for the numbers

- Date and time: 28 Nov 2026, night
- Status: accepted (a team member's answers in chat on 28 Nov 2026). It replaces points 3 and 5 of decision 008. **Point 7 (users) is replaced by decision 013:** one main user; companies are second. Decision 011 completes point 3 with the depth rule for a section. **Point 2 ("no direct damage, no other cost categories") is changed by decision 020: the output exposed in places cut off is added, and the repair cost of flooded roads if time.**
- What was asked and what follows: points 1, 2, 3 (the 0.3 m threshold), 5, 6 (NACH), 7 and 8 were stated or chosen in chat. Points marked "(from the base plan)" follow from point 1 and were not asked separately.
- Context:
  - A teammate's review (`docs/reviews/2026-11-27-plan-review-and-model-proposal.md`, prototype branch) proposed a leaner model and app.
  - Our refinement (`docs/reviews/2026-11-28-refinement-of-plan-review.md`) listed possible extensions.
  - The team wants to follow the teammate's plan, keep it small, and stay on the key idea.
- Options:
  - What to compute:
    - indirect costs, with water depth deciding whether a road is slow or closed;
    - indirect costs, water yes/no;
    - indirect plus direct damage (depth-damage curves and land use).
  - Hospitals and NACH in the demo:
    - no hospitals, NACH only if time;
    - no hospitals, NACH in the core;
    - hospital flag kept, NACH only if time.
  - How the numbers are broken down: by road section, by settlement, by day, or by cost type.
- Decision:
  1. **Base plan:** the teammate's review and model proposal. Add something only if it clearly improves what the app does.
  2. **Scope:** floods only, indirect costs only. Nothing else: no other hazards, no direct damage, no hospital access, no mobile cells, no other cost categories.
  3. **Water depth decides passability**, for precision (Pregnolato et al. 2017 to verify; Assumed thresholds):
     - below 0.3 m: passable at low speed;
     - 0.3 m or more: closed;
     - a section counts as touched when at least 20 m of it is under water (from the base plan).
  4. **Depth data per scenario** (checked in the data on 28 Nov 2026):
     - **Evros 2026:** CEMS flood depth raster, continuous metres, about 30 m pixels, labelled Modelled (CEMS method "Modelling"). The flood extent itself stays Observed.
     - **Gabrovo, hypothetical:** JRC 100-year map, depth in metres, 100 m pixels, Modelled. Only 5.5 % of its wet pixels are below 0.3 m, so depth changes little there.
     - **Tsarevo 2023:** no depth data. Closures come from records; destroyed bridges are closed.
  5. **No hospital access in the demo.** It is a next feature (replaces decision 008, point 3).
  6. **NACH only if time** (replaces decision 008, point 5; chosen in chat). **Priority F is dropped:** the best order is found on the whole timeline (from the base plan).
  7. **Users:** professional organisations - state institutions and private companies. The app must be simple enough for any professional user to work with.
  8. **Interface:**
     - **qualitative presentation on the map:** where the water is, how deep (two classes), which roads are slow, closed or unclear, and which closures matter most (as classes);
     - **quantitative presentation in charts and tables**, broken down **by cost type**: lost time, extra kilometres, trips that cannot be made.
- Reason: the key idea is indirect flood costs. Depth makes the closures more precise without new scope. One clear breakdown keeps the numbers easy to use.
- Consequences:
  - The engine must keep the three cost types apart, including trips that cannot be made. The A/B test code merges them; the app must not.
  - Extensions in the refinement that fall outside this scope are dropped (see its outcome note).
  - The concept for the screen is in `docs/spec/2026-11-28-interface-concept.md`.
  - Plan revision 4 should be written from the teammate's plan with this decision, and approved by the team.
  - To check: the 0.3 m threshold and the low speed below it (Pregnolato et al. 2017).
- Related files:
  - `docs/reviews/2026-11-27-plan-review-and-model-proposal.md`
  - `docs/reviews/2026-11-28-refinement-of-plan-review.md`
  - `docs/decisions/008-indirect-costs-lead.md`
  - `docs/spec/2026-11-28-interface-concept.md`
