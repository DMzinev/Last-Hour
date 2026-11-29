# Last Hour: the idea on one page

- Written: 29 Nov 2026, 12:48 EET, by Dimitar's assistant. **A draft: nobody of the team has read it.**
- **Brought in line with Ivan's commit `b4df351` (branch `build`, 12:55) at 12:59:** every figure below was read from the results files of that commit (`ivan/results/evros-2026.json`, `ivan/results/gabrovo-hypothetical.json`). New against the first version: both ends of each Evros date, the people cut off in Gabrovo, the second satellite reading, "a worst case, not a proven ceiling".
- **The name "Last Hour" is Dimitar's choice for everything of the upload (in chat, 29 Nov, 13:46).** `summary.md`, `stack-summary.md`, `plan.md` and the deck (`Last-Hour-pitch.pdf`) follow it. Ivan's page and his `README.md` still say "The Next Hour" until he changes them.
- The longer text for the upload form is `docs/presentation/summary.md`.
- In Bulgarian: `idea-one-page.bg.md`. Both as a PDF of one page each (`idea-one-page.pdf`, `idea-one-page.bg.pdf`), made from these files without these notes; make them again after any change of the text (the script is local, in `handoff/records-2026-11-29/deck/one_page_pdf.py`).

## The idea in one sentence

A flood closes roads, and the detours cost time and fuel every day, also in places that stay dry. The person who decides which road to check or reopen first decides without a number. A flood map shows where the water is. **Last Hour shows what the cut roads cost per day, and which doubtful road is worth checking first.** It is a decision-support tool for floods: it prices the time lost on cut roads (what every lost hour costs) and the extra kilometres, and counts the people cut off.

## What is new

- **The cost a flood map leaves out:** from a satellite flood map to euros per day, also for the places that stay dry.
- **The next check, not only the damage:** the doubtful roads whose answer on the ground changes that cost come first, so that one car is sent where it matters.

## What the page does

1. Takes a satellite flood map (Copernicus) and the road network (OpenStreetMap).
2. Marks each road section: closed, slow, or unclear.
3. Prices the detour per day in euros. No hidden model:
   vehicles × people per car × extra hours × value of time, plus vehicles × extra kilometres × cost per kilometre.
4. **"Check first":** lists the unclear sections whose answer in the field changes the number, with the result ready for "confirmed open" and "confirmed closed".
5. Compares two or three actions: wait, keep a bypass passable, reopen a road.

Every number says how it is known (Observed, Derived, Modelled, Declared or Assumed) and names its source. A value with nothing behind it stays empty.

## The proof: Evros, Greece, February 2026 (a real flood)

| Date | Detour cost per day if every unclear road is open | If every unclear road is closed (the number that leads) | Extra minutes on road 51, Soufli - Didymoteicho, in that case |
|---|---|---|---|
| 19 Feb | 1,547 EUR | at most 2,665 EUR | 2 |
| 24 Feb | 0 EUR | at most 46,634 EUR | 29 |
| 26 Feb | 0 EUR | at most 36,265 EUR | 22 |
| 27 Feb | 22,129 EUR | at most 46,634 EUR | 29 |

- "At most": the traffic count is borrowed from the next stretch of the same road. Read it as a worst case, not as a proven ceiling.
- **Why "check first" matters:** the gap between the two columns is what nobody has looked at yet. On 26 Feb one field check of one bridge piece of road 51 ('Ardaniou - Orestiadas' on the page), if it finds the bridge open, takes the figure from at most 36,265 to at most 5,675 EUR per day.

## Three cases, one method

| | Case | What it shows |
|---|---|---|
| Past | Tsarevo, Bulgaria, 2023 (real) | The map and dated closure records with their sources. No euros: no traffic count exists there. |
| Present | Evros, Greece, 2026 (real) | The full calculation on four dates (the table above). |
| Future | Gabrovo, Bulgaria (hypothetical) | Six what-if floods, none of them a flood that happened: three from the flood hazard maps, three from a river rise of 1, 2 and 3 m. Detour cost 817 to 2,499 EUR per day; 128 to 26,829 people cut off when every unclear road is counted as closed. |

## How space data are used

- **Copernicus:** the flood maps of the Emergency Management Service (activation EMSR868, four dates) say which roads are under water and how deep. A second satellite reading (Global Flood Monitoring) is shown beside them as evidence and changes no number. The flood hazard maps and the elevation model of Copernicus make the hypothetical Gabrovo case; the river rise is an illustration, not validated.
- **Galileo:** one field report measured on a bridge in Gabrovo with a phone (6 Galileo satellites among the 29 the phone used, reported position error 3.6 m). It says where the person who checked a crossing stood. We do not check that a signal is genuine.

## What it is not

- Detour cost only: stopped business and supply-chain effects are not computed.
- Counted traffic exists on one road, from 2015 and 2016; so only Evros has measured traffic behind its euros. A proof of concept, built during the hackathon.

## For whom

Civil protection, a road agency, a municipality: where to send the field check and what to reopen first. A company: its own detour cost from its own figures, in a calculator that sends nothing out of its computer.

## The team (UNWE)

- **Nataliya Stefanova, socioeconomic analysis and business development:** municipal administration, economic analysis, cross-border project management in crises, especially floods.
- **Dimitar Mizinev, application development (coordinator):** the data, the scenarios, the page; software development.
- **Ivan Bardukov, application development:** the calculation, the look, the business calculator; software engineering.
- **Simeon Andreev, business administration and the user's view:** the users and the practical value; business analysis.
