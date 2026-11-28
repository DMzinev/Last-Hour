# Design system: Signpost (The Next Hour)

- Date: 28 Nov 2026, night
- Status: **proposal, not approved by the team** (decision 010). Nobody has yet reviewed how the screens render.
- Follows: decision 009 and `docs/spec/2026-11-28-interface-concept.md` (the map for the picture, charts and
  tables for the numbers, by cost type; no hospital access in the demo).
- Sketches: `docs/design/canvas/` holds the source of four artboards drawn on a design canvas. They are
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
- **Honest labels.** Every number says where it comes from (Observed, Derived, Modelled, Assumed).

## 2. Colours

| Token | Value | Use |
|---|---|---|
| `--ground` | `#FFFFFF` | The page |
| `--ink` | `#10264D` | All text, the main button |
| `--muted` | `#4C5B78` | Secondary text, column heads |
| `--rule` | `#D9DFEA` | The line between table rows |
| `--sign` | `#1B4FA8` | The map field; once per screen |
| `--sign-yellow` | `#FFD500` | Affected roads and local-script names, on the blue field only |
| `--water` | `#9DC3F2` | The flood hatch on the map |
| `--c-cannot` | `#D9730D` | Chart: trips that cannot be made |
| `--c-time` | `#2F6FD0` | Chart: lost time |
| `--c-km` | `#2A9D8F` | Chart: extra kilometres |

**Rules:**

- Blue is a field, not an accent: it appears once, as the map.
- Yellow never sits on white (it fails contrast there).
- The three chart colours keep this order and never change with the data. They passed a palette check for
  colour-blind separation and contrast (run on 28 Nov 2026).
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
- **One number leads** (the indirect cost per day). The second headline number (the rise of travel cost in
  the network) is smaller.
- Groups are separated by space, not by boxes. Spacing steps: 4, 8, 12, 16, 24, 32, 40.
- At phone width the columns stack and the table scrolls sideways inside its own box.

## 5. Elevation and depth

None. No shadows, no gradients, no glass. The only surface that differs from the page is the blue map field.

## 6. Shapes

- Map field: 16 px corners, with a 3 px white line 13 px inside the edge (the border of a road sign).
- Buttons: 6 px corners. Bar segments: 3-4 px corners, 2 px apart.
- No pills, no cards, no coloured stripe on the edge of a block.

## 7. Components

| Component | What it is |
|---|---|
| **Map field** | The blue sign with the schematic or real map. Roads are white; affected sections are yellow |
| **Road states** | Open: solid white. Slow (water below 0.3 m): long yellow dashes. Closed (0.3 m or more): short yellow dashes. Unclear: yellow dots. Line width shows the importance class: low, medium, high |
| **Lead number** | The indirect cost per day, with one sentence under it for the state and the range |
| **Option row** | A text button with the option's name (the chosen one is underlined), the total, and a stacked bar by cost type |
| **Cost table** | Rows: the three cost types and the total. Columns: per day now, then each option |
| **Source list** | Two columns: the label (Observed, Derived, Modelled, Assumed) and what it covers |
| **Main button** | Ink background, white text. It names its action: "Export the table (CSV)", "Print this brief" |
| **Switch** | Text buttons; the current one has a 3 px ink underline |

**The page computes nothing.** Every screen is a template over one results file from the engine
(`results/<scenario>.json`, interface concept, section 5): totals, ranks and labels come from the data, and
the page only formats numbers and scales the bars. Missing values are shown as "not computed" or "unknown".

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

## 9. The three screens and the specimen

| File in `docs/design/canvas/` | Screen |
|---|---|
| `Main.dc.html` | A. Map and numbers: the layout of the interface concept |
| `Briefing.dc.html` | B. Brief for printing: one column, no map |
| `Options.dc.html` | C. Options first: the chart leads, the map is small |
| `System.dc.html` | The specimen of this design system |

All three screens show the team's worked example (`docs/spec/2026-11-28-technical-proposal-refined.md`,
section 6): **illustrative numbers, all assumed.** The rise of travel cost (+452%) is derived here from that
example: 18,000 EUR on a baseline of 3,980 EUR per day.

## 10. Checks and limits

- A static design linter found no issues in the four files (28 Nov 2026).
- **Not checked:** how the screens actually render; whether Sofia Sans loads in the venue's network; the real
  scenarios (Evros, Tsarevo, Gabrovo) have not been drawn.
- An earlier sketch built around a hospital sign was dropped, because decision 009 takes hospital access out
  of the demo.

## 11. Credits

The rules against a generic machine-made look were drawn from these open skills, read as reference only and
not installed or copied: `heydamir/unslop` (CC BY 4.0), `Nutlope/hallmark` (MIT), `felipebasurto/unslop-ui`
(MIT). Parts of this document and of the sketches were produced with an AI assistant and are for the team
to review.
