# 014. The final idea: inputs with sources, the early cut, and the business model

- Date and time: 28 Nov 2026, about 12:15 EET
- Status: accepted (a team member's instruction in chat on 28 Nov 2026: "take the best decisions"). The other
  developer has not yet seen it. **Point 7 changes how decision 003 is applied and waits for that developer's
  yes.** **Points 1 and 4 are replaced by decision 017 (roles by name; the branch `build` and two work folders).** **Point 12 is replaced by decision 015. "Still Assumed" in the consequences is changed by decision 016 (points 17 and 18). Point 8 is corrected by decision 018: only Evros is fitted. The limit of 5.6 km per person per day (consequences) is withdrawn by decision 018, point 10.** **Point 8 is replaced by decision 019.** **Point 2: the screen look is replaced by decision 022; "no background tiles" still holds.** The number 014 was free on `prototype` when this was written; renumber if another 014 exists.
- Context:
  - By Saturday noon the project had thirteen decisions, a specification with nine open questions and no code.
  - The specification had no business model, and every money input was Assumed with no source.
  - A team member asked for one final version of the idea, backed by real data, and for the open decisions to
    be taken.
  - Public sources were opened and read on 28 Nov 2026. The full text and the source list are in
    `docs/spec/2026-11-28-final-idea.md`.
- Options:
  - Leave the questions of `docs/SPEC.md` open until both developers meet.
    - Pro: both agree before anything is fixed. Con: questions Q1 and Q6 block every task, and it is Saturday
      midday.
  - Take the decisions now, as one team member, and let the other developer object.
    - Pro: work starts today; every point has a written reason and can be reversed. Con: one person decided;
      the specification must be brought in step.
- Decision:
  1. The teammate takes the data and the page; the other developer takes the calculation. (Q1)
  2. The "Signpost" look, one screen with a print view, and Leaflet for the map, with no background tiles, so
     that the page opens with the network off. This confirms decision 010 and point G of plan revision 4. (Q2)
  3. Trips are counted per person. Value of time per person-hour from the EU handbook on the external costs of
     transport (table 87): Greece 4.1 / 7.8 / 11.4 EUR, Bulgaria 3.0 / 5.8 / 8.5 EUR; the middle value is the
     midpoint, Assumed. People per car: 1.7 (table 94). Cost per km per car: 0.13 / 0.16 / 0.30 EUR. (Q3)
  4. Code goes on `prototype`, with the calculation in `src/` and the page in `web/`. (Q6)
  5. The pitch is in English, to be confirmed with the organisers. (Q7)
  6. The 0.3 m threshold and the 20 km/h stay Assumed. (Q8)
  7. The cut of Saturday 15:00 is taken now: Evros 2026 in full; Tsarevo 2023 and Gabrovo light (the map and
     one comparison). The Tsarevo closure list and the measured Galileo position stay.
  8. The trips per person per day are fitted to real traffic in all three cases. Evros: counts of 2016 on
     road 51 (Soufli bypass, 2,137 vehicles per day in February; Didymoteicho - Thourio, about 5,000-5,900),
     Observed. Tsarevo: 10,000-15,000 vehicles per day on road II-99 north of Primorsko (2014), Observed, as an
     upper limit. Gabrovo: 1,788 to 9,205 vehicles per day by section of road I-5 (2008), Modelled, fitted to
     counts. This completes point 3 of decision 008.
  9. Tsarevo uses the five closure records that were opened and read, each with its source.
  10. Permanent repair of a destroyed bridge is counted in months: on the Tsarevo - Ahtopol road the new bridge
      was due about seven months after the flood.
  11. GFM is mentioned as an early signal. It is not an input of the calculation.
  12. Business model: the first customer is a national authority that manages roads or civil protection. The
      first income is a pilot paid by an EU civil-protection grant. The event page is free. Data for companies
      come third. No price is set for the third step; it is set after three talks with carriers or insurers
      during the pilot.
  13. Every screen and the pitch say "detour cost, one part of the indirect loss".
- Reason: each point either unblocks a task today or replaces an assumption with a figure that has a source.
  The early cut protects the one case that rests on real satellite maps.
- Consequences:
  - Easier: task T1 can start; the money inputs can be defended before a jury; the business slide has a
    customer, a funding route and a reason for the timing.
  - Harder: the specification and the task board must be updated (requirements C4, D4 and O1; questions
    Q1-Q8); Tsarevo and Gabrovo will show less than decision 003 promised.
  - Still Assumed: the fall of trips with travel time, and the hours counted for a trip that cannot be made.
    The traffic counts are 10 to 18 years old.
  - Opened and read after the first draft: the text of directive 2022/2557 (articles 5, 6, 12 and the annex)
    and the 2026 grant call document. Still to check by a person: the Dnevnik article on Tsarevo (the site
    refuses automated requests), the terms of the population grid and of GFM.
  - In Evros the trips per person per day are limited by a real figure: 5.6 km travelled per person per day
    in Greece (Eurostat travel surveys).
  - Not done: the Tsarevo roads on the road agency's traffic page; the measured Galileo position.
- Related files:
  - `docs/spec/2026-11-28-final-idea.md`
  - `docs/SPEC.md`, `docs/TASKS.md`
  - `docs/decisions/003-three-scenarios-full-loop.md`, `009-focus-and-interface.md`, `010-interface-design-system.md`, `011-plan-revision-4-approved.md`, `013-lead-case-language-main-user.md`
  - `docs/experiments/2026-11-28-ab-robustness-results.md`
