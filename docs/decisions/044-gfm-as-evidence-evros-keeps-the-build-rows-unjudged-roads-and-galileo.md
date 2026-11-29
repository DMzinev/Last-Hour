# 044. GFM is shown as evidence only; Evros keeps the data build's rows; roads nobody could judge stay open and are named; Galileo is described in words

- Date and time: 29 Nov 2026, morning (EET); the exact time of Ivan's words is (to be completed). This record
  was written at about 11:00.
- Status: **taken by Ivan.** Quoted: "Reason about it and go with your suggestions about the decisions - the
  ones that perhaps may not hallucinate much. And fix the three things." The four suggestions below are the ones
  he accepted. Dimitar has not seen it.
- Context: decision 041 built readers for the Copernicus products (`ivan/sources/`) and wired them into the
  engine (`ivan/engine/products.py`, requirement P5 of `docs/SPEC.md`). Four questions were left to the owner:
  whether the Global Flood Monitoring (GFM) water counts; whether Evros switches to reading the rapid-mapping
  packages natively; what a road that no product could judge becomes; and what the engine says about Galileo
  from the one real phone fix of 28 Nov 2026 (decision 042). What was measured, by subagents on 29 Nov 2026:
  - On 19 Feb and 24 Feb 2026 GFM and the rapid-mapping product (CEMS) used the **same Sentinel-1 image**: the
    GFM slice of 19 Feb 16:07 covers the CEMS image footprint with an overlap (IoU) of 0.996; on 24 Feb the
    slices 04:22:23 and 04:22:48 (IoU 0.226 and 0.774) together make the CEMS footprint. GFM there is a second
    algorithm on one image, not a second observation. On 26 and 27 Feb GFM has no value on any Evros road.
  - Tsarevo, 5 Sep 2023: the service's record of activation EMSR693 lists one area of interest (Tsarevo) and
    one delineation product, with status code N and the reason "Not produced because of remote sensing
    limitations." GFM has no pass on 5, 6 or 7 Sep; the first pass after the flood that covers the roads
    (9 Sep 16:08) shows no water on any road it could judge, and it could judge only about 12% of the road metres.

## The four decisions

1. **GFM is shown as evidence on real events, and changes nothing.** Where it saw water, where it judged a road
   dry and where it could not judge are shown beside the date's water. It changes **no** road section's status
   and **no** figure.
   - Option not taken: count GFM-seen water as observed water (combine rule R4 as written). On 24 Feb this
     closes the Δαδιά - Λυκόφως road (Dadia - Lykofos) and **cuts 621 people off** (0 -> 621), and makes the
     vehicles with no route unknown (0 -> None). The water that does it lies outside the area that the
     rapid-mapping product covers, and nobody has checked it. On 19 and 24 Feb it would also count one image
     twice.
   - Option not taken: let GFM "dry" turn CEMS modelled water open. A Sentinel-1 classifier cannot see shallow
     water under vegetation or beside embankments, and the CEMS model puts water exactly where the radar did not
     see it; on the same image GFM judges at least half the piece dry on 69 of 75 modelled pieces (19 Feb) and
     82 of 97 (24 Feb), which fits what a model layer is and proves nothing about the road.
2. **Evros keeps the rows of the data build** (`dimitar/scenarios/evros-2026/flood.json`). Reading the
   rapid-mapping packages natively is not switched on.
   - Option not taken: switch to native reading. It gives the same date totals of money and people on all four
     dates, but 2, 3, 2 and 8 section statuses differ (table (a) below; the two expected failures of
     `ivan/tests/test_sources_cems.py`). Causes: `map.json` lines simplified to about 10 m, and counting by 5 m
     steps.
   - The four packages are kept outside the repository with a `SOURCE.txt` each (`docs/stack.md`, the
     rapid-mapping row). Those of 26 and 27 Feb were downloaded on 29 Nov 2026 by an AI assistant's subagent
     before the owner had approved; the owner then said to keep them and put them in order. All four are byte
     for byte the files the data build read (same SHA-256 as `dimitar/scenarios/evros-2026/sources.json`).
3. **A road that no product could judge is not turned into a closure.** It stays open for routing, and the
   engine says in plain words, where the number is read, how much road nothing could judge.
   - Option not taken: close such roads. That would invent closed roads: at Tsarevo 384,989 m (385 km) of road
     that GFM could not judge on 9 Sep 2023.
4. **Galileo:** the engine states what the real phone fix of 28 Nov shows about the Galileo satellites, small
   as it is, with its limits.
   - Option not taken: compute whether the report would still be accepted without Galileo, as a verdict.
     Removing Galileo also moves the position and changes the phone's filter, and the phone's error figure is
     not HDOP times a range error (proposal of the raw-log reader lane).

- Reason: each option taken writes nothing that no product says. Water outside a product's mapped area, a
  second reading of one image, a closure on an unjudged road and an accepted-without-Galileo verdict would each
  put a claim on the screen that no source makes (decision 024, no made-up data).

## Figures (copied from the wiring lane's tables, 29 Nov 2026; Evros scenario, scratch runs)

(a) Unchanged folder against CEMS read natively (evros-0 against evros-a):

| Date | Detour cost per day, likely (EUR) | Vehicles with no route | People cut off | Sections that change status | Unclear | Closed |
|---|---|---|---|---|---|---|
| 19 Feb | 2,665.28 on both sides | 0 = 0 | 0 = 0 | 2 | 58 -> 56 | 15 -> 16 |
| 24 Feb | 46,633.57 on both sides | 0 = 0 | 0 = 0 | 3 | 74 -> 72 | 19 -> 19 |
| 26 Feb | 36,265.27 on both sides | 0 = 0 | 0 = 0 | 2 | 54 -> 52 | 11 -> 12 |
| 27 Feb | 55,739.73 on both sides | 0 = 0 | 0 = 0 | 8 | 41 -> 45 | 23 -> 20 |

(b) CEMS against CEMS plus GFM:

| Date | GFM passes | Sections that change status | From -> to | Detour cost per day | Unclear | Closed |
|---|---|---|---|---|---|---|
| 19 Feb | same image only (160617/642/707) | 4 | open->unclear 2, open->closed 1, unclear->slow 1 | 2,665.28 -> 2,665.28 | 56 -> 57 | 16 -> 17 |
| 19 Feb | both passes (adds 04:14) | 6 | open->unclear 2, open->closed 2, unclear->closed 2 | 2,665.28 -> 2,665.28 | 56 -> 56 | 16 -> 20 |
| 24 Feb | same image only, and both passes | 5 | open->closed 3, unclear->closed 1, open->unclear 1 | 46,633.57 -> 46,633.57 | 72 -> 72 | 19 -> 23 |
| 26 Feb | 04:06, 15:58 | 0 | - | 36,265.27 | 52 -> 52 | 12 -> 12 |
| 27 Feb | 15:51 | 0 | - | 55,739.73 | 45 -> 45 | 20 -> 20 |

On 24 Feb (both runs), vehicles with no route go 0 -> None (unknown) and people cut off go 0 -> 621.

(c) Tsarevo (tsarevo-0 against tsarevo-c): 0 sections change status and 0 of 1,237 numbers differ. Source text
per pass, in metres of road:
- 8 Sep am: water 0, no water 0, cannot judge 0, says nothing 436,166 (no coverage).
- 9 Sep pm: water 0, no water 51,162, cannot judge 384,989 (88.3%), says nothing 15.

Galileo, from the nine screenshots of the 28 Nov fix (the sky lane's tables; geometry from whole-degree
elevations and azimuths, unweighted): in the four complete tables Galileo gives 5 to 7 of the 29 to 32
satellites used (17 to 23%); without them the horizontal dilution of precision is about 4 to 15% weaker; the
computed figures are about 15 to 20% above the phone's own HDOP and PDOP (VDOP agrees). Galileo was received on
E1 only.

## Consequences: what a presenter must say out loud

- "On 19 and 24 February the two Copernicus products read the same Sentinel-1 image. Where they agree, that is
  two methods on one image, not two satellites confirming." GFM is shown as evidence; it changes no figure.
- The Evros figures come from the rapid-mapping packages through our data build. The engine can read the
  packages itself and gets the same day totals, but a few road statuses differ, so the build's rows are shown.
- Tsarevo has no Copernicus flood map: the rapid-mapping product was not produced (the service's words:
  "Not produced because of remote sensing limitations."), and the radar satellite did not pass on 5 to 7
  September. Its closures come from written records. Roads nobody could judge are routed as open, and the
  screen says how much road that is.
- Galileo: the figures describe how well the satellites were spread across the sky, not metres of accuracy; the
  effect of Galileo in this one fix is small; nothing checks that a signal was genuine, and the High Accuracy
  Service was not used.
- Two of the four packages were downloaded by an AI assistant before the owner's word; they were kept on his
  word afterwards, and they are the same bytes as the team's.

## Not done

- Whether the engine already writes the sentences of decisions 1, 3 and 4 is the work of other lanes of the same
  morning; this record does not check it.
- The water GFM saw outside the rapid-mapping area on 24 Feb is not checked against any other source.
- Fact F54 of `dimitar/data/recipes/tsarevo-2023.facts.json` cites a different record (the On Demand Mapping
  activation page) and says "1 product" and "The record holds no road or bridge text"; the rapid-mapping record
  lists that one product as not produced and its reason text names the closed road Tsarevo - Sinemoretz. F54 was
  not changed: its own record was not re-read.
- `docs/reviews/2026-11-29-where-the-data-come-from.md` (line 13) still says the Tsarevo product "was not
  downloaded"; the page data and the results file of Tsarevo carry the old sentence until the engine is run
  again and the page is published.
- The service's terms and citation pages were not re-read on 29 Nov; the licence lines are those of 28 Nov.

- Related files: `ivan/engine/products.py`, `ivan/engine/status.py`, `ivan/engine/field_report.py`,
  `ivan/sources/gfm.py`, `ivan/sources/cems_rapid_mapping.py`, `ivan/sources/combine.py`,
  `ivan/sources/galileo_fix.py`, `ivan/tests/test_sources_cems.py`, `ivan/tests/test_sources_wiring.py`,
  `ivan/tests/test_engine_evidence.py`, `ivan/tests/test_engine_field_report.py`,
  `dimitar/scenarios/evros-2026/flood.json`, `dimitar/scenarios/evros-2026/sources.json`,
  `dimitar/scenarios/tsarevo-2023/flood.json`, `dimitar/scenarios/tsarevo-2023/scenario.json`,
  `dimitar/data/recipes/tsarevo-2023.json`, `dimitar/data/recipes/evros-2026.json`, `docs/stack.md`,
  `docs/backlog.md`, `docs/SPEC.md`. Outside the repository: `local-work/data/emsr868_del`, `emsr868_m2`,
  `emsr868_m3`, `emsr868_m4` (each `pkg.zip` and `SOURCE.txt`), `local-work/data/cems/EMSR693.json` and
  `EMSR868.json`. Decisions 024, 041, 042 and 043.
