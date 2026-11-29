# 046. A light look and a backdrop of relief, rivers and woods: two switches, off when the page opens

- Date and time: 29 Nov 2026, 10:30 EET (written down at 10:36)
- Status: **left out of the final version of 29 Nov 2026.** The page of Ivan's build (`d77873b`) has no switches; by step 4c of `docs/plan/2026-11-29-dimitar-finalize-by-1400.md` they wait for a yes from Ivan and from Dimitar. The code of the switches, the data step `dimitar/data/backdrop.py`, its test and its three files are at commit `5326e10`. This record was number 031 on `build-dimitar` until 12:45 (Ivan's own decision 031 keeps its number). Before that: accepted by Dimitar in chat ("Copernicus level data, and the forest and rivers data, please add them, as well as a light theme for the web UI, as suggestions"; asked how, he chose "switches in the page"). **Ivan has not seen this record.** The look is his part (decision 017) and the dark dashboard is his decision 022: the two switches are a suggestion to him, and they change nothing until someone presses them. On the side branch `build-dimitar-design` first; `build` needs Dimitar's own yes. The wording of this record is the assistant's.
- Context:
  - The pitch slides got maps with relief, rivers and woods, and a picture of the page in a light look (29 Nov, morning). Dimitar then asked for the same in the page itself.
  - The page shows a results file and a map file and computes nothing; its packed data (`data.js`) are 17.96 MB of a limit of 20 MB, so nothing large can be added to them.
  - Ivan was merging the page and the engine on his computer at that hour.
- Options:
  1. Change the page's own look to light and always draw the backdrop. For: one look. Against: it overrides decision 022 without its owner, and changes what the jury sees an hour before the upload.
  2. Two switches in the top bar, both off when the page opens. For: the default page is as it was, to the pixel; whoever wants the other look presses a button or opens an address. Against: two more buttons; the backdrop exists for one scenario only.
  3. Only a written proposal to Ivan. For: no risk. Against: nothing to look at.
- Decision: option 2.
  1. **"Light look" / "Dark look":** a class on the root element (`look-light`) gives the stylesheet's tokens light values; yellow becomes a dark gold, because a pure yellow cannot be read on a light ground. Paper keeps its own values.
  2. **"Show relief, rivers, woods" / "Hide ...":** a class on the root element (`backdrop-on`). The data are not in `data.js`: a new data step, `dimitar/data/backdrop.py`, writes `dimitar/web/data/backdrop.js` (rivers, lakes and woods of OpenStreetMap, simplified) and two pictures of the relief per scenario (for the dark and the light look) from one tile of the Copernicus elevation model. The page asks for that file only when the switch is pressed. Built for Evros 2026 only: the one elevation tile on disk covers it. Another scenario says "No relief, rivers or woods are prepared for this scenario."
  3. An address may ask for them from the start: `?look=light` and `?land=on` before the `#` part.
  4. Under the map, while the backdrop is on, one line names whose data it is (the credit of the elevation model and of OpenStreetMap); its hover text says that no number uses it.
- Reason: Dimitar wants the page to read like the maps people know, and the picture of the slides to be true of the product; Ivan owns the look and must be able to say no without anything to undo.
- Consequences:
  - Easier: slide 3 can show the product as it can really be switched; a second Copernicus product is on the page, as a backdrop.
  - Harder: three more files in `dimitar/web/data/` (0.26 MB, 1.1 MB, 1.6 MB); a fifth and sixth button in the top bar; the words of the buttons are in the views, not in the view state, so the help tab does not name them.
  - **The backdrop is a picture: the engine does not read it and no number changes.** The pitch may say that the page can show the relief of the Copernicus elevation model; it must not say that the calculation uses it.
  - To verify: the licence text of the elevation model and its credit line (the register says so); whether the rivers of OpenStreetMap near the border are the Evros itself was not checked piece by piece.
  - Not tested by the page tests: the two buttons (the stand-in page of the tests has no root element); they were tried in a browser, through the local server and from disk.
- Related files: `dimitar/data/backdrop.py`, `dimitar/tests/test_backdrop.py`, `dimitar/web/data/backdrop.js`, `dimitar/web/data/relief-evros-2026-light.png`, `relief-evros-2026-dark.png`, `dimitar/web/js/views/headline.js`, `dimitar/web/js/views/map.js`, `dimitar/web/css/page.css` (its last block), `docs/stack.md` (the row of the elevation model), `docs/decisions/022-dark-dashboard-...`, `029-the-map-as-a-road-map-offline-with-colour.md`.
