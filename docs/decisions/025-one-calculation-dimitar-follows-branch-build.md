# 025. One calculation: Dimitar's side follows branch `build`; the second calculation is stopped

- Date and time: 28 Nov 2026, 17:44 EET (written down at 18:50)
- Status: accepted by Dimitar in chat on 28 Nov 2026. His words at 17:41, in one assistant session: "no the main
  building wiil be done in another chat from the requirements of ivan". At 17:44, in the session that then led the
  work: "continue with wroking with the task that ivan gave us and dont work on the own solution". **Ivan has not
  seen this record.** Its wording is the assistant's.
- Context:
  - At 17:13 Dimitar had told an assistant session: "ivan is working on another porotype and i want to go with the
    original idea and see the whole thing build so we have a tought demo and then we will refine it". That session
    started a second calculation in `dimitar/engine/`, on the earlier method (an estimate of trips between places).
  - At that time Dimitar's working folder had last been compared with the repository at 14:12. Between 14:26 and
    17:14 Ivan had pushed 22 commits to branch `build`: specification versions 5 to 8, decisions 019 to 023, the
    engine in `ivan/engine/` and the example results file. Decision 019 had replaced the trip estimate by traffic
    per corridor; decision 017 gives the calculation to Ivan.
  - An outside audit at 17:26 named this as the main risk: two file forms that do not fit, and a second
    calculation being written. Dimitar pasted it into the leading session at 17:38.
- Options:
  1. Follow branch `build`: Dimitar's data and page move to Ivan's file forms; one calculation, Ivan's. For: one
     owner for every sum; the two parts fit; no work on a replaced method. Against: every number of the demo then
     depends on Ivan's engine and on what the new rules leave of the data.
  2. Keep the second calculation as a fallback, so that a full demo exists whatever Ivan delivers. For: no
     dependence on the other developer. Against: two apps that do not fit at the 23:00 checkpoint; a method the
     team had already replaced; Ivan's part of the work done twice.
- Decision: option 1.
  - The second calculation was stopped at 17:41. Its files (`dimitar/engine/`, `dimitar/results/`) are unfinished
    and unchecked: they are never shown, quoted, packed into the page or committed. They are kept, not deleted.
  - Dimitar's data follow agreement A of specification version 5 and later; the page reads agreement B as the
    engine writes it (`contracts/worked-example.results.json`).
  - One assistant session writes in the folder; the two older sessions were told and stopped.
- Reason: Dimitar's instruction, quoted above. He gave no further reason in the chat (to be completed).
- Consequences:
  - Easier: the engine's command reads the worked example and the Evros folder; the page shows the engine's own
    output of the worked example; no number is computed twice.
  - Harder: the lead case has no number of its own to fall back on. With the data that decision 024 allows, the
    engine gives 0 euros for Evros on all four dates, and it stops on the Tsarevo folder
    (`docs/reviews/2026-11-28-audit-of-1726-checked-and-risks.md`, risks 1 and 7).
  - To check: that nothing of `dimitar/engine/` or `dimitar/results/` reaches the repository when it turns public
    (the same file, risk 10).
- Related files: `dimitar/TASKS.md` (section "Now"), `docs/log/2026-11-28-dimitar.md`,
  `docs/reviews/2026-11-28-audit-of-1726-checked-and-risks.md`, `docs/decisions/017-roles-two-contracts-three-layer-page.md`,
  `docs/decisions/019-traffic-per-road-and-five-points-of-verification.md`.
