// What it does: draws the records of a scenario folder that has no results
//   file yet, one block per record: what it is about, the kind (a written
//   record replayed, a simulated what-if, or a measured field report), the
//   status it gives, its date or time, on which dates it holds, who speaks,
//   the dated events, the numbers of days, what a phone reported (position
//   error, satellite systems, Galileo satellites) where the record holds it,
//   how it was placed on the map, and its source. A long source is folded
//   behind one line. It also shows the note that nothing here claims a
//   satellite signal was checked as genuine.
//   For a scenario with a results file this place is hidden: the field
//   reports of the results file are drawn by js/views/reports.js.
// What it reads: screen.records of js/viewstate.js (dimitar/web/SCREEN.md,
//   section 17). A value the record leaves empty arrives as "not computed".
// What it gives: NextHour.views.records(screen, send). It draws into the
//   element "view-records". It sends no action, holds no arithmetic and never
//   reads a file.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};
  var views = NextHour.views = NextHour.views || {};
  var dom = NextHour.dom;

  function card(record) {
    var box = dom.el("li", "report record");
    if (!record.holds_now) {
      box.classList.add("record-other-date");
    }

    box.appendChild(dom.el("h3", "item-heading", record.title));
    box.appendChild(dom.el("p", "report-kind", record.kind_text));
    box.appendChild(dom.el("p", "report-status", record.status_text));
    // The date or time: a number with its label and source where the record
    // has a label; otherwise plain text, as the record writes it, beside the
    // line that says the label is missing.
    if (record.time) {
      box.appendChild(dom.line("report-line", record.time_name, record.time, "full"));
    } else {
      var time = dom.el("p", "report-line");
      time.appendChild(dom.el("span", "line-name", [record.time_name, ": "].join("")));
      time.appendChild(dom.el("span", "", record.time_text));
      box.appendChild(time);
    }
    if (record.label_text) {
      box.appendChild(dom.el("p", "report-line fig-missing", record.label_text));
    }
    box.appendChild(dom.el("p", "report-line", record.holds_text));
    if (record.reliability_text) {
      box.appendChild(dom.el("p", "report-line", record.reliability_text));
    }

    if (record.events.length) {
      var events = dom.el("ul", "record-events");
      record.events.forEach(function (event) {
        var entry = dom.el("li", "record-event");
        entry.appendChild(dom.el("span", event.dated ? "event-date" : "event-date fig-missing", event.date_text));
        entry.appendChild(dom.el("span", "event-text", event.text));
        events.appendChild(entry);
      });
      box.appendChild(events);
    }

    record.days.forEach(function (row) {
      box.appendChild(dom.line("report-line", row.name, row.value, "full"));
    });
    record.phone.forEach(function (row) {
      box.appendChild(dom.line("report-line", row.name, row.value, "full"));
    });
    if (record.interference_text) {
      box.appendChild(dom.el("p", "report-line", record.interference_text));
    }
    record.notes.forEach(function (note) {
      var line = dom.el("p", "report-line");
      line.appendChild(dom.el("span", "line-name", [note.name, ": "].join("")));
      line.appendChild(dom.el("span", "", note.text));
      box.appendChild(line);
    });

    if (record.place_text) {
      var place = dom.el("p", "report-line", record.place_text);
      if (record.place_title) {
        place.title = record.place_title;
        place.classList.add("fig");
      }
      box.appendChild(place);
    }
    if (record.on_map_text) {
      box.appendChild(dom.el("p", "report-line", record.on_map_text));
    }

    if (record.source_text) {
      var source = dom.el("p", "record-source", record.source_text);
      if (record.source_folded) {
        box.appendChild(dom.folded("record-fold", record.source_name, source));
      } else {
        var line = dom.el("p", "report-line");
        line.appendChild(dom.el("span", "line-name", [record.source_name, ": "].join("")));
        line.appendChild(dom.el("span", "", record.source_text));
        box.appendChild(line);
      }
    }
    return box;
  }

  views.records = function (screen) {
    var mount = dom.mount("view-records");
    if (!mount) {
      return;
    }
    var view = screen.records;
    if (!dom.showMount(mount, view.show)) {
      return;
    }
    dom.clear(mount);

    mount.appendChild(dom.el("h2", "section-heading", view.heading));
    if (view.intro) {
      mount.appendChild(dom.el("p", "section-intro", view.intro));
    }
    if (view.empty_text) {
      mount.appendChild(dom.el("p", "note", view.empty_text));
    }
    // What the chosen date itself says: closures without a place on the map,
    // and records whose state on this date is not stated.
    [view.not_placed_text, view.not_stated_text].forEach(function (text) {
      if (text) {
        mount.appendChild(dom.el("p", "note", text));
      }
    });

    var list = dom.el("ul", "report-list");
    view.cards.forEach(function (record) {
      list.appendChild(card(record));
    });
    mount.appendChild(list);

    if (view.honesty_note) {
      mount.appendChild(dom.el("p", "note", view.honesty_note));
    }
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
