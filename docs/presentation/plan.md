# Presentation plan: Last Hour

- Written: 29 Nov 2026, 08:45 EET, by Dimitar's assistant, with the team's command `/hk-presentation`. **A draft: nobody of the team has read it.**
- **Brought in line with Ivan's build `b4df351` (the final version, his push of 12:55) on 29 Nov, 13:05:** 27 Feb is at most 46,634; the range of 24 Feb is 39,460 to 57,170; Gabrovo shows what-if floods with euros; the row of the demonstration is the first row; the deck was built again from that version.
- **Length: 3 minutes of pitch and 2 minutes of questions** (the organisers' slides "Pitch Training Saturday 12th edition", pages 18 and 19, read on 29 Nov at 09:45 from the file Dimitar gave). The same slides: everything in one presentation file; submitted through TAIKAI with the pitch attached; deadline Sunday 15:00 CET, no exceptions; the pitching order is the local organiser's. **Sections 1 to 3 below were written for 5 minutes, before that file was read; the deck as built (section 1a) is for 3 minutes.**
- What the organisers score (pages 4 to 7): relevance (the link to one of the three challenges; the use of Copernicus, Galileo or satellite connectivity); innovativeness (a clear customer with a problem, the value created, how new it is against products on the market, whether a business could come of it); team quality (technical experience, business experience, commitment beyond the hackathon, how well the 3 minutes are presented). The story they suggest (pages 9 to 16): a hook, the problem, the solution, the value to the customer, the fit to the challenge, what is new, the progress of the weekend, the business model with the next 1 to 5 years, the team.
- Language of the pitch: plain English (an international jury may follow; the first team goes on to a live pitch in English).
- Sources: `README.md`, `docs/SPEC.md` (section 1), `docs/stack.md`, `docs/decisions/` (015, 024, 028, 029, 030), `docs/reviews/2026-11-28-evros-numbers-audit.md`, `docs/reviews/2026-11-29-where-the-data-come-from.md`, `dimitar/scaling-plan.md`, and the page as it is at commit `ce488af`.
- The jury scores three things from 0 to 5: relevance to the challenge; innovativeness and value for future users; quality of the team. Local evaluators also look at the team's commitment to go on.

## 0. Three rules for whoever speaks

1. **Say "detour cost, one part of the indirect loss".** Never "the loss", never "the cost of the flood".
2. **Every Evros figure is "at most".** It is an upper case: every unclear road is counted as closed, and the traffic count is borrowed from the next stretch of the same road. Say so once, early, in one sentence. Do not call an option "the best": say "the options compared".
3. **Galileo: one phone position, 6 Galileo satellites among the 29 the phone used.** We do not check that a signal is genuine. Gabrovo is a "hypothetical scenario" every time it is named.

## 1a. The deck as built: five slides (Dimitar's word, 29 Nov, about 09:15)

Dimitar asked for five slides, a good look, and a map that reads like a common road map, on the slides only. The file is `docs/presentation/Last-Hour-pitch.pptx`. The seven sections of section 1 below are folded into the five slides; the words for each slide are in its speaker notes.

| Slide | Holds | Sections of section 1 |
|---|---|---|
| 1 | "A flood closes a road. Everyone drives around it." The map of 24 Feb 2026: the usual route on road 51 from Soufli to Didymoteicho, the detour (+28.8 min, +19.7 km a trip), at most 4,954 vehicles a day, at most 46,634 EUR per day | 1 and 2 |
| 2 | "One check on the ground moves the number." The map of 26 Feb: one bridge piece of road 51; counted as closed at most 36,265 EUR per day (+21.9 min), confirmed open at most 5,675 (+4.8 min) | 2 and 3 |
| 3 | "Built this weekend, running on a real flood" (the organisers' "progress"): a picture of the page; a real flood end to end; three cases; over 800 automatic tests (on Ivan's build of 12:55, on Dimitar's computer: 194 of the page, 41 of the calculator, 368 of the engine and its readers and 239 of the data work pass); the four dates | 3 |
| 4 | "EU space data: measured, modelled, and not claimed" (relevance, Challenge 2); the three limits | 4 and 5 |
| 5 | "Who it is for, what comes next, and who we are": an institution (per event report or a yearly plan), a company, residents later; the first 6 months, then, after that; the team: Dimitar Mizinev (data and the page), Ivan Bardukov (the calculation and the look), Simeon Andreev (the business model), Natalia Stefanova (economist, experience in disasters), as Dimitar gave them in chat on 29 Nov. The coordinator of the team is Dimitar (for the upload form; the slide does not name a coordinator) | 6 and 7 |

- **The picture of the page on slide 3 is in a light look with the relief under its map (Dimitar's word, 29 Nov, 10:00): made for the slide only.** It is the real page with its real data and numbers, loaded through a wrapper file outside the repository that adds a light set of colours and lays the relief of the Copernicus elevation model (faded at its edges) under the roads. **The product itself is dark and has no relief under its map**; the slide says so in small type, and whoever speaks must not present the light look or the relief as part of the product. Script: `handoff/records-2026-11-29/deck/app_light.py`.
- The order follows the organisers' story: hook and problem (1), solution and what is new (2), progress of the weekend (3), fit to the challenge and EU space data (4), customers, the next steps and the team (5). The speaker notes of the five slides are a spoken text of about 400 words, for 3 minutes.
- **Since 09:50 the two maps also show the land:** the shadow and colour of the relief from the Copernicus elevation model (Copernicus DEM, 30 m, one tile, 44.4 MB, from its public store; © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA), and rivers, lakes and woods of OpenStreetMap (two answers of its query service, 1.5 MB and 3.2 MB). Both were downloaded on 29 Nov at 09:47 to 09:50 with Dimitar's yes ("both"), are kept in `dimitar/data/raw/copernicus-dem/` and `dimitar/data/raw/slides-osm/` (never committed), and are used for the slide maps only: nothing of them is in the product, and the pitch must not say that the product uses the elevation model. An answer of OpenStreetMap's place search for the river (0.2 MB) was fetched in the same run and is not used.

- **The two maps are for the slides only.** They are drawn from the project's own data (roads and places of OpenStreetMap, the flood water of the Copernicus maps, the status of each road from the results file) in a light road-map style; they are not the page and not a map service. The routes were searched on the same graph that the engine builds and checked against the engine's own figures: +28.76 min and +19.72 km on 24 Feb; +21.9 min and +16.0 km on 26 Feb; +4.8 min and +0.5 km with the bridge piece confirmed open (state `S1101`, 5,675 EUR per day). The usual route is 27.7 km.
- The script that draws them and the one that builds the deck are kept in `handoff/records-2026-11-29/deck/` (`slide_maps.py`, `build-deck5b.ps1`; local only). The earlier deck of eleven slides is kept there too.
- Second look, 29 Nov, 09:35 (Dimitar: "a little better look", and the names of the two other members): tinted cards, the lead number on a blue card, small pictures in the cards of slide 4, the team of four with initials, the typeface Segoe UI (on every Windows computer). **A copy as PDF stands beside the deck (`Last-Hour-pitch.pdf`): it looks the same on any computer and is the safer file for the upload.**

## 1. The slides (5 minutes)

| # | Section | Time |
|---|---|---|
| 1 | Problem and user | 0:40 |
| 2 | Solution: one sentence and one picture | 0:25 |
| 3 | Demonstration (live) | 1:45 |
| 4 | Space data: what is measured and what is modelled | 0:40 |
| 5 | Limits and honesty | 0:30 |
| 6 | Value and next steps | 0:35 |
| 7 | The team | 0:25 |

### Slide 1. A flood closes roads, and the detours cost money every day

- A flood map shows where the water is. It does not show what the cut roads cost where it stays dry.
- The person who decides which road to check or reopen first has an hour, a map and no number.
- Evros, Greece, February 2026: four satellite flood maps in nine days along road 51, the main road of the valley.

Speaker notes: "When a flood cuts a road, people and goods drive longer routes. That costs time and fuel every day, also in villages that never see water. The duty officer of a region, or the road agency, must decide in the next hour which crossing to send a car to and which road to reopen first. Today they decide from a flood map alone."

### Slide 2. Last Hour: what one more day of closed roads costs, and which check changes the number

- One sentence: **from a Copernicus flood map to the detour cost per day, the people cut off, and the unclear roads worth a check in the field.**
- Picture: the page with the Evros map on 24 Feb 2026 and the lead number "at most 46,634 EUR per day".
- Every number on the page says how it is known: Observed, Derived, Modelled, Declared or Assumed. None is made up.

Speaker notes: "We take the flood map of the Copernicus Emergency Management Service, lay it over the roads of OpenStreetMap, and price the detour of the counted traffic: lost time plus extra kilometres. The page shows it as a range, per day. It is a proof of concept, built this weekend."

### Slide 3. Demonstration

- Live, from a file on disk, with no network (section 2 below, step by step).
- Three things to see: the cost by date; one field check that changes the number; the three options side by side.
- If the page fails: the screenshots of this slide (to make before the pitch: section 2, "Backup").

Speaker notes: follow section 2. Say the numbers slowly; each is on the screen.

### Slide 4. Space data: what is measured, what is modelled

- **Copernicus Emergency Management Service, activation EMSR868 (Evros):** the flood outlines of 19, 24, 26 and 27 Feb 2026. The water the satellite saw is Observed (Sentinel-1 on 19 and 24 Feb; TerraSAR-X and ICEYE through the service on 26 and 27 Feb). The water depth and the water added by the service's flood model are Modelled.
- **Galileo:** one field report, measured with a phone on a bridge over the Yantra in Gabrovo on 28 Nov 2026: 6 Galileo satellites among the 29 the phone used, reported position error 3.6 m. It shows where the person who checked a crossing stood. Galileo gives no road or damage data.
- **Also from the European Commission (Joint Research Centre):** the population grid GHS-POP R2023A (Modelled) for the people of places with no figure in OpenStreetMap.
- **In Ivan's build of 29 Nov, for the hypothetical Gabrovo case:** the Copernicus Emergency Management Service flood hazard maps (the 10-, 100- and 500-year flood) and a river rise of 1, 2 and 3 m over the Copernicus elevation model (an illustration, not validated). Both are Modelled. The page also shows, as evidence only, how much road Sentinel-1 judged dry or wet (Global Flood Monitoring); it changes no figure.

Speaker notes: "Our check of the flood data: for 19 February we measure 1.59, 0.52 and 4.86 kilometres of flooded road by road type; the service's own map sheet says 1.6, 0.5 and 4.6. Roads, bridges and places are from OpenStreetMap. The traffic count is from the Greek road operator, Egnatia Odos." Do not say the population grid is "Copernicus data" unless a team member has verified it (open point: `docs/reviews/2026-11-29-where-the-data-come-from.md`, section 2).

### Slide 5. What it does not do, and how it says so

- The euros are an upper case, marked "at most": every unclear road counts as closed, and the count is borrowed from the next stretch of road 51 (4,954 vehicles a day, counted in December 2015).
- Detour cost only. Not counted, and said on the page: stopped business, supply chains, vehicles with no route (they are counted, not priced).
- Tsarevo 2023 shows the map and the records, no euros: no traffic count exists there, and we fill in no number of our own. Gabrovo (hypothetical) shows what-if floods: the Copernicus flood hazard maps (the 10-, 100- and 500-year flood) and a river rise of 1, 2 and 3 m, at 817 to 2,499 EUR per day with the traffic figure of a study of 2012. None of them is a flood that happened, and the page says so in its banner.

Speaker notes: "An independent audit recomputed every Evros figure with code written anew: the arithmetic is right to the cent. The same audit showed how much rests on the unclear roads: with all of them open the four days would cost 1,547, 0, 0 and 22,129 euros in place of 2,665, 46,634, 36,265 and 46,634 (the page says both ends under 'What this number rests on'). That gap is the reason for 'check first': a field check moves a road from unclear to known."

### Slide 6. Value and next steps

- Who uses the same results: an institution (what does a day cost, what do we check or reopen first), a company (what does this closure cost my routes: the business calculator, nothing typed leaves the computer), later residents (can I get there, how much longer).
- Two ways to pay, no amount set: per job (an event report, a what-if study) or a yearly plan. Nobody outside the team has been asked yet.
- Next: ask the road agencies for counted traffic; one what-if study with a municipality that writes its own closure list; a second mapped flood built by recipe only.

Speaker notes: "The same steps work for any cause of a closed road: a landslide, a fire, snow, damage from conflict. For those nothing is built yet. What limits the euros today is counted traffic: it exists on one road. So the first letters go to the road agencies."

### Slide 7. The team

- Dimitar Mizinev: the data work, the scenario folders, the page.
- Ivan (family name to complete): the calculation (the engine), the look, the business calculator.
- Team coordinator, further members and the business role: **to complete by the team.** University: UNWE.

Speaker notes: "Two parts that exchange only files: the data and the page on one side, the calculation on the other. Each part has its own tests: 217 for the data, 96 for the page, 49 for the engine and the calculator. Parts of the code and the text were written with an AI assistant and reviewed by us; all code was written this weekend."

### If the pitch is 3 minutes

Keep slides 1, 2, 3 and 4. Say slide 5 as one sentence inside the demonstration ("every figure is 'at most', and here is why a field check matters"). Say slide 6 as its last bullet only. Name the team in one sentence.

## 2. The demonstration, step by step (1:45)

Before the pitch: open `dimitar/web/index.html` from disk in Chrome or Edge, full screen, network off. Layout with the map filling the window needs a window of at least 1,200 by 700 pixels.

| Step | Do | The screen shows | Say |
|---|---|---|---|
| 1 | The page opens on Evros 2026, 19 Feb | The map with the flood water in blue; the lead number "at most 2,665 EUR per day" | "Evros, 19 February 2026. The blue is the water of the Copernicus map. This is what the closed roads cost per day in detours." |
| 2 | Press Space ("Play the dates") | The dates run 19, 24, 26, 27 Feb; the number changes: at most 2,665, 46,634, 36,265, 46,634 | "Four satellite maps in nine days. The cost goes from under three thousand to about forty-six thousand euros a day." |
| 3 | Press the date 26 Feb, then the tab "Check first" (key 2) | The rows whose answer changes a number stand first: 6 of 54 unclear sections | "For 54 road sections the map cannot say whether they can be driven: they are unclear. Six of them change the number." |
| 4 | In the first row, 'Ardaniou - Orestiadas', press "Show on the map", then "Confirmed open" | A ring on the bridge piece of road 51; the lead number goes from at most 36,265 to at most 5,675 EUR per day | "One car sent to this bridge. If it is open, the cost of the day falls from thirty-six thousand to under six thousand. That is the check worth making first." |
| 5 | Press "Take the answer back"; press the date 24 Feb, then the tab "Options" (key 3) | Three options, each over 1 day: reopen the main road at most 4,717; keep the bypass street passable at most 35,739; wait at most 46,634 | "The same day, three actions compared." |
| 6 | Choose the scenario Gabrovo (it opens on the 10-year flood), press the date "All open", then the tab "Check first" | It opens on the 10-year flood, where the lead reads "People cut off: 26,829 people". The banner "Hypothetical scenario: modelled floods and river rises, none of them a flood that happened"; on the date "All open", under "Field reports", the footbridge, measured with a phone. The page says that 6 of the 29 satellites at 14:07 were Galileo; the record's fix of 14:07:01 has 5 of 26 and an error of 3.6 m | "Gabrovo, a flood that has not happened. Yesterday we stood on this bridge with a phone: the report carries its position, measured with Galileo satellites among others." |

- A shortcut straight to step 4: add `#scenario=evros-2026&date=2026-02-26&tab=check` to the address. To Gabrovo: `#scenario=gabrovo-hypothetical&date=what-if&tab=check`.
- Keys: Space plays the dates; the left and right arrows change the date; 1 to 5 choose a tab.
- **Played step by step on Ivan's page of 12:55 (29 Nov, 13:17, by a script, with motion reduced): every step of the table gave what the table says.** Space ran the dates (at most 2,665, 46,634, 36,265, 46,634) and stopped; the answer gave at most 5,675 on the tab "Now"; "Take the answer back" gave 36,265 again; the first option of 24 Feb read "Detour cost: at most 4,717 EUR". Not watched by a person in a window.
- Space after a click: the code review of 29 Nov found that Space pressed the clicked button a second time (after "Confirmed open" it took the answer back). **Fixed on 29 Nov; the fix is in Ivan's build.** On a copy of the page from before that fix, press Space only as the first action, or use the button "Play the dates".
- The row for step 4 is the first row of "Check first" on 26 Feb, 'Ardaniou - Orestiadas' (Ivan's page of 29 Nov shows no raw section ids). Its two lines read "If it is closed: at most 36,265 EUR per day" and "If it is open: at most 5,675 EUR per day".
- The deck: `docs/presentation/Last-Hour-pitch.pptx` (five slides, section 1a; speaker notes on every slide). Built with the installed PowerPoint; the picture of the page was taken with the page opened from disk in Edge without a window, at 1,600 by 900 pixels. Four pictures of the page for a fallback are in `handoff/records-2026-11-29/deck/shots/`.
- If there is a spare 15 seconds: the tab "Numbers and sources" (every number with its label and source), or the link "For a business: the calculator".

**Backup.** The page needs no internet by design (no request leaves it; checked in the assistant's browser through a local server). **Not yet checked by a person: the page opened from disk on the demo machine since the new layout, and on the projector.** Until that is done, also start the local server before the pitch (`python -X utf8 dimitar/serve.py`, then `http://localhost:8766/`). Make six screenshots of the steps above and put them on slide 3 as the last fallback. A backup video does not exist.

## 3. Eight questions the jury may ask

1. **How accurate are the euros?** The arithmetic was recomputed four times with code written anew and matches to the cent. Each figure is an upper case, marked "at most": every unclear road is counted as closed, and the traffic (4,954 vehicles a day) is the count of the next stretch of road 51. The only count of the flood's month at the stretch itself is 2,137; with it each figure would be 43 % of what is shown. We show the upper case and say so on the first screen.
2. **What exactly do you use from Copernicus?** The rapid mapping products of the Emergency Management Service for activation EMSR868, area Orestiada: the observed flood outline of four dates, the modelled extent and the depth. We do not make flood maps of our own. Our flooded kilometres of 19 Feb match the service's own table.
3. **And from Galileo? Do you check that the signal is genuine?** One measured field report: a phone position that used 6 Galileo satellites among 29, error 3.6 m as the phone reports it. No, we do not check the signal (OSNMA) and we claim nothing about it. The report stands on a footbridge, joined to no road, so it changes no cost. The use we build towards: a field report whose position can be trusted decides whether an unclear crossing counts as open.
4. **Why does Tsarevo show no cost, and what are the Gabrovo figures?** No traffic count exists on the Tsarevo road. Our rule (decision 024): a value with nothing behind it stays empty. Gabrovo is a what-if: the Copernicus flood hazard maps and a river rise computed over the Copernicus elevation model (an illustration, not validated), priced with the traffic of road I-5 from a study of 2012 (4,379 vehicles a day, modelled by the study): 817 to 2,499 EUR per day, none of it a flood that happened. For Tsarevo the page shows the dated closure records: the state bridge of road III-9901 collapsed on 5 Sep 2023, a temporary ford opened after 22 days, the new bridge after 226 days.
5. **What is new here?** The cost that a flood map leaves out: what cut roads cost per day where it stays dry. And "check first": which unclear road changes the number when someone looks at it. Every euro can be recomputed with a calculator: vehicles, people per car, extra hours, value of time, extra kilometres, cost per kilometre.
6. **Who would pay for it?** An institution, per job (an event report or a what-if study) or by a yearly plan; a company gets its own detour cost from the calculator. No amount is set and nobody outside the team has been asked. The first step is one study with one municipality.
7. **How much work is another flood?** The data of a flood is one folder built from a recipe: the service's map packages, the roads of OpenStreetMap, the population grid. The calculation for Evros runs in about two minutes. Still by hand today: typing in the traffic counts and naming the options to compare.
8. **How does a flood fit a challenge on crisis response and resilience?** The steps are the same for any cause of a closed road: which sections are cut, what the detour costs per day, which check to make first. This weekend only floods are built, with data of two real events and one hypothetical one.

## 4. To complete or verify before the pitch

- The length of the pitch and the format of the deck (to ask the organisers).
- The team: coordinator, Ivan's family name, further members, who holds the business role.
- A person opens the page from disk on the demo machine and on the projector; then the six screenshots.
- The road operator's traffic table was opened on Ivan's side only: a person on the team should be ready to say so if asked.
- Whether the population grid may be called Copernicus data (the service's own map sheet calls it "the Copernicus Global Human Settlement Layer"; our registers name only the Joint Research Centre).
- The wording of Challenge 2 on a slide: open the organisers' text again before quoting it.
