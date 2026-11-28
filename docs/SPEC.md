# Specification: what the app must do

- Version 1, 28 Nov 2026, 11:20 EET. **Living document.**
- Managed by the AI assistant of the team's working folder, at a team member's request (decision 012).
- Built from plan revision 4 (approved, decision 011) and from a team member's answers in chat on 28 Nov 2026 (decisions 012 and 013). It adds no new scope.
- The teammate has not yet seen this file.
- Written in plain words. Where a short technical name is needed in the code, it is explained in section 2.

## 0. How we work with this file

1. **This file says what the app must do.** Each requirement has a number and a check.
2. **`docs/TASKS.md` says who does what now.** Each task names the requirements it serves.
3. **Code is written only for a task.** A task is done only when its check passes.
4. **A new idea during work goes to the "Later" list** in `docs/TASKS.md`. It does not go into the code.
5. **To change a requirement:** change it here first and add a line to the change log (section 7). If the change touches a recorded decision, write the decision record first.
6. **Something has no answer:** it becomes a numbered question in section 6. The manager asks the team. Nobody guesses.
7. **Plan revision 4** stays as the approved baseline and keeps the timeline. Later changes are made here, not in the plan.

## 1. The idea, so that we do not lose it

- A flood closes roads. People and goods must then drive longer routes, or cannot travel at all. This costs money every day, also in places that stay dry. We call it the **indirect cost**.
- The app shows this cost per day for one flood, as a range and split into three parts. It compares a few actions and says **which uncertain crossing to check first** in the field.
- **Satellite flood maps** from the European Union's Copernicus programme say where the water is. A position from **Galileo**, the European Union's satellite navigation system, shows where the field check was made.
- **The main user** is the person who decides which road to check or restore first: civil protection, the road agency, a municipality. Companies (carriers, insurers) use the exported data (decision 013).
- **Three cases:** Evros 2026 (a real flood in Greece, with satellite maps) leads the demo. Tsarevo 2023 (a real flood in Bulgaria) shows the order of repairs. Gabrovo (a flood that has not happened, computed) closes with the local story.

## 2. Words we use

| Word | Meaning |
|---|---|
| Indirect cost | The cost of longer routes and of trips that cannot be made. It is one part of all indirect losses: lost working time and stopped business are not counted |
| Section | A stretch of one road that is opened or closed as a whole |
| Status of a section | `open`, `slow`, `closed`, `unclear`, `confirmed_open`, `confirmed_closed` |
| Scenario | One case with its data: Evros 2026, Tsarevo 2023 or Gabrovo (hypothetical) |
| State | Which sections are closed or slow on one day |
| Option | A set of actions that is compared with other sets, for example "repair bridge 1 first" |
| Trip estimate | We have no traffic counts. We estimate the trips between two places from their population and the distance between them: bigger and closer places exchange more trips. Transport studies call this a gravity model |
| Value of time | How many euros one hour of travel is worth. Assumed |
| Range: low / most likely / high | We repeat the calculation 1,000 times with different assumed values. "Low" is the result that only 1 in 10 repeats falls below. "High" is the one that only 1 in 10 exceeds. In the results file they are named `p10`, `p50` and `p90` |
| Labels | Every number says how we know it. **Observed:** seen or measured. **Derived:** computed from observed data. **Modelled:** produced by someone's computer model. **Assumed:** our own assumption |
| Copernicus emergency maps | A European Union service that maps a flood from satellite images when authorities ask for it. Our Evros maps come from it |
| European flood hazard map | A map by the European Commission's research centre that shows a river flood expected once in 100 years. It is computed, not seen. Our Gabrovo flood comes from it |
| OpenStreetMap | The open world map. Our roads, bridges and place names come from it |
| European population grid | A map by the same research centre that gives the number of people in each 100 m square |
| Results file | One file per scenario that the calculation writes and the page reads: `results/<scenario>.json` |
| Field report | A message from a person at a crossing: open or closed, with the position |

## 3. Requirements

Priority: **Must** (no demo without it), **Should**, **If time**. "Source" names the plan section or the decision.

### 3.1 Data

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| D1 | Treat a scenario as a folder of data. No code is written for one scenario only | The same code runs on all scenario folders | Must | Plan 5 |
| D2 | Take roads, bridges and place names from OpenStreetMap and cut the roads into sections | Sections and bridges are drawn on a map and looked at by a person | Must | Plan 2 |
| D3 | Evros 2026: use the Copernicus emergency maps of 19, 24, 26 and 27 Feb 2026. The water seen by the satellite is Observed; the water depth is Modelled | For 19 Feb our flooded kilometres by road type are compared with the service's own figures (1.6 / 4.6 / 0.5 km) and the difference is written down | Must for 19 and 24 Feb; Should for the rest | Plan 3 |
| D4 | Tsarevo 2023: use a list of real closures, each with its source. There is no flood map | At least 3 closures with a source | Should | Plan 3 |
| D5 | Gabrovo: use the European flood hazard map (Modelled) | "Hypothetical scenario" is shown on every view | Should | Plan 3 |
| D6 | Take the number of people from the European population grid. If that fails, from OpenStreetMap | The total is compared with a known figure for the area | Must | Decision 011, point E |

### 3.2 Which roads are passable

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| P1 | Decide the status of a section in this order: (1) a field report or a closure record decides; (2) a bridge over the water is `unclear`, and so is water that only the model shows in Evros; (3) at least 20 m under water 0.3 m deep or more: `closed`; also `closed` if at least 20 m are under water and no depth is known; (4) at least 20 m under water, but less than 20 m of it that deep: `slow`; otherwise `open` | A small test with one section for each rule | Must | Plan 2; decision 011, point D |
| P2 | Compute an `unclear` section both ways, open and closed. Show the "closed" result until a report arrives, and say so | Both results are in the results file | Must | Plan 2 |
| P3 | Use 20 km/h on a `slow` section (Assumed) | The value is one setting, with its label | Must | Plan 2 |

### 3.3 The cost

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| C1 | Keep three parts of the cost apart: lost time, extra kilometres, trips that cannot be made | The three parts add up to the total | Must | Decision 009 |
| C2 | Report trips that cannot be made also as a number per day, not only in euros | The number is in the results file | Must | Plan 2 |
| C3 | Measure the extra time and the extra distance of a trip on the same route: the fastest one | A test on a small network | Must | Plan 2 |
| C4 | Use the trip estimate, labelled Assumed. If a real traffic count is found within 1 hour per scenario, adjust the estimate to it and label that road Observed | The label is shown next to the number | Must | Decisions 004 and 008 |
| C5 | Give every money figure as a range: low / most likely / high, from 1,000 repeats that are the same for all options | Two runs give the same numbers | Must | Plan 2 |
| C6 | Show three headline numbers: indirect cost per day in euros (the options are ranked by it); rise of total travel cost in the area in %; trips that cannot be made per day | All three are in the results file | Must | Decision 008; plan 2 |
| C7 | Pass the worked example: options of 30,360, 68,220 and 110,460 euros, with the split in plan section 4 | An automatic test | Must | Plan 4 |
| C8 | Never give a lower cost when one more road is closed | An automatic test | Must | Plan 5 |

### 3.4 Options and "check first"

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| O1 | Compare 2-3 options in every scenario. Evros: wait for the water to drain; keep the bypass street passable; reopen the main road if its bridge is found passable. Tsarevo: best order with one temporary bridge; best order with repairs only; a simple order. Gabrovo: no action; protect weak link 1; protect weak link 2 | The options are in the results file of each scenario | Must for Evros; Should for the others | Plan 3 |
| O2 | Find the best order of repairs by trying all orders (up to 6 sites; one crew; at most one temporary bridge, Assumed) | No hand-written order is cheaper than the best order | Must for Tsarevo | Plan 3 |
| O3 | Say how sure the choice is: "Option A is cheaper than option B in N % of the repeats" | The sentence is in the results file | Must | Plan 2 |
| O4 | For each `unclear` section, say what we lose if we act on its wrong status. The largest loss is "check first" | For Evros, the main road with the bridge appears in the list | Must | Plan 3 |
| O5 | Mark each field report as measured, replayed from a record, or simulated. Accept a report only if its position error is below half the distance to the nearest other candidate. If the phone reports signal interference, ask for a second report | A small test for each rule | Must | Plan 3 |
| O6 | Add one sentence per option: "This action avoids X-Y euros per day, so a measure that costs less than K × X pays for itself in K days" | The sentence is on the screen | Should | Plan 2 |

### 3.5 The screen

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| S1 | Be one page that opens without internet and without a server. It only shows the results file; it computes nothing | Opened from disk with the network off | Must | Plan 1 |
| S2 | Use English on the screen | Read by a person | Must | Decision 013 |
| S3 | Show the picture on the map: water in two depth classes; sections by status, with a line pattern and a colour; the more important closures drawn wider. No numbers on the map | Readable when printed in black and white | Must | Decision 009 |
| S4 | Show the numbers in one chart and one table, split by the three parts of the cost, for each option | The table matches the results file | Must | Decision 009 |
| S5 | Show a "check first" block with a button "confirmed open / confirmed closed" that switches between the two prepared results | Pressing the button changes the numbers | Must | Decision 011, point C |
| S6 | Have a scenario selector, a date slider for Evros, and a banner: "Real event" or "Hypothetical scenario" | Looked at for each scenario | Must | Plan 3 |
| S7 | Show the label and the source of a number when the pointer is over it | Tried on five numbers | Must | Working rules |
| S8 | Be understood in ten seconds by a person outside the team: "What does this flood cost per day, and where?" | Tried with one such person | Must | Interface concept 6 |
| S9 | Export the table as a file for spreadsheets and offer a one-page print view | Both tried | Should | Plan 5 |

The look of the screen (the "Signpost" design, one screen with a print view, the map drawing tool) is the teammate's proposal and not yet confirmed: question Q2.

### 3.6 Honesty

| # | The app must | Check | Priority | Source |
|---|---|---|---|---|
| H1 | Carry one of the four labels on every number | A search of the results file finds no number without a label | Must | Working rules |
| H2 | Say on every screen and in the pitch that the figure covers the detour cost only | Read by a person | Must | Plan 1 |
| H3 | Leave the Galileo fields empty for reports replayed from records. Claim nothing about checking that a satellite signal is genuine | Read by a person | Must | Working rules |

### 3.7 Delivery

| # | We must | Check | Priority | Source |
|---|---|---|---|---|
| X1 | Freeze the results file (section 4) before the two developers start. After that, fields are only added | The example file exists and both developers have read it | Must | Plan 4 |
| X2 | Write all code new. From the earlier experiment only the downloaded data may be used | A person looks at the first commit of each code file | Must | Decisions 001 and 011 |
| X3 | Use only libraries with permissive licences, and record each new library or data source in `docs/stack.md` before it is used | `docs/stack.md` has a row for each | Must | Working rules |
| X4 | Have a README, the code in the main branch, and the repository public before the upload. Upload by 14:30 on Sunday; the deadline is 15:00 | Checked on Sunday at 13:00 | Must | Plan 6 |
| X5 | Lead the demo with Evros 2026 and close with Gabrovo | The demo script | Must | Decision 013 |

## 4. The results file

One file per scenario. This is the agreement between the calculation and the page.

| Block | What it holds |
|---|---|
| `scenario` | id, name, kind (`real` or `hypothetical`), banner text, dates, sources |
| `sections` (per date) | id, name, status, evidence (`field`, `record`, `observed`, `modelled`), depth class, flooded metres, bridge, importance (`high`, `medium`, `low`) |
| `states` (per date or step) | lost time, extra km and trips that cannot be made in euros (`p10`, `p50`, `p90` each); total; trips that cannot be made per day; rise of total travel cost in % |
| `options` | id, name, actions; totals for the three parts of the cost (`p10`, `p50`, `p90`); share of repeats in which it is cheaper than each other option; euros avoided per day |
| `check_first` | section id, loss if wrong, the result if open and the result if closed, one sentence |
| `field_reports` | section id, kind (`measured`, `replay_of_record`, `simulated`), source, position error in metres, interference flag, Galileo fields (empty for records) |
| Every number | label and source |

## 5. What we do not build

- Access to hospitals. A score for the importance of a road from the shape of the network. Direct damage to buildings and roads. Other hazards. Data from mobile phone networks.
- Lost working time and stopped business.
- Our own flood maps from satellite images.
- A server that computes while the user waits. Text written by a language model.
- Planning for more than one repair crew.

Ideas that are kept for later are in the "Later" list of `docs/TASKS.md`.

## 6. Open questions

| # | Question, in plain words | Options and the manager's suggestion | Who answers | It blocks |
|---|---|---|---|---|
| Q1 | Which of the two developers takes the calculation, and which takes the data and the page? | Suggestion: the developer of this working folder takes the calculation, because the experiment here already dealt with it; the teammate takes the data and the page, because the teammate drew the screen | Both developers | All tasks after T1 |
| Q2 | Does the teammate confirm the look of the screen ("Signpost"), one screen with a print view, and a ready map drawing tool for the page? | Suggestion: yes to all three | The teammate | T5a |
| Q3 | Which money values do we assume? Value of one hour of travel; cost of one kilometre; trips per person per day; hours counted for a trip that cannot be made | Suggestion: the ranges of the teammate's test (4 / 8 / 14 euros per hour; 0.15 / 0.25 / 0.40 euros per km; 0.15 / 0.30 / 0.60 trips per person per day), and 1 / 3 / 6 hours for a trip that cannot be made. None has a source yet; all are Assumed | Both developers; sources by a person | T4 |
| Q4 | Who collects the Tsarevo closures with their sources, and what was the date of the flood? | - | The team | T6a |
| Q5 | Who measures a position on a bridge in Gabrovo, and with which phone app? | - | The team | T6d |
| Q6 | In which branch and folders of the repository does the code go? | Suggestion: the working branch (`prototype`), with the calculation in `src/` and the page in `web/`, so that the two developers do not edit the same files | Both developers | T1 |
| Q7 | In which language is the pitch? | - | The team | The pitch |
| Q8 | Who reads the study behind the 0.3 m threshold and the slow speed, to confirm both numbers? | - | The team | Nothing; the values stay labelled Assumed until then |
| Q9 | How many hours can each developer work today and on Sunday morning? | - | Both developers | The risk estimate only |

## 7. Change log

| When | What changed | Why |
|---|---|---|
| 28 Nov 2026, 11:20 | Version 1 | Built from plan revision 4 and decisions 011-013 |
