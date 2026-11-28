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
    // The language of the page: a plain link to the same page in the other
    // language, keeping the choices of the address.
    var language = screen.page.language;
    if (language && language.text) {
      var other = dom.el("a", "top-link language-link", language.text);
      var kept = root.location && root.location.hash ? root.location.hash : "";
      other.setAttribute("href", language.href + kept);
      other.title = language.hint;
      bar.appendChild(other);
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
      main.setAttribute("data-panel", panels.chosen);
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

  // One option of the answer line: its name, its detour cost and the days
  // that cost is counted over, all as the options list gives them.
  function answerOption(label, option, className, noRouteName) {
    var row = dom.el("p", className);
    row.appendChild(dom.el("span", "line-name", label + " "));
    row.appendChild(dom.el("strong", "answer-name", option.name));
    row.appendChild(dom.space());
    row.appendChild(dom.figure(option.cost, "answer-cost", "full"));
    if (option.period && option.period.computed) {
      row.appendChild(dom.space());
      row.appendChild(dom.figure(option.period, "answer-period", "full"));
    }
    // The count that the order rests on, beside the cost: a count, not euros.
    row.appendChild(dom.el("span", "line-name answer-noroute", "; " + noRouteName + ": "));
    row.appendChild(dom.figure(option.no_route, "answer-noroute-value", "full"));
    return row;
  }

  // The answer in one line, above the lead number.
  function drawAnswer(mount, answer, send) {
    if (!answer || !answer.show) {
      return;
    }
    var box = dom.el("div", "answer-line");
    box.appendChild(dom.el("h2", "section-heading", answer.heading));
    box.appendChild(answerOption(answer.best_label, answer.best, "answer-best", answer.no_route_name));
    if (answer.next) {
      box.appendChild(answerOption(answer.next_label, answer.next, "answer-next", answer.no_route_name));
    }
    box.appendChild(dom.el("p", "note answer-note", answer.note));
    box.appendChild(dom.button(answer.action_text, "text-button answer-more", answer.action, send, "answer:more"));
    mount.appendChild(box);
  }

  function drawLead(screen, send) {
    var mount = dom.mount("view-lead");
    if (!mount) {
      return;
    }
    dom.clear(mount);
    var lead = screen.lead;

    drawAnswer(mount, screen.answer_line, send);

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
    if (lead.at_most_note) {
      mount.appendChild(dom.el("p", "note at-most-note", lead.at_most_note));
    }
    if (lead.how_known) {
      mount.appendChild(dom.el("p", "note how-known", lead.how_known));
    }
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
        low.appendChild(dom.el("span", "line-name", item.range_name + ": "));
        low.appendChild(dom.figure(item.range, "", "full"));
        row.appendChild(low);
      }
      second.appendChild(row);
    });
    mount.appendChild(second);

    // The detour cost of every date, side by side; a press chooses the date.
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
    drawDates(screen, send);
    drawTabs(screen, send);
    drawLead(screen, send);
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
