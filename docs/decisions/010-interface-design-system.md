# 010. The look of the interface: the "Signpost" design system

- Date and time: 28 Nov 2026, night
- Status: **proposed** (drafted by an AI assistant at a team member's request; to be confirmed by the team). **Confirmed by one team member in decision 014, point 2 (28 Nov 2026); Dimitar's yes is question Q10 of `docs/SPEC.md`. The typeface is stored in the repository and is not loaded from the internet (`docs/SPEC.md`, section 4.5).** **Task T5d (28 Nov 2026) brought `docs/design/DESIGN.md` in step with specification version 4: one screen, a print view and a component for every screen requirement. The look did not change.** **Decision 022 (28 Nov 2026, evening) replaces the screen part: a dark dashboard with the real map first. The white look stays for the print view.**
- Context:
  - Decision 009 fixed what the screen shows: the map for the picture, charts and tables for the numbers, by
    cost type. `docs/spec/2026-11-28-interface-concept.md` gives the layout.
  - The first sketches of the screen looked like a generic machine-made dashboard: a default typeface, the
    page cut into identical rounded cards, small capital labels over every block, a row of equal big numbers.
  - The team member asked for a design that is tied to the hackathon, to our theme and to our idea, and for
    the screen to stay a template over a results file (no logic in the page).
- Options:
  - Keep the generic dashboard look.
    - Pro: nothing more to do.
    - Con: it looks like any other generated page; nothing in it says "roads" or "flood".
  - A newspaper-like page: thin rules, square corners, dense columns.
    - Pro: reads as serious and prints well.
    - Con: it is another common default, and it has no link to the subject.
  - "Signpost": the map sits on one blue road-sign field; everything else is plain text on white; one type
    family for Latin, Greek and Cyrillic.
    - Pro: comes from the subject (roads, detours, signs); blue and yellow suit an EU space event; the three
      scripts of the scenarios are covered; one loud element, so the screen stays calm.
    - Con: one more external resource (the font); the map must be drawn light-on-blue; not yet seen by anyone
      outside the team.
- Decision (proposed): use "Signpost" as described in `docs/design/DESIGN.md`.
- Reason: it is the only option that takes its form from what the app is about, and it follows the published
  rules against a generic look without adding work for the engine.
- Consequences:
  - The app's page uses the tokens in `docs/design/DESIGN.md`, sections 2 and 3.
  - The font Sofia Sans is a new external resource: recorded in `docs/stack.md`, licence to verify. If it
    cannot be loaded at the venue, the fallback stack applies and the page still works.
  - The sketches in `docs/design/canvas/` are not application code and do not count as part of the app.
  - The earlier sketch built around a hospital sign is dropped (decision 009).
  - To check before building: the ten-second test of the interface concept (section 6) on screen A.
- Related files:
  - `docs/design/DESIGN.md`
  - `docs/design/canvas/`
  - `docs/decisions/009-focus-and-interface.md`
  - `docs/spec/2026-11-28-interface-concept.md`
