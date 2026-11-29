# Plan: finish and upload by 14:00 on Sunday, on top of Ivan's full version

- Written: 29 Nov 2026, 10:45 EET, by Dimitar's assistant with the team's commands `/hk-plan` and `/hk-risk`, at Dimitar's word: "push the things to GitHub in build-dimitar so that there is no merge conflict; Ivan is building the whole version of the application and everything must be built on top of it very lightly and exactly; we also need a plan for how to finish by 2 in the afternoon."
- **Status: a proposal. Nothing of it is carried out until Dimitar writes "одобрявам".** Ivan has not seen it.
- **Changed at 10:50, at Dimitar's word ("I do not want a conflict or wrong data; Ivan is preparing a massive push"): `build` was set back to the commit of last night, `ce488af`.** It was a forced push, the one exception to the team's rule, chosen by Dimitar when asked; it was made only after a check that `build` was still at `f441e44` and that `build-dimitar` holds every commit that was taken off. Nothing is lost: the six commits of this morning that were in `build` are on `build-dimitar`, with the two that came after them. So Ivan's push now meets nothing of ours, as long as his own copy starts from last night's `build`. The table below and steps 1 and 4 are corrected for this.
- Time left when written: 3 hours 15 minutes (195 minutes) to 14:00. The organisers' own deadline is 15:00 CET (their training slides, page 19), which leaves a reserve after 14:00.

## Understanding

Ivan is putting the page and the engine together into one full version on his computer and will push it to `build`. From now on nothing of Dimitar's goes straight into `build`: Dimitar's work stays on his own branch, `build-dimitar` (since 10:42 it holds everything of today, commit `753c418`; `build-dimitar-design` is the same commit). When Ivan's version is on GitHub, Dimitar's changes are laid on top of it one small piece at a time, each tested, and only the pieces both agree on. Then the final version goes to `main`, the repository is made public, and the project is uploaded with the deck by 14:00.

## Where things stand (checked at 10:42 on GitHub)

| Branch | Commit | What it is |
|---|---|---|
| `build` | `ce488af` | The state of the night (02:05), as Ivan last could have pulled it. Nothing of this morning is in it. Ivan has pushed nothing since 28 Nov, 18:57 |
| `build-dimitar` = `build-dimitar-design` | `26d53c5` and later | `build` plus eight commits of this morning: the page fixes, the pitch documents, the tidy-up, the register, the two switches of decision 031, this plan |
| `main` | `3cace84` | The first commit only |

**What of this morning touches files that Ivan may also have changed** (all of it is on `build-dimitar` only; it was in `build` from 09:59 to 10:49 and is taken out again):

| File | Lines | What |
|---|---|---|
| `dimitar/web/js/views/dom.js` | 8 | A press with the pointer leaves no focus on a button |
| `dimitar/web/js/views/headline.js` | 5 | The date slider sends when it is let go |
| `dimitar/web/css/page.css` | 4 | The map column has no name of its own in a glide (inside the block of the wide layout) |
| `dimitar/web/js/app.js` | 3 | A pasted address stops the player |
| `dimitar/web/tests/views.test.js` | 82 | One new test (the player and the keys) |
| `dimitar/data/agreement_files.py`, `people.py`, `dimitar/publish.py`, two test files | about 110 | A second writer of `traffic.json` deleted; a tag "15.000"; a size check |
| `docs/TASKS.md` | 33 | Point 16 of the message to Ivan |
| `docs/stack.md` | 40 | Statuses, three rows, licences |
| New files only | - | `docs/presentation/`, three files in `docs/reviews/`, `docs/log/2026-11-29-milestone.md` |

Nothing in `ivan/`, `README.md`, `docs/SPEC.md`, `docs/design/`, `contracts/`, the scenario folders, `ivan/results/` or `dimitar/web/data/data.js` was changed. No number changed.

## Steps

| # | Goal | Files that change | How we know it works | Minutes | Priority |
|---|---|---|---|---|---|
| 1 | **Ivan knows that `build` is as he left it last night, and that our work waits on `build-dimitar`.** Dimitar tells him: push your full version to `build`; if you pulled `build` between 09:59 and 10:49 today, say so (your push then brings our six commits back, which harms nothing); read point 16 of the message to you on `build-dimitar` (`docs/TASKS.md`) | None | Ivan answers; his push goes through | 5 (a person) | P1 |
| 2 | **Take in Ivan's full version the moment it is on `build`.** Fetch; back up every local file that differs; copy his files into the working folder; run every test | The working folder follows `build`; a backup under `handoff/` | 97 page tests, 221 data tests, Ivan's 49 (or his new count) pass; `/hk-repo-check` clean | 20 | P1 |
| 3 | **Check the page and the pitch against his version.** Pack the page again if his results file changed (`python -X utf8 dimitar/publish.py --first evros-2026`; it now ends with an error over 20,000,000 bytes). Play the demonstration in the browser and from disk. Compare the five figures of the deck (46,634; 36,265; 5,675; +28.8 min; +21.9 and +4.8 min) with the new results | `dimitar/web/data/data.js` only if the results changed; the deck, its plan and the summary only if a figure changed | The demonstration runs with no error in the browser's log; the figures of the slides equal the page, or the deck is built again from the new ones | 25 | P1 |
| 4 | **Lay Dimitar's pieces on top of Ivan's version, lightly.** In this order, each a commit of its own on `build-dimitar`, tests after each: (a) the three page fixes and the stopped player (they are not in `build` any more); (b) the test of the player; (c) the two switches of decision 031, only if Ivan and Dimitar both say yes. A piece that does not fit in ten minutes is left out and written down | A few lines in `dimitar/web/js/views/dom.js`, `headline.js`, `app.js`, `css/page.css`; for (c) also `js/views/map.js` and three files in `dimitar/web/data/` | Tests pass after each piece; the page as it opens looks as Ivan's version does | 25 | (a) P1, (b) P2, (c) P3 |
| 5 | **A person sees the page and rehearses.** Dimitar opens `dimitar/web/index.html` from disk on the demo computer, on the projector, network off; the team says the 3 minutes once with the deck and a clock | None | The page opens with no error; the pitch fits 3 minutes | 20 (people) | P1 |
| 6 | **The final version to `main`, and the repository public.** `/hk-repo-check`; `build` to `main` as a plain move forward; a person makes the repository public in its settings. Before that, Dimitar's decision on question 3 below | `main` on GitHub; no file | `main` equals the final `build`; the repository opens without a login | 20 | P1 |
| 7 | **Upload.** The texts are ready: `docs/presentation/summary.md` (the summary and the fields of the form), `docs/presentation/stack-summary.md` (space data and tools), the deck as PDF and as PPTX. Dimitar, the coordinator, fills the form and marks it completed | None | The project page shows the deck, the team, the challenge and the link; a second person reads it once | 20 (a person) | P1 |

Clock, if Ivan pushes by 11:45: step 1 now; steps 2 and 3 from his push to about 12:30; step 4 to 12:55; step 5 from 12:30 in parallel (people); step 6 at 13:10; step 7 at 13:30; done by 13:50.

**No cut by the clock.** An earlier version of this plan said: if Ivan has not pushed by 12:30, `build-dimitar` as it stands is the final version. Dimitar took that rule out at 11:27 ("remove the rule that my branch is taken if Ivan commits nothing by 12:30: Ivan will push it"). The final version is the one that Ivan pushes; steps 2 to 4 start at his push, whenever it comes.

## Answers given after the approval

- **Approved** by Dimitar at 10:52 ("одобрявам").
- **Question 3, answered by Dimitar at about 11:15: the repository stays private.** So step 6 is only "the final version to `main`" (a plain move forward, with his yes); nobody makes the repository public, the history is not rewritten, and the upload carries no link to the code unless the form demands one (to see on the form: the rules of 2024 call the repository optional). If the jury asks for the code, it can be shown on the team's computer.

## Out of scope

- Any new function, any new scenario, a relief for Gabrovo or Tsarevo, charts, a video.
- A change of a number. Finding 5 of the code review (the bridge with 6.8 m of water, 9,106 EUR a day of the 27 Feb figure) stays as it is unless both developers decide by 12:00; after that it is an answer for the questions, not a change.
- A rewritten history or a forced push, unless Dimitar says so in question 3.
- A pass over the comments of the code (`/hk-comments`); findings 11, 12, 15 and 17 of the code review.
- Anything in `ivan/`, `README.md` or `docs/SPEC.md` from Dimitar's side: Ivan's files, said to him, not edited.

## Open questions

1. **Ivan:** when does he push, and which files of `dimitar/web/` does his full version change? Step 4 depends on it.
2. **Ivan and Dimitar:** do the two switches (a light look; relief, rivers and woods) go into the final version? Until both say yes they stay on `build-dimitar` only.
3. **Dimitar:** the repository before it is public. Commit `88c00c0` in the history of `build` holds six lines with a path of his computer; the pitch documents hold the full names of the four members; Ivan's commits carry his e-mail address. Three ways: (a) publish as it is; (b) rewrite the history first (a forced push, and Ivan must clone again: at least 30 minutes, and risky at this hour); (c) leave the repository private and upload without a link (the rules of 2024 call the repository optional; to verify on the form).
4. **The team:** who speaks, and who presses the keys during the demonstration?
5. **Dimitar:** is the pitch shown from the PPTX on the organisers' computer or from the team's own? The PDF copy is the safe one on a computer without the typeface Segoe UI.

## Risk

Points from 1 (low) to 3 (high).

| Step | Unknowns | Dependencies | Size | Cost of failure | Sum |
|---|---|---|---|---|---|
| 1 Tell Ivan | 1 | 2 (Ivan) | 1 | 1 | 5 |
| 2 Take in his version | 3 (nobody has seen it) | 3 (Ivan, GitHub) | 2 | 2 | 10 |
| 3 Check page and pitch | 2 | 2 | 2 | 2 | 8 |
| 4 Lay our pieces on top | 2 | 2 | 2 | 2 | 8 |
| 5 A person sees it, rehearsal | 1 | 2 (the projector, the team) | 1 | 3 | 7 |
| 6 `main` and public | 2 | 2 (a person, GitHub) | 1 | 3 | 8 |
| 7 Upload | 2 (the form was not seen) | 3 (TAIKAI, the internet) | 1 | 3 | 9 |

- **Total 55 of 84. The steps need 135 of the 195 minutes: 69 %.** No single step is over 50 % of the time left. Step 2 has three unknowns, the most; no smaller version of it is set (see "No cut by the clock").
- **The three largest risks:**
  1. *Ivan's version comes late, or his push meets ours.* Early sign: no push by 12:00, or he reports a refused push. Fallback for a late push: none is set, at Dimitar's word (Ivan will push); the later the push, the fewer of the pieces of step 4 are laid on, in their order. For a refused push: he pulls with `--rebase` and keeps his own lines, and step 4 lays the fixes on again.
  2. *His results file changes the figures of the slides.* Early sign: step 3, the first five minutes: the lead number of 24 and 26 Feb on the page. Fallback: the deck is built again by its script in about ten minutes (`handoff/records-2026-11-29/deck/`); if there is no time, the slides are presented with the older figures and the page of the older commit.
  3. *The upload or the public repository fails at the last minute.* Early sign: the form is opened at 13:00, not at 13:50, and the repository's settings are looked at then. Fallback: upload the deck and the summary without the link; the repository follows before the organisers' own deadline.
