# Review — specification, stack, decisions 001-017, data-backed approaches — 28 Nov 2026 — Fable 5.2 — EXTERNAL

Verdict: **accepted with fixes made.** One A and fourteen B, all fixed in place; no A or B open. Fixes are
SELF, not reviewed again. Documents only; no code exists. Rules for the fixes (Ivan, in chat): no invented
value; nothing tailored to one case; every decision backed by a named source. Rows 8-10 needed a choice:
decision 018, points 10-12; Ivan left it to the reviewer. The sources of each point are listed in that record.

## Findings

| # | Grade | How it happens | Where | Status |
|---|---|---|---|---|
| 1 | A | Dimitar writes T1a today. The worked example gives trip flows and options with days; agreement A had no file for either, so O1 and C7 needed code for one scenario (against D1) | SPEC 4.3, 4.4 | fixed: `options.json`, `trips.json`, a settings file per run |
| 2 | B | Rule P1, step 2, said "in Evros" (against D1) and needs "a bridge over the water", which `flood.json` could not tell | SPEC P1, 4.3 | fixed: kind `real`; bridge field |
| 3 | B | The measured Galileo report arrives; its position had no field | SPEC 4.3 | fixed |
| 4 | B | Evros has a date slider; `options` and `check_first` were not per date, and "the result if open" had no form | SPEC 4.4 | fixed |
| 5 | B | A fast bypass closes and traffic takes a shorter, slower road: kilometres fall, and the test of C8 fails on a correct engine | SPEC C8 | fixed: the check is narrowed to lost hours |
| 6 | B | The pitch says "fitted in all three cases"; Tsarevo has an upper limit, Gabrovo a range | SPEC C4; FI 0 | fixed: C4 written for any scenario, labelled by what was done |
| 7 | B | Source re-read: the ratio 1.6-2.0 of the two stations is May-Aug 2016 (1.87, 1.99, 1.66, 1.59); station 33 has no Jan-Apr; the text said "February and yearly level" | FI 4, 8b | fixed |
| 8 | B | The fit sets person-trips in cars against 2,137 vehicles, 1,678 of them in class 2: euros about 27 % apart | SPEC C4 | fixed: all vehicles, labelled Assumed, said on the page; class 2 goes to "Later" (no legend) |
| 9 | B | Source re-read: the 5.6 km per person per day is for urban trips only, yet it capped trips between places, and could contradict the fit | FI 2; dec. 014 | fixed: the limit is withdrawn |
| 10 | B | H1 asks for one of four labels; a euro figure had no rule, "fitted" was a fifth word, four inputs had a source and no label | SPEC H1, 2; FI 2 | fixed: five labels; the weakest input decides |
| 11 | B | The age of the counts is scaled by a modelled grid and was labelled Derived | FI 8b; dec. 016 | fixed: Modelled |
| 12 | B | The check of D3 ("the difference is written down") could not fail; every euro rests on it | SPEC D3 | fixed: accepted by Ivan before T4 |
| 13 | B | The stack row let the typeface load from Google Fonts; stylesheet and font sit in another folder; a map tool built as modules does not load from disk | stack; SPEC 4.5 | fixed |
| 14 | B | A reader acts on a replaced point: 015 "no amounts" against 016; 010 "proposed"; 003, 004, 006, 007, 012, 013, 014 | decisions | fixed: ten status lines, record 018 |
| 15 | B | The pitch claims Galileo; the one measured position (T6d) has no owner (Q5) and no requirement, so every report in the demo could be replayed or simulated | SPEC 3.7; TASKS | fixed: requirement X7, with a check. Q5 still needs a name |
| 16 | C | Rows missing before first use: Leaflet, Python libraries, Node.js, three data sources | stack | backlog |
| 17 | C | The Geofabrik fallback is `.pbf`; the library may not read it | stack | backlog |
| 18 | C | The fallback path `data/` predates the work folders | stack | backlog |
| 19 | C | No requirement shows the OpenStreetMap and Copernicus credits; derived files stay ODbL | SPEC S3; README | backlog |
| 20 | C | The "known figure" of D6 and the grid year are not named | SPEC D6 | backlog |
| 21 | C | C10's low limit has no value when no pair has a detour | SPEC C10 | backlog |
| 22 | C | `importance` and "the same two roads lead" have no stated measure | SPEC 4.4, C11 | backlog |
| 23 | C | `viewstate.js` must load in the browser and in Node.js | SPEC 4.6 | backlog |
| 24 | C | "Decision 17-21" reads like records 017-021 | FI 0 | backlog |
| 25 | C | "2,090 person-trips, 1,200 cars" has no recorded run | FI 3 | backlog |
| 26 | C | The trial range is 5th-95th percentile, the page 10th-90th; two trials are mixed | FI 3, 6 | backlog |
| 27 | C | Money values are in 2016 and 2012 prices; no price year in the results | FI 2 | backlog |
| 28 | C | "Notebook first" predates the page | dec. 001 | backlog |
| 29 | C | The "not decided here" list is answered by 013, 014, 017 | dec. 011 | backlog |

## What is fine

- **The parts fit.** The engine reads agreement A and a settings file; the page reads agreement B and the map
  file. No requirement names a station, a month or a country figure.
- **Checks.** Of 50 requirements, the automatic ones and the comparisons (C11, D3, O2, O4) can fail; D2, D8,
  S2, H2, H3 are "read by a person", which suits them.
- **The worked example** adds up to 30,360 / 68,220 / 110,460 and matches the refined proposal line by line.
- **The stack fits both constraints:** plain scripts, data packed as script files, Leaflet without tiles, the
  typeface in the repository. Libraries: MIT or BSD expected; confirm from each licence file.
- **Honesty rules** hold: no Galileo over-claim, GFM is not an input, the price is called a hypothesis.

## Sources re-opened

| Source | Result |
|---|---|
| EU handbook, table 87 (inter-urban, 2016 euros per person-hour) | Confirmed: Greece 4.1 and 11.4; Bulgaria 3.0 and 8.5 |
| EU handbook, table 94 | Confirmed: 1.7 people per car, EU28 |
| Road 51 counts | Confirmed: 2,137 in Feb at station 32; 4,954 to 5,889 at station 33. Rows 7, 8 |
| Road II-99 report (news.bg, 28 Aug 2014) | Confirmed: 10,000 to 15,000 vehicles per day, from test counts; no period stated |
| Direct-award limit | Confirmed on the law site: EUR 25,564.59 for services. The law's text is still to check |
| Eurostat, 5.6 km | The figure is right; its use was not. Row 9 |
| Gabrovo - Shipka report (AECOM, 2012) | Confirmed: table 5.1, 1,788 to 9,205 vehicles per day on I-5 in 2008, 2,215 to 11,914 for 2020; table 7.4, 0.129 and 0.155 EUR per car-km; value of time 4.4 and 11.9 EUR per hour |
| Copernicus emergency service, terms and citation pages | Opened: free, full and open (Regulation (EU) 2021/696); the source must be named; the credit text is in the stack row. Commercial use is not mentioned |
| Android `GnssStatus`; GPSTest | Opened: since Android 7.0 the phone reports each satellite's system and whether it was used in the fix. GPSTest is Apache-2.0 and supports Galileo; that it shows the count is checked on the phone |
| Trial figures | In the repository: the 27 Nov review, section 9.3; the experiments file (7,930 of 8,434) |

## Still "to verify" in the stack

Owners of every row. Licences: GFM, the population grid, Eurostat,
Geofabrik, Sofia Sans, the AI tools. The phone app. The rows of finding 15 and the organisational platforms.

## Waiting for a yes

| Who | What |
|---|---|
| Dimitar | Decisions 011-018, none seen: Q10, seven points; blocks T1c |
| Ivan | Nothing: points 10-13 of decision 018 were left to the reviewer in chat and stand |
| The team | Q5, Q12 |
| The organisers | Q11; not asked in any file: submission channel, pitch length, an AI-use rule |

## Acceptance

No commands: no code and no tests. Twelve sources opened (table above); the worked-example split and the four
station ratios recomputed; decisions 001-017 each read against the later ones.

## Not checked (and why)

- The operator's legend of the vehicle classes: not published where three searches looked; its observatory
  prints only "light" and "heavy". The fit does not depend on it (row 8). A person can ask the operator.
- The Tsarevo articles and the business sources of FI 6: not inputs of the calculation.
- `docs/design/`, time boxes, repository visibility. "Reference Branch" and local-work: excluded.
