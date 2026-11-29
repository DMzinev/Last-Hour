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

  function card(report) {
    var box = dom.el("li", "report");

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

  views.reports = function (screen) {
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
