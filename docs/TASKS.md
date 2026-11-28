# Task board

- Managed by the AI assistant of the team's working folder (decision 012). Updated after every finished task and at every checkpoint.
- What the app must do is in `docs/SPEC.md`. The numbers in the "Serves" column are its requirements.
- Last update: 28 Nov 2026, 11:20 EET.

## Now

- **Next task:** T1, the results file and the example.
- **Waiting for answers:** Q1 (who takes what) and Q6 (where the code goes), both in `docs/SPEC.md`, section 6.
- **No code exists yet.**

## Rules that keep us moving

1. **One task in progress per person.**
2. **Every task has a time box.** When the time is over and the task is not done, stop and tell the manager. Then we cut it, split it or ask. Nobody runs over in silence.
3. **A new idea goes to the "Later" list below.** It does not go into the task in progress.
4. **A blocked task is marked "blocked" with the number of its question.** The person takes the next task that is not blocked.
5. **A task is done only when its check passes** and the manager has written one line in the log.
6. **Checkpoints:** Saturday 15:00 and 23:00; Sunday 11:00. At each one the manager writes a short report and the team decides what to cut.

## Tasks

Status: `to do`, `in progress`, `blocked`, `done`. Time boxes are from plan revision 4; the split of T6 and T7 is the manager's (Assumed).

| # | Task | Serves | Who | Minutes | Needs first | Done when | Status |
|---|---|---|---|---|---|---|---|
| T1 | Agree the results file and write an example of it from the worked example | X1, C7 | Both developers | 45 | Q6 | The example file exists and both developers have read it | to do |
| T2a | Evros 2026 data for 19 Feb: sections, bridges, water, people | D1, D2, D3, D6 | Data and page | 80 | T1, Q1 | Our flooded kilometres are compared with the service's figures and the difference is written down | to do |
| T2b | Evros 2026 data for 24 Feb, then 26 and 27 Feb | D3 | Data and page | 40 | T2a | The bypass street is dry on 24 Feb | to do |
| T3 | Calculation, part 1: status of sections, cost of one state in three parts | P1-P3, C1-C3, C7, C8 | Calculation | 150 | T1, Q1 | The worked example and the automatic tests pass | to do |
| T4 | Calculation, part 2: trip estimate, ranges, options, best order, "check first", the results file | C4-C6, O1-O5 | Calculation | 150 | T3, T2a, Q3 | The results file for Evros exists; the two roads south of Didymoteicho carry most of the cost, as in both earlier tests | to do |
| T5a | The page, filled from the example file: layout, map, headline, chart, table | S1-S4, S7 | Data and page | 120 | T1, Q2 | It opens with the network off; one person outside the team passes the ten-second test | to do |
| T5b | The page on real results: scenario selector, date slider, "check first" block and button | S5, S6, S8 | Data and page | 120 | T4, T5a | Looked at in a browser for each scenario that has a results file | to do |
| T6a | Tsarevo 2023: list of real closures with sources | D4 | A person, not a developer | 60 | Q4 | At least 3 closures with a source | to do |
| T6b | Tsarevo 2023: scenario folder and results file | D4, O1, O2 | Data and page | 50 | T4, T6a | The best order is shown; no simple order is cheaper | to do |
| T6c | Gabrovo: scenario folder and results file | D5, O1 | Data and page | 50 | T4 | "Hypothetical scenario" is on every view | to do |
| T6d | Gabrovo: one position measured by phone on a bridge | O5, H3 | A person, not a developer | 20 | Q5 | One report in the scenario folder, marked "measured" | to do |
| T7a | Put it together: all tests pass, the demo runs with the network off, a backup video is recorded | S1, X5 | All | 90 | T5b | Saturday 23:00: the first complete demo | to do |
| T7b | README, and the working branch merged into the main branch | X4 | A person writes the README | 45 | T7a | Sunday 11:00: the main branch holds the code | to do |
| T7c | Final checks, repository made public, upload | X4, H1-H3 | All | 45 | T7b | Uploaded by Sunday 14:30 | to do |

**Other work for people who do not write code:**

| # | Task | Serves | Done when |
|---|---|---|---|
| N1 | Look for one real traffic count on a main road of each scenario, at most 1 hour per scenario | C4 | A count with its source, or "not found" |
| N2 | The pitch: 3 minutes, Evros first, Gabrovo last | X5, H2 | Rehearsed three times |
| N3 | Sources for the money values of question Q3 | C4 | A source for each value, or it stays Assumed |

## What we cut first if we are late

1. Everything marked "If time", then everything marked "Should" in `docs/SPEC.md`.
2. **At Saturday 15:00:** Tsarevo 2023 and Gabrovo become light: the map and one comparison, without "check first" and without the field report.
3. Never cut: the real Evros case, the labels, the "Hypothetical scenario" banner, the three parts of the cost, the upload.

## Later (ideas we keep and do not build now)

| Idea | Where it came from | Why not now |
|---|---|---|
| Access to hospitals as a second result | The first technical solution | Decision 009: a next feature |
| A score for the importance of a road from the shape of the network | The first technical solution | Decision 009: only if time |
| Lost working time and stopped business | Decision 008 | Needs data we do not have |
| Our own flood maps from satellite images | Plan revision 3 | Decision 011: cancelled |
| A file with the detour route for a navigation device | Plan revision 3 | If time |
| The cost split by settlement ("who bears the cost") | Our refinement of 28 Nov | Decision 009: out of scope |
| "At risk next": roads near the water's edge | The teammate's plan | Decision 009: out of scope |
| More than one repair crew | The first technical solution | Adds complexity |
| A special view for carriers and insurers | The independent review | After the hackathon |

## Done

| When | Task | Result |
|---|---|---|
| - | - | Nothing yet |
