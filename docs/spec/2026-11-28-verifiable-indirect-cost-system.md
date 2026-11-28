# Can the indirect cost be computed at all? The original idea, today's evidence, and a system that can be verified

- Date: 28 Nov 2026, evening. Written at Ivan's request: "scan the documents from earlier, compare, see if it is
  even possible; the formula needs lots of data; we need a verifiable system with the business putting in its
  own data; diagrams as well".
- Status: research note with a proposal. The parts already decided are marked with their decision record.
- Sources marked **opened** were read; the others are search summaries with their link.

## 1. Short answer

**A formula alone cannot give the indirect cost of a flood. Ivan and the mentor are right.** Every term of the
original formula needs a number that nobody publishes: the trips between all places, the stock of each
business, its output per day. A proxy for those numbers is what the mentor called made up, and our own test of
a ready-made traffic model confirmed it.

**What can be done is a system that collects each number from the one who has it, and proves the rest from
space.** This is also how such losses are established in practice: official assessments collect them sector by
sector, and insurers compute them per business from that business's own accounts.

## 2. The original idea against what we now know

Original: `Documents/tehnichesko-reshenie.docx`, 11 Aug 2026 (**opened**).

| Part of the original idea | Data it needs | What today showed | What we do |
|---|---|---|---|
| Detour cost, `ΔL = Σ T_ij (GC'_ij − GC_ij)`: trips between every pair of zones | Trips between all places. The document itself says: "if there are no traffic data, use a proxy and label it" | The proxy fails. A gravity model had two counts for two unknowns; a published trained model was 2 to 7 times off on five of six roads | Only where traffic is counted on the cut road: vehicles × detour (decision 019) |
| "After the stock runs out, losses jump: stopped production" (section 2.5) | Stock and output of each business. The document says thresholds "are taken from data or marked as assumptions" | No open data set holds them, for any region | **The business enters them itself** (decision 021) |
| Access to hospitals, counted in people | Population, hospitals | Not tested | Dropped earlier (decision 009); people cut off are still counted |
| NACH, a score from the shape of the network | The network only | It measures connection, not money | Dropped earlier (decision 009) |
| Priority score with weights, divided by repair cost and time | Weights and repair costs | Not tested | Replaced by a ranking that needs no weights (decision 019) |
| Comparison of repair options; avoided loss | The above | - | Kept |
| Ranges; a label on every number; a source for every sum | - | - | Kept, and made a requirement with checks (section 3.8 of the specification) |
| "The result must be compared with a real past flood" | A real case | Evros 2026 has real flood maps and counted traffic | Kept |

The original document is honest about this. It calls the trips a weakness, asks for labels, and says a case for
validation was not found. What it could not know is that the proxy would not survive a test.

## 3. How indirect losses are established in practice

| Who | How | Source |
|---|---|---|
| Governments with the EU, the UN and the World Bank | Post-disaster needs assessments: a loss is a change in economic flows until recovery; sector teams collect existing figures and then validate them in the field by surveys and interviews; satellite images are used to cross-check | PDNA guidelines, volume A; the Pakistan 2022 assessment (search summaries): https://documents1.worldbank.org/curated/en/978841493102105778/pdf/114517-WP-PUBLIC-ADD-SERIES-pdna-guidelines-vol-a.pdf |
| Insurers, for one business | (standard turnover − actual turnover) × rate of gross profit + increased cost of working − savings, all from the business's own accounts | The London Business Interruption Association's guide and claims practice (search summaries): http://london-bia.org/lectures/LBIABIManual.pdf |
| Insurers, when the site is dry but cannot be reached | "Prevention of access" or "denial of access" cover. The business must show that access was prevented, by what, and for how long; insurers may answer that another route existed | Trade press and case commentary (search summaries): https://www.irmi.com/articles/expert-commentary/business-interruption-for-denial-of-access-to-insured-property |

Nobody computes these losses from a formula over open data. They are collected, with evidence.

## 4. The system

**One sentence:** the business brings its own figures, space data prove when and where the road was cut and
whether another route existed, and the app joins the two into a file that anyone can check.

### 4.1 Who provides what

```mermaid
flowchart LR
  subgraph Space and open data
    A[Copernicus flood maps: where the water was, on which dates]
    B[OpenStreetMap: roads and places]
    G[Galileo: where the person who checked the crossing stood]
  end
  subgraph Authorities
    C[Traffic counts on the road]
    R[Closure records]
  end
  subgraph The business
    D[Its own trips, its gross profit per day, its days of stock]
    E[The document behind each figure]
  end
  A --> F[Facts we establish: which roads were cut, on which days, and the detour]
  B --> F
  G --> F
  R --> F
  C --> P[Public figure: detour cost of all traffic on the road]
  F --> P
  D --> Q[The business's own figure]
  F --> Q
  E --> V[Evidence file for that business and that flood]
  Q --> V
  F --> V
```

### 4.2 What is computed for one business

```mermaid
flowchart TD
  T[Trips per day on its road] --> X[Extra cost of working = trips × extra hours × cost per vehicle-hour + trips × extra km × cost per km]
  DT[Our detour on the days with a road] --> X
  N[Days its place had no road] --> K[Days at risk = days with no road − days of stock, not below zero]
  S[Its days of stock] --> K
  K --> L[Gross profit at risk = days at risk × its gross profit per day]
  GP[Its gross profit per day, from its income statement] --> L
  X --> O[Two lines, never added on the same day]
  L --> O
```

This follows the insurers' worksheet. "Increased cost of working" is our detour cost of the business's own
trips. "Loss of gross profit" is its gross profit per day times the days at risk. We do not have its actual
turnover after the flood, so the second line is what is **at risk**, not a settled loss.

### 4.3 How far a figure has been verified

```mermaid
stateDiagram-v2
  [*] --> Declared: the business types the figure
  Declared --> Documented: it names the document and the page, and the file's checksum is recorded
  Documented --> Confirmed: a third party signs it off, for example an accountant, the municipality or an insurer
  Confirmed --> [*]
```

The app shows the level next to every figure and never shows a higher level than was reached.

### 4.4 From single businesses to the whole event

```mermaid
flowchart LR
  V1[Evidence file, business 1] --> M[The municipality or the insurer loads the files]
  V2[Evidence file, business 2] --> M
  V3[Evidence file, business n] --> M
  P[Public figure: detour cost on counted roads] --> M
  M --> T[Event ledger: one line per source, each with its level of verification; totals only over lines of the same kind]
```

The total indirect cost of a flood is then not estimated. It grows as businesses add their files, and it says
how many did.

## 5. What exists today, and what would be built

| Piece | Status |
|---|---|
| The facts from space: cut roads, days, detour | Specified (decision 019); the engine is the next task |
| The public figure on counted roads | Specified; one figure worked by hand (about 12,000 EUR a day for Soufli - Didymoteicho) |
| The calculator for one business | **Built and tested:** `ivan/calc/business.js`, nine tests pass |
| The level of verification next to each figure | Proposed here: requirement B5 |
| The evidence file a business can save | Proposed here: requirement B6 |
| The event ledger over several files | Proposed here: requirement B7, if time |

## 6. Why this fits a CASSINI project

- Copernicus is not decoration: its dated flood maps are the proof of when a road was under water.
- Galileo is not decoration: a position measured on the spot shows that the crossing was really checked.
- The business keeps its figures on its own computer; the page sends nothing.

## 7. Limits, said plainly

- We cannot check what a business types. The levels of section 4.3 say how far it was checked by others.
- "At risk" is not "lost": a business may catch up later, or lose more than its stock covers.
- Businesses that enter nothing are not in the ledger. The public figure covers only roads with a count.
- The practice in section 3 comes from search summaries; none of those sources was opened in full.
