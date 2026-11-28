# contracts: the two examples that both sides build against

This folder holds the worked example of `docs/spec/2026-11-28-technical-proposal-refined.md`, section 6, in the
form of the two agreements of `docs/SPEC.md`, section 4. **All its numbers are Assumed and illustrative.**

| Path | Agreement | Written by | Approved by | Task |
|---|---|---|---|---|
| `worked-example/` | A: a scenario folder (`docs/SPEC.md`, section 4.3) | Dimitar | Ivan | T1a |
| `worked-example.results.json` | B: a results file (`docs/SPEC.md`, section 4.4) | Ivan | Dimitar | T1b |
| `worked-example.settings.json` | The toy values of the example, in the form of the engine's settings file (not part of an agreement) | Ivan | - | T1b |

- The engine's first test: reading `worked-example/` must give the numbers of `worked-example.results.json`.
- The page's first test: `worked-example.results.json` goes in, the prepared screen comes out.
- **After both yeses of task T1c the form is frozen:** fields are only added, never renamed or removed, and each
  addition raises `contract_version`.
