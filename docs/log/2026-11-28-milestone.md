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

# Milestone report: Saturday 28 Nov 2026, 23:00 (written at 23:42)

The checkpoints of 10:00, 12:00 and 15:00 have no report. This one covers the whole Saturday on Dimitar's side (the data and the page) and what is known of the rest.

## 1. Done

Only what was checked, with the check.

- **The data in today's form for three scenarios** (`dimitar/scenarios/evros-2026`, `gabrovo-hypothetical`, `tsarevo-2023`). Check: 174 tests pass (`python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider`, run at 23:33).
- **Ivan's engine gives a result for Evros** (`ivan/results/evros-2026.json`, four dates: at most 2,665 / 46,634 / 36,265 / 55,740 EUR per day). Check: his 40 and 9 tests pass (23:33); five independent recomputations give the same figures (`docs/reviews/2026-11-28-evros-numbers-audit.md`).
- **The page shows the engine's real results** (`dimitar/web/`): dark look with the map first, tabs, a timeline of dates, "what this number rests on", "check first" with the sections whose answer changes a number first, options, records, sources, help. Check: 91 page tests pass (`node --test dimitar/web/tests/`, 23:33); seen in a browser through the local server on Evros, Gabrovo and Tsarevo at 1280 and 1680 px; the browser's log is empty.
- **Three reviews of the page and the numbers this evening**, each finding checked by a second reader: a hunt for bugs (20:14), an audit of the Evros numbers (22:34), a review of the evening's changes (22:48), a critique by three outside rule sets (23:27). Files in `docs/reviews/`.
- **The repository:** `origin/build` is `819d255` (23:32). No secret, no private file, no file over 20 MB (`/hk-repo-check`, 23:33). `README.md`, `requirements.txt`, `LICENSE`, `.gitignore` exist.

## 2. In progress

- A refined version of the page for its audience, and a map that reads like a real map (asked by Dimitar at 23:38; being scoped).
- A table of where every kind of data comes from and how reliable it is (being traced and checked).
- An outside review by a third person on branch `review-comments` (`comments/`, `web-suggested/`): read at 23:40, not yet answered.

## 3. Dropped or postponed

- A page built with React: not taken (decision 017 stands; way A of `docs/plan/2026-11-28-dimitar-react-front-end.md`).
- The own calculation of the morning (`dimitar/engine/`, `dimitar/results/`): set aside, never shown (decision 025).
- A cost for Gabrovo and Tsarevo: the engine gives 0 or no price, because the one counted corridor crosses none of the closed bridges (Gabrovo) and no traffic count exists (Tsarevo). They are shown from their folders, with no cost.
- Hospital access, a trained traffic model, a filter switch in "check first": in the "Later" list.

## 4. New risks and unknowns

1. **Every Evros figure is a worst case.** Every unclear road is counted as closed (with them open: 1,547 / 0 / 0 / 18,054 EUR per day, computed by the audit, not by the engine), and the traffic count is borrowed from the next stretch (4,954 against 2,137 vehicles a day). The page now says so on the first screen; the engine cannot yet give the other end.
2. **The traffic table of the road operator was never opened by anyone on Dimitar's side.** The three counts rest on it. To verify by a person.
3. **Nobody has opened the page from disk with the network off** (requirement S1), nor seen it on a projector.
4. **The places hold more people than the population grid** (Gabrovo 131,826 against 78,446; Evros 65,105 against 53,928). It bends "people cut off" in a what-if.
5. **No jury material exists** (deck, two-page summary, demo script, backup video), and `main` holds only the first commit. Upload is due on Sunday by 14:30.
6. **Ivan has pushed nothing since 18:57** and has not seen decisions 025, 026, 028 or the eleven points of the message to him in `docs/TASKS.md`.
7. The results file is 18.9 MB and `data.js` 16.5 MB against a limit of 20 MB per file.

## 5. Decisions

- `docs/decisions/024-no-made-up-data.md` (Ivan): a value with nothing behind it stays empty.
- `docs/decisions/025-one-calculation-dimitar-follows-branch-build.md` (Dimitar).
- `docs/decisions/026-people-without-a-tag-from-the-population-grid-2025.md` (Dimitar).
- `docs/decisions/027-business-figures-are-never-stored.md` (Ivan).
- `docs/decisions/028-gabrovo-the-report-on-the-footbridge-one-bridge-at-a-time.md` (Dimitar; Ivan has not agreed).
- Not yet written as records, taken by Dimitar in chat this evening: no React, the design work only (21:15); in "check first" the sections whose answer changes a number stand first (23:30, without waiting for Ivan's yes); the side branch brought into `build` (23:32).

## 6. Next 3 steps

1. The jury material: a demo script on the real page, a two-page summary, a deck, a backup video (the team; nothing exists).
2. One person opens `dimitar/web/index.html` from disk with the network off and on the demo machine; then `build` goes to `main` with Dimitar's yes.
3. Ivan and Dimitar, five minutes: the worst-case figures (the audit, section 6), decision 028, the people of the places, the new order in "check first".
