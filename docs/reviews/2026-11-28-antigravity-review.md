# Independent Review of the Plan, Concept and Three Variants (Antigravity)

- Date: 28 Nov 2026
- Status: **proposal / independent external review, not yet approved by the team.**
- Review type: **INDEPENDENT** (separate AI model family: Gemini / Antigravity), requested by a team member to provide a second perspective alongside the plans and reviews developed with Claude.
- Scope & constraints: Documentation and concept refinement only (indirect flood costs, the three scenarios/modes/implementation variants, interface concept, and planning for 100% agent-coded execution). Throwaway experiment code in `experiments/` is intentionally excluded. No existing files were modified; nothing was pushed to GitHub; `handoff/` was not read.
- Files reviewed:
  - `CLAUDE.md`
  - `docs/decisions/001-new-code-only.md` through `010-interface-design-system.md`
  - `docs/plan/2026-11-27-approved-plan.md`
  - `docs/reviews/2026-11-27-plan-review-and-model-proposal.md`
  - `docs/reviews/2026-11-28-refinement-of-plan-review.md`
  - `docs/spec/2026-11-28-interface-concept.md`
  - `docs/spec/2026-11-28-technical-proposal-refined.md`
  - `docs/design/DESIGN.md` and `docs/design/canvas/*.dc.html`
  - `docs/stack.md`
  - `docs/log/2026-11-28-milestone.md`, `docs/log/2026-11-28-project-journal.md`, `docs/log/2026-11-28-session-log.md`
  - `context/cassini12-hackathon-facts.md` and `context/tehnichesko-reshenie.txt`

---

## 1. Executive Summary

**Core verdict:** The central idea — estimating indirect economic losses from flood-induced road closures, comparing recovery or operational options, and identifying which uncertain crossing to verify first in the field — is conceptually sound, well differentiated, and **highly feasible to build with coding agents** (roughly ~1,000 lines of clean code across three decoupled modules, `Assumed`).

The prior planning and the teammate's review (`2026-11-27-plan-review-and-model-proposal.md`) already made several strong, high-leverage improvements:

- Dropping the additive priority score `F` because closed road segments interact as substitutes or complements and their single-site benefits do not add up.
- Leading with a relative network travel-cost index (`+%`) and explicit uncertainty ranges rather than fragile point EUR estimates.
- Choosing a precomputed static web page over a live server.
- Enforcing strict epistemic labels (`Observed`, `Derived`, `Modelled`, `Assumed`, `to verify`) and avoiding AGPL/GPL traps (`cityseer`, `igraph`) in favour of permissive libraries (`networkx`, `scipy`, `momepy`).

At the same time, reading the full documentation set as an outsider reveals **five conceptual and structural gaps** — plus a critical **agent-execution risk** from having 10+ overlapping planning and decision files with zero application code yet written. Resolving these gaps before launching coding agents will prevent rework and keep the hackathon story cohesive.

---

## 2. Five Conceptual Gaps in the Current Documentation

### Gap 1: Narrative vs. Model ("Indirect Flood Costs" vs. "Detour Costs Only")

`context/tehnichesko-reshenie.txt` frames the problem vividly: a factory remains dry outside the flood zone yet stops production because its supply road is cut. In contrast, Decisions `008` and `009` scope the demo model strictly to **transport detour costs** (lost time, extra kilometres, and trips that cannot be made), with no production-stoppage modelling and no observed traffic counts (unless found within the 1-hour search per scenario).

- **Refinement:**
  1. **Name the scope accurately:** Frame the engine output as **"indirect losses from broken road connectivity"** and state explicitly that it represents a **conservative lower bound** on wider economic losses (prior to supply-chain or production stoppages).
  2. **Reframe the value proposition from "euro calculator" to "decision support under uncertainty":** Because uncalibrated gravity-model traffic makes absolute EUR levels sensitive to assumptions, lead with three metrics that remain stable and defensible:
     - **Relative network travel-cost shock (`+%`)** — scale-invariant with respect to the unknown total trip constant.
     - **Decision robustness** — *"Option A beats Option B in N% of draws"* plus the parameter switching value.
     - **Break-even intervention budget** — instead of inventing repair or temporary-bridge CAPEX, report avoided indirect cost per day (*"keeping this bypass open saves X–Y EUR/day, so any emergency measure below K × X EUR pays for itself within K days"*). This turns missing construction cost data into an analytical strength.
  3. **Modelling hygiene requirements for the specification:**
     - Always report **trips that cannot be made** as a physical count (`trips/day`) alongside the monetised EUR figure, and include the assumed time penalty per unmade trip (e.g., `3 h` in the worked example, `Assumed`) inside the Monte Carlo parameter distribution rather than fixing it as a deterministic constant.
     - Include **external transit portal nodes** at study-area boundaries (as noted in `plan-review` §6.1.6, e.g., EO51 cross-border/Alexandroupoli corridors in Evros, II-99 toward Burgas in Tsarevo, E85/Shipka in Gabrovo) so regional through-traffic is not artificially truncated.
     - Require time (`Δt`) and distance (`Δd`) deltas to be measured along the **same chosen path** (a single shortest-path search with predecessor reconstruction), never from two separate independent shortest-path searches (one on time, one on distance).

### Gap 2: Target User Dilution (`009-focus-and-interface.md` & `interface-concept.md`)

Decision `009` and `docs/spec/2026-11-28-interface-concept.md` broaden the target audience to *"state institutions (civil protection, road agencies, municipalities) and private companies (transport and logistics firms, insurers)"*.

- **Problem:** These user groups do not make the same decision:
  - A **road agency / municipality / civil protection duty officer** decides which corridors to verify, protect, or restore first for total network welfare.
  - A **logistics company** cannot order public bridge repairs; it needs route-level passability for its own fleet.
  - An **insurer** evaluates asset-specific business interruption, not system-wide commuter detours.
- **Refinement:** Keep **one primary decision-owner** (the infrastructure / crisis operator: road agency, municipality, civil protection) for the screen layout and option ranking. Position private companies (logistics, insurers) cleanly as **secondary consumers** of the exported open/closed corridor data and detour-cost layer (or a B2B roadmap tier).

### Gap 3: Disappearance of Galileo and "Check First" from the Post-009 Interface Concept

Per `context/cassini12-hackathon-facts.md`, Challenge 2 is *"space-enabled crisis response and civil resilience"* under the theme *"EU Space for Peace and Resilience"*, explaining EU space data/signals (**Copernicus + Galileo**) is mandatory, and ties are broken by **Relevance to the theme and challenge**.

Following Decision `009` (which appropriately removed hospital access from the demo), both **"Check first"** and the **Galileo field-confirmation loop** dropped out of `docs/spec/2026-11-28-interface-concept.md`. In `docs/design/canvas/Main.dc.html`, `checkFirst` is present in the JavaScript `data()` block (line 121) and returned by `renderVals()` (line 149), but is **never rendered in the HTML markup** (unlike `Briefing.dc.html` and `Options.dc.html`).

- **Refinement:** Keep hospital access out of the demo as decided in `009`, **but restore "Check first" + Galileo field confirmation as a core block on the main screen**. This forms the essential link between economics and EU space infrastructure:
  1. **Copernicus** flags flooded zones and uncertain crossings.
  2. The **economic model** ranks which uncertain crossing has the highest Value of Information (regret: *"if this crossing is actually open vs. closed, the best plan changes"*).
  3. A **Galileo-tagged field report** (carrying accuracy threshold validation and an interference/spoofing safeguard — simulated replay for past events, and a real phone GNSS fix on a Yantra bridge for Gabrovo, explicitly labelled) resolves that uncertainty and switches the displayed branch on screen.

### Gap 4: Water Depth (`<0.3 m` / `>=0.3 m`) vs. Bridges and Missing Depth Data

Decision `009` sets water depth as the passability rule (`<0.3 m` slow, `>=0.3 m` closed, `>=20 m` flooded length), while noting that Tsarevo has no depth data, Gabrovo's 100 m JRC raster has 94.5% of wet pixels at `>=0.3 m` (`Observed` in session log), and Evros's ~30 m `floodDepthA` raster is `Modelled`. In coarse or floodplain-interpolated rasters, raised highway bridges (`bridge=yes`) over a river appear deeply submerged even when the deck is dry.

- **Refinement — 4-tier evidence-first passability hierarchy:**
  1. **Field confirmation** (Galileo-tagged report or sourced official closure record) → `confirmed_open` or `confirmed_closed` (always overrides remote-sensing status).
  2. **Bridge or raised embankment** (`bridge=yes` intersecting water) or **modelled-only water** without observed water → `unclear` (automatically flagged as a *"Check first"* candidate).
  3. **Ordinary road with depth `>= 0.3 m`** (or flooded length `>= 20 m` where no depth layer exists) → `probable_closed`.
  4. **Ordinary road with depth `< 0.3 m`** (and flooded length `>= 20 m`) → `probable_slow` (reduced speed, `Assumed`, threshold from Pregnolato et al. 2017 `to verify`).

### Gap 5: Structural Mismatch Between "Three Modes" and the Single-Screen UI

`plan-review` (§6) and `refinement` (§5) propose *"one engine, three modes"* where only Tsarevo evaluates multi-step repair options, whereas Evros and Gabrovo do not. However, `interface-concept.md` and `Main.dc.html` dedicate roughly half of the screen to stacked bars and a multi-option comparison table. If Evros and Gabrovo lack options, half the interface becomes empty or agents must build and maintain divergent screen layouts per scenario.

- **Refinement:** Unify all three scenarios under a single **"Action Options"** schema representing the three phases of the disaster management cycle (detailed in Section 3.1).

---

## 3. Refining the Three Variants

The project documentation refers to "three variants" across three distinct layers: the three scenarios, the three technical implementation variants, and the three UI screen sketches.

### 3.1 Three Scenarios — Unified as "1 Engine, 1 UI, 3 Disaster-Cycle Phases"

Rather than giving only Tsarevo action options, define **2–3 realistic, non-invented action options** for every scenario so the same engine contract and the same UI work uniformly across all three:

| Scenario | Disaster Phase & Network Topology | Role in Demo | Action Options Compared (No Invented Repair Schedules in Evros) | Key Data Fix Needed |
|---|---|---|---|---|
| **1. Evros 2026** *(Real, CEMS 4 dates: 19, 24, 26, 27 Feb)* | **Active Flood Response** — *Parallel substitutes* (two southern routes carry ~90% of detour cost together) | Lead proof on real satellite time series | **(A)** Wait for natural drainage (observed 19→24→26→27 Feb timeline); **(B)** Keep/pump the short bypass street passable; **(C)** Field-verify & open EO51 bridge if passable | Apply `bridge=yes` → `unclear` rule on EO51 so 30 m modelled depth does not force a false closure |
| **2. Tsarevo 2023** *(Real, no CEMS delineation)* | **Post-Flood Recovery** — *Serial coastal corridor / tree* (repair order matters critically) | Lead proof of repair sequencing & why satellite alone is insufficient | **(A)** Optimal order + **1 temporary bridge** (resource-constrained); **(B)** Optimal permanent-only order; **(C)** Naive order (nearest-first or single-site-benefit) | Cancel the 2 h own Sentinel-1 spike (`GFM` on 9 Sep 2023 is already `Observed` empty — keep as finding); gather 4–6 sourced real closures (RIA, municipality, media) |
| **3. Gabrovo, hypothetical** *(Modelled JRC 100-yr + real measured Galileo fix)* | **Preparedness / "What If"** — *Host-city vulnerability* | Local story + real measured Galileo signal | **(A)** Baseline 100-year shock (no pre-positioning); **(B)** Pre-position bypass / protect chokepoint #1; **(C)** Protect chokepoint #2 | Replace sparse OSM population tags (21/211 places) with **GHS-POP** (100 m, Copernicus/JRC, licence `to verify`) |

**Why resource constraints matter here:** If temporary bypasses are modelled with zero direct cost and unlimited deployment, "temporary first" trivially wins every comparison. Constraining resources explicitly (e.g., **1 repair crew, at most 1 temporary bridge**) and framing the financial output as a **daily break-even budget** turns the comparison into a genuine operational trade-off.

### 3.2 Three Technical Implementation Variants (`tehnichesko-reshenie.txt` §3.3 vs. Static Page)

- **Variant 1 (Jupyter Notebook + Folium):** Fast to prototype, but looks unfinished to a jury and does not meet Decision `009`'s requirement for an interface simple enough for non-technical professional users.
- **Variant 2 (Interactive Python app, e.g., Streamlit):** Higher risk of UI latency, layout constraints against the *Signpost* design system, or live-demo glitches.
- **Variant 3 (Backend API + Web Frontend):** Unnecessary operational complexity (CORS, server state, process management) for a hackathon weekend.
- **Recommended — "Variant 2.5" (Offline Python Engine → Precomputed JSON/GeoJSON → Static HTML/CSS/JS):**
  - Eliminates live server failures at the venue (100% offline-capable).
  - Gives 0 ms switching across scenarios, Evros dates, action options, and precomputed *"Check first"* Galileo open/closed branches.
  - Ideal for parallel agent coding: the Python engine agent and the Frontend agent communicate strictly through one frozen JSON schema.

### 3.3 Three UI Screen Variants (`docs/design/canvas/` & Decision `010` — Signpost)

The *Signpost* design system (`docs/design/DESIGN.md`) is strong: it avoids generic dashboard clutter, links visually to European direction signs and EU space colours, and handles Latin, Greek, and Cyrillic scripts via Sofia Sans (with fallback stack). However, three concrete clarifications are needed before agents build it:

1. **Build only one interactive screen (`Main`):** Enhance `Main` with the scenario selector, the Evros date slider, and the *"Check first"* + Galileo branch-switching block.
2. **Deliver `Briefing` purely via `@media print` CSS on `Main`:** Triggered by a *"Print brief"* button (`window.print()`). Do not maintain a second HTML/JS template.
3. **Drop `Options` as a separate screen.**
4. **Resolve the map rendering ambiguity now:** `Main.dc.html` uses a 3-node schematic SVG, while `DESIGN.md` says *"schematic or real map"*. A raw SVG of thousands of real road edges will become unreadable. Specify **Leaflet (or MapLibre) styled in Signpost's `#1B4FA8` / `#FFFFFF` / `#FFD500` palette** rendering a **filtered GeoJSON** (major road classes `motorway/trunk/primary/secondary/tertiary` plus affected and detour segments only), supporting zoom/pan, line patterns (`solid`, `long dash`, `short dash`, `dot`), width by importance class, and hover metadata (`status`, `depth class`, `source`, `label`).

---

## 4. Structuring the Plan for 100% Agent-Coded Execution

When coding is performed entirely by agents, failure rarely comes from syntax — it comes from **contradictory context** and **missing executable verification**.

### 4.1 Replace Layered Override Documents with One Canonical `docs/SPEC.md`

Currently, `approved-plan.md` (rev 3), `003`, `008`, `009`, `010`, `plan-review`, `refinement`, `technical-proposal-refined` (which still contains hospital flags and `F` in its JSON schema), and `interface-concept` partially override one another. Launching coding agents into this folder without consolidation risks mixing superseded requirements (e.g., hospital access or Priority `F`) into the code.

- **Recommendation:** Instead of writing a long narrative *Plan Revision 4* with back-references, freeze **one concise, self-contained coding contract (`docs/SPEC.md`, ~100–150 lines)** plus a **frozen `results/<scenario>.json` schema** (mandating `label` and `source` fields per metric, and precomputed open/closed branches for *"Check first"* crossings). Instruct every coding agent to treat `docs/SPEC.md` as the single source of truth for code.

### 4.2 Lighter Process Ceremony, Stronger Automated Gates

- **Keep `/hk-*` governance at three high-leverage checkpoints:** (1) team approval of `docs/SPEC.md`, (2) scheduled milestone reports, and (3) pre-push / pre-submission audits (`/hk-repo-check`, `/hk-licenses`, `/hk-stack-summary`, `/hk-presentation`). Avoid heavy manual approval pauses between micro-steps during active agent coding.
- **Enforce quality with automated executable checks (`pytest` + browser check):**
  1. **Golden worked-example test:** The `Town A / B / C` example from `technical-proposal-refined.md` §6 (`30,360 / 68,220 / 110,460 EUR`, decomposed into the three cost types: lost time, extra km, trips that cannot be made).
  2. **Graph & economic invariant tests:**
     - *Monotonicity:* closing an additional road edge never decreases daily detour cost.
     - *Conservation:* `lost_time_eur + extra_km_eur + unmade_trips_eur == total_eur`.
     - *Single-path consistency:* `Δt` and `Δd` are summed along the identical chosen route.
     - *Optimality:* no hand-crafted heuristic option beats the exact DP optimum (bounded to `K <= 6` key sites and constrained temporary actions so state evaluation stays fast).
  3. **Real browser visual check** on all three scenarios (not just a static linter on the toy example), verifying `Sofia Sans` fallback, map legibility, and print view.

### 4.3 Three Decoupled Parallel Agent Tracks

1. **Track 1 — Data (`src/build_data.py`):** Produces standardized `data/<scenario>/` folders (CEMS 4 dates + depth, JRC depth, **GHS-POP**, border transit portal nodes, `bridge=yes` tags, and human-sourced Tsarevo closures). Reuse already cached/downloaded raw data in the local environment rather than re-querying Overpass.
2. **Track 2 — Engine (`src/engine.py` + `tests/`):** Reads `data/<scenario>/`, runs offline calculations + paired Monte Carlo + DP search + regret branches, passes all `pytest` invariants, and exports `results/<scenario>.json`, filtered GeoJSON, and GPX.
3. **Track 3 — Static Web UI (`web/`):** Built **immediately in parallel** against a mock JSON matching the frozen schema (starting from the worked example), implementing Signpost styling, Leaflet map, cost-type charts/table, *"Check first"* + Galileo toggle, CSV export, and `@media print` brief.

---

## 5. Comparison Against Decisions 008–010 and the Teammate's Plan

| Topic | Decisions `008`–`010` | Teammate's Plan (`plan-review`) | This Review's Position | Suggested Action |
|---|---|---|---|---|
| **Headline metric & cost breakdown** | `008` / `009`: EUR range leads; 3 cost types (`time`, `km`, `cannot`) | Relative `%` rise leads; EUR range third; paired comparison | Lead with relative `%`, decision win-rate (`N%`), and **break-even budget**; show physical unmade trips (`trips/day`) and include penalty in MC | **Refine** |
| **F, NACH, Hospital access** | `009`: No hospitals in demo; `F` dropped; NACH only if time | Drop `F` and NACH; hospital access first (predates `009`) | Keep `009` (no hospitals, `F` dropped, NACH only if time) to protect schedule | **Keep** |
| **Target user** | `009`: State institutions & private companies | Duty officer (civil protection / road agency) | One primary decision-owner (infrastructure / crisis operator); private sector as secondary data consumer | **Refine** |
| **Water depth & bridges** | `009`: `<0.3 m` slow, `>=0.3 m` closed, `>=20 m` length | Depth-speed curve (Pregnolato 2017); bridges `unclear` | 4-tier evidence hierarchy: field confirmation > `bridge=yes`/modelled-only (`unclear`) > depth `>=0.3 m` > depth `<0.3 m` | **Refine** |
| **Three scenarios / modes** | `003` (full loop) vs `009` (adopts teammate's base plan) | One engine, three modes (only Tsarevo compares options) | **1 engine, 1 UI, 3 disaster-cycle phases** — define operational/recovery/preparedness options in all 3; cancel Tsarevo S1 2 h spike | **Propose change** |
| **Galileo & "Check first" in UI** | Dropped from `interface-concept.md` after `009` | Core feature: regret per crew minute + measured Galileo fix | **Restore** *"Check first"* + Galileo confirmation toggle onto `Main` (`Screen A`) for Challenge 2 alignment | **Propose change** |
| **Delivery architecture** | `interface-concept.md`: Static page over `results/<scenario>.json` | Static page over precomputed results | **Variant 2.5** (offline Python → JSON/GeoJSON → static HTML/JS) beats Notebook, Streamlit, and Live API for agent coding | **Keep** |
| **Signpost & 3 UI screens** | `010` (proposed): Signpost, 3 canvas sketches | One screen, offline HTML, print brief | Build **`Main` only**; render **`Briefing`** via `@media print`; drop `Options`; use **Signpost-styled Leaflet** on filtered GeoJSON | **Refine** |
| **Execution plan format** | `CLAUDE.md`: Plan rev 4 + step-by-step `/hk-*` gates | Leaner plan for 2 developers | Consolidate into **one `docs/SPEC.md` + frozen JSON schema** + `pytest` invariants; reserve `/hk-*` for key gates | **Propose change** |

---

## 6. Six Team Decisions Needed Before Locking `docs/SPEC.md`

1. **Primary user:** Confirm one primary decision-owner (road agency / municipality / civil protection duty officer), keeping logistics and insurers as secondary consumers?
2. **Unified three phases + Tsarevo spike:** Confirm unified *"Action Options"* across Evros (active response), Tsarevo (recovery sequencing, 1 crew / max 1 temporary bridge), and Gabrovo (preparedness), and formally cancel the 2-hour Tsarevo Sentinel-1 attempt?
3. **Restore Galileo & "Check first" + bridge rule:** Restore *"Check first"* + Galileo branch toggle on `Main`, and adopt the 4-tier evidence hierarchy (`bridge=yes` over water → `unclear`)?
4. **Economic & data hygiene:** Adopt break-even budget framing, **GHS-POP** for population (replacing sparse OSM tags), external transit portal nodes, physical unmade-trip counts with MC uncertainty, and single-path `Δt`/`Δd` calculation?
5. **UI & Map implementation:** Confirm Variant 2.5 (offline engine → static HTML/JS), single screen `Main` + `@media print` for `Briefing`, and **Leaflet styled in Signpost** over filtered GeoJSON?
6. **Agent coding contract:** Replace a narrative Plan Revision 4 with one canonical `docs/SPEC.md` + frozen JSON schema + automated `pytest` invariants as the contract for coding agents?
