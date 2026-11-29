# 045. A bridge is unclear only when the water under it is long, or covers all of it, or its length is unknown

- Date and time: 29 Nov 2026, about 12:00 (EET); the exact time of Ivan's words is (to be completed).
- Status: **taken by Ivan.** Quoted: "I agree with gpenchev rule for when the whole bridge is covered". Option 3
  below was then built by the assistant. Dimitar's side reviewed gpenchev's version of the rule on 29 Nov at 12:05
  and found it sound, asking for Ivan's yes and a decision record (section 4 of
  `docs/reviews/2026-11-29-finish-plan-and-the-mail-of-1145-checked.md`); gpenchev, after the push of 12:19, confirmed that the four Evros day
  figures equal those of his own branch (his mail to the team of 29 Nov). The addition about the river under a
  bridge (`river_cell_m`) is Ivan's side's and was not in the version they reviewed.
- Context: until today rule P1 of `docs/SPEC.md` said: a bridge over the water is always "unclear" (counted as
  closed until someone checks it). Two reviews found the same case on Evros, 27 Feb 2026: the bridge section
  "Αγίας Παρασκευής" is 167.6 m long, has 6.8 m of it in the water, and carried 9,106 EUR a day of that date's
  55,740 EUR (Dimitar's code review, finding 5; gpenchev's audit, finding 5). gpenchev wrote a rule by length on
  his branch `finish-plan` (commit beb52c5, 11:45): a bridge is unclear from 20 m of water, or when the whole
  section is wet (0.5 m tolerance), or when its length is unknown; otherwise the ordinary 20 m rule. Dimitar's
  note of 11:30 (`docs/FOR-IVAN.md` on `build-dimitar`) proposed to leave the rule as it was for the pitch.

## Options

1. **Keep "every bridge over water is unclear".** Pro: no number changes; the deck's PDF stays valid. Con: a
   bridge touched by 6.8 m of water carries 9,106 EUR a day.
2. **gpenchev's rule as written.** Pro: it is the rule of the audit. Con: it would also open 23 or 24 Gabrovo
   bridges on each flood-map date, because those rows carry 0 m of road under water and give the river
   separately.
3. **The rule, plus one addition (built).** The metres of a bridge over the river of a flood map
   (`river_cell_m` in `flood.json`) count as water at the bridge. Pro: the rule holds on Evros and does not open
   the Gabrovo bridges that have the river under them. Con: the addition is ours; gpenchev's branch does not have it.

## Decision and reason

Option 3. A bridge is unclear when it has 20 m or more of water under it, or when the whole section is wet (0.5 m
tolerance, `WHOLE_BRIDGE_TOLERANCE_M` in `ivan/engine/status.py`), or when its length is unknown. Otherwise the
ordinary 20 m rule applies. A short touch of water no longer closes a long bridge, and an unknown length is never
read as safe.

## Consequences (read from `ivan/results/evros-2026.json` and `ivan/results/gabrovo-hypothetical.json`, 29 Nov)

- Evros, detour cost per day, most likely value, per date (19 / 24 / 26 / 27 Feb): 2,665 / 46,634 / 36,265 /
  46,634 EUR. On 27 Feb it was 55,740 EUR (range then 47,222 to 68,205; now 39,458 to 57,167). The other three
  dates did not change. On the main corridor the extra minutes of 27 Feb go from 34.1 to 28.8.
- Evros, unclear sections: 19 Feb 58 to 57, 27 Feb 41 to 39 (three sections go from unclear to open); 24 and
  26 Feb unchanged (74 and 54). The same four cost figures stand on gpenchev's branch, from code written
  separately.
- Gabrovo, people cut off and detour cost per day (most likely), per date:

  | Date | People cut off | Detour cost (EUR) | Of the people: firm / in doubt |
  |---|---|---|---|
  | Baseline, every bridge open | 0 | 0 | |
  | 10-year flood | 26,829 | 1,840 | 2,123 / 24,706 |
  | 100-year flood | 26,829 | 1,840 | 25,842 / 987 |
  | 500-year flood | 26,829 | 2,499 | 25,842 / 987 |
  | River +1 m | 128 | 817 | 0 / 128 |
  | River +2 m | 1,384 | 817 | 1,256 / 128 |
  | River +3 m | 1,716 | 2,499 | 1,588 / 128 |

  Against this morning's committed run, read from both files: no figure of people cut off and no detour cost
  changes on any Gabrovo date. What changes is the count of unclear sections where water only touches a bridge:
  the 500-year flood 40 to 39, and the river rises 21 to 12 (+1 m), 28 to 18 (+2 m) and 31 to 24 (+3 m). The
  bridges over the river of the flood map stay unclear, because the river under them counts as water at the bridge.
- Not changed by us: the team's deck. Its PDF and Dimitar's `summary.md` still say 55,740 EUR for 27 Feb, and the
  deck's 24 Feb range (39,730 to 57,900) differs from the results file (39,458 to 57,167). Both are for the
  deck's owners to change.

- Related files: `ivan/engine/status.py`, `ivan/engine/run.py`, `ivan/tests/test_engine_core.py` (five tests),
  `docs/SPEC.md` (rule P1), `ivan/results/evros-2026.json`, `ivan/results/gabrovo-hypothetical.json`. Branch
  `finish-plan` (beb52c5) and `build-dimitar` (`docs/FOR-IVAN.md`) of the same day.
