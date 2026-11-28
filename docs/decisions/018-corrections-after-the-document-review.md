# 018. Corrections after the document review of 28 Nov 2026

- Date and time: 28 Nov 2026, 13:31 EET
- Status: accepted by Ivan's instruction in chat on 28 Nov 2026 ("fix A and B findings in place; a decision is
  corrected by a status line or a new record"). The wording is the reviewer's (an AI assistant). Points 10-13
  were put to Ivan in chat; his answer: "take the decision that is the most realistic to develop and back
  up". They stand on that test (below). **Dimitar has not yet seen this record (question Q10 of
  `docs/SPEC.md`).** Q10: Ivan answered yes on Dimitar's behalf in chat on 28 Nov 2026 ("take my word as Dimitar's"). Dimitar has not confirmed it himself.
- Later: points 5, 10 and 11, and the label "Fitted" of point 12, are replaced by decision 019.
- Context:
  - One review of the specification, the stack register, decisions 001-017 and the data-backed approaches:
    `docs/reviews/2026-11-28-spec-stack-decisions.md`.
  - It found one point where the two parts do not fit, and several where a wrong number or a wrong label could
    reach the pitch.
  - Rule for the fixes (Ivan, in chat): no over-engineering, and no assumption unless a model estimates it. So
    a fix that needs a modelling choice is a numbered question, not a new value.
- Options:
  - Leave the findings as a list for the team.
    - Pro: nobody decides alone. Con: task T1 freezes two agreements today with a known hole.
  - Fix in place; where a choice is needed, take the reading that the recorded decisions already imply, and
    add no value (chosen).
    - Pro: the freeze of T1 is safe; no value is invented; no new open question. Con: points 10-12 were chosen
      by the reviewer and must be read by Ivan.
- Decision:
  1. **Agreement A gains two files.** `options.json`: the options to compare, as data, so that requirement O1
     needs no code for one scenario (D1). `trips.json`, only where trips are given: the worked example states
     its three flows directly and cannot come from the trip estimate. The toy values of the worked example and
     the trial's inputs are settings files that the engine's command names.
  2. **Fields added.** `flood.json`: whether a bridge of the section lies over the water (rule P1, step 2).
     `records.json`: the position of a report. `counts.json`: vehicle classes where the source gives them.
     `map.json`: place names by place id. Agreement B: `options` and `check_first` per date.
  3. **Rule P1** says "a scenario of kind `real`" where it said "Evros".
  4. **Requirement C8** now tests lost hours, not total cost. The route is the fastest one (C3), so closing a
     fast road can shorten the kilometres, and the total can fall on a correct engine. This narrows a check;
     the alternative, choosing the route by cost, is a change of the model and was not taken.
  5. **Requirement C4 is written for any scenario, and each value is labelled by what was done.** The
     requirement names no station, month or country (Ivan, in chat: a general solution, not one tailored to
     Greece); the facts of each case stay in the final idea and in the scenario folder. Only Evros is fitted to two counts. The
     Tsarevo count is an upper limit. Gabrovo is checked against a modelled range. A value that is not fitted
     stays Assumed. This corrects "fitted in all three cases" (decision 014, point 8).
  6. **Decision 016, point 20:** the scaling by population change is Modelled, not Derived, because the
     population grid is a modelled product.
  7. **Decision 016, point 17, and the final idea, section 4:** the two stations on road 51 report together
     only in May to August 2016. Station 33 has no February figure and neither station has a full year.
  8. **Requirement D3:** the difference to the service's figures is accepted by Ivan before task T4.
  9. **Stack:** the typeface is stored in the repository (the register said "Google Fonts or self-hosted").
  10. **The limit of 5.6 km per person per day is withdrawn** (raised as Q13; decision 014, consequences).
      Re-opened on 28 Nov: the Eurostat article gives 5.6 km for urban trips only, under 100 km inside one
      urban area. The trip estimate counts trips between places, so the figure bounds another quantity. No
      other limit replaces it. Not taken: keeping it as a check next to the fitted value.
  11. **The fit uses the counts as decision 014, point 8, names them** (raised as Q14): all 2,137 vehicles of
      February 2016 at station 32, each taken as a car with 1.7 people, and the ratio of May to August 2016.
      Both are said on the page; the first is labelled Assumed. Not taken: a fit to vehicle class 2 only
      (1,678 vehicles, euros about 27 % lower), because the table has no legend. One thesis says class 2 is
      private cars and light vans (search summary, not opened); the operator's own legend was not found. It
      goes to the "Later" list.
  12. **Five labels; the weakest input decides** (raised as Q15). "Fitted" is a label of its own, as decision
      016 already asks ("fitted to counts of <year>"). A computed number carries the label of its weakest
      input, in the order Observed, Derived, Modelled, Fitted, Assumed; a stronger label would say more than
      its definition allows. Every euro figure therefore stays Assumed. The four sourced inputs get their
      labels in the final idea, section 2.
  13. **New requirement X7: Copernicus and Galileo are used, and a check can fail.** Ivan, in chat: the
      hackathon is CASSINI, so both must be used. Copernicus was already a Must (D3). Galileo rested on task
      T6d, which has no owner (Q5) and had no requirement behind it: without it every field report in the demo
      is replayed or simulated. X7 asks for one measured report with the Galileo fields filled.
- Sources and providers behind each point (opened on 28 Nov 2026 unless marked):
  - Points 1-4, 8, 9: the repository itself (the worked example of the refined proposal, section 6; plan
    revision 4, section 4; `docs/SPEC.md`, section 4.5). No outside data is involved.
  - Points 5, 7, 11: Egnatia Odos SA, monthly mean daily traffic at the new counting stations, 2016
    (`http://observatory.egnatia.gr/presentations/2016/EOAE_new_traffic_counts_2016.01-08_v01.pdf`), stations
    32 and 33. AECOM, Gabrovo - Shipka cost-benefit report, 2012, table 5.1 (1,788 to 9,205 vehicles per day
    on road I-5 in 2008) and table 7.4 (0.129 and 0.155 EUR per car-km for 2015 and 2020). The II-99 report
    (news.bg, 28 Aug 2014) was re-opened: 10,000 to 15,000 vehicles per day, from test counts, no period stated. The operator's legend of the vehicle classes was not found: its observatory publishes
    only "light" and "heavy" (search summary).
  - Point 6: the population grid of the Joint Research Centre, labelled Modelled in `docs/stack.md`.
  - Point 10: Eurostat, "Passenger mobility statistics"
    (`https://ec.europa.eu/eurostat/statistics-explained/SEPDF/cache/81760.pdf`): "Daily urban trips: longest
    distances in Germany and shortest in Greece"; urban mobility is restricted to trips shorter than 100 km.
  - Point 12: no outside source. It follows the label definitions of `docs/SPEC.md`, section 2, and decision
    016. **The order of Modelled and Fitted is a stated convention**, like the 8 hours of decision 016.
  - Point 13: Ivan's instruction; the contest's submission rule on the use of space data (team guide). The
    Copernicus emergency service gives free, full and open access under Regulation (EU) 2021/696 and asks for
    the credit "Copernicus Emergency Management Service (© 2026 European Union), [EMSR868]" (its terms and
    citation pages, opened). Android reports for each satellite its system and whether it was used in the
    position fix (`GnssStatus`, since Android 7.0; developer documentation, opened). GPSTest: Apache-2.0,
    supports Galileo (its repository page); that it shows the count on its screen is to check on the phone.
  - Inputs confirmed in the same review: EU handbook on the external costs of transport (CE Delft for the
    European Commission, 2019), tables 87 and 94; the direct-award limit on a law site.
- Why points 10-13 stand on Ivan's test (most realistic to develop, and backed by a source):
  - 10: no limit means no code for it, and the only figure offered measures another quantity (Eurostat).
  - 11: the total count of 2,137 vehicles is printed in the operator's table; the split into cars rests on a
    legend that the operator does not publish, so a cars-only fit cannot be backed today.
  - 12: one rule and five words; every label can be traced to the definitions of the specification.
  - 13: the team is in Gabrovo this weekend, so one measured position is a walk of about 20 minutes (task
    T6d), and it is the only real Galileo data in the demo. Without it the Galileo part is simulated only.
- Reason: each point either lets task T1 freeze a form that the worked example can be written in, or stops a
  label from saying more than the data hold.
- Consequences:
  - Easier: T1a and T1b can be written; the engine needs no scenario name in its code.
  - Harder: Dimitar's T1a and T2a write one more file (`options.json`). The order of Modelled and Fitted in
    point 12 is the reviewer's reading; it changes no euro label.
  - Re-opened and confirmed: tables 87 and 94 of the EU handbook; the direct-award limit; the road 51 counts.
    Re-opened and not confirmed: the 5.6 km limit (point 10).
- Related files:
  - `docs/reviews/2026-11-28-spec-stack-decisions.md`, `docs/backlog.md`
  - `docs/SPEC.md` (version 4), `docs/spec/2026-11-28-final-idea.md`, `docs/stack.md`
  - `docs/decisions/014-final-idea.md`, `016-rules-that-close-four-gaps.md`
