# 046. The size guard of the packed file is 60 MB, and the strip of dates follows the lead number

- Date and time: 29 Nov 2026, about 13:30 (EET).
- Status: **taken by gpenchev** for the branch `finish-final`, on the owner's word that the 20 MB limit of
  requirement X6 falls away (decision of 29 Nov, written in `docs/SPEC.md` row X6). The team (Ivan, Dimitar) is
  asked to accept the merge below; nothing has been pushed to `main`, `build` or `build-dimitar`.
- Context: `build` (Ivan's full version) and `build-dimitar` (Dimitar's page work) had each moved on from the
  common ground. `dimitar/publish.py` still refused any packed file over 20,000,000 bytes, and the packed
  `dimitar/web/data/data.js` is 43,729,206 bytes (Gabrovo has seven dates). The strip "Detour cost per day, date by
  date" is nearly flat on Gabrovo, where the lead number of every flood date is the people cut off, and the cost
  is one of two or three values.

## What was done

1. **The merge.** `finish-final` is `build` with `build-dimitar` merged. Where both sides changed the same line,
   `build`'s side was kept (the other end of the range, the locators of the sections, the new heading of the
   places); Dimitar's switches and his map note were kept. The test that pins the player's figure for 27 Feb now
   reads 46,634 (it read 55,740 before decision 045).
2. **`SIZE_LIMIT` is 60,000,000.** The guard stays, as a check against a file that grows by mistake: GitHub warns at
   50 MB and refuses a file over 100 MB. Repacking leaves `data.js` byte for byte as it was.
3. **The strip of dates counts what the lead counts.** If any date of the scenario has people cut off, the strip
   shows the people cut off by date, with its own heading, note and name; otherwise it shows the detour cost per
   day, as before. Evros is unchanged. The page still adds up and ranks nothing.
4. **The six identical Gabrovo options.** Nothing was added: the engine already marks an option whose figures
   equal another's with `same_as`, and the page folds them ("6 options change nothing on this date").
5. **Slides and documents.** The deck says that Gabrovo has numbers, with limits (one counted road, river rises
   not validated, most people in doubt); the test count is 849 (237 + 368 + 244); the Galileo wording gives both
   counts, 5 of 26 in the fix shown with the position and 6 of 29 in the table the page reads.

## What is not done

- The PDF of the deck is exported by PowerPoint and was **not** regenerated: it still shows 55,740 on slide 3 and
  362 tests. Dimitar must export it again from the edited `.pptx` before the upload.
- Gabrovo's cost rests on one counted road (I-5, 4,379 vehicles a day, 2008, modelled), and 24,706 of the 26,829
  people cut off on the 10-year flood are "in doubt". The page and the deck say so.
