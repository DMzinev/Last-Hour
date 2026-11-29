// What it does: draws the field reports, one block per report: the crossing,
//   the kind of the report (measured, replayed from a record, or simulated),
//   what it says, the time, the reported position error, the satellite systems
//   used, the number of Galileo satellites with the engine's sentence on what
//   Galileo added and what that does not show (where the file holds them),
//   what the phone said about interference, and the engine's verdict with its
//   reason, both as the engine wrote them. A replayed written record shows
//   no phone lines it does not hold. A report that the file gives no label
//   says so, except a replayed record, whose kind line says it. It also
//   shows the note that nothing here claims a satellite signal was checked as
//   genuine. A results file without a list of reports says "not computed".
//   Only the reports of the date on show arrive; a sentence says when others
//   were left out because they hold on another date.
// What it reads: screen.reports of js/viewstate.js (dimitar/web/SCREEN.md,
//   section 11). A field the file leaves empty arrives as "not computed"
//   (for a replayed written record, a phone value arrives as null instead).
// What it gives: NextHour.views.reports(screen, send). It draws into the
//   element "view-reports". It sends no action, holds no arithmetic and never
//   reads the results file.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};
  var views = NextHour.views = NextHour.views || {};
  var dom = NextHour.dom;

  var SVG = "http://www.w3.org/2000/svg";

  // An element of the sky plot; a page without SVG (the test stand-in) gets
  // a plain element, which draws nothing and fails nothing.
  function svg(tag, className, attrs) {
    var doc = root.document;
    var node = doc && typeof doc.createElementNS === "function" ? doc.createElementNS(SVG, tag) : dom.el(tag, "");
    if (className) {
      node.setAttribute("class", className);
    }
    Object.keys(attrs || {}).forEach(function (key) { node.setAttribute(key, String(attrs[key])); });
    return node;
  }

  // The sky plot: rings at the horizon, 30 and 60 degrees up, a tick at the
  // north, and one mark per satellite where the screen object placed it.
  // Galileo is a diamond, every other system a dot; a used satellite is
  // filled, an unused one a ring (the stylesheet draws is-used / is-unused).
  function skyPlot(sky) {
    var plot = svg("svg", "sky-plot", { viewBox: "0 0 100 100", role: "img", "aria-label": sky.name });
    [45, 30, 15].forEach(function (radius) {
      plot.appendChild(svg("circle", "sky-ring", { cx: 50, cy: 50, r: radius }));
    });
    plot.appendChild(svg("path", "sky-north", { d: "M50 2 L50 8" }));
    sky.points.forEach(function (point) {
      var state = point.used ? "is-used" : "is-unused";
      var mark = point.galileo
        ? svg("path", "sky-sat-galileo " + state, {
          d: "M" + point.x + " " + (point.y - 4) + " L" + (point.x + 4) + " " + point.y + " L" + point.x + " " + (point.y + 4)
            + " L" + (point.x - 4) + " " + point.y + " Z"
        })
        : svg("circle", "sky-sat " + state, { cx: point.x, cy: point.y, r: 2.6 });
      var name = svg("title", "", {});
      name.textContent = point.name;
      mark.appendChild(name);
      plot.appendChild(mark);
    });
    return plot;
  }

  // Two thin bars of the geometry figure with and without Galileo; the
  // engine's sentence beside them says what the difference means.
  function hdopBars(hdop) {
    var box = dom.el("div", "hdop");
    [[hdop.with_name, hdop.with, hdop.with_width], [hdop.without_name, hdop.without, hdop.without_width]].forEach(function (one) {
      var row = dom.el("div", "hdop-row");
      row.appendChild(dom.el("span", "hdop-name", one[0]));
      var bar = dom.el("span", "hdop-bar");
      bar.style.width = one[2];
      bar.title = hdop.name + " " + one[1].text + ". " + one[1].title;
      row.appendChild(bar);
      box.appendChild(row);
    });
    return box;
  }

  function card(report) {
    var box = dom.el("li", "report");
    // With a sky: the plot and the engine's sentences lead the card, and the
    // label/value lines move into "Details".
    if (report.sky) {
      return skyCard(report, box);
    }

    box.appendChild(dom.el("h3", "item-heading", report.section_name || report.section));
    box.appendChild(dom.el("p", "report-kind", report.kind_text));
    box.appendChild(dom.el("p", "report-status", report.status_text));
    // What the report or record says, in its own words, where it says it.
    if (report.what_text) {
      box.appendChild(dom.el("p", "report-line", report.what_text));
    }

    box.appendChild(dom.line("report-line", "Time", report.time, "full"));
    // A replayed written record had no phone: a phone value it does not hold
    // arrives as null and its line is left out.
    if (report.error) {
      box.appendChild(dom.line("report-line", report.error_name, report.error, "full"));
    }
    if (report.satellites) {
      box.appendChild(dom.line("report-line", report.satellites_name, report.satellites, "full"));
    }
    if (report.galileo) {
      box.appendChild(dom.line("report-line", report.galileo_name, report.galileo, "full"));
    }
    // The engine's sentence on what Galileo added, as written, on a line of
    // its own right under the number of Galileo satellites; what those
    // figures do not show directly under it, muted like a note.
    if (report.galileo_sentence) {
      box.appendChild(dom.el("p", "report-line", report.galileo_sentence));
    }
    if (report.galileo_limits) {
      box.appendChild(dom.el("p", "report-line note", report.galileo_limits));
    }
    if (report.interference_text) {
      box.appendChild(dom.el("p", "report-line", report.interference_text));
    }
    // A report whose file gives it no label says so, always in sight.
    if (report.label_text) {
      box.appendChild(dom.el("p", "report-line fig-missing", report.label_text));
    }

    // The engine's verdict and its reason, as the engine wrote them.
    var verdict = dom.el("p", "report-verdict");
    verdict.appendChild(dom.el("span", "line-name", "Verdict of the calculation: "));
    var word = dom.el("span", "fig verdict-word", report.verdict.text);
    var about = [report.verdict.label, report.verdict.source].filter(Boolean).join(". Source: ");
    if (about) {
      word.title = about;
    }
    verdict.appendChild(word);
    box.appendChild(verdict);
    if (report.verdict.reason) {
      box.appendChild(dom.el("p", "report-line", report.verdict.reason));
    }
    return box;
  }

  function skyCard(report, box) {
    box.appendChild(dom.el("h3", "item-heading", report.section_name || report.section));
    box.appendChild(dom.el("p", "report-kind", report.kind_text + " · " + report.status_text));
    var galileo = dom.el("div", "report-galileo");
    var plot = dom.el("div", "sky-plot-box");
    plot.appendChild(skyPlot(report.sky));
    // The card is never only a picture: a key in words under the plot.
    if (report.sky.key_text) {
      plot.appendChild(dom.el("p", "note sky-key", report.sky.key_text));
    }
    galileo.appendChild(plot);
    var text = dom.el("div", "sky-text");
    if (report.galileo_sentence) {
      text.appendChild(dom.el("p", "galileo-sentence", report.galileo_sentence));
    } else {
      // Without the engine's sentence the facts of the record stay in sight,
      // so the word Galileo is on the card.
      [[report.satellites_name, report.satellites], [report.galileo_name, report.galileo]].forEach(function (pair) {
        if (pair[1]) {
          text.appendChild(dom.line("report-line", pair[0], pair[1], "full"));
        }
      });
    }
    if (report.sky.hdop) {
      text.appendChild(hdopBars(report.sky.hdop));
    }
    if (report.galileo_limits) {
      text.appendChild(dom.el("p", "galileo-limits", report.galileo_limits));
    }
    galileo.appendChild(text);
    box.appendChild(galileo);
    var details = dom.el("div", "report-details-body");
    if (report.what_text) {
      details.appendChild(dom.el("p", "report-line", report.what_text));
    }
    details.appendChild(dom.line("report-line", "Time", report.time, "full"));
    var detailPairs = [[report.error_name, report.error]];
    if (report.galileo_sentence) {
      detailPairs.push([report.satellites_name, report.satellites], [report.galileo_name, report.galileo]);
    }
    detailPairs.forEach(function (pair) {
      if (pair[1]) {
        details.appendChild(dom.line("report-line", pair[0], pair[1], "full"));
      }
    });
    if (report.interference_text) {
      details.appendChild(dom.el("p", "report-line", report.interference_text));
    }
    if (report.label_text) {
      details.appendChild(dom.el("p", "report-line fig-missing", report.label_text));
    }
    var verdict = dom.el("p", "report-verdict");
    verdict.appendChild(dom.el("span", "line-name", "Verdict of the calculation: "));
    verdict.appendChild(dom.el("span", "fig verdict-word", report.verdict.text));
    details.appendChild(verdict);
    if (report.verdict.reason) {
      details.appendChild(dom.el("p", "report-line", report.verdict.reason));
    }
    box.appendChild(dom.folded("report-details", report.sky.details_heading, details));
    return box;
  }

  views.reports = function (screen, send) {
    var mount = dom.mount("view-reports");
    if (!mount) {
      return;
    }
    var view = screen.reports;
    // Without a results file the records of the scenario folder are drawn by
    // js/views/records.js, and this place is hidden.
    if (!dom.showMount(mount, view.show)) {
      return;
    }
    dom.clear(mount);

    mount.appendChild(dom.el("h2", "section-heading", view.heading));
    if (view.empty_text) {
      mount.appendChild(dom.el("p", "note", view.empty_text));
    }
    // The reports that hold on another date are left out; one sentence says so.
    if (view.other_dates_text) {
      mount.appendChild(dom.el("p", "note", view.other_dates_text));
    }
    // A report that holds on another date: one line and a button to that date.
    if (view.elsewhere && typeof send === "function") {
      var away = dom.el("p", "reports-elsewhere", view.elsewhere.text + " ");
      away.appendChild(dom.button(view.elsewhere.button, "text-button reports-elsewhere-go", view.elsewhere.action, send, "reports:elsewhere"));
      mount.appendChild(away);
    }

    var list = dom.el("ul", "report-list");
    view.cards.forEach(function (report) {
      list.appendChild(card(report));
    });
    mount.appendChild(list);

    if (view.honesty_note) {
      mount.appendChild(dom.el("p", "note", view.honesty_note));
    }
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
