# Help: how to read the page

- This is the help of the page `dimitar/web/index.html`, as the tab "Help" of the page shows it (written 28 Nov 2026 with the guide's command `/hk-help`).
- The words below are the page's own: they are kept in `dimitar/web/js/viewstate.js` (`TEXT.helpItems`, `TEXT.helpFolder`, `TEXT.helpRecords`), and a test checks that the buttons they name exist. Change them there, then copy them here.
- To open the page: open `dimitar/web/index.html` from disk, or run `python -X utf8 dimitar/serve.py` in the top folder of the repository and open `http://localhost:8766/`. That small server tells the browser to keep no copy, so a reload always shows the files as they are; Python's own `http.server` does not, and a browser then shows an older copy of the page for a while.
- The tabs of the page: "Now", "Check first" (a scenario with a result), "Options", "Records" (a scenario without a results file), "Numbers and sources", "Help".
- The fuller help, with the menu bar, the modelled line, the notes on what an option leaves out and the business calculator, is [`README.md`](README.md) in this folder.

## What the page shows

A flood closes roads. This page shows what the closures cost per day as detour cost: the lost time and the extra kilometres of the traffic on the roads that are cut. Detour cost is one part of the indirect loss; lost working time and stopped business are not counted. People cut off and vehicles with no route are counted, never priced.

## Scenario and date

Choose a scenario at the top. A scenario with several dates has them under the map: the map and every number follow the chosen date. A hypothetical scenario is marked as such beside its name. The address of the page keeps the scenario, the date and the tab, so a reload or a copied address opens the same view.

## The map

A white line is an open road. A yellow line is a road that is slow, closed or unclear; the pattern of the line says which (open "Legend" under the map). Hatching is the water of the chosen date. On the tab "Options", a dashed yellow ring marks a road whose status the chosen option changes; a larger dashed ring marks the road you picked. Press a marked road to read under the map what we know about it and how we know it. The buttons + and - and the wheel zoom; with a mouse the map can be dragged. Your zoom stays when you change the tab or the date; "Whole area" starts it anew. The chips under the map count the roads by status; press one to bring those roads forward.

## Where the water on the map comes from

Seen by a satellite on that day (a real event). Or a published flood hazard map: how far a flood of a given rarity would reach (a what-if). Or a river rise we set ourselves, drawn from a terrain model (an illustration, not validated). Where the Global Flood Monitoring is shown, it is a second satellite reading, shown for comparison; it changes no number.

## Names, roads and sources on the map

A name that the map data give only in Greek or Cyrillic letters is also shown in Latin letters; the Latin form is our own letter-by-letter rendering for reading, not an official name. A main road is drawn wider than a street. Rivers, the state border and road numbers are drawn where the data on hand hold them; the legend says what is missing. The scale bar is the map's own. The lines under the map name whose data the picture is: the flood map of the chosen date with its provider, and the other providers; "All sources" opens the full list.

## Playing the dates, keys and the panel

"Play the dates" shows the dates one after another; the slider beside it is the same choice as the date buttons. The space bar starts and stops it, the left and right arrows go one date back or forward, and the keys 1 to 6 open the tabs. On a wide window the map fills the window and the tabs sit in a panel on the right: "Hide the panel" gives the map all the room. A slow pulse on the map marks an unclear road whose answer changes the numbers of the date.

## Now

The number that leads is the people cut off when there are any, otherwise the detour cost per day. "At most" before a number means that the traffic behind it was counted on a neighbouring stretch of the same road: read the number as a worst case, not as a proven ceiling. "Low to high" is a range: the calculation is run many times with different values of the uncertain inputs; 1 run in 10 falls below "low" and 1 in 10 above "high".

## What the number rests on

Under the lead number, "What this number rests on" says in plain words what makes it a worst case: how many roads are unclear and counted as closed, whether the satellite saw water on them, and how many places keep a longer route. "The corridors behind this cost" lists each corridor with its extra minutes and kilometres. Where a scenario has several dates, a strip shows the detour cost per day of each date; press a date to choose it.

## Check first

The roads whose status is unclear. Each is counted as closed until a report arrives. "Confirmed open" or "Confirmed closed" switches the whole page to the result that the calculation prepared for that answer. The road sections whose answer changes a number shown stand first. One answer is kept at a time, and "Take the answer back" returns to the result of the date. "Show on the map" marks the road. While an answer is on show, a line under the tabs says so, and the strip of dates keeps every date as the calculation gives it. An answer on this page is not a field report.

## Options

The options stand in the order the calculation gave them, best first: fewest vehicles with no route, then lowest detour cost. Press the name of an option to see its steps. The two bars of an option count different things and are never added.

## Numbers and sources

The table holds the numbers for now and for each option. Under it stand the sources of the data, the inputs of the calculation and the traffic of each corridor. Point at any number on the page to read its label and its source.

## The five labels

Every number says how we know it. Observed: seen or measured. Derived: computed from observed data. Modelled: produced by someone's computer model. Declared: typed in by a user from their own records (the business calculator, a page of its own). Assumed: our own assumption. A number computed from several inputs carries the label of its weakest input.

## What the page does not do

It computes nothing: every number is read from the results of the calculation. "Not computed" means that the calculation gives no value; it never means zero. A scenario that has not been through the calculation shows its map, its records and its options, and no cost.

## For a business

The link at the top right opens the business calculator, a page of its own, where a business enters its own figures. It opens when this page is opened from the project folder.

## A scenario without a result

Such a scenario is shown from its folder. (None of the three scenarios of the packed data is in this case today.) It has no tab "Check first"; these parts of the help read differently:

- **The map.** A line is a road. A road has no status until a record gives it one; the legend under the map (open "Legend") names each kind of line. A ring marks the place of a record. Press a marked road, or the ring on it, to read under the map what the record says; a larger dashed ring then marks the road you picked. The buttons + and - zoom; with a mouse the map can be dragged.
- **Now.** This scenario has no result of the calculation yet. The page shows what the scenario holds for the chosen date, and no cost.
- **Options.** The options of the scenario as it states them, each with its steps. No calculation has run for them, so they are not ranked and carry no cost on this page.
- **Numbers and sources.** The sources of the data of the scenario and, where it has them, the traffic of its corridors or its traffic counts. Point at any number on the page to read its label and its source.
- **Records.** The closure records and the field reports of the scenario: what each says, where and when it holds, and its source. A record placed on a road gives that road its status on the map.

## Limits of this help

- It describes the page only. The business calculator (`ivan/calc/business.html`) is a page of its own and has no help here.
- The page is in English; so is this help.
- Not checked by a person outside the team yet (requirement S8).
