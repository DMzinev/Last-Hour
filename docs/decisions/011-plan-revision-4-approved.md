# 011. Plan revision 4 is approved; it replaces revision 3

- Date and time: 28 Nov 2026, 11:12 EET
- Status: accepted (a team member's "одобрявам" in chat on 28 Nov 2026). The teammate has not yet reviewed the plan. Point G of the plan is not part of this decision.
- Context:
  - Revision 3 of the plan was out of date after decisions 008 and 009, and it had to be read together with them and with the teammate's review (the base plan).
  - A team member asked a different AI model family (Antigravity / Gemini) for an independent review: `docs/reviews/2026-11-28-antigravity-review.md`.
  - The team member asked for the plan to be updated with the best proposals of that review. The result is `docs/plan/2026-11-28-plan-revision-4.md`, written with `/hk-plan`, `/hk-risk` and `/hk-review-plan`.
  - The plan review asked for four fixes. The team member answered four questions in chat, and the fixes were applied before the approval.
- Options:
  - Keep revision 3 and read it with decisions 008 and 009.
    - Pro: no new document. Con: three files to read together, with parts that contradict each other; a risk for people and for coding agents.
  - One `docs/SPEC.md` instead of a plan revision, as the independent review proposed.
    - Pro: short, made for coding agents. Con: one more document type next to the plan; it leaves the hk process.
  - Plan revision 4, written to be read alone, with the contract for the results file inside it.
    - Pro: one file to follow; it stays in the hk process. Con: it changes parts of decision 003 and must list them openly.
- Decision: plan revision 4 is the working plan. With it the team member confirmed points A-F of its section 0:
  1. **A.** The 2-hour own Sentinel-1 map for Tsarevo 2023 is cancelled. The empty GFM result of 9 Sep 2023 is kept as a finding. (Changes decision 003.)
  2. **B.** One options table in all three scenarios; the kind of action differs per scenario. (Changes decision 003; refines the "three modes" of the base plan.)
  3. **C.** The "check first" block and the Galileo field report are on the main screen. (Adds to the interface concept.)
  4. **D.** Passability follows an order of evidence: a field report or a closure record first; a bridge over the water is "unclear"; then the depth rule. A section is closed when at least 20 m of it lie under water 0.3 m deep or more. (Completes decision 009, point 3.)
  5. **E.** Population comes from GHS-POP (licence to verify); OSM tags are the fallback.
  6. **F.** Upload by 14:30 on Sunday; the deadline is 15:00.
  - Answered in chat before the approval and written into the plan:
    - owners stay as roles until the team names the two developers;
    - from `experiments/` only the downloaded data may be reused; all code is new;
    - Sunday morning is for finishing work, with no new features.
- Reason: one plan that can be read alone removes the contradictions between the earlier files. The points taken from the independent review add function at little cost, or prevent errors. The points not taken would have changed decisions 008 and 009 or the team member's instruction on the hk process.
- Consequences:
  - Easier: one file to follow; the engine and the page can be built in parallel against the results file of section 4.
  - Harder: the options for Evros 2026 and Gabrovo must be defined as comparisons of states; the depth rule needs the flooded length at 0.3 m or more for each section.
  - Decision 003 keeps its three scenarios and its cut rule at Saturday 15:00. Its Sentinel-1 time box for Tsarevo no longer applies.
  - Not decided here:
    - point G (one screen with a print view; a map library), which waits for the teammate and decision 010;
    - the lead case;
    - one primary user or both groups (decision 009, point 7, stays as it is);
    - the names of the owners.
  - To check: the 0.3 m threshold and the slow speed (Pregnolato et al. 2017); the GHS-POP licence; sources for the value of time, the cost per km and the hours per trip that cannot be made.
- Related files:
  - `docs/plan/2026-11-28-plan-revision-4.md`
  - `docs/plan/2026-11-27-approved-plan.md` (revision 3, history)
  - `docs/reviews/2026-11-28-antigravity-review.md`
  - `docs/reviews/2026-11-27-plan-review-and-model-proposal.md`
  - `docs/decisions/003-three-scenarios-full-loop.md`
  - `docs/decisions/008-indirect-costs-lead.md`
  - `docs/decisions/009-focus-and-interface.md`
  - `docs/log/2026-11-28-session-log.md`
