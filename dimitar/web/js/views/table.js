// What it does: draws the table of the numbers. Rows: the vehicles with no
//   route, the people cut off and the output exposed (three numbers that stand
//   beside the detour cost and are never added to it), then lost time, extra
//   kilometres and the detour cost. Columns: now (per day), then each option
//   (over its days). The column of the chosen option is underlined in the
//   head. A note under the table says what is never added. On a narrow screen
//   the table scrolls sideways inside its own box.
// What it reads: screen.table of js/viewstate.js (dimitar/web/SCREEN.md,
//   section 9). Every cell arrives as a ready figure.
// What it gives: NextHour.views.table(screen, send). It draws into the element
//   "view-table". It sends no action, holds no arithmetic and never reads the
//   results file: the detour cost row is the engine's number, not a sum made here.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};
  var views = NextHour.views = NextHour.views || {};
  var dom = NextHour.dom;

  function headCell(head) {
    var cell = dom.el("th", "");
    cell.scope = "col";
    cell.appendChild(dom.el("span", "head-text", head.text));
    if (head.unit) {
      cell.appendChild(dom.el("span", "head-unit", head.unit));
    }
    dom.add(cell, [dom.figure(head.period, "head-unit", "full")]);
    if (head.chosen) {
      cell.classList.add("col-chosen");
    }
    return cell;
  }

  views.table = function (screen) {
    var mount = dom.mount("view-table");
    if (!mount) {
      return;
    }
    var view = screen.table;
    // A scenario whose calculation has not run has no cost to put in a table.
    if (!dom.showMount(mount, view.show)) {
      return;
    }
    dom.clear(mount);

    mount.appendChild(dom.el("h2", "section-heading", view.caption));
    mount.appendChild(dom.el("p", "scope-line", view.scope));

    var table = dom.el("table", "cost-table");
    table.setAttribute("aria-label", view.caption);

    var head = dom.el("thead", "");
    var headRow = dom.el("tr", "");
    view.head.forEach(function (cell) {
      headRow.appendChild(headCell(cell));
    });
    head.appendChild(headRow);
    table.appendChild(head);

    // The columns that hold numbers: every column after the name column.
    var columns = view.head.slice(1);

    var body = dom.el("tbody", "");
    view.rows.forEach(function (row) {
      // A row the file holds no figure for on this date leaves the table.
      var held = row.cells.some(function (fig) { return !fig || fig.computed !== false; });
      if (row.cells.length > 0 && !held) {
        return;
      }
      var line = dom.el("tr", [row.is_total ? "row-total" : "", row.beside ? "row-beside" : "row-cost"].filter(Boolean).join(" "));
      var name = dom.el("th", "row-name");
      name.scope = "row";
      if (row.css_class) {
        name.appendChild(dom.el("span", ["key", row.css_class].join(" ")));
      }
      name.appendChild(dom.el("span", "", row.name));
      // In which unit the row counts, under its name.
      if (row.unit_text) {
        name.appendChild(dom.el("span", "row-unit", row.unit_text));
      }
      line.appendChild(name);

      row.cells.forEach(function (fig, index) {
        var cell = dom.el("td", "");
        if (fig && fig.computed === false) {
          // One dash for a figure the file does not hold; the reason is its hover.
          var dash = dom.el("span", "fig fig-missing", "—");
          dash.title = fig.title;
          cell.appendChild(dash);
        } else {
          cell.appendChild(dom.figure(fig, "", "text"));
        }
        if (columns[index] && columns[index].chosen) {
          cell.classList.add("col-chosen-cell");
        }
        line.appendChild(cell);
      });
      body.appendChild(line);
    });
    table.appendChild(body);

    var box = dom.el("div", "table-box");
    box.appendChild(table);
    mount.appendChild(box);

    // What is never added to the detour cost, and what the output exposed is.
    if (view.note) {
      mount.appendChild(dom.el("p", "note table-note", view.note));
    }
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
