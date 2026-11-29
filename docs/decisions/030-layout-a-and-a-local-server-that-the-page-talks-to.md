# 030. The page takes layout A (the map fills the window); a server that the page talks to is put off

- Date and time: 29 Nov 2026, 01:28 to 01:55 EET (written down at 01:40, rewritten at 02:10)
- Status: accepted by Dimitar in chat, in two steps. **Ivan has not seen this record.** Its wording is the assistant's.
  - 01:28, after six mock-ups of a map-first layout: "I like variant A more; make it with a dynamic showing of the user interface, and make it so that the front end and the back end communicate; then push everything to GitHub, branch build."
  - 01:55, while both were being built: "the server part is not that needed; rather get the user interface done and sent, faster."
- Context:
  - Until now the page had the map on the left and the tabs on the right. Requirement S1 of `docs/SPEC.md`: the page opens from disk with no server and no internet, and computes nothing. Decision 017: plain scripts, no framework, no build step. Decision 029: the map is drawn offline from our own data, in colour.
  - `dimitar/serve.py` is a small server for this computer only (so that a reload shows the files as they are). The page reads one packed file, `dimitar/web/data/data.js`.
- Options:
  1. Layout A only. For: the least risk, and it is what the second word asks for. Against: no loop between the page and the calculation is shown.
  2. Layout A, and a server that the page needs. For: the simplest code for a live page. Against: breaks S1.
  3. Layout A, and a server that the page uses when it is there and does without when it is not. For: S1 holds. Against: more to build and to check on the night before the upload.
- Decision: option 1 now; option 3 is prepared and put off.
  - **Layout A** for a window at least 1,200 px wide and 700 px high: the map fills the window; three things float over it: a top bar (the app, the scenarios as pills, the name of the scenario and its banner, the link to the business calculator), a panel on the right (the tabs and all their parts, with its own scroll; a button hides it and shows it again) and a dock at the lower left (the chips of the statuses, the line of the picked road, the legend, the player and the dates, the credit of the flood map). The map is fitted into the free area between them, measured from their real boxes; the user's own zoom still wins. A smaller window and paper keep the stacked layout as it was.
  - One translucent form of the ground colour (`--float`) is used for the floating parts; no new colour.
  - **The server link is not built.** What stays in the page for it: a small interface in `js/app.js` (`NextHour.app`: send, apply, screen, onDraw, onSend, reloadData), an empty `js/live.js` that does nothing, and a hidden element `view-live`. The page makes no request of any kind. A first, unfinished and unchecked version of the server interface is kept outside the repository (local notes only).
- Reason: Dimitar's second word; the upload is on the same day; the layout is what the jury sees.
- Consequences:
  - The page still computes nothing and still opens from disk; nothing about the data or the calculation changed.
  - In the dock the credit names the flood map of the date; the other providers are one press away ("All sources") and on the tab "Numbers and sources". In the stacked layout both lines stand as before.
  - The lead number is drawn in 46 px in the panel (58 px in the stacked layout): the panel is narrower than the old column.
  - To check by a person before the demo: the page from disk in the browser of the demo machine at the size of the projector; the print view (it uses the stacked layout).
  - If the server link is taken up again, what it should carry was sketched as four things, none of them decided: the state of the data; packing again on request; running the calculation again and saying whether its figures equal the stored results; one shared answer to "check first" between two windows. Each needs its own check, above all that the server serves nothing but the page's own files.
