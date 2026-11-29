// What it does: draws the top of the page and the lead number.
//   Top: the name of the app, the scenario switch (past, present, future: the
//   pillar word stands before the name of a scenario that has a story), the
//   name of the scenario, the banner ("Real event" or "Hypothetical
//   scenario") and the one-sentence notice of test data.
//   Dates: the timeline under the map, one button per date.
//   Tabs: the row of tabs of the right side ("Now", "Check first", "Options",
//   "Records", "Numbers and sources"); it writes the tab on show on the
//   element "view-main", and the stylesheet hides the parts of the others.
//   Lead: the lead number (the people cut off when there are any, otherwise
//   the detour cost per day) with its sentence and, for a cost, its range;
//   the second numbers beside it (vehicles a day with no route, output
//   exposed as an upper bound, detour cost, extra minutes on the main
//   corridor), each on its own line; and the line that says which case is on
//   show. For a scenario whose calculation has not run, the lead says so in
//   one line and shows no cost.
// What it reads: the screen object of js/viewstate.js (dimitar/web/SCREEN.md,
//   sections 4 to 7). It never reads the results file.
// What it gives: NextHour.views.headline(screen, send). It draws into the
//   elements "view-top" and "view-lead" and sends the action of a switch
//   button on a click. It holds no arithmetic and keeps no choice.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};
  var views = NextHour.views = NextHour.views || {};
  var dom = NextHour.dom;

  // A switch: text buttons, the current one underlined. An item may carry a
  // word that stands before its text (the pillar of a scenario).
  function switchRow(name, items, textField, send) {
    var nav = dom.el("nav", "switch");
    nav.setAttribute("aria-label", name);
    nav.appendChild(dom.el("span", "switch-label", name));
    items.forEach(function (item) {
      var key = [name, item.id].join(":");
      var button = dom.button(item[textField], "text-button switch-button", item.action, send, key, item.chosen);
      if (item.pillar_text) {
        dom.clear(button);
        button.appendChild(dom.el("span", "switch-pillar", item.pillar_text));
        button.appendChild(dom.space());
        button.appendChild(dom.el("span", "switch-name", item[textField]));
      }
      if (item.chosen) {
        button.classList.add("is-current");
      }
      nav.appendChild(button);
    });
    return nav;
  }

  // The words of the button that hides the panel of layout A.
  var PANEL_HIDE = "Hide the panel";
  var PANEL_SHOW = "Show the panel";

  // The words of two switches that are off when the page opens (suggestions
  // of 29 Nov 2026): a light look, and a backdrop of relief, rivers, lakes
  // and woods under the map. Like the hidden panel, each is how the page is
  // drawn, not a choice of the data: a class on the root element.
  var LOOK_LIGHT = "Light look";
  var LOOK_DARK = "Dark look";
  var LAND_SHOW = "Show relief, rivers, woods";
  var LAND_HIDE = "Hide relief, rivers, woods";

  function tell(name) {
    if (typeof root.dispatchEvent === "function" && typeof root.Event === "function") {
      root.dispatchEvent(new root.Event(name));
    }
  }

  // An address may ask for them from the start: "?look=light" and "?land=on"
  // before the "#" part.
  (function () {
    var rootNode = root.document && root.document.documentElement;
    var asked = root.location && typeof root.location.search === "string" ? root.location.search : "";
    if (rootNode && rootNode.classList) {
      if (/[?&]look=light(&|$)/.test(asked)) { rootNode.classList.add("look-light"); }
      if (/[?&]land=on(&|$)/.test(asked)) { rootNode.classList.add("backdrop-on"); }
    }
  }());

  function drawTop(screen, send) {
    var mount = dom.mount("view-top");
    if (!mount) {
      return;
    }
    dom.clear(mount);

    var bar = dom.el("div", "topbar");
    bar.appendChild(dom.el("p", "brand", screen.page.title));
    if (screen.scenarios.length) {
      bar.appendChild(switchRow("Scenario", screen.scenarios, "name", send));
    }
    // The business calculator is a page of its own: a plain link, whose
    // address is a constant of the page, never a text of the data.
    var calculator = screen.page.calculator;
    if (calculator) {
      var link = dom.el("a", "top-link", calculator.text);
      link.setAttribute("href", calculator.href);
      link.title = calculator.hint;
      bar.appendChild(link);
    }
    // On a wide window the map fills the window and the tabs sit in a panel
    // on the right. This button hides the panel and shows it again. Whether
    // it is hidden is how the page is drawn, not a choice: it is kept as a
    // class on the root element, so that it survives every redraw, and the
    // map is told, so that it can use the room.
    var rootNode = root.document && root.document.documentElement;
    if (rootNode && rootNode.classList) {
      var panelHidden = rootNode.classList.contains("panel-hidden");
      var toggle = dom.button(panelHidden ? PANEL_SHOW : PANEL_HIDE, "panel-toggle", null, function () {
        rootNode.classList.toggle("panel-hidden");
        var nowHidden = rootNode.classList.contains("panel-hidden");
        toggle.textContent = nowHidden ? PANEL_SHOW : PANEL_HIDE;
        toggle.setAttribute("aria-expanded", String(!nowHidden));
        if (typeof root.dispatchEvent === "function" && typeof root.Event === "function") {
          root.dispatchEvent(new root.Event("nexthour:layout"));
        }
      }, "panel:toggle");
      toggle.setAttribute("aria-expanded", String(!panelHidden));
      toggle.setAttribute("aria-controls", "view-side");
      bar.appendChild(toggle);

      var light = rootNode.classList.contains("look-light");
      var look = dom.button(light ? LOOK_DARK : LOOK_LIGHT, "look-toggle", null, function () {
        rootNode.classList.toggle("look-light");
        var nowLight = rootNode.classList.contains("look-light");
        look.textContent = nowLight ? LOOK_DARK : LOOK_LIGHT;
        look.setAttribute("aria-pressed", String(nowLight));
        tell("nexthour:backdrop");   // the picture of the relief follows the look
      }, "look:toggle", light);
      look.title = "Light colours for the page. The dark look is the page's own.";
      bar.appendChild(look);

      var landOn = rootNode.classList.contains("backdrop-on");
      var land = dom.button(landOn ? LAND_HIDE : LAND_SHOW, "look-toggle", null, function () {
        rootNode.classList.toggle("backdrop-on");
        var nowOn = rootNode.classList.contains("backdrop-on");
        land.textContent = nowOn ? LAND_HIDE : LAND_SHOW;
        land.setAttribute("aria-pressed", String(nowOn));
        tell("nexthour:backdrop");
      }, "land:toggle", landOn);
      land.title = "A backdrop under the map: relief from the Copernicus elevation model, rivers, lakes and woods from OpenStreetMap. No number uses it.";
      bar.appendChild(land);
    }
    mount.appendChild(bar);

    mount.appendChild(dom.el("h1", "page-heading", screen.banner.name || screen.page.title));

    var banner = dom.el("p", "banner", screen.banner.text);
    if (screen.banner.hypothetical) {
      banner.classList.add("banner-hypothetical");
    }
    mount.appendChild(banner);


    // Test data: one short sentence, and nothing of the file's own long note.
    if (screen.notice.on) {
      mount.appendChild(dom.el("p", "notice", screen.notice.text));
    }
  }

  // The dates as a timeline under the map: one button per date, in the order
  // of the file, each with its label in two lines. The chosen one is marked.
  // A scenario with one date has no timeline.
  function drawDates(screen, send) {
    var mount = dom.mount("view-dates");
    if (!mount) {
      return;
    }
    var dates = screen.dates;
    if (!dom.showMount(mount, dates.show)) {
      return;
    }
    dom.clear(mount);
    mount.setAttribute("aria-label", dates.name);
    // The player: one button that shows the dates one after another, and a
    // slider over them. Both only press the date buttons below; the wiring
    // (js/app.js) holds the timer.
    var player = NextHour.player;
    if (player) {
      var bar = dom.el("div", "player");
      var playText = player.playing ? "Pause" : "Play the dates";
      var play = dom.button(playText, "player-button", null, function () { player.toggle(); }, "player:toggle", player.playing);
      play.title = "Shows the dates one after another (Space). Left and right arrows: the date before and after.";
      if (player.playing) {
        play.classList.add("is-on");
      }
      bar.appendChild(play);
      var slider = dom.el("input", "player-slider");
      slider.type = "range";
      slider.min = "0";
      slider.max = String(dates.items.length - 1);
      slider.step = "1";
      dates.items.forEach(function (item, index) { if (item.chosen) { slider.value = String(index); } });
      slider.setAttribute("aria-label", dates.name);
      slider.setAttribute("data-key", "player:slider");
      // "change", not "input": the page moves when the slider is let go. A
      // redraw at every step would take the slider from under the pointer
      // and end the drag at the next date.
      slider.addEventListener("change", function () {
        var item = dates.items[Number(slider.value)];
        if (item && !item.chosen) {
          send(item.action);
        }
      });
      bar.appendChild(slider);
      mount.appendChild(bar);
    }
    var list = dom.el("div", "timeline-dates");
    dates.items.forEach(function (item) {
      var key = [dates.name, item.id].join(":");
      var button = dom.button("", "date-button", item.action, send, key, item.chosen);
      button.appendChild(dom.el("span", "date-main", item.main));
      if (item.sub) {
        button.appendChild(dom.el("span", "date-sub", item.sub));
      }
      if (item.chosen) {
        button.classList.add("is-current");
      }
      list.appendChild(button);
    });
    mount.appendChild(list);
  }

  // Whose data this is, in sight under the map on every tab: the flood map of
  // the date with its provider, the other providers, a measured field report;
  // and one button that opens the full list of sources.
  function drawCredits(screen, send) {
    var mount = dom.mount("view-credits");
    if (!mount) {
      return;
    }
    dom.clear(mount);
    var credits = screen.credits;
    if (!dom.showMount(mount, credits.show)) {
      return;
    }
    credits.lines.forEach(function (line) {
      mount.appendChild(dom.el("p", "map-credit map-credit-" + line.kind, line.text));
    });
    mount.appendChild(dom.button(credits.button.text, "text-button map-credit-button", credits.button.action, send, credits.button.key));
  }

  // The tabs of the right side: one part of the page is on show at a time,
  // and the map stays in sight. The name of the part on show is written on
  // the main element; the stylesheet hides the parts of the other tabs.
  function drawTabs(screen, send) {
    var mount = dom.mount("view-tabs");
    if (!mount) {
      return;
    }
    dom.clear(mount);
    var panels = screen.panels;
    var main = dom.mount("view-main");
    if (main && main.setAttribute) {
      // Another tab: the part that comes into sight rises in briefly (the
      // stylesheet does it, and does nothing for a person who asked for less
      // motion). The mark is taken away again, so that a redraw of the same
      // tab moves nothing.
      if (main.getAttribute("data-panel") !== panels.chosen && main.classList && typeof root.setTimeout === "function") {
        main.classList.add("panel-enter");
        root.setTimeout(function () { main.classList.remove("panel-enter"); }, 450);
      }
      main.setAttribute("data-panel", panels.chosen);
    }
    // The lines under the tabs (what the euros are; that an answer is on
    // show), on the tabs where the lead block is out of sight.
    var notes = dom.mount("view-tabnotes");
    if (notes) {
      dom.clear(notes);
      if (dom.showMount(notes, panels.notes.length > 0)) {
        panels.notes.forEach(function (note) {
          notes.appendChild(dom.el("p", note.kind === "answer" ? "case-line case-answered" : "scope-line", note.text));
        });
      }
    }
    // One tab only: nothing to choose, so no row of tabs.
    if (!dom.showMount(mount, panels.items.length > 1)) {
      return;
    }
    panels.items.forEach(function (item) {
      var key = [panels.name, item.id].join(":");
      var button = dom.button(item.text, "text-button switch-button tab-button", item.action, send, key, item.chosen);
      if (item.chosen) {
        button.classList.add("is-current");
      }
      mount.appendChild(button);
    });
  }

  // The lead number that was drawn last: where the next one rolls from.
  var lastLead = { key: null, text: null };

  function drawLead(screen, send) {
    var mount = dom.mount("view-lead");
    if (!mount) {
      return;
    }
    dom.clear(mount);
    var lead = screen.lead;

    mount.appendChild(dom.el("h2", "section-heading", lead.heading));

    var number = dom.el("p", "lead-number");
    var leadFigure = dom.figure(lead.value, "lead-value", "text");
    number.appendChild(leadFigure);
    // The lead number rolls from the value that stood here before, when both
    // are of the same scenario and the same kind of number.
    var rollKey = [screen.chosen.scenario, lead.heading].join("|");
    if (lastLead.key === rollKey && lead.value.computed) {
      dom.roll(leadFigure, lastLead.text, lead.value.text);
    }
    lastLead = { key: rollKey, text: lead.value.computed ? lead.value.text : null };
    if (lead.value.unit) {
      number.appendChild(dom.el("span", "lead-unit", lead.value.unit));
    }
    mount.appendChild(number);

    // No results file yet: one clear line, the words of the date, and no
    // number of any kind.
    if (!lead.calculated) {
      mount.appendChild(dom.el("p", "no-calculation", lead.no_calculation_text));
      if (lead.sentence) {
        mount.appendChild(dom.el("p", "lead-sentence", lead.sentence));
      }
      return;
    }

    // The order of the lead block: the number; the date; the answer on show
    // (when there is one); the range; the label of the number; what the euros
    // are (for a cost); what the number counts; what it rests on; the cost of
    // every date; the second numbers; the corridors. Blocks are moved, never
    // reworded: the words and the numbers are the screen object's.
    mount.appendChild(dom.el("p", "lead-sentence", lead.sentence));

    // The line that says which case is on show. An answer of the user changes
    // the number above, so it is said directly under it; without an answer
    // the line closes the block.
    function drawCaseLine() {
      var caseLine = dom.el("p", "case-line", screen.case_line.text);
      if (screen.case_line.answered) {
        caseLine.classList.add("case-answered");
      }
      mount.appendChild(caseLine);
    }
    if (screen.case_line.answered) {
      drawCaseLine();
    }

    // The range of the lead number: a cost has one, a count of people has none.
    if (lead.range && lead.range_text) {
      var range = dom.el("p", "lead-range");
      var rangeText = dom.el("span", "fig", lead.range_text);
      rangeText.title = lead.range.title;
      if (lead.range.computed === false) {
        rangeText.classList.add("fig-missing");
      }
      range.appendChild(rangeText);
      mount.appendChild(range);
    }

    // How we know the lead number: the label the file gives it, in sight and
    // not only as hover text. A number without a label in the file gets no line.
    if (lead.value.computed && lead.value.label) {
      mount.appendChild(dom.line("lead-label", lead.label_name, lead.value, "label"));
    }

    // The sentence that must be on the page: what the euros are and are not.
    // Under a cost it stands with the number; under a count of people it
    // would read as if people were a cost, so there it closes the block.
    if (lead.kind === "cost") {
      mount.appendChild(dom.el("p", "scope-line", lead.scope));
    }

    // What the lead number counts, in one sentence.
    if (lead.meaning) {
      mount.appendChild(dom.el("p", "note lead-meaning", lead.meaning));
    }

    // What the lead number rests on: said in sight, right under the number.
    var rests = screen.rests_on;
    if (rests && rests.show) {
      var restsBox = dom.el("div", "rests");
      restsBox.appendChild(dom.el("h3", "item-heading", rests.heading));
      var restsList = dom.el("ul", "rests-list");
      rests.notes.forEach(function (note) {
        restsList.appendChild(dom.el("li", "rests-note", note));
      });
      restsBox.appendChild(restsList);
      mount.appendChild(restsBox);
    }

    // The second numbers stand beside the lead number, each on its own line;
    // none of them is added to another. Drawn after the cost of every date.
    function drawSecond() {
      var second = dom.el("ul", "second");
      screen.second.forEach(function (item) {
        var row = dom.el("li", "second-item");
        row.appendChild(dom.figure(item.value, "second-value", "full"));
        // The short words beside the number; the full sentence is their hover text.
        // A number that is not computed has no unit before the words, so its
        // full name is written.
        var name = dom.el("span", "second-name", item.value.computed === false ? item.name : (item.label || item.name));
        if (item.hint) {
          name.title = item.hint;
          name.classList.add("has-hint");
        }
        row.appendChild(name);
        if (item.range && item.value.computed) {
          var low = dom.el("span", "second-range");
          low.appendChild(dom.el("span", "line-name", "Low to high: "));
          low.appendChild(dom.figure(item.range, "", "full"));
          row.appendChild(low);
        }
        second.appendChild(row);
      });
      mount.appendChild(second);
    }

    // The corridors of the state on show: where the cost comes from.
    function drawCorridors() {
      var corridors = screen.corridors;
      if (corridors && corridors.show) {
        var corridorBox = dom.el("div", "corridors");
        corridorBox.appendChild(dom.el("h3", "item-heading", corridors.heading));
        var corridorList = dom.el("ul", "corridor-list");
        corridors.rows.forEach(function (row) {
          var entry = dom.el("li", "corridor");
          var head = dom.el("p", "corridor-head");
          head.appendChild(dom.el("span", "corridor-name", row.name));
          head.appendChild(dom.figure(row.vehicles, "corridor-vehicles", "full"));
          entry.appendChild(head);
          if (!row.has_route) {
            entry.appendChild(dom.el("p", "corridor-line", row.no_route_text));
          } else {
            var detour = dom.el("p", "corridor-line");
            detour.appendChild(dom.figure(row.minutes, "", "full"));
            detour.appendChild(dom.el("span", "line-name", ", "));
            detour.appendChild(dom.figure(row.km, "", "full"));
            entry.appendChild(detour);
            entry.appendChild(dom.line("corridor-line", row.lost_name, row.lost, "full"));
            entry.appendChild(dom.line("corridor-line", row.km_cost_name, row.km_cost, "full"));
          }
          corridorList.appendChild(entry);
        });
        corridorBox.appendChild(corridorList);
        corridorBox.appendChild(dom.el("p", "note", corridors.note));
        mount.appendChild(corridorBox);
      }
    }

    // The detour cost of every date, side by side; a press chooses the date.
    // It follows what the number rests on: how the number moved over the dates.
    var strip = screen.strip;
    if (strip && strip.show) {
      var stripBox = dom.el("div", "strip");
      stripBox.appendChild(dom.el("h3", "item-heading", strip.heading));
      var stripList = dom.el("ul", "strip-list");
      strip.rows.forEach(function (row) {
        var entry = dom.el("li", "");
        var key = [strip.name, row.id].join(":");
        var button = dom.button("", "strip-row", row.action, send, key, row.chosen);
        button.title = row.label;
        if (row.chosen) {
          button.classList.add("is-current");
        }
        button.appendChild(dom.el("span", "strip-date", row.main));
        var track = dom.el("span", "strip-track");
        var bar = dom.el("span", "strip-bar");
        bar.style.width = row.width;
        track.appendChild(bar);
        button.appendChild(track);
        button.appendChild(dom.figure(row.value, "strip-value", "full"));
        entry.appendChild(button);
        stripList.appendChild(entry);
      });
      stripBox.appendChild(stripList);
      stripBox.appendChild(dom.el("p", "note", strip.note));
      mount.appendChild(stripBox);
    }

    drawSecond();
    drawCorridors();

    if (lead.kind !== "cost") {
      mount.appendChild(dom.el("p", "scope-line", lead.scope));
    }
    if (!screen.case_line.answered) {
      drawCaseLine();
    }
  }

  views.headline = function (screen, send) {
    drawTop(screen, send);
    drawDates(screen, send);
    drawCredits(screen, send);
    drawTabs(screen, send);
    drawLead(screen, send);
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
