# 008. Indirect costs are the key result; hospital access is secondary

- Date and time: 28 Nov 2026, early morning
- Status: accepted (a team member's answers in chat on 28 Nov 2026). It replaces parts of decisions 004 and 006 and the "lead criterion" in the approved plan (revision 3). **Points 3 (hospital flag) and 5 (NACH in the core) are replaced by `009-focus-and-interface.md`:** no hospital access in the demo; NACH only if time. **Point 2 (detour cost only) is widened by decision 020: the output exposed in places cut off, and the repair cost of roads if time. Point 4 (the gravity proxy) is replaced by decision 019.**
- Context:
  - The approved plan (revision 3) and the refined proposal made "people without timely hospital access" the lead criterion, with money second.
  - The team corrected this: the key idea is to estimate the **indirect costs** of a flood. Hospital access is a next feature of the app.
- Options:
  - Hospital access in the demo:
    - out of the demo, roadmap only (pro: less work; con: loses a strong human angle);
    - secondary information: computed and shown as a flag, but it does not rank the options (pro: keeps the human angle at low cost; con: one more number on the screen).
  - Indirect cost categories in the demo:
    - detour cost only (B: extra time and km, plus trips that cannot be made);
    - plus lost working time (needs an assumed employment share and daily wage);
    - plus stopped business after stock depletion (all numbers assumed).
  - Traffic:
    - keep the proxy only (decision 004);
    - spend up to 1 h per scenario finding a real traffic value on the main roads, to calibrate the proxy.
  - NACH (space syntax, the basis of the indirect-loss method in Penchev 2017):
    - keep it as "if time" (decision 006);
    - bring it back into the core scope.
- Decision:
  1. **The key result is the indirect cost in EUR**, shown as a range (P10 / P50 / P90). Options are ranked by it.
  2. **Indirect cost in the demo = detour cost only (indicator B).** Lost working time and stopped business stay in the roadmap.
  3. **Hospital access is secondary information.** It is computed and shown as a flag per option, but it does not change the ranking.
  4. **Traffic:** up to 1 h per scenario to find a real traffic value (annual average daily traffic) on the main roads. If found, it calibrates the proxy on that road and is labelled Observed. If not, the proxy stays (Assumed). This replaces "no search for real counts" in decision 004.
  5. **NACH is back in the core scope.** It is computed with momepy (BSD) on the angular (dual) graph and is part of the priority F. This replaces the first change in decision 006.
- Reason: the team's idea, from the original technical solution, is indirect loss estimation with space syntax (Penchev 2017). The money result must therefore lead and must rest on as much real data as we can get.
- Consequences:
  - The money result now carries the main message, but it rests on assumed traffic unless real values are found. Ranges and switching values must be visible on the main screen.
  - The A/B test on the traffic formula becomes more important: if the best option changes with the formula, the calibration is essential.
  - The model track gets about 2-3 h more work for NACH (Assumed). NACH leaves the cut order's first place.
  - The decision rule changes: lowest money P50; show the runner-up, the switching value and the hospital flag.
  - The plan (revision 3) must be updated in the teammate's revision: the lead criterion, the cut order, step 2 and the pitch story.
  - To check: the exact NACH formula in Hillier, Yang and Turner (2012), as the technical solution says.
- Related files:
  - `docs/decisions/004-traffic-gravity-proxy.md`
  - `docs/decisions/006-plan-changes-after-archive-review.md`
  - `docs/spec/2026-11-28-technical-proposal-refined.md`
  - `context/tehnichesko-reshenie.txt`
