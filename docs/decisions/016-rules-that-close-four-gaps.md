# 016. Five rules that close the four remaining gaps

- Date and time: 28 Nov 2026, 12:49 EET
- Status: accepted (a team member's instruction in chat on 28 Nov 2026: "save all the decisions; fill in the
  gaps"). The other developer has not yet seen it. Nothing here is computed yet: these are rules for the code
  of task T4 and for the pitch. **Corrected by decision 018: in point 20 the population scaling is
  Modelled, not Derived; in point 17 the ratio of the two stations exists only for May to August 2016.** **Points 17, 18 and 20 are replaced by decision 019.**
- Context:
  - After decisions 014 and 015 four gaps were still open: two model inputs were assumed; the Evros figures
    came from trial scripts; the traffic counts are 10 to 18 years old; the business model had no amounts.
  - Each can be closed with what the project already has: the two models, the counts found on 28 Nov 2026 and
    the "pays for itself" sentence of requirement O6.
- Options:
  - Leave the four gaps open and say so in the pitch.
    - Pro: nothing to build. Con: a jury asks "where does this number come from?" four times.
  - Run more one-off scripts now to produce numbers.
    - Pro: numbers today. Con: more trial figures of the kind that is itself one of the gaps.
  - Fix the rules now; let the product code produce the numbers.
    - Pro: every number that is shown comes from the real code with a stated rule. Con: the numbers exist only
      after task T4.
- Decision (numbers as in section 0 of `docs/spec/2026-11-28-final-idea.md`):
  - **17.** The fall of trips with travel time and the trips per person per day are fitted to the two counts on
    road 51 in Evros. The first comes from the ratio of the two stations (1.6 to 2.0 in the months both
    report); the second from their level. Gabrovo does the same with the sections of road I-5. Tsarevo has one
    count and reuses the Evros value for the first, and says so.
  - **18.** A trip that cannot be made is counted at between the longest detour of any pair that still has a
    route (low) and 8 hours, one working day (high); the most likely value is the middle. This replaces
    1 / 3 / 6 hours. The number of such trips per day is always shown next to the euros.
  - **19.** The trial figures for Evros are shown only until the product code repeats them. Task T4 is done
    when, with the trial's inputs, the cost of 19 Feb 2026 falls inside 6,430 to 20,030 EUR per day and the
    same two roads lead. After that only the product code's numbers are shown.
  - **20.** The age of the counts is one more uncertain input in the 1,000 repeats. Gabrovo: the forecast of
    the Gabrovo - Shipka report without the project, about 2,310 to 12,230 vehicles per day by section for
    2026 (a straight line between its 2020 and 2030 values; Modelled). Evros and Tsarevo: the count scaled by
    the change of population between the 2015 and 2025 layers of the population grid (Derived), with 20 %
    either way (Assumed). For the February flood the February count is used.
  - **21.** The price rule. A job costs three days of the avoided detour cost that it finds for the area, and
    never more than the limit for direct award (about EUR 25,565 without VAT; the law's text is to check). The
    yearly plan costs two jobs. For an area like Evros: about 24,000 EUR per job and about 48,000 EUR per year.
    These are hypotheses from preliminary figures, labelled Assumed.
- Reason: a number with a stated rule can be defended; a number from a guess cannot. The rules cost no
  development time beyond task T4, which already has to compute the same things.
- Consequences:
  - Easier: the pitch can answer "how much does it cost?" and "where does the traffic come from?".
  - Harder: task T4 gains the fitting step and the reproduction check; the results file needs the label
    "fitted to counts of <year>".
  - Still conventions, and said so: the 8 hours, the middle values, the 20 %, "three days" and "two jobs".
  - The fit rests on two points and on a road graph that misses through traffic. It is a weak fit, and the
    page says "fitted to two counts", not "validated".
  - To check by people: the price rule with the business mentors; the direct-award limit in the law.
- Related files:
  - `docs/spec/2026-11-28-final-idea.md` (sections 0, 2, 4 and 8b)
  - `docs/decisions/014-final-idea.md`, `015-three-audiences-two-ways-to-pay.md`
  - `docs/SPEC.md` (requirements C4, C5, O6; question Q3), `docs/TASKS.md` (task T4)
