// What it does: draws the top of the page and the lead number.
//   Top: the name of the app, the scenario switch (past, present, future: the
//   pillar word stands before the name of a scenario that has a story), the
//   name of the scenario, the banner ("Real event" or "Hypothetical
//   scenario"), the date switch and the one-sentence notice of test data.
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
    mount.appendChild(bar);

    mount.appendChild(dom.el("h1", "page-heading", screen.banner.name || screen.page.title));

    var banner = dom.el("p", "banner", screen.banner.text);
    if (screen.banner.hypothetical) {
      banner.classList.add("banner-hypothetical");
    }
    mount.appendChild(banner);

    if (screen.dates.show) {
      mount.appendChild(switchRow("Date", screen.dates.items, "label", send));
    }

    // Test data: one short sentence, and nothing of the file's own long note.
    if (screen.notice.on) {
      mount.appendChild(dom.el("p", "notice", screen.notice.text));
    }
  }

  function drawLead(screen) {
    var mount = dom.mount("view-lead");
    if (!mount) {
      return;
    }
    dom.clear(mount);
    var lead = screen.lead;

    mount.appendChild(dom.el("h2", "section-heading", lead.heading));

    var number = dom.el("p", "lead-number");
    number.appendChild(dom.figure(lead.value, "lead-value", "text"));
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

    mount.appendChild(dom.el("p", "lead-sentence", lead.sentence));
    // What the lead number counts, in one sentence.
    if (lead.meaning) {
      mount.appendChild(dom.el("p", "note lead-meaning", lead.meaning));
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

    // The second numbers stand beside the lead number, each on its own line;
    // none of them is added to another.
    var second = dom.el("ul", "second");
    screen.second.forEach(function (item) {
      var row = dom.el("li", "second-item");
      row.appendChild(dom.figure(item.value, "second-value", "full"));
      row.appendChild(dom.el("span", "second-name", item.name));
      if (item.range && item.value.computed) {
        var low = dom.el("span", "second-range");
        low.appendChild(dom.el("span", "line-name", "Low to high: "));
        low.appendChild(dom.figure(item.range, "", "full"));
        row.appendChild(low);
      }
      if (item.note) {
        row.appendChild(dom.el("span", "second-note", item.note));
      }
      second.appendChild(row);
    });
    mount.appendChild(second);

    // The sentence that must be on the page: what the euros are and are not.
    mount.appendChild(dom.el("p", "scope-line", lead.scope));

    var caseLine = dom.el("p", "case-line", screen.case_line.text);
    if (screen.case_line.answered) {
      caseLine.classList.add("case-answered");
    }
    mount.appendChild(caseLine);
  }

  views.headline = function (screen, send) {
    drawTop(screen, send);
    drawLead(screen);
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
