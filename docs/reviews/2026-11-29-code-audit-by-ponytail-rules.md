# Code audit of the whole repository by the rules of the plugin "ponytail" (29 Nov 2026, 09:15)

- **Why:** Dimitar's word at about 08:50: "use ponytail to get the code review and to wrap up the app", while Ivan merges the page and the engine on his side.
- **How:** the audit skill of the plugin ponytail (`ponytail-audit`, version 5.3.3; its rules are instructions for an assistant, nothing of it is in the product). Three independent readers, each with the same rules and one part of the code: (a) `ivan/engine/`, `ivan/calc/`; (b) `dimitar/data/`, `dimitar/publish.py`, `dimitar/serve.py`; (c) `dimitar/web/`. Read only: no file of the project was changed, no request left the computer. Each finding has a concrete case; "ran" means the reader ran a script of its own outside the project, "read" means it follows from the code alone. Dimitar's assistant then read the code behind findings 1, 2, 5 and 15 again and listed the three flood rows of finding 5 from `flood.json`.
- **State of the code:** commit `ce488af` (what is on `origin/build`). Findings in `ivan/` are for Ivan.
- **Fixed on 29 Nov at Dimitar's word ("yes, fix them"), local, not pushed: findings 2, 3 and 4.** 96 page tests pass. Seen in the browser through the local server: (2) at 1,440 by 900, a click with the pointer on "Confirmed open" leaves the focus on no button, the number reads at most 5,675, and Space then starts the player ("Pause") with the answer still standing; (3) in layout A the map column has no name of its own in a glide (`view-transition-name: none`), and outside layout A it keeps it; the blink itself was never seen, before or after; (4) at 1,024 by 768 a movement of the slider leaves the page and the slider as they are, and letting it go on the last step opens 27 Feb, at most 55,740 (tried with the two events a browser sends, not with a real drag: the tool's drag did not move the slider). The slider is not shown in layout A at all, so finding 4 only ever touched a window smaller than 1,200 by 700. Every other finding is as written below.
- **Fixed at 10:25 the same day, at Dimitar's word to tidy up while Ivan writes the shared changes: findings 13, 14, 16 and 20, and the size check of the left-out list.** (13) the second writer of `traffic.json` is deleted from `dimitar/data/agreement_files.py` with its one test and four helpers that nothing else used (about 70 lines); (14) a test plays the dates of Evros with Space to the last one, tries the arrows, the digit 2, Space on a button, and the press with the pointer (`dimitar/web/tests/views.test.js`); (16) a pasted address stops the player (seen in the browser: the run stopped and 26 Feb stayed on show); (20) a tag "15.000" is no longer read as 15; `dimitar/publish.py` ends with an error when `data.js` is over 20,000,000 bytes. 97 page tests and 216 data tests pass (one data test went with finding 13). Not done of Dimitar's side: 11, 12, 15, 17 and the label "Assumed" of the people in two recipes (it needs the folders built again).
- The scratch scripts of the readers are in the session's temporary folder (`audit-engine`, `audit-data`, `audit-web`); they may be gone later.

**What this repo does:** a flood closes roads; the data code prepares one folder per flood, the engine prices the detours of the counted traffic and writes a results file, and a static page shows it. **Load assumed:** one developer runs the scripts by hand on a laptop; one person opens the page from disk for a five-minute demonstration. No server, nothing stored about users.

## What held

- 40 engine tests, 9 calculator tests, 96 page tests and 217 data tests pass.
- A fresh run of the engine on today's Evros folder gives the stored figures (2,665 / 46,634 / 36,265 / 55,740). In all 1,347 Evros states the "likely" figure lies between the low and the high one.
- The three scenario folders, built again from the saved downloads into a scratch folder, are byte for byte the stored ones (`map.json`: the stored file is the new one plus the keys of the road map).
- The demonstration was replayed twice on the real `data.js` (through the view state, and through `app.js` with all views but the map): every step holds, the answer on 26 Feb gives at most 5,675 and the take-back 36,265; no "undefined" or "NaN" in any text; six broken addresses fall back to Evros, 19 Feb.
- The page uses no request and no storage; text from the data is never written as markup. `serve.py` refused twelve tries to read outside the served folder and listens on this computer only. The calculator stores and sends nothing.
- No unused function was found in the data code or the page.

## Must fix

1. **The business calculator always takes the first date** (`ivan/calc/business-page.js:L58` and `L70`)
   - **What this is:** The list "action to look at" of the calculator page, and the lookup of the chosen action.
   - **Problem:** The Evros file has 12 option rows: 3 ids on each of 4 dates. The list shows them without a date and the lookup finds by id, so it always takes the row of 19 Feb. A business with 20 trips a day on Soufli - Didymoteicho under "wait" sees 10.76 EUR; the row of 27 Feb gives 225.03 EUR.
   - **Fix:** Use the index of the row as the value and show the date in the label. Two lines.
   - **If we skip it:** Every business figure for 24, 26 and 27 Feb is the figure of 19 Feb. (Ran `business.js` on the real file; the lookup was read.)

## Should fix

2. **Space after a mouse click presses that button again** (`dimitar/web/js/app.js:L283-288`, `js/views/dom.js:L152-154`)
   - **What this is:** Space plays the dates, except when a button has the focus; after every redraw the page puts the focus back on the pressed button.
   - **Problem:** Click "Confirmed open", then press Space: the browser presses the focused button again, which now takes the answer back. The number jumps from 5,675 to 36,265 and nothing plays.
   - **Fix:** In `dom.button`, a press with the pointer leaves no focus behind: `if (event && event.detail > 0) { node.blur(); }` before `send(action)`. One line; keyboard presses keep their focus.
   - **If we skip it:** The answer can vanish in front of the jury. Until then: Space only as the first action (written into the demonstration script). (Ran; the fix is not tried in a browser.)

3. **On a wide window a tab press probably hides the panel and the top bar for a quarter of a second** (`dimitar/web/css/page.css:L817-819` and `L2762-2774`)
   - **What this is:** A change of tab or scenario uses the browser's glide between views; the map column has a name of its own so that it stands still.
   - **Problem:** In layout A the map column is fixed over the whole window with an opaque ground. A named part is painted above the rest during the glide, so the full-window map covers the panel and the top bar for about 260 ms.
   - **Fix:** One line inside the block of layout A: `.column-map { view-transition-name: none; }`.
   - **If we skip it:** The right panel may blink on the projector at every tab change. **Read only: not seen in a browser.** Ten seconds in full-screen Chrome settle it.

4. **The date slider cannot be dragged past one date** (`dimitar/web/js/views/headline.js:L143-157`)
   - **What this is:** A slider over the dates beside the play button.
   - **Problem:** It sends on every movement; the first step redraws the timeline and destroys the slider under the pointer, so the drag ends at the next date.
   - **Fix:** Listen to `change` in place of `input`. One word.
   - **If we skip it:** The slider looks broken if someone drags it. The date buttons and the arrow keys work. (Ran for the redraw; that the browser drops the drag is by reading.)

5. **A bridge that touches water for a few metres counts as "a bridge over the water", and that is 9,106 EUR a day on 27 Feb** (`dimitar/data/water.py:L279-281` and `L328`; read by `ivan/engine/status.py:L47-50`)
   - **What this is:** A road piece gets a flood row from 0.1 m of water. If the piece is a bridge, the row says `bridge_over_water`, and the engine calls every such row "unclear" before its 20 m rule; the Evros figures count unclear as closed.
   - **Problem:** On 27 Feb the bridge piece `1306748042-1306748337-0` (Agias Paraskevis street, the bypass in Didymoteicho, 167.6 m long) has 6.8 m in water. That alone makes it unclear. A piece that is no bridge would be open with 6.8 m. With this one row not flagged the day costs 46,634 in place of 55,740 EUR (ran the engine three times). Three rows of this kind exist: this one, the road 51 bridge on 27 Feb (5.5 m of 115.2 m; no effect on the cost) and one on 19 Feb (12.1 m of 67.2 m).
   - **Fix:** A decision of both developers first, because it changes the largest number on the page. Either the data work sets the flag only from 20 m of water or when the whole piece is in water (one line, one test, then the engine and the pack again), or the engine tests the 20 m before the bridge rule (then four short bridges that lie wholly in water turn open).
   - **If we skip it:** Nothing is wrong by the rule as written (rule P1: a bridge over water is unclear), and the page already shows this piece under "check first" for 27 Feb with exactly these two figures. But a question about that bridge needs the answer "6.8 metres at one end".

6. **A step of unknown length is counted as 0 days** (`ivan/calc/business.js:L113-L127`)
   - **What this is:** The loop that adds up days with no road and detour euros over the steps of an option.
   - **Problem:** Tsarevo's option "metal-bridge-as-announced" has `days: null`. The calculator multiplies by it and shows "0 EUR" and "0 days with no road".
   - **Fix:** At the top of the loop: for `step.days === null` mark both results unknown, add one line to the problems, and go on. Four lines and one test.
   - **If we skip it:** An option that nobody can cost looks free for the business. (Ran.)

7. **"Check first" stops with an error on two inputs, and its main branch has no test** (`ivan/engine/run.py:L573-L595`, `L615-L631`)
   - **What this is:** The code that says what is lost if we act on the wrong answer for an unclear road.
   - **Problem:** With an empty `options.json` and one unclear section it stops (`IndexError`). With one corridor of unknown traffic and two options it stops (`TypeError`). All 227 Evros entries and the one test take the same branch, so the branch "check this one first" never runs anywhere.
   - **Fix:** Return nothing from `_regret` for an empty list or a rank of `None`; one test with a two-option folder.
   - **If we skip it:** A folder like Tsarevo (traffic unknown) that gains one unclear bridge gives no results file. No real folder triggers it today. (Ran both cases on a copy of the worked example.)

8. **The corridor list of the calculator shows a raw id for the main town** (`ivan/calc/business-page.js:L53-L57`; cause in `ivan/engine/run.py:L663-L667`, `L694-L708`)
   - **What this is:** The list "road your vehicles use" names a corridor by its two end places.
   - **Problem:** The results file leaves the main town out of `places` and drops the names of the ends. Tsarevo shows "node-273488674 to Ahtopol", Gabrovo "node-31058174 to Shipka".
   - **Fix:** Pass `from_name` and `to_name` through in the traffic block; use them in the page. Three lines.
   - **If we skip it:** The one corridor of Tsarevo and of Gabrovo cannot be read by a business. Evros is fine. (Ran.)

9. **A negative figure is ignored but labelled "your figure"** (`ivan/calc/business-page.js:L30-L33`, `L88-L96`)
   - **What this is:** Reading the typed fields and naming where each unit value comes from.
   - **Problem:** Type -5 as cost per vehicle-hour: the calculator rightly uses the file's value, and still writes "(your figure, Declared)".
   - **Fix:** Let `entered()` return nothing for a value that is not zero or more. One line.
   - **If we skip it:** A wrong label of origin on a number, in a project whose point is the label. (Ran the arithmetic; the label was read.)

10. **A total that leaves out a corridor does not say so** (`ivan/engine/cost.py:L177-L186`, `ivan/engine/run.py:L370-L385`)
    - **What this is:** The detour total of a state when some corridor has no traffic figure.
    - **Problem:** If one corridor is priced and another is not, the total is the sum of the priced ones, and the count of the others is computed but never written to the file.
    - **Fix:** Write `corridors_without_traffic` into the totals of a state; the page can then say "at least". One line.
    - **If we skip it:** The first scenario with one counted and one uncounted road shows a part as the whole. No real folder has that mix today. (Ran on a copy of the worked example.)

11. **The checksum of a raw file is checked after the folder is already overwritten** (`dimitar/data/build_scenario.py:L1220-1241`; the check in `dimitar/data/agreement_files.py:L114-116`)
    - **What this is:** The recipe holds the checksum of the population tile and of two Eurostat tables; the build stops when the file on disk is another one.
    - **Problem:** The build writes nine files first and checks last. A wrong tile gives a new `places.json` from the wrong file, then the error, with the old `sources.json` beside it.
    - **Fix:** Compute the traffic rows and the source rows before the first write. About six lines move up; none is added.
    - **If we skip it:** After such an error the folder is half new; if the error is missed in a hurry, the packer packs it. (Ran with the checksum made wrong, into a scratch folder.)

12. **In Gabrovo 19 of 211 places are tied to a road junction 0.5 to 2.2 km away, and nothing says so** (`dimitar/data/people.py:L140-155`, `dimitar/data/build_scenario.py:L122-126`, `dimitar/data/roads.py:L89-97`)
    - **What this is:** Each place is tied to its nearest junction; the build keeps only the largest connected part of the road network.
    - **Problem:** Gabrovo loses 32 km of road in 27 small islands; eleven villages beside such a road are tied to a junction elsewhere (Lagat 2,219 m). The distance is computed and never written or checked.
    - **Fix:** One check and one note in the build that list the places more than 500 m from their junction. About five lines.
    - **If we skip it:** Nothing changes today (Gabrovo costs 0 on every option). Once an option cuts a part of the network, the 2,251 people of these places are counted from the wrong spot. Evros and Tsarevo have no such place. (Ran.)

13. **A second writer of `traffic.json` disagrees with the build** (`dimitar/data/agreement_files.py:L251-294`)
    - **What this is:** `add_to_folder()` and `main()` let the file run alone on a built folder; only two tests use them.
    - **Problem:** Run alone, it writes `traffic.json` without the station of each corridor and rewrites two other files in another layout.
    - **Fix:** Delete the two functions, the command in the docstring and the two tests. About 55 lines.
    - **If we skip it:** Someone follows the docstring on a stored folder and the station of a corridor is gone; one folder test would catch it, if run. (Ran into a scratch folder.)

14. **The player of the dates and the keys have no test** (`dimitar/web/js/app.js:L171-300`)
    - **What this is:** The timer that steps the dates, Space, the arrows, the digit keys and the listener of the address.
    - **Problem:** The stand-in page of the tests has no timer and ignores key listeners, so none of this runs in the 96 tests.
    - **Fix:** One test with a stand-in timer: press Space, run the timer four times, expect 24, 26, 27 Feb and then "not playing". About 25 lines.
    - **If we skip it:** A last-hour change of `app.js` can break the first move of the demonstration unseen. (The reader ran these steps by hand; they pass today.)

## Nice to have

15. **The lead number never rolls on Evros** (`dimitar/web/js/views/dom.js:L101-130`)
    - **What this is:** The lead number should count from its old value to the new one.
    - **Problem:** `roll` takes only plain whole numbers; every Evros lead text begins with "at most", so it returns at once.
    - **Fix:** Either roll the digits and keep the words before them (about 5 lines), or delete `roll` (about 35 lines).
    - **If we skip it:** Nothing is wrong on the screen. Do not announce a rolling number. (Ran.)

16. **A pasted address does not stop the player** (`dimitar/web/js/app.js:L323-328`)
    - **What this is:** A change of the part after "#" opens that view.
    - **Problem:** The timer goes on: the pasted date shows, and the next one 1.4 s later.
    - **Fix:** `stopPlayer();` as the first line of the handler.
    - **If we skip it:** It matters only if someone pastes an address while the dates play. (Ran.)

17. **Wiring kept for the server link that was put off; one helper written twice** (`dimitar/web/js/app.js:L105-119`, `L133-141`, `L330-364`; `js/views/map.js:L449-454` and `js/viewstate.js:L2753-2758`)
    - **What this is:** The hooks of `NextHour.app` exist only for `live.js`, which does nothing; `middle()` of the map view is a copy of `middleOf()` of the view state.
    - **Problem:** Nothing calls the hooks; the copy can drift, and a beacon and a ring would then stand on different points of one road.
    - **Fix:** After the upload: delete the hooks with `live.js` (about 50 lines); let the view state hand over the place of a beacon.
    - **If we skip it:** No effect today; about 55 lines to read for nothing.

18. **About half the run time of the engine recomputes routes that never change** (`ivan/engine/cost.py:L100-L109`)
    - **What this is:** For every state the engine builds the network with every road open again and searches its routes again.
    - **Problem:** Evros has 1,347 states, so half of the 2,694 builds and 8,082 searches repeat the same work.
    - **Fix:** Build the open network once and pass it in. About six lines.
    - **If we skip it:** A run before the upload takes about 110 s where about 60 s would do (the 60 s is an estimate).

19. **Twelve pieces are "slow" with 20 m or more of water of unknown depth** (`ivan/engine/status.py:L54-L57`)
    - **What this is:** The last step of the status rule: deep water closes, shallow water slows.
    - **Problem:** The engine does not read `depth_known_m`. A piece with 159.2 m in water and a depth known for 129.4 m comes out slow; the rule says that water of unknown depth closes. 3 pieces on 24 Feb, 9 on 27 Feb.
    - **Fix:** One more condition on the unknown metres.
    - **If we skip it:** Twelve pieces are drawn slow where the rule says closed. With them closed the detour cost of all four dates does not change by one euro. (Ran.)

20. **A population tag "15.000" is read as 15 people, labelled Observed** (`dimitar/data/people.py:L65-67`)
    - **What this is:** The reader of a population tag accepts a whole number, also one ending in ".0".
    - **Problem:** The pattern also accepts ".000", and a dot is the thousands mark in Greek and Bulgarian writing.
    - **Fix:** `(\.0+)?` becomes `(\.0)?`, and one case in the existing test.
    - **If we skip it:** No number is wrong today: no tag of the three areas has this form. It waits for the next area. (Ran the function; listed every tag.)

Three smaller findings are left out of the numbering: the list "sources" of `scenario.json` labels the people of a place "Assumed" for Tsarevo (all 19 are tags: Observed) and for Evros (34 Observed, 38 Modelled), one word in each recipe; nothing checks the limit of 20,000,000 bytes in `publish.py` (three lines; `data.js` has 1.8 MB of room, a fresh results file is itself 20,105,569 bytes); two timers of 800 ms in `js/views/map.js` are never cancelled.

## End

- **Verdict:** healthy for a proof of concept: no wrong number in the engine or on the page. First: fix 1 (Ivan), fix 2 (one line, the demonstration), look at 3 in a real browser, and decide 5 together.
- **Lean:** about -145 lines possible (13, 15 if deleted, 17), no dependency to remove.
- **Not checked:** anything in a real browser (the drawing of the map with Leaflet, finding 3 on the screen, the print view); `business.html` in a browser; the engine with unit values for Bulgaria (no such settings file exists); the routes against a second router; whether the water outline at the bypass bridge on 27 Feb is right on a real map; `map_extras.py` and `publish.py` were read, not run; licences. One-way streets are driven both ways (known).
