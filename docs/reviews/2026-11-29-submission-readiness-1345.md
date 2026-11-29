# Are the documents of the submission ready? Checked at 13:45

- Written: 29 Nov 2026, 13:45 EET, by Dimitar's assistant, at his question. Local only. GitHub was read at 13:44.
- The list of what a submission holds is the one of the Rules of Contest of 2024 (`context/cassini12-hackathon-facts.md`); whether the form of the 12th edition asks for the same is to verify on the form.

## 1. The branches at 13:44

| Branch | Head | What it is |
|---|---|---|
| `finish-final` | `6b77da2` (Ivan, 13:40) | The candidate for the final version: `build` + the merge of `build-dimitar` as of 12:04 + gpenchev's commit of 13:04 + Ivan's README |
| `build` | `b4df351` (Ivan, 12:55) | Ivan's full version, without the documents of the pitch |
| `build-dimitar` | `c68fb73` (13:21) | Equal to the working folder for every document below |
| `main` | `3cace84` | Still the first commit of 27 Nov: nothing of the product |

The three results files in the working folder equal those of `finish-final` byte for byte.

## 2. Each thing the submission asks for

| Asked for | File | State |
|---|---|---|
| Summary of up to 2 pages | `docs/presentation/summary.md`, sections 1 to 5 | Ready; follows Ivan's `b4df351`. 976 words with its table (its own header says "about 600"): **whether it fits two pages of the form is to verify.** Nobody of the team has read it. A shorter one: `idea-one-page.pdf` (one page) |
| Coordinator, members, roles | `summary.md`, section 6 | Ready |
| Use of space data | `summary.md`, section 3; `stack-summary.md` | Ready |
| Libraries and tools | `summary.md`, section 6; `docs/stack.md` | Ready |
| Hardware | `summary.md`, section 6 | Ready |
| Pitch deck | `docs/presentation/The-Next-Hour-pitch.pdf` and `.pptx` (working folder = `build-dimitar`) | Ready: `deck-figures.py` says 0 of 13 figures differ from the results file |
| Video | none | "If available" in the rules of 2024; to verify on the form |
| Repository link | none (the repository stays private) | Dimitar's decision of 29 Nov |
| README, licence, help | on `finish-final` | Ready |

## 3. What is wrong or open

1. **The deck on `finish-final` is the old one.** Its slide 3 says 27 Feb = 55,740 (the page says 46,634) and "362 tests"; its slide 4 says Gabrovo has no euros. The right deck is in the working folder and on `build-dimitar`. If `finish-final` goes to `main` as it is, `main` holds a deck that contradicts the page. Ivan must take the documents of `build-dimitar` (`c68fb73`) first.
2. **`summary.md` on `finish-final` is older too:** it lacks the two Copernicus rows (the elevation model, Global Flood Monitoring). It has one thing the local one lacks: the note that the page's satellite table counts 6 Galileo satellites of 29, against 5 of 26 in the fix.
3. **Two names.** The page, the README, the deck and `summary.md` say "The Next Hour"; `idea-one-page` says "Last Hour". The rename of `summary.md` and `stack-summary.md` made at about 13:03 was overwritten at 13:04 by a sync from `build-dimitar` in another chat.
4. **`main` is empty of the product**, and the final version is on a branch that is neither `build` nor `main`.
5. **Not checkable from here:** the project on TAIKAI (location tag, challenge category, "completed"); the page opened from disk on the demo computer and on the projector; a rehearsal of the 3 minutes.

## 5. Added at 13:46: the name is "Last Hour" (Dimitar's choice in chat)

Done in the working folder, local only: `summary.md`, `stack-summary.md`, `plan.md`, `idea-one-page*.md`; a copy of the deck with the new name on every slide and in the speaker notes, `docs/presentation/Last-Hour-pitch.pptx` and `.pdf` (the text of all five slides equals the old deck but for the name; checked). The old `The-Next-Hour-pitch.*` are left in the folder, because another chat keeps the folder equal to `build-dimitar`: **upload the `Last-Hour-pitch.pdf`.** These changes are lost if that chat syncs the folder again before they are pushed to `build-dimitar`.

**For Ivan, the places that still say "The Next Hour" on `finish-final` (`6b77da2`):**

- what the jury sees: `dimitar/web/index.html` (3 places: the comment, `<title>`, the brand in the top bar), `dimitar/web/js/viewstate.js` (1), `ivan/calc/business.html` (2), `ivan/design/logo.svg` (2), `README.md` (2), `docs/help/README.md` (3);
- tests that pin the name and must change with it: `dimitar/web/tests/views.test.js` (1), `dimitar/tests/test_serve.py` (1);
- the documents: `docs/presentation/*` (take them from `build-dimitar` once the rename is pushed there);
- not worth the time before the pitch: `docs/design/*`, `docs/spec/*`, `dimitar/web/SCREEN.md`, `ivan/design/specimen.html`, `signpost.css`.

The small picture of the page on slide 3 of the deck still shows "The Next Hour" in the page's top bar; a new picture needs the renamed page.

## 4. Readiness (the assistant's estimate, not a measurement)

- The documents themselves: about 90 %.
- The submission as a whole (uploaded, `main` final, one name, demo tried, pitch rehearsed): about 70 %.
