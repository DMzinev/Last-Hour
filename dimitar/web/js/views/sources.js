// What it does: draws where the numbers come from: the sentence "detour cost,
//   one part of the indirect loss" with what is not counted; the source list
//   (for a results file: provider, address, licence, day of download; for a
//   scenario folder: label, what it covers, source); the notes of a scenario
//   folder that were written for the screen; the inputs of the calculation
//   (most likely value, low to high, and the note of the input); and the
//   traffic of each corridor (vehicles per day, low to high, the kind of
//   value, the provider; the rows of the gravity estimate folded). For a scenario folder without a traffic file, its
//   traffic counts.
// What it reads: screen.sources and screen.page of js/viewstate.js
//   (dimitar/web/SCREEN.md, sections 4 and 13).
// What it gives: NextHour.views.sources(screen, send). It draws into the
//   element "view-sources". It sends no action, holds no arithmetic and never
//   reads the results file.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};
  var views = NextHour.views = NextHour.views || {};
  var dom = NextHour.dom;

  // The two-column source list. Left: the provider (a results file) or the
  // label (a scenario folder). Right: the lines that the view state prepared.
  function sourceList(rows) {
    var list = dom.el("dl", "source-list");
    rows.forEach(function (row) {
      var label = dom.el("dt", "source-label", row.label);
      var what = dom.el("dd", "source-what");
      if (row.title) {
        what.title = row.title;
      }
      what.appendChild(dom.el("span", "source-covers", row.what));
      if (row.source) {
        what.appendChild(dom.el("span", "source-from", row.source));
      }
      row.details.forEach(function (detail) {
        what.appendChild(dom.el("span", "source-from", detail));
      });
      list.appendChild(label);
      list.appendChild(what);
    });
    return list;
  }

  function inputs(view) {
    var box = dom.el("div", "sources-block");
    box.appendChild(dom.el("h3", "item-heading", view.heading));

    var table = dom.el("table", "input-table");
    table.setAttribute("aria-label", view.heading);
    var head = dom.el("thead", "");
    var headRow = dom.el("tr", "");
    ["Input", "Most likely", "Low to high"].forEach(function (text) {
      var cell = dom.el("th", "", text);
      cell.scope = "col";
      headRow.appendChild(cell);
    });
    head.appendChild(headRow);
    table.appendChild(head);

    var body = dom.el("tbody", "");
    view.rows.forEach(function (row) {
      var line = dom.el("tr", "");
      var name = dom.el("th", "row-name");
      name.scope = "row";
      name.appendChild(dom.el("span", "", row.name));
      // The note that the file gives with this input.
      if (row.note) {
        name.appendChild(dom.el("span", "row-unit", row.note));
      }
      line.appendChild(name);
      var value = dom.el("td", "");
      value.appendChild(dom.figure(row.value, "", "full"));
      line.appendChild(value);
      var range = dom.el("td", "");
      range.appendChild(dom.figure(row.range, "", "full"));
      line.appendChild(range);
      body.appendChild(line);
    });
    table.appendChild(body);

    var tableBox = dom.el("div", "table-box");
    tableBox.appendChild(table);
    box.appendChild(tableBox);
    return box;
  }

  // The traffic of each corridor: the vehicles per day that the cost is
  // computed with, their low and high value, and where the value comes from.
  // The rows of the gravity estimate (thousands on a big network) are folded
  // behind one line and drawn only when the fold is opened; "wasOpen" keeps an
  // opened fold open over a redraw.
  function traffic(view, wasOpen) {
    var box = dom.el("div", "sources-block");
    box.appendChild(dom.el("h3", "item-heading", view.heading));
    if (!view.available) {
      box.appendChild(dom.el("p", "note", view.empty_text));
      return box;
    }
    if (view.rows.length) {
      box.appendChild(trafficList(view.rows));
    }
    if (view.more_rows.length) {
      box.appendChild(dom.foldedLater("notes-fold traffic-fold", view.more_heading, function () {
        return trafficList(view.more_rows);
      }, wasOpen));
    }
    return box;
  }

  function trafficList(rows) {
    var list = dom.el("ul", "count-list");
    rows.forEach(function (row) {
      var entry = dom.el("li", "count");
      var countName = dom.el("p", "count-name", row.name);
      // The ids behind a corridor named from its road id: hover only.
      if (row.name_title) {
        countName.title = row.name_title;
      }
      entry.appendChild(countName);
      entry.appendChild(dom.line("count-line", row.vehicles_name, row.vehicles, "full"));
      if (row.range) {
        entry.appendChild(dom.line("count-line", row.range_name, row.range, "full"));
      }
      if (row.at_most) {
        entry.appendChild(dom.line("count-line", row.at_most_name, row.at_most, "full"));
      }
      [row.kind_text, row.provider_text, row.when_text].forEach(function (text) {
        if (text) {
          entry.appendChild(dom.el("p", "count-line", text));
        }
      });
      list.appendChild(entry);
    });
    return list;
  }

  // The traffic counts of a scenario folder that has no results file yet and
  // no traffic file: the counted traffic alone, as the folder gives it.
  function counts(view) {
    var box = dom.el("div", "sources-block");
    box.appendChild(dom.el("h3", "item-heading", view.heading));
    if (view.note) {
      box.appendChild(dom.el("p", "note", view.note));
    }
    if (view.empty_text) {
      box.appendChild(dom.el("p", "note", view.empty_text));
    }
    var list = dom.el("ul", "count-list");
    view.rows.forEach(function (count) {
      var entry = dom.el("li", "count");
      entry.appendChild(dom.el("p", "count-name", count.name));
      if (count.station_text) {
        entry.appendChild(dom.el("p", "count-line", count.station_text));
      }
      entry.appendChild(dom.line("count-line", count.counted_name, count.counted, "full"));
      if (count.range) {
        entry.appendChild(dom.line("count-line", count.range_name, count.range, "full"));
      }
      if (count.when_text) {
        entry.appendChild(dom.el("p", "count-line", count.when_text));
      }
      if (count.use_text) {
        var use = dom.el("p", "count-line", count.use_text);
        if (count.use_title) {
          use.title = count.use_title;
          use.classList.add("fig");
        }
        entry.appendChild(use);
      }
      list.appendChild(entry);
    });
    box.appendChild(list);
    return box;
  }

  views.sources = function (screen) {
    var mount = dom.mount("view-sources");
    if (!mount) {
      return;
    }
    // An opened fold of the gravity rows stays open over a redraw.
    var oldFold = typeof mount.querySelector === "function" ? mount.querySelector(".traffic-fold") : null;
    var trafficOpen = oldFold !== null && oldFold !== undefined && oldFold.open === true;
    dom.clear(mount);
    var view = screen.sources;

    mount.appendChild(dom.el("h2", "section-heading", view.heading));
    mount.appendChild(dom.el("p", "scope-sentence", screen.page.scope_sentence));

    var columns = dom.el("div", "sources-columns");

    var left = dom.el("div", "sources-block");
    left.appendChild(dom.el("h3", "item-heading", view.rows_heading));
    left.appendChild(sourceList(view.rows));
    if (view.notes.length) {
      var notes = dom.el("ul", "plain-list source-notes");
      view.notes.forEach(function (note) {
        notes.appendChild(dom.el("li", "", note));
      });
      // Many notes are folded behind one line; a few are shown as they are.
      left.appendChild(view.notes_folded ? dom.folded("notes-fold", view.notes_heading, notes) : notes);
    }
    left.appendChild(dom.el("p", "note", "The map is drawn from our own map data with Leaflet 1.9.4. No background map is loaded."));
    columns.appendChild(left);

    var right = dom.el("div", "sources-block");
    if (view.inputs.show) {
      right.appendChild(inputs(view.inputs));
    }
    if (view.traffic.show) {
      right.appendChild(traffic(view.traffic, trafficOpen));
    }
    if (view.counts.show) {
      right.appendChild(counts(view.counts));
    }
    columns.appendChild(right);

    mount.appendChild(columns);
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
