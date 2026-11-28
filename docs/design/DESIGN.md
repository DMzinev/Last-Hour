# Design system: Signpost (The Next Hour)

- Date: 28 Nov 2026, night
- Status: the look was confirmed by one team member (decisions 010 and 014, point 2). **Updated on 28 Nov 2026
  (task T5d) to `docs/SPEC.md` version 4: one screen and a print view, and a component for every screen
  requirement.** The look itself did not change. Nobody has yet reviewed how the screens render.
  **Decision 019 (28 Nov 2026) changes two things that this file and the sketches still show the old way: the
  cost has two parts in euros (lost time, extra kilometres) with the vehicles that have no route as a count,
  and there are four labels again. Decision 020 adds a line for places cut off: the people, and the output
  exposed as an upper bound, never added to the cost. Decision 021 adds the business calculator: a small form and its result lines.**
- Follows: decision 009 and `docs/spec/2026-11-28-interface-concept.md` (the map for the picture, charts and
  tables for the numbers, by cost type; no hospital access in the demo).
- Sketches: `docs/design/canvas-v2/` holds the source of the two current artboards; `docs/design/canvas/` holds
  the four earlier ones (history). They are
  sketches for choosing the look, **not application code**, and they do not run outside the canvas.

## 1. Overview

The app is about roads that a flood has cut. The screen therefore borrows from road signs: **one blue field
with a white inset border carries the map**, and everything else is plain text on white. The sign is the only
loud thing on the page.

Why this fits the hackathon and the idea:

- **Roads and detours** are the subject, and a road sign is the form people already read at a glance.
- **Blue and yellow** are the colours of European direction signs. They also sit close to the colours of the
  EU, which suits an EU space hackathon. The EU emblem and the Copernicus, Galileo and EUSPA marks are **not**
  imitated; they are added only where the contest rules ask for them.
- **Three scripts.** The scenarios are in Greece and Bulgaria, so one type family covers Latin, Greek and
  Cyrillic. On the map a place can carry its local name in yellow and its Latin name in white, as on Greek
  road signs.
- **Honest labels.** Every number says where it comes from (Observed, Derived, Modelled, Fitted, Assumed).

## 2. Colours

| Token | Value | Use |
|---|---|---|
| `--ground` | `#FFFFFF` | The page |
| `--ink` | `#10264D` | All text, the main button |
| `--muted` | `#4C5B78` | Secondary text, column heads |
| `--rule` | `#D9DFEA` | The line between table rows |
| `--sign` | `#1B4FA8` | The map field; once per screen |
| `--sign-yellow` | `#FFD500` | Affected roads and local-script names, on the blue field only |
| `--water` | `#9DC3F2` | The flood hatch on the map: sparse for water under 0.3 m, dense for 0.3 m or deeper |
| `--c-cannot` | `#D9730D` | Chart: trips that cannot be made |
| `--c-time` | `#2F6FD0` | Chart: lost time |
| `--c-km` | `#2A9D8F` | Chart: extra kilometres |

**Rules:**

- Blue is a field, not an accent: it appears once, as the map.
- Yellow never sits on white (it fails contrast there). Yellow is a line on the blue field, or one panel inside
  it with ink text: the "check first" panel.
- The three chart colours keep this order and never change with the data. They passed a palette check for
  colour-blind separation and contrast (run again on 28 Nov 2026 for task T5d: all checks pass; blue and teal
  are close for one rare kind of colour blindness, so the 2 px gap and the table stay).
- Text is always ink or muted, never the colour of a bar.

## 3. Typography

- **Family:** Sofia Sans (Latin, Greek, Cyrillic), weights 400, 500 and 600. Fallback: `"DIN Next",
  "Helvetica Neue", Arial, sans-serif`.
- **Hierarchy by size, not by weight:** 58 (the lead number), 44 (page heading), 22 (section heading), 17
  (body), 15 (notes), 14 (legends).
- **Numbers:** tabular figures; one format everywhere (`18,000 EUR`, `+452%`, `9 days`).
- **Labels:** sentence case, one step smaller than the text they label. No capitals with letter spacing, no
  small label above a heading.

## 4. Layout

- One screen, left aligned, in a container of at most 1240 px.
- **The map shows the picture, charts and tables show the numbers.** No numbers on the map; no map in a table.
- **One number leads** (the detour cost per day). The two other headline numbers (the rise of total travel
  cost in the area, and the trips a day that cannot be made) are sentences in smaller type, not a row of big
  numbers.
- **Left: the road. Right: the money.** The sign carries the map, the scenario plate and the "check first"
  panel. The right column carries the cost, or, in the "For residents" view, the answer for one place.
- Groups are separated by space, not by boxes. Spacing steps: 4, 8, 12, 16, 24, 32, 40.
- At phone width the columns stack and the table scrolls sideways inside its own box.

## 5. Elevation and depth

None. No shadows, no gradients, no glass. The only surface that differs from the page is the blue map field.

## 6. Shapes

- Map field: 16 px corners, with a 3 px white line 13 px inside the edge (the border of a road sign).
- Buttons: 6 px corners. Bar segments: 3-4 px corners, 2 px apart.
- No pills, no cards, no coloured stripe on the edge of a block.

## 7. Components

The class names are where the stylesheet (`ivan/design/`) and the views (`dimitar/web/`) meet.

| Component | Class | What it is | Serves |
|---|---|---|---|
| **Map field** | `.sign`, `.sign__credit` | The blue sign with the map. Roads are white; affected sections are yellow. The credit line names the sources of the map | S3, X7 |
| **Scenario plate** | `.plate` | A white plate with a 2 px ink border, on the sign: "Real event", "Hypothetical scenario", or the worked example's own line. Always visible | S6 |
| **Road states** | `.road--open`, `--slow`, `--closed`, `--unclear`; width `.road--low`, `--medium`, `--high` | Open: solid white. Slow: long yellow dashes. Closed: short yellow dashes. Unclear: yellow dots. Confirmed open and confirmed closed look like open and closed, with the report ring | S3 |
| **Report ring** | `.report-ring` | A ring on a section where a field report was made | S3, S5, X7 |
| **Water** | `.water--shallow`, `.water--deep` | Sparse hatch under 0.3 m, dense hatch for 0.3 m or deeper. A pattern, so it also reads in black and white | S3 |
| **Map legend** | `.legend` | A line sample and plain words for each state | S3 |
| **Check first panel** | `.check`, `.check__btn`, `.facts` | The one yellow panel, inside the sign: the crossing, its status in words, why it matters, three buttons (confirmed open, confirmed closed, no report), and the facts of the report: kind, position and accuracy, satellite systems and the number of Galileo satellites, verdict. Before a report: "None yet" and what we lose if we guess wrong | S5, O4, O5, X7 |
| **Switch** | `.switch` | Text buttons; the current one has a 3 px ink underline. Used for the scenario and for the reader ("For decisions", "For residents") | S6, S10 |
| **Date slider** | `.date` | The browser's own slider with its label. Where a scenario has one date it is switched off and says so | S6 |
| **Lead number** | `.lead`, `.lead__note`, `.headline-line` | The detour cost per day; one sentence for the state, the range and "one part of the indirect loss"; then two sentences for the other headline numbers | C6, H2 |
| **Option row** | `.option`, `.bar`, `.bar__seg--cannot`, `--time`, `--km`, `.range` | A text button with the option's name (the chosen one is underlined), the total, a stacked bar by cost type, and the range mark: a 2 px line from low to high with a dot at most likely. The mark is drawn only when a range exists | O1, S4, C5 |
| **Option sentences** | `.sentence` | "Option A is cheaper than option B in N % of the repeats" and "pays for itself in K days". "Not computed" when the engine gives none | O3, O6 |
| **Cost table** | `.cost-table`, `.num` | Rows: the three cost types and the total. Columns: per day now, then each option. Each number can be pointed at or reached with the tab key | S4 |
| **Source line** | `.source-line` | One line under the table with the label and the source of the number under the pointer or the focus | S7 |
| **Source list** | `.labels` | Two columns: the five labels and what each covers | H1 |
| **Buttons** | `.btn`, `.btn--line` | Main: ink background, white text. Second: ink outline. Each names its action: "Export the table (CSV)", "Print this brief", "Export the closed roads" | S9, S11 |
| **Residents view** | `.residents`, `.place-answer`, `.place-row` | No euros. The answer for the chosen place in one line ("Village B to Town A: no route"), then one row per place: name and "No route", "+20 minutes" or "No delay" | S10 |
| **Finding** | `.finding` | The result in one sentence, under both columns | S8 |
| **Print view** | `.print` | One A4 page: the map as ink lines on white inside the sign's outline, the same three headline numbers, "check first", the table (no chart), the labels, the credits | S9, S12 |

**The page computes nothing.** Every screen is a template over one results file from the engine
(`ivan/results/<scenario>.json`, `docs/SPEC.md`, section 4.4): totals, ranks, labels and both results of
"check first" come from the data, and the page only formats numbers and scales the bars. Missing values are
shown as "Not computed" or "unknown".

## 8. Do and do not

| Do | Do not |
|---|---|
| Say the finding in one sentence | Add a small label above every heading |
| Let one number lead | Put a row of equal big numbers |
| Separate groups with space | Chop the page into identical rounded cards |
| Name the action on the button | End a button with an arrow |
| Use one fact per line | Chain facts with a middle dot |
| Keep the three chart colours fixed | Colour text with the colour of its bar |
| Show the source of every number | Add badges or dots that reflect no real state |

## 9. The screen, the print view and the specimen

| File in `docs/design/canvas-v2/` | What it shows |
|---|---|
| `Main.dc.html` | The one screen. The switch "For decisions / For residents" changes the right column; the three buttons of "check first" switch between the two prepared results |
| `Briefing.dc.html` | The print view, one A4 page |

Both show the team's worked example (`docs/spec/2026-11-28-technical-proposal-refined.md`, section 6):
**illustrative numbers, all assumed.** Two values are derived here from that example: the rise of travel cost
with both crossings closed (+452 %: 18,000 EUR on a baseline of 3,980 EUR per day) and with X2 open (+60 %:
2,370 EUR on the same baseline). The example defines no options for the state "X2 open", so they read "Not
computed". The fields of the field report are placeholders: the real values come from task T6d.

The specimen is task T5c: `ivan/design/specimen.html`, every component of section 7 with its class name. The
earlier artboards in `docs/design/canvas/` (three screens and a specimen) are history: the "options first"
screen is not in the specification.

## 10. Checks and limits

- The three chart colours passed the palette check again on 28 Nov 2026 (lightness, colour-blind separation,
  contrast on white).
- **Not checked:** how the two artboards actually render; the ten-second test with a person outside the team
  (requirement S8); the real scenarios (Evros, Tsarevo, Gabrovo) have not been drawn.
- **Not drawn, because the worked example has no value for it:** the range mark on an option, and the two
  option sentences with real numbers.
- The sketches load Sofia Sans from the internet. The app does not: the typeface is stored in `ivan/design/`.
- An earlier sketch built around a hospital sign was dropped, because decision 009 takes hospital access out
  of the demo.

## 11. Credits and references

Reference only: nothing was installed or copied, and no mark or brand of these sources is used.

| What we took | From | Status |
|---|---|---|
| A row is a name and its status in plain words ("check first", the place rows) | GOV.UK Design System, task list component | Opened 28 Nov 2026. Content under the Open Government Licence v3.0 |
| Key and value in two columns (the report facts, the five labels) | GOV.UK Design System, summary list component | Opened 28 Nov 2026 |
| A stacked bar for a whole with few parts; a line with a dot for a low-to-high range | Financial Times, Visual Vocabulary | Opened 28 Nov 2026. © The Financial Times, all rights reserved: read only |
| The form of the credit line on the map | Copernicus Emergency Management Service, citation guidelines | Opened 28 Nov 2026 |
| The plate on the sign and the yellow panel for a temporary instruction | European direction signs | From general knowledge; no source was opened |
| The rules against a generic machine-made look | The open skills `heydamir/unslop` (CC BY 4.0), `Nutlope/hallmark` (MIT), `felipebasurto/unslop-ui` (MIT) | Read earlier by the team's assistant |

Parts of this document and of the sketches were produced with an AI assistant and are for the team to review.
