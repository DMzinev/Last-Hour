# Last Hour: project summary for the upload

- **The name of the project is "Last Hour" on everything for the upload: Dimitar's choice in chat, 29 Nov, 13:46.** Changed here, in `stack-summary.md`, `plan.md`, `idea-one-page*.md` and in the deck (new files `Last-Hour-pitch.pptx` and `.pdf`; the old `The-Next-Hour-pitch.*` are the same deck with the old name: do not upload them). Still "The Next Hour": Ivan's page and `README.md` on `finish-final` (the list of places is in `docs/reviews/2026-11-29-submission-readiness-1345.md`, section 5), and so the small picture of the page on slide 3.
- Written: 29 Nov 2026, 08:50 EET, by Dimitar's assistant. **A draft: nobody of the team has read it.** It follows the list of what a submission holds in the Rules of Contest of 2024 (`context/cassini12-hackathon-facts.md`; whether the 12th edition asks for the same is to verify on the upload form).
- **Brought in line with Ivan's build `b4df351` (the final version, his push of 12:55) on 29 Nov, 13:05:** the figure of 27 Feb, the Gabrovo case, and three more uses of Copernicus data in section 3.
- Sections 1 to 5 are the summary of up to two pages (about 600 words). Section 6 holds the short fields of the form.
- Nothing is left "to complete" since 29 Nov, 10:55: the team, its roles and the coordinator are as Dimitar gave them. Still to do by a person: read it once, and check the fields against the upload form itself.

## 1. The problem

A flood closes roads. People and goods then drive longer routes, and that costs time and fuel every day, also in places that stay dry. A flood map shows where the water is; it does not show what the cut roads cost, or which doubtful crossing is worth sending a car to. The person who decides what to check or reopen first decides without a number.

## 2. What we built

**Last Hour** is a decision-support tool for floods. It estimates one part of the indirect cost of cut roads: the cost of the detour, which is what every lost hour and every extra kilometre costs, per day; and it counts the people cut off. It is a proof of concept, built during the hackathon. It takes a satellite flood map, finds the road sections it closes, and shows on one page:

- **the detour cost per day**, as a range in euros, split into lost time and extra kilometres (the detour cost is one part of the indirect loss, and the page says so);
- **the people cut off**, and the places that keep a longer route;
- **"check first"**: the unclear road sections whose answer in the field changes the number, each with the result prepared for "confirmed open" and "confirmed closed";
- **two or three actions compared** (wait, keep a bypass passable, reopen a road);
- **a business calculator**: a company types its own figures and gets its own detour cost; nothing it types leaves its computer.

Every number says how it is known (Observed, Derived, Modelled, Declared or Assumed) and names its source. A value with nothing behind it stays empty.

**Three cases.** Evros 2026 (a real flood in Greece, four dates, with the calculation in full): at most 2,665, 46,634, 36,265 and 46,634 EUR per day on 19, 24, 26 and 27 February 2026. Each figure is an upper case: every unclear road is counted as closed, and the traffic count is borrowed from the next stretch of the same road. On 26 February one field check of one bridge piece takes the figure from at most 36,265 to at most 5,675 EUR per day. Tsarevo 2023 (a real flood in Bulgaria): the map and dated closure records, each with its source; no euros, because no traffic count exists there. Gabrovo (a hypothetical scenario): what-if floods from the Copernicus flood hazard maps (the 10-, 100- and 500-year flood) and from a river rise of 1, 2 and 3 m, priced with the traffic figure of a study of 2012 (817 to 2,499 EUR per day), none of them a flood that happened; and one field report measured on a bridge over the Yantra.

## 3. How space data, services and signals are used

| Programme | What we use | For | How it is known |
|---|---|---|---|
| Copernicus | Emergency Management Service, rapid mapping, activation EMSR868 (Evros, area Orestiada): the products of 19, 24, 26 and 27 Feb 2026 | Which road sections are under water on each date, and how deep | The water the satellite saw: Observed. The depth and the water added by the service's flood model: Modelled |
| Copernicus | Emergency Management Service, European flood hazard maps: the 10-, 100- and 500-year flood | The hypothetical Gabrovo case: where a flood of that size would stand, and which roads it would cut | Modelled (a hazard map, not an event) |
| Copernicus | Copernicus DEM GLO-30 (elevation model, 30 m) | The hypothetical Gabrovo case: the water and its depth from a stated river rise of 1, 2 and 3 m. Also the relief under the maps of the pitch slides | Modelled; an illustration, not validated |
| Copernicus | Global Flood Monitoring (Sentinel-1) | Shown on the page as evidence: how much road the satellite judged dry or wet on a date. It changes no figure | Observed by the satellite; shown, not counted |
| Galileo | One field report from a bridge over the Yantra in Gabrovo, measured with an Android phone on 28 Nov 2026: 6 Galileo satellites among the 29 the phone used at 14:07 (the screen of the fix itself showed 5 of 26; the page says why the two counts differ), reported position error 3.6 m | Where the person who checked a crossing stood | Observed (the phone's own fix). We do not check that a signal is genuine, and Galileo gives no road or damage data |
| European Commission, Joint Research Centre | Population grid GHS-POP R2023A, estimate for 2025 | The people of places with no population figure in OpenStreetMap | Modelled |

Our check of the flood data: for 19 Feb we measure 1.59, 0.52 and 4.86 km of flooded road by road type; the service's own map sheet gives 1.6, 0.5 and 4.6 km. Credit: Copernicus Emergency Management Service (© 2026 European Union), [EMSR868] Orestiada.

## 4. What is new, and for whom

**The innovation in two sentences.** A flood map shows where the water is; Last Hour turns it into what the cut roads cost per day, also in the places that stay dry. And it puts first the doubtful roads whose answer on the ground changes that cost, so that the first field check is sent where it matters.

- The cost that a flood map leaves out: what cut roads cost per day where it stays dry.
- "Check first": which unclear road changes the number when someone looks at it, so that a field check is sent where it matters.
- No hidden model: every euro is vehicles × people per car × extra hours × value of time, plus vehicles × extra kilometres × cost per kilometre, and can be recomputed with a calculator.
- Users of the same results: an institution (civil protection, a road agency, a municipality), a company (its own routes), later residents. Payment per job or by a yearly plan; no amount is set and nobody outside the team has been asked yet.

## 5. Limits and next steps

- Detour cost only: stopped business and supply-chain effects are not computed. Vehicles with no route are counted, not priced.
- Counted traffic exists on one road, from 2015 and 2016; so only Evros has euros, and they read "at most".
- Next: ask the road agencies for counted traffic; one what-if study with a municipality that writes its own closure list; a second mapped flood built from a recipe only; a field report on a road bridge.

## 6. The short fields of the form

- **Challenge:** Challenge 2, space-enabled crisis response and civil resilience. Location: Gabrovo, Bulgaria.
- **Team and roles** (the roles and the expertise as Nataliya Stefanova wrote them in her mail of 29 Nov, with the part each one built added; her mail says "floods and fireworks": the second word is left out until she says what was meant). University: UNWE. Team coordinator: Dimitar Mizinev (his word in chat, 29 Nov).
  - **Nataliya Stefanova, socioeconomic analysis and business development.** She connects the socioeconomic analysis with what institutions need and with practical adoption; experience in municipal administration, economic analysis and cross-border project management in the field of crises, especially floods.
  - **Dimitar Mizinev, application development.** The data, the scenarios and the page; experience in software development.
  - **Ivan Bardukov, application development.** The calculation (the engine), the look and the business calculator; expertise in software engineering.
  - **Simeon Andreev, business administration and the user's view.** Who the users are and what the practical value is; expertise in business analysis.
- **Other data:** OpenStreetMap (roads, bridges, places; © OpenStreetMap contributors, ODbL); traffic counts of Egnatia Odos SA on road 51 (2015 and 2016); the EU handbook on the external costs of transport (value of time, people per car); the Gabrovo - Shipka transport report (cost per kilometre); Eurostat regional accounts.
- **Libraries and tools:** Python 3 (the engine uses the standard library only); OSMnx, geopandas, shapely, pyproj, pyogrio, rasterio, numpy, pandas, scipy, networkx, pytest (the data work); requests and pillow (two data tools); Leaflet 1.9.4 (the map of the page; plain JavaScript, no framework, no server); Node.js (tests only). The full register with licences: `docs/stack.md`.
- **AI:** parts of the code and the text were produced with Claude Code and reviewed by the team.
- **Hardware:** an Android phone for the one measured position. Nothing else.
- **Repository:** `DMzinev/Last-Hour` on GitHub (MIT). **It stays private (Dimitar's decision, 29 Nov): leave the field of the form empty if the form allows it.** The code can be shown on the team's computer.
- **Video:** none.
- **Pitch deck:** `docs/presentation/Last-Hour-pitch.pdf` (the same deck as a PowerPoint file: `Last-Hour-pitch.pptx`). Five slides, for 3 minutes.
- **Space data and tools, the half page for the form:** `docs/presentation/stack-summary.md`.
