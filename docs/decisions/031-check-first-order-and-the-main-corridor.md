# 031. The order of "check first" when no answer changes the choice; which corridor is "the main corridor"

- Date and time: 28 Nov 2026, 21:10 (EET)
- Status: taken by Ivan's assistant on Ivan's instruction in chat ("finish the rest of the task ... fix issues
  as you go"). **Ivan has not read the wording. Dimitar has not seen it**; it answers three things he found on
  the page (`docs/TASKS.md`, "Message to Ivan", point 2).
- Context: on `ivan/results/evros-2026.json` (a) every one of the 227 "check first" entries has a regret of 0,
  because the best plan is the same whether the section is open or closed, so the list stood in the order of
  `network.json` and ranked nothing; (b) "extra minutes on the main corridor" (requirement C6) read 0 on every
  state, beside "at most 46,634 EUR per day": two corridors carry the same 4,954 vehicles a day, and the engine
  took the first in `traffic.json`, which has no detour; (c) a state without a given name was named by a
  listing of every section that is not open, about 2,500 characters, and the page leaves out a name over 120.
- Options, "check first":
  1. Leave the order; the page says nothing ranks. For: no new rule. Against: requirement O4 asks for an order,
     and the 13 entries whose answer moves the day's cost stand anywhere in the list.
  2. Break a tie of regrets by how much the answer moves the day's figures: vehicles a day with no route, then
     detour cost per day, then people cut off. For: the first two are the ranking of O1; the figures are
     already in the file. Against: it is not a regret, and must not be called one.
  3. A probability of "closed" and an expected loss. Against: decision 023 rules it out; no source gives one.
- Options, the main corridor:
  1. Keep "the first of equal ones". Against: the headline number is 0 beside the largest cost.
  2. Of the counted corridors that share the most vehicles a day, take in each state the one with no route, or
     else the one with the most extra minutes; name it in the state. For: the number is the one the cost comes
     from. Against: the corridor can differ from one state to the next, so the file must say which it is.
  3. Let the scenario folder name the main corridor. Against: a new field of agreement A before the freeze.
- Decision: option 2 for both.
  - "Check first": the regret still sorts first (decision 023 stands). Entries with the same regret are ordered
    by the larger absolute difference between the "if closed" and the "if open" state: vehicles a day with no
    route, then detour cost per day (most likely figure), then people cut off. Each entry gains
    `if_closed_minus_if_open` (the three differences) and `answer_changes_the_result` (true or false), so the
    page can hide the entries whose answer changes nothing without computing anything itself (requirement S1).
  - The main corridor: as option 2; a state's totals gain `main_corridor`. With one counted corridor nothing
    changes.
  - A state's name: a listing over 120 characters is replaced by a count ("104 sections affected: 71 closed,
    ..."); the two answer states of a "check first" entry are then named "<section>: confirmed closed" and
    "<section>: confirmed open". Shorter names stay as they were.
  - `contract_version` of the results file rises to 3. Fields are only added.
- Reason: the smallest rule that makes the two numbers say what their labels say, from figures the file
  already holds; no value is invented and no probability is assumed.
- Consequences: the page still reads the old fields; its switch "only where the answer changes the cost"
  (`dimitar/TASKS.md`, 20:31) can read `answer_changes_the_result` when Dimitar builds it. The sentence of an
  entry is unchanged: where the choice does not change, it still says so. The tie-break is to be called "what
  the answer changes", never "what we lose".
- Related files: `ivan/engine/run.py`, `ivan/tests/test_engine_run.py`, `docs/SPEC.md` (C6, section 4.4,
  section 7), `contracts/worked-example.results.json`, the three files in `ivan/results/`, decision 023.
