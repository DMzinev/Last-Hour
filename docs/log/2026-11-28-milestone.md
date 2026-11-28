# Milestone report: Saturday 28 Nov 2026, night - end of planning, before code

Written with `/hk-report`. Details are in `docs/log/2026-11-28-session-log.md`.

## 1. Done

Only items that were checked; the check is in brackets.

- Decisions 008 and 009 recorded; the status lines of 003-007 reworded; a note added to plan revision 3. All pushed to `prototype` (commits `54d3e28` and `01262b5`; `git ls-remote` shows `01262b5`).
- A/B robustness test run on Evros 2026, Tsarevo 2023 and Gabrovo (results tables made by the script from `results/*.json`; `docs/experiments/2026-11-28-ab-robustness-results.md`).
- The teammate's plan review read in full and compared (`docs/reviews/2026-11-28-refinement-of-plan-review.md`). The teammate's files are unchanged in the repository (git diff after each push).
- Data checks: the CEMS packages, the JRC licence, the depth data and OSM quality (session log, section 3).
- This folder synced with `prototype` at `d8e0e69` (all 62 repository files compared; identical). The teammate added:
  - decision 010 (proposed): the "Signpost" design system;
  - `docs/design/`;
  - `.gitignore`;
  - `docs/stack.md`.
- **`docs/stack.md`:** the teammate's register from the repository is the one in use. A local draft made with `/hk-stack-init` was not kept, because that command does not overwrite an existing register. Rows missing from the register are proposed for `/hk-stack-add`.

## 2. In progress

- Interface concept: a proposal, not approved (`docs/spec/2026-11-28-interface-concept.md`).
- Refined technical proposal: a draft, not reviewed by the team.

## 3. Dropped or postponed

- **Hospital access** in the demo: postponed to a next feature (decision 009).
- **NACH:** only if time (009).
- **Priority F:** dropped (from the base plan).
- "Who bears the cost" and "at risk next": dropped, to keep the plan small (outcome note in the refinement).
- **Renaming E1/T1/G1 in the documents:** postponed until plan revision 4.

## 4. New risks and unknowns

- **Euros:** they move up to 2.6x with the traffic formula, and no real traffic value has been found yet.
- **Population:** OSM population tags are sparse (Gabrovo: 21 of 211 places). The source is open: GHS-POP or OSM.
- **Gabrovo:** the JRC 100 m map gives only 4 cut sites, and 94.5 % of its wet pixels are 0.3 m deep or more.
- **Evros:** roads reopen when the water drains, so repair days cannot be used there.
- **Deadline:** the teammate's review reads the deadline as 15:00. The plan uploads at 15:00-15:30. The upload time is open.
- **People and code:** there is no project code yet, and the team has 2 developers (teammate's review).

## 5. Decisions

- `docs/decisions/008-indirect-costs-lead.md`
- `docs/decisions/009-focus-and-interface.md`
- `docs/decisions/010-interface-design-system.md`: **proposed** by the teammate; the team still has to confirm it.
- **Process** (an instruction from a team member, not a decision record): from 28 Nov the AI assistant applies the hk-* commands after each development step.

## 6. Next 3 steps

1. `/hk-plan` for plan revision 4, from the teammate's plan with decisions 008 and 009. Then `/hk-risk` and `/hk-review-plan`. The team approves with "одобрявам".
2. The team answers the open questions:
   - the lead case;
   - the Tsarevo Sentinel-1 time box;
   - the population source;
   - the upload time;
   - the owner of each track.
3. Before coding:
   - the team confirms or changes decision 010;
   - fill in the owners in `docs/stack.md`;
   - a person writes `README.md` and `docs/plan/00-goal.md` (listed in the teammate's journal).

   The `.gitignore` is done; the teammate added it.
