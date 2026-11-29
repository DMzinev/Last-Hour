# 034. What an option avoids per day, and the importance of a section, with no invented value

- Date and time: 28 Nov 2026, 23:25 (EET)
- Status: taken by Ivan's assistant on Ivan's instruction in chat ("we need to fulfil all the tasks").
  **Ivan has not read the wording. Dimitar has not seen it**; three of his page tests were changed for it.
- Context: two fields of the results file were always empty, and the page already reads both.
  (a) Requirement O6, "this action avoids X-Y euros per day, so a measure that costs less than K x X pays for
  itself in K days": no baseline was defined (`docs/backlog.md`). (b) The importance of a section (section
  4.4; requirement S3 draws the more important closures wider): the specification said "the class limits are
  a setting", and no source gives a limit (decision 024 forbids inventing one).
- Options, O6:
  1. A baseline option named in `options.json`. Against: a new field of agreement A before the freeze.
  2. No action: the roads stay as they are on the option's date (the state the options start from; under a
     "check first" answer, the answer state). For: it is already in the file; it is what "avoids" means.
  3. Compare with the worst-ranked option. Against: the worst option is not what happens if nobody acts.
- Options, importance:
  1. Leave it empty until a source gives limits. Against: S3 is a Must and the map draws one width.
  2. Limits as a share of the day's cost, chosen by us. Against: an invented value.
  3. Classes by rank, with no limit.
- Decision: option 2 for O6 and option 3 for the importance.
  - **What an option avoids per day** = the detour cost per day of no action minus the option's detour cost
    spread over its days, in every repeat (the same draws as everything else). It is given only when the
    option leaves the same vehicles with no route as no action; otherwise euros are not comparable, because
    vehicles with no route are counted and not priced, and the sentence says so and gives their difference.
    The sentence says "avoids" with its range, or "changes no detour cost", or "adds" when the option costs
    more than no action. In that last case, where the lost time did not rise and the kilometre cost did, it
    adds that the cost is measured on the fastest route (requirement C3) and that this route is longer in
    kilometres: the answer to why "Reopen the main road" costs more than "Wait" on Evros, 19 Feb. With one
    day (the unit of a per-date comparison) the pay-back keeps the K of the requirement; with more days it
    is written out.
  - "At most" is inherited: a difference of two upper limits is itself an upper limit only while every
    priced corridor on both sides is an upper-limit corridor or does not move. That holds in the three
    scenarios (Evros: one upper-limit corridor carries all the euros) and is written as a known limit in
    the code.
  - **What returns when a section alone is reopened**: the figures of the date minus the same figures with
    that one section open, for the vehicles with no route, the detour cost per day (most likely) and the
    people cut off. Kept in the file as `returns_if_reopened`, for every section that is closed, slow or
    unclear on the date. No state is added to the file for it.
  - **Importance**: `high` is the largest return of the date (by vehicles with no route, then detour cost,
    then people cut off), taken among the sections that return something; `medium` is any other section
    that returns something; `low` is a section whose reopening alone returns nothing; empty for an open
    section or when nothing is known. A section in a row of several closed pieces returns nothing alone and
    is `low`: that is what "this section alone" means, and the pitch should say it.
  - `contract_version` 4. Fields are only added.
- Reason: both fields are now made from figures the file already holds, by a rule a person can repeat, with
  no threshold and no probability.
- Consequences: on Evros one section per date is `high` (19 Feb: Αγίας Παρασκευής) and at most a handful
  `medium`; most cut sections are `low`, because road 51 is cut in several places at once. The page draws
  three widths and their legend. Three page tests that asserted the empty fields on the worked example now
  blank the field in a copy first, and one test was added for the filled case. The Evros run takes about
  70 s (it took about 60). The page shows a negative "avoided" range beside a sentence that says "adds"
  (`docs/backlog.md`, for Dimitar).
- Related files: `ivan/engine/run.py`, `ivan/tests/test_engine_run.py`, `dimitar/web/tests/views.test.js`,
  `dimitar/web/tests/viewstate.test.js`, `docs/SPEC.md` (O6, section 4.4, section 7), the four results files.
