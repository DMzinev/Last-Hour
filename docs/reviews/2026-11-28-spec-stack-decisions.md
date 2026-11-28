# Review — specification, stack, decisions 001-017, data-backed approaches — 28 Nov 2026 — Fable 5.2 — EXTERNAL

Verdict: **accepted with fixes made.** One A and thirteen B, all fixed in place. No A or B open. Fixes are
SELF and were not reviewed again. Documents only; no code exists. Rule for the fixes: no invented value.
Three fixes (rows 8-10) needed a choice; each takes the reading the recorded decisions already imply and is
point 10, 11 or 12 of decision 018, for Ivan to read.

## Findings

| # | Grade | How it happens | Where | Status |
|---|---|---|---|---|
| 1 | A | Dimitar writes T1a today. The worked example gives three trip flows and options with days; agreement A had no file for options or for given trips, so O1 and C7 needed code for one scenario (against D1) or a broken freeze | SPEC 4.3, 4.4 | fixed: `options.json`, `trips.json`, a settings file per run |
| 2 | B | The engine applies rule P1, step 2: it said "in Evros" (against D1) and needs "a bridge over the water", which `flood.json` per section could not tell | SPEC P1, 4.3 | fixed: kind `real`; bridge field |
| 3 | B | The one measured Galileo report arrives; its position had no field in either agreement | SPEC 4.3 `records.json` | fixed |
| 4 | B | Evros has a date slider; `options` and `check_first` were not per date, and "the result if open" had no form | SPEC 4.4 | fixed |
| 5 | B | A fast bypass closes and traffic takes a shorter, slower road: extra kilometres fall, and the test of C8 fails on a correct engine | SPEC C8 | fixed: the check is narrowed to lost hours (decision 018, point 4) |
| 6 | B | The pitch says "fitted to real traffic in all three cases". Tsarevo has an upper limit from the next section; Gabrovo a range of 1,788-9,205 | SPEC C4; FI 0, row 8 | fixed: labelled by what was done |
| 7 | B | Source re-read. The ratio 1.6-2.0 of the two stations is May-Aug 2016 (1.87, 1.99, 1.66, 1.59). Station 33 has no Jan-Apr figure; the final idea said "February and yearly level" | FI 4, 8b; dec. 016 | fixed: text; C4 says "ratio of May to August 2016" |
| 8 | B | T4 fits person-trips in cars to 2,137 vehicles; 1,678 of them are in class 2. Fitted to all vehicles, the trip rate and the euros are about 27 % higher | SPEC C4, `counts.json` | fixed: the fit keeps all vehicles as decision 014 names them, labelled Assumed and said on the page; class 2 only goes to "Later" (dec. 018, point 11) |
| 9 | B | The road graph misses through traffic, so the fitted trip rate can exceed the 5.6 km limit; no rule said which holds | SPEC C4 | fixed: a fitted value holds, the limit bounds the Assumed range, both are shown (dec. 018, point 10) |
| 10 | B | H1 asks for one of four labels on every number. No rule gives the label of a euro figure; "fitted" is a fifth word; value of time, people per car and cost per km have a source and no label | SPEC H1, C9; FI 2 | fixed: "Fitted" is a fifth label; the weakest input decides; the four inputs are labelled (dec. 018, point 12) |
| 11 | B | The age of the counts is scaled by two layers of a modelled grid and was labelled Derived | FI 8b; dec. 016, point 20 | fixed: Modelled |
| 12 | B | The check of D3 ("the difference is written down") could not fail, and every euro rests on the flooded kilometres | SPEC D3 | fixed: accepted by Ivan before T4 |
| 13 | B | The stack row let the typeface load from Google Fonts; the page links a stylesheet and a font in another folder from disk; a map tool built as modules does not load from disk | `docs/stack.md`; SPEC 4.5 | fixed: row; the T5a disk check; "one plain script" |
| 14 | B | A reader of one decision acts on a replaced point: 015 "no amounts are set" against 016 point 21; 010 still "proposed"; 003, 004, 006, 007, 012, 013, 014 replaced without a note | `docs/decisions/` | fixed: ten status lines, decision 018 |
| 15-28 | C | Fourteen items | - | `docs/backlog.md` |

## What is fine

- **The four parts hold together.** After the fixes the engine reads only agreement A and a settings file; the
  page reads only agreement B and the map file. No requirement contradicts another.
- **Checks.** Of 50 requirements, the automatic ones (C1, C3, C7, C8, C10, P1, O5) and the comparisons (C11,
  D3, O2, O4) can fail. D2, D8, S2, H2 and H3 are "read by a person", which suits them.
- **The worked example.** The split of plan revision 4 adds up to 30,360 / 68,220 / 110,460 and matches the
  refined proposal, section 6, line by line.
- **The stack fits both constraints.** Plain scripts, data packed as script files, Leaflet without background
  tiles and a typeface in the repository open from disk with the network off. Road-network, number and test
  libraries and Leaflet are expected to be permissive (MIT or BSD); confirm from each package's licence file.
  OpenStreetMap data are ODbL: data, not a library (backlog).
- **Sources re-opened, both confirmed.** Direct award: EUR 25,564.59 for supplies and other services (the law
  site, dated 31 Jan 2026; the law's text is still to check). Road 51: station 32 from 2,009 (Jan) to 3,591
  (Aug) with 2,137 in February; station 33 from 4,954 (Dec 2015) to 5,889 (Jul 2016).
- **Trial figures have a file.** 6,430 / 11,650 / 20,030: the 27 Nov review, section 9.3. "About 8,000 avoided":
  7,930 of 8,434 in the experiments file. They come from two different trials (backlog).
- **Honesty rules.** No Galileo over-claim; GFM is not an input; "detour cost, one part of the indirect loss";
  the price is called a hypothesis.

## Still "to verify" in the stack

Owners of every row. Licences and terms: Copernicus EMS (and its credit text), GFM, the population grid,
Eurostat, Geofabrik, Sofia Sans, the AI tools. The phone app. Rows missing before first use: Leaflet; the
Python libraries (road network, numbers, a reader for the flood and population grids, the test tool); Node.js;
the EU handbook; the Gabrovo - Shipka report; the road 51 counts; the II-99 report; `traffic.api.bg`; the
organisational platforms.

## Waiting for a yes

| Who | What |
|---|---|
| Dimitar | Decisions 011-018, none seen yet: Q10, now seven points. It blocks T1c |
| Ivan | The wording of decision 018, above all points 10-12 |
| The team | Q5 (who measures the position), Q12 (the Tsarevo records) |
| The organisers | Q11: pitch language; code written before the event. Not asked in any file: submission channel, pitch length, an AI-use rule |

## Acceptance

No commands: the slice has no code and no tests. Checks made: three sources re-opened (two confirmed, one
failed); the worked-example split added by hand; the four station ratios recomputed (5,286 / 2,821 = 1.87 in May); each of decisions 001-017 read against the later ones.

## Not checked (and why)

- The Eurostat page behind "5.6 km per person per day": HTTP 500 on four tries. The limit no longer cuts a fitted value, but the figure is still to check.
- The legend of the vehicle classes in the road 51 table: not in the file, and one search found none.
- Tables 87 and 94 of the EU handbook and tables 5.1 and 7.4 of the Gabrovo - Shipka report: large files,
  outside the 30 minutes. The value of time scales every euro, so this is the next source to re-open.
- The Tsarevo articles and the business-model sources of the final idea, section 6: not inputs of the
  calculation.
- `docs/design/`, the three task boards beyond their task lists, the time boxes, the repository's visibility.
- "Reference Branch" and local-work: excluded by the request.
