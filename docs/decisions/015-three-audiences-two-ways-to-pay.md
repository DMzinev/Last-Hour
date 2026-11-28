# 015. Three audiences on one map; two ways to pay

- Date and time: 28 Nov 2026, 12:30 EET
- Status: accepted (a team member's instruction in chat on 28 Nov 2026, after a mentor's feedback). The other
  developer has not yet seen it. **Corrected at 12:36 the same day:** the first text said "no subscription"; the
  team member's instruction is that both ways to pay are offered. It replaces point 12 of decision 014. For the business model it widens point 3
  of decision 013 ("one main user"); the decision screen of the specification does not change.
  **"No amounts are set" (point 2) is replaced by decision 016, point 21 (the price rule).**
- Context:
  - A mentor told the team on 28 Nov 2026 that the use case and the user base are too narrow, that a competing
    team with five functions in one could push the project aside, and that a subscription is not an effective
    business plan.
  - A team member asked for a wider scope with institutions and ordinary people as users, with no growth of
    functions, and for a tool that is easy to use and to understand.
  - Sources were searched the same day; they are listed in `docs/spec/2026-11-28-final-idea.md`, section 9.
- Options:
  - Add functions to match a "five in one" competitor (warnings, forecasts, navigation).
    - Pro: a longer list on the slide. Con: each exists already and is free; no time; it breaks the cut rules.
  - Keep one main user and a subscription.
    - Pro: nothing changes. Con: it ignores the feedback.
  - One calculation, three views, payment per job or by a yearly plan.
    - Pro: wider users with two small additions; it fits how public bodies buy. Con: income is uneven; the
      route to ordinary people depends on a municipality.
- Decision:
  1. Three audiences use the same results: people (can I get there, and how much longer), institutions (what
     does it cost per day, what to check or reopen first), companies (what does it cost my routes).
  2. Two ways to pay, chosen by how the client uses the tool. Once: a price per job, a study or an event
     report. All year: a yearly plan, with every event in the client's area and the scenarios kept current.
     People use it free. The first year is paid by prizes and grants. No amounts are set.
  3. Two additions, both cut first if we are late: a "For residents" view of the page (priority Should), and a
     closures file that a municipality can pass to navigation apps (priority If time).
  4. A person's report from a phone, with its position, is the field report of the specification. No new rule.
  5. We do not add functions to match competitors. The pitch says which layer is ours: the cost of the closures
     and what to check first.
  6. Other causes of cut roads (landslides, fires, snow, damage from conflict) are named as the wider use case.
     Nothing is built for them this weekend.
- Reason: the feedback asked for a wider base, and the cheapest honest way to widen is to show the same numbers
  to more people, not to compute more things.
- Consequences:
  - Easier: the pitch has a user everyone recognises; the Galileo report has a natural sender; a public body
    can buy one study without a tender (the limit is to check in the official text).
  - Harder: the results file gets one more block (per place: extra minutes, route or no route); the page gets a
    switch; the specification needs two new rows and a change to its section 1.
  - No price is set for company data.
  - To check by a person: the direct-award limit in the law; that a Bulgarian municipality can join the
    navigation apps' programme for public bodies; the terms of the CASSINI prizes.
- Related files:
  - `docs/spec/2026-11-28-final-idea.md` (section 6)
  - `docs/decisions/013-lead-case-language-main-user.md`, `014-final-idea.md`
  - `docs/SPEC.md`, `docs/TASKS.md`
