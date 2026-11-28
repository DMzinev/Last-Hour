# 024. No made-up data, proof of concept included

- Date and time: 28 Nov 2026, evening
- Status: accepted by Ivan in chat on 28 Nov 2026: "It is proof of concept, but made up data is not acceptable.
  And that rule applies for the project as a whole." Then: "the data may not be as accurate, but I don't want
  complete made-up data." **Dimitar has not seen it.** The wording of this record is the assistant's.
- Context: the Evros folder gave 38 of its 72 places a default number of people (300 for a village, 30 for a
  hamlet, label Assumed) where OpenStreetMap has no population tag: 9,510 of 59,489 people. Those numbers feed
  "people cut off", the number that leads the screen when there are any (C6), and the output exposed (C12).
- Options:
  1. Keep defaults, labelled Assumed. For: every place has a number. Against: the number is invented, and the
     headline rests on it.
  2. Write "unknown" (null) where no source gives a value; fill it later from a real source. For: nothing is
     invented; the engine already shows "not computed" for a total with an unknown part. Against: a headline
     may be "not computed" until the source is in.
- Decision: option 2, for the whole project.
  - Rough but real data is allowed: an old count, an OpenStreetMap tag, a model's output, each labelled for
    what it is. A value with nothing behind it is not: it is written as null.
  - A default that fills a missing value is made up, whatever its label.
  - Only the worked example, a test fixture of toy values, may hold invented numbers. It is never shown as a
    result about a real place.
  - The engine refuses a scenario folder in which a number of people or of vehicles is labelled Assumed
    (`ivan/engine/run.py`, `read_folder`; test `test_a_made_up_number_in_a_scenario_folder_is_refused`).
- Reason: Ivan's rule. A juror who asks "where does this number come from?" must get a source, never "we
  chose it".
- Consequences:
  - Dimitar: places without a population tag get the number of the European population grid (requirement D6),
    or null until the grid is in (task T2c).
  - Settings (value of time, cost per km, people per car) need a published source for their range; the most
    likely value inside a sourced range may stay a stated convention.
  - The Evros run (T4) waits for T2c.
- Related files: `docs/SPEC.md` (H7), `ivan/engine/run.py`, `dimitar/data/people.py`, `docs/TASKS.md`.
