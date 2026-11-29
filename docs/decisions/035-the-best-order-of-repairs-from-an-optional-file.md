# 035. The best order of repairs is computed from an optional file, and from nothing invented

- Date and time: 28 Nov 2026, 23:55 (EET)
- Status: taken by Ivan's assistant on Ivan's instruction in chat ("we need to fulfil all the tasks").
  **Ivan has not read the wording. Dimitar has not seen it**: it adds an optional file to agreement A.
- Context: requirement O2 (Should) asks for the best order of repairs by trying all orders: up to six sites,
  one crew, at most one temporary bridge. No task of the boards built it. No scenario folder holds the days of
  a repair for more than one site: Tsarevo has one bridge with dated durations, and Dimitar's rule is that a
  duration enters a folder only with a dated source. Decision 024 forbids inventing one.
- Options:
  1. Leave O2 unbuilt and say so. For: nothing to defend. Against: the requirement stays open, and its check
     ("no hand-written order is cheaper than the best order") can be shown on the worked example today.
  2. Derive the repairs from the steps of the listed options. Against: a guess at what the steps mean.
  3. An optional file of the scenario folder, `repairs.json`, with the repair actions and their days; the
     engine orders them only where the folder gives them.
- Decision: option 3.
  - `repairs.json`: a list of actions, each with id, name, section, the status after it (`open` or `slow`),
    days, temporary yes or no, label and source. The folder is refused when an action names an unknown
    section, a status other than the two, days that are not a number above 0, a label outside the five, when
    more than six actions are not temporary, when a temporary action has no permanent one on its section, or
    when two ids are equal.
  - The orders tried: every order of the permanent repairs, and each of them with one temporary action put at
    every position before the permanent repair of its section. One crew: one action at a time.
  - An order is costed exactly as an option: while an action runs, the statuses are those before it; when it
    ends, its section takes the new status. The best order is rank 1 by the ranking of O1.
  - The results file gains the block `repair_order`, one entry per date: the repairs, how many orders were
    tried, the best order with its steps, the listed options that rank ahead of it, and one sentence. Without
    the file the block is `null` and nothing else in the results changes. `contract_version` 5.
- Reason: the method is built and checked, and it produces a number only where a folder holds real repair
  days with a source.
- Consequences: the block is `null` in all four results files of today, and the page does not read it, so
  **nothing of O2 is on the screen**. The check of O2 is an automatic test on a copy of the worked example:
  of five orders the best is the hand-written option O3 (500 vehicle-days with no route, 12,360 euros), and
  no listed option ranks ahead of it; each of the five was also worked out by hand by an independent check.
  For the pitch: "the order of repairs is computed where repair times with a source exist; Tsarevo shows the
  two sequences that happened or were possible". Known limits are in `docs/backlog.md` (a malformed file
  stops with a raw error; with the file the state ids of later dates shift).
- Related files: `ivan/engine/run.py`, `ivan/tests/test_engine_run.py`, `docs/SPEC.md` (O2, sections 4.3, 4.4
  and 7), the four results files, decisions 024 and 034.
