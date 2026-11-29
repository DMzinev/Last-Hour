# contracts: the two examples that both sides build against

This folder holds the worked example of `docs/spec/2026-11-28-technical-proposal-refined.md`, section 6, in the
form of the two agreements of `docs/SPEC.md`, section 4. **All its numbers are Assumed and illustrative.**

| Path | Agreement | Written by | Approved by | Task |
|---|---|---|---|---|
| `worked-example/` | A: a scenario folder (`docs/SPEC.md`, section 4.3) | Dimitar | Ivan | T1a |
| `worked-example.results.json` | B: a results file (`docs/SPEC.md`, section 4.4) | Ivan | Dimitar | T1b |
| `worked-example.settings.json` | The toy values of the example, in the form of the engine's settings file (not part of an agreement) | Ivan | - | T1b |

- **`worked-example.results.json` is the engine's own output** for `worked-example/` (written on 28 Nov 2026, task
  T3; it replaced the file typed by hand in task T1b, at Ivan's word). The figures worked out by hand (requirement
  C7) are typed into the engine's tests, so they are checked apart from this file. Dimitar has not approved it yet
  (task T1c).
- **How it was written:** `python3 -m ivan.engine.run <folder> --settings contracts/worked-example.settings.json
  --out contracts/worked-example.results.json`, on a copy of `worked-example/` with `traffic.json` and
  `sources.json` added (`ivan/tests/test_engine_run.py`, `folder_in_todays_form`). Once the folder itself has the
  two files, the command runs on it directly.
- **How to read a number:** the `label` and `source` of an object cover every number inside it that has no label of
  its own. A money figure is `p10` / `p50` / `p90`; in this example the three are equal, because its inputs have no
  range. `null` means "not computed".
- **The eight states:** `S0` is the day after the flood (X1 `confirmed_closed`, X2 `unclear`). `S1` and `S2` are
  the two answers to "check first" for X2. `S3` to `S7` are the states of the option steps. Find a state by its id
  from `scenario.dates`, `check_first` or an option's `steps`; never by its position. A value the engine has not
  computed yet is `null`.
- The engine's first test: reading `worked-example/` must give the numbers of `worked-example.results.json`.
- The page's first test: `worked-example.results.json` goes in, the prepared screen comes out.
- **What-if river rise (requirement P4):** the example has no `elevation.json` and no date with `what_if`, so its
  results are unchanged by them. A copy with both is built in `ivan/tests/test_engine_elevation.py`; the form of
  the file and of the date block is in `docs/SPEC.md`, section 4.3. A what-if date's `what_if` block is copied into
  `scenario.dates` of the results like every other field of a date, so `contract_version` was not raised.
- **Water products read by the engine (requirement P5):** the example names no `water` products on any date, so
  its results are unchanged. A copy with a fake product is built in `ivan/tests/test_sources_wiring.py`; the form of
  the date's `water` block and of the data folder is in `docs/SPEC.md`, section 4.3. The block is copied into
  `scenario.dates` of the results like every other field of a date, so `contract_version` was not raised.
- **After both yeses of task T1c the form is frozen:** fields are only added, never renamed or removed, and each
  addition raises `contract_version`.
