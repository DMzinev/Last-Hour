# Milestone report: Sunday 11:00 (29 Nov 2026)

Written at 10:25 EET by Dimitar's assistant with the team's command `/hk-report`. It covers Dimitar's side since the Saturday 23:00 report (`docs/log/2026-11-28-milestone.md`). Ivan's side is as GitHub shows it: he has pushed nothing since 28 Nov, 18:57, and is said to be merging the page and the engine on his computer. The upload is planned for 14:30; the organisers' deadline is 15:00 CET.

## 1. Done (checked)

- **The page in `build` (`850c05a`):** the road map with colour and built-up areas, motion (a player of the dates, keys), layout A with the map filling the window. 97 page tests and 216 data tests pass (run at 10:21); Ivan's 49 passed at 02:04 and his files are unchanged since.
- **A code review of the whole repository** by three independent readers: `docs/reviews/2026-11-29-code-audit-by-ponytail-rules.md`. No wrong number in the engine or on the page; 20 findings. Fixed and seen in a browser: Space after a click, the map column in a glide between views, the date slider, a pasted address that stops the player. Fixed with tests: a population tag "15.000", a size check in the packer, a second writer of `traffic.json` deleted, a test of the player and the keys.
- **The page opens from disk:** drawn by Edge without a window at 1,600 by 900, layout A, no error (the pictures of the deck). By a tool, not yet by a person.
- **The jury material:** `docs/presentation/` holds the deck of five slides with a PDF copy, the plan of the pitch with the demonstration step by step and eight questions, the summary for the upload, and the half page on space data and tools. The pitch is 3 minutes and 2 of questions (the organisers' training slides). Every slide was looked at as a picture.
- **The register checked against the project and the licences read:** `docs/reviews/2026-11-29-stack-check-and-licences.md`. Every Python library is under MIT, BSD or Apache-2.0 (read from the installed packages).
- **The outside review, round 5, checked:** `docs/reviews/2026-11-29-outside-review-round-5-checked.md`. Its top risk (no jury material) is closed, except a video.

## 2. In progress

- Ivan's merge of the page and the engine (on his computer; not on GitHub at 10:24).
- The message to Ivan, point 16 (`docs/TASKS.md`): eight findings in his files, the first one visible to a user (the business calculator always takes the first date).
- The register: six changes proposed, none written (each needs Dimitar's "да").

## 3. Dropped or postponed

- A link between the page and a local server (decision 030): put off at Dimitar's word.
- Charts with a downloaded library: not answered, not built.
- A backup video: not made.
- Findings 11, 12, 15 and 17 of the code review (Dimitar's side): they change no number today.
- A light look and a relief in the product itself: only the picture on slide 3 has them, and the slide says so.

## 4. New risks and unknowns

- **One bridge with 6.8 m of water carries 9,106 EUR a day of the 27 Feb figure** (finding 5): right by the rule as written, and a question a juror may ask. A decision for both developers.
- **The page was not seen by a person from disk or on the projector** since layout A.
- **Ivan's merge will meet four new commits on `build`:** he must pull before he pushes.
- **`main` holds only the first commit, and the repository is private.** Before it is public: six lines with a path of Dimitar's computer are in the history of `build` (commit `88c00c0`), and the full names of the four members are in the pitch documents.
- The credit line of the Copernicus elevation model on slide 4, and the terms of Eurostat and of the traffic counts, are "to verify".
- The road operator's traffic table, which multiplies every Evros euro, was opened on Ivan's side only.

## 5. Decisions

- `docs/decisions/029-the-map-as-a-road-map-offline-with-colour.md` and `030-layout-a-and-a-local-server-that-the-page-talks-to.md` (Dimitar's, of the night; Ivan has not answered).
- Taken in chat on 29 Nov and recorded in `docs/log/2026-11-28-dimitar.md`, with no decision record: the deck has five slides for 3 minutes; the maps of the slides show relief, rivers and woods and are for the slides only; two downloads for them (the Copernicus elevation model, 44.4 MB; rivers and woods of OpenStreetMap); the team is Dimitar Mizinev (coordinator), Ivan Bardukov, Simeon Andreev and Natalia Stefanova.

## 6. Next 3 steps

1. A person opens `dimitar/web/index.html` from disk on the demo computer and on the projector, and rehearses the 3 minutes with the deck.
2. Ivan pulls `build`, fixes finding 1, pushes his merge; then both decide finding 5.
3. The final version goes to `main`, the repository is made public (after the decision on the history), and the project is uploaded with the deck by 14:30.
