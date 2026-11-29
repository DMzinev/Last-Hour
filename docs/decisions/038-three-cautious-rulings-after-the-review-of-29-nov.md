# 038. Three cautious rulings after the review of 29 Nov: pay-back, a start from "every road open", closures not placed

- Date and time: 29 Nov 2026, 08:33 to 09:12 (EET), the times of commits 5975725, 7c7c51c and 725eefe
- Status: **taken by Ivan's assistant, not by Ivan. Each waits for Ivan's read.** Ivan said "Fix the findings"
  and did not choose between the options of the review. The assistant took the cautious direction every time
  (the one that claims less). Ivan may reverse any of them. Dimitar has not seen them.
- Context: the review of both sides (`docs/reviews/2026-11-29-review-of-both-sides.md`, section "Waits for
  Ivan") listed findings where the fix is a choice, not a bug fix: two grade B and one grade A. This record
  holds the three choices the assistant made, so that Ivan can find them in one place.
- Options and decision, one ruling at a time:
  1. **The "pays for itself" sentence (grade B, `ivan/engine/run.py`, rule O6).** Seven Evros sentences said
     "a measure that costs less than K x X pays for itself" where the saving X is only "at most" (an upper
     limit). Options: drop the pay-back clause for an upper limit; or turn it round ("costs more than ... does
     not pay"). Taken: **a saving that is only "at most" gives no pay-back figure.** For: a cost below an
     upper limit is not known to pay for itself. Against: the page says less where it could say a figure.
     Commit 5975725.
  2. **An option that starts from every road open (grade A, Tsarevo, 5 Sep).** The options "as it happened"
     and "no temporary crossing" show 0 person-days cut off and 0 EUR exposed over a step whose source says
     "5 Sep to 27 Sep", under a headline of 480 people cut off. Cause: `steps_start_from: all_open` leaves out
     the closures of 5 Sep, and a test asserts the 0 on purpose. Options: change the start of the option (a
     change of what is counted); or say in words what it leaves out. Taken: **words only, no count changes.**
     Every option now carries `starts_from_note`: a sentence naming the closures of its date that the option
     leaves out, shown on the page. The test that asserts the 0 is untouched. Against: the 0 is still in the
     file and on the screen beside the sentence. Commit 7c7c51c (engine), 725eefe (page).
  3. **Closures that could not be placed (grade B).** The totals of Tsarevo read as exact (480 people) while
     the date lists closures the engine cannot place on the network (`closed_but_not_placed`, read nowhere).
     Options: a new field of agreement B with the ids and "at least"; or only a sentence on the page. Taken:
     **a sentence on the page that names them and says the figure is a lower bound.** No new field in the
     contract. Commit 725eefe.
- Reason: the project's rule is to claim less when two readings are possible (decisions 024, 033). Each ruling
  can be reversed in a few lines; none changes a number of any results file (commit 5975725 records "no number
  changed, only 1,391 sentences and 4 importance values").
- Consequences:
  - A presenter must say: on Tsarevo, 5 Sep, the 0 person-days of the options "as it happened" and "no
    temporary crossing" is not "nobody is cut off"; the option starts from every road open and leaves out the
    closures of its date. The headline of 480 people is a lower bound, because some closures could not be
    placed.
  - A presenter must not say that a repair "pays for itself" from a saving that is only "at most".
  - A grade A finding was answered with words, not with a changed count. If Ivan wants the count changed, it
    is a change to `steps_start_from` and to the test at `ivan/tests/test_engine_run.py`, and the results files
    are written again.
  - What Ivan has to answer: keep the three rulings, or choose the other option for each (list above).
- Related files: `ivan/engine/run.py`, `ivan/calc/business-page.js`, `dimitar/web/js/viewstate.js`,
  `dimitar/web/js/views/options.js`, `docs/reviews/2026-11-29-review-of-both-sides.md`,
  `docs/log/2026-11-29-ivan.md`. Commits: 8e184df (the review), 5975725, 7c7c51c, 725eefe. Decisions 024, 031,
  033.
