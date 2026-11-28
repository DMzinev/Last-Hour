# contracts: the two examples that both sides build against

This folder holds the worked example of `docs/spec/2026-11-28-technical-proposal-refined.md`, section 6, in the
form of the two agreements of `docs/SPEC.md`, section 4. **All its numbers are Assumed and illustrative.**

| Path | Agreement | Written by | Approved by | Task |
|---|---|---|---|---|
| `worked-example/` | A: a scenario folder (`docs/SPEC.md`, section 4.3) | Dimitar | Ivan | T1a |
| `worked-example.results.json` | B: a results file (`docs/SPEC.md`, section 4.4) | Ivan | Dimitar | T1b |
| `worked-example.settings.json` | The toy values of the example, in the form of the engine's settings file (not part of an agreement) | Ivan | - | T1b |

- **Written on 28 Nov 2026 (task T1b):** `worked-example.results.json` and `worked-example.settings.json`. The numbers were
  worked out by hand from the example and typed in; a script only assembled the file and checked that the parts add
  up to requirement C7. Dimitar has not approved them yet (task T1c).
- **How to read a number:** the `label` and `source` of an object cover every number inside it that has no label of
  its own. A money figure is `p10` / `p50` / `p90`; in this example the three are equal, because its inputs have no
  range. `null` means "not computed".
- **The five states** are `S0` (both crossings closed) to `S4`; an option is a list of states with days.
- The engine's first test: reading `worked-example/` must give the numbers of `worked-example.results.json`.
- The page's first test: `worked-example.results.json` goes in, the prepared screen comes out.
- **After both yeses of task T1c the form is frozen:** fields are only added, never renamed or removed, and each
  addition raises `contract_version`.
