// What it does: draws the "check first" block: the sections whose status is
//   unclear, in the order the engine gave them (its first one is the one to
//   check first). Each has the engine's own sentence, what we lose if we act
//   on its wrong status (two sides: planned for closed and found open, planned
//   for open and found closed), the prepared numbers if it is open and if it
//   is closed (detour cost per day, people cut off, vehicles a day with no
//   route), and two buttons, "Confirmed open" and "Confirmed closed". The
//   pressed button is marked; a click on it, or on "Take the answer back",
//   takes the answer back. More sections than the first few are folded behind
//   one line.
// What it reads: screen.check_first of js/viewstate.js (dimitar/web/SCREEN.md,
//   section 10). A value the file leaves empty arrives as "not computed".
// What it gives: NextHour.views.checkfirst(screen, send). It draws into the
//   element "view-checkfirst" and sends the action of a button on a click.
//   It holds no arithmetic, keeps no answer and never reads the results file.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};
  var views = NextHour.views = NextHour.views || {};
  var dom = NextHour.dom;

  // "<name>: <number>; <number>; <number>" on one line.
  function several(className, name, figs) {
    var line = dom.el("p", className);
    line.appendChild(dom.el("span", "line-name", [name, ": "].join("")));
    figs.forEach(function (fig, index) {
      if (index > 0) {
        line.appendChild(dom.el("span", "line-name", "; "));
      }
      line.appendChild(dom.figure(fig, "", "full"));
    });
    return line;
  }

  // The prepared numbers of one answer; a figure the file does not hold is
  // left out, so the line ends at the last number it has.
  // "other" is the other answer's numbers: a count that reads 0 under both
  // answers (nobody cut off, no vehicle without a route, either way) is left
  // out of both lines, so that each line says what the answer changes. The
  // cost is always written.
  function branch(view, other) {
    var zeroBoth = function (fig, twin) {
      return fig && fig.text === "0" && (!twin || twin.text === "0");
    };
    var figs = [view.total];
    if (!zeroBoth(view.people, other && other.people)) { figs.push(view.people); }
    if (!zeroBoth(view.no_route, other && other.no_route)) { figs.push(view.no_route); }
    figs = figs.filter(function (fig) {
      return fig && fig.computed !== false;
    });
    return several("check-line", view.name, figs);
  }

  // What we lose if we act on the wrong status: the engine's two sides, each
  // as one plain row "If we treat it as ... : <cost> more in detour cost,
  // <count> more vehicle-days with no route". A loss that neither side costs
  // is not drawn here: its row writes one muted line instead (see below).
  // The plans the engine compared go into the details.
  function loss(view) {
    var box = dom.el("div", "wrong-status");
    box.setAttribute("aria-label", view.name);
    view.sides.forEach(function (side) {
      var row = dom.el("div", "wrong-row");
      row.appendChild(dom.el("span", "wrong-if", side.if_text));
      row.appendChild(dom.space());
      var then = dom.el("span", "wrong-then");
      then.appendChild(dom.figure(side.change, "", "full"));
      then.appendChild(dom.el("span", "line-name", " " + side.change_name + ", "));
      then.appendChild(dom.figure(side.added, "", "text"));
      then.appendChild(dom.el("span", "line-name", " " + side.added_name));
      row.appendChild(then);
      box.appendChild(row);
    });
    return box;
  }

  // The plans the engine compared for the two sides, for the details.
  function plans(view) {
    var box = dom.el("div", "check-plans");
    (view.sides || []).forEach(function (side) {
      if (side.plan_text) {
        box.appendChild(dom.el("p", "check-line note", side.if_text + " " + side.plan_text));
      }
    });
    return box;
  }

  // One section to check, as a short row: on the left its name and the two
  // prepared results side by side ("if closed", "if open"); on the right the
  // two answer buttons. The engine's sentence, the note and what we lose if
  // we act on the wrong status sit behind one line, "Details".
  function item(entry, send, detailsHeading, openRows) {
    var box = dom.el("li", "check-item");
    if (entry.answer) {
      box.classList.add("check-answered");
    }

    var facts = dom.el("div", "check-facts");
    // The name in bold; a name in other letters, where the row carries one, as
    // a small line under it. The full name, with the id of the road section
    // where the name alone does not tell the rows apart, is the hover text: a
    // raw id is not for the heading. The buttons keep it for a screen reader.
    var heading = dom.el("h3", "item-heading", entry.title);
    if (entry.name && entry.name !== entry.title) {
      heading.title = entry.name;
    }
    if (entry.id_text) {
      heading.appendChild(dom.space());
      heading.appendChild(dom.el("span", "check-id", entry.id_text));
    }
    facts.appendChild(heading);
    // Two prepared results that hold the same numbers are written once.
    if (entry.if_either) {
      facts.appendChild(branch(entry.if_either, null));
    } else {
      facts.appendChild(branch(entry.if_closed, entry.if_open));
      facts.appendChild(branch(entry.if_open, entry.if_closed));
    }
    // What a wrong guess costs, in sight under the two results; where it is
    // not costed, one muted line under them says what is missing (beside the
    // name it read as "no costs here" over two lines of costs).
    // It goes into "Details" (seen on 29 Nov 2026: in the card it stood above
    // the name, and on most cards it says "0 more" twice).
    var wrongGuess = entry.loss.not_costed
      ? dom.el("p", "check-line note", entry.loss.not_costed_text)
      : loss(entry.loss);
    box.appendChild(facts);

    var details = dom.el("div", "check-details-body");
    // The engine's own sentence, as written; "not computed" where it gave none.
    var sentence = dom.el("p", "check-sentence");
    sentence.appendChild(dom.figure(entry.sentence, "", "text"));
    details.appendChild(sentence);
    details.appendChild(dom.el("p", "note", entry.shown_as_text));
    details.appendChild(wrongGuess);
    details.appendChild(plans(entry.loss));

    if (entry.picked) {
      box.classList.add("is-picked");
    }
    var buttons = dom.el("div", "check-buttons");
    entry.buttons.forEach(function (button) {
      var key = ["check", entry.section, button.id].join(":");
      var node = dom.button(button.text, "answer-button", button.action, send, key, button.pressed);
      // Every card has the same two buttons: the name read aloud says which
      // section the button answers for.
      node.setAttribute("aria-label", [button.text, entry.name].join(": "));
      if (button.pressed) {
        node.classList.add("is-pressed");
      }
      buttons.appendChild(node);
    });
    if (entry.undo.show) {
      var undoKey = ["check", entry.section, "undo"].join(":");
      buttons.appendChild(dom.button(entry.undo.text, "text-button undo-button", entry.undo.action, send, undoKey));
    }
    box.appendChild(buttons);

    // "No answer yet" is said by the two unpressed buttons; the line is
    // written only for an answer that was given.
    if (entry.answer) {
      facts.appendChild(dom.el("p", "answer-text", entry.answer_text));
    }
    // The foot of the row: "Details" on the left; on the right the button that
    // shows the section on the map and what we know about it (a second press
    // takes the mark away).
    var foot = dom.el("div", "check-foot");
    var fold = dom.folded("check-details", detailsHeading, details);
    fold.setAttribute("data-section", String(entry.section));
    fold.open = openRows.indexOf(String(entry.section)) !== -1;
    foot.appendChild(fold);
    if (entry.pick && entry.pick.show) {
      var pickKey = ["check", entry.section, "pick"].join(":");
      foot.appendChild(dom.button(entry.pick.text, "text-button pick-button", entry.pick.action, send, pickKey, entry.picked === true));
    }
    box.appendChild(foot);
    return box;
  }

  // One section as a compact row of the summary's fold: its name, the two
  // answer buttons and "Show on map". The buttons say in full, to a screen
  // reader, which answer they give for which road.
  function compactRow(entry, send, summary) {
    var row = dom.el("li", "check-row");
    if (entry.answer) {
      row.classList.add("check-answered");
    }
    if (entry.picked) {
      row.classList.add("is-picked");
    }
    row.appendChild(dom.el("span", "check-row-name", entry.title));
    entry.buttons.forEach(function (button) {
      var key = ["check", entry.section, button.id].join(":");
      var short = button.id === "open" ? "Open" : "Closed";
      var node = dom.button(short, "answer-button", button.action, send, key, button.pressed);
      node.setAttribute("aria-label", [button.id === "open" ? summary.open_text : summary.closed_text, entry.name].join(": "));
      if (button.pressed) {
        node.classList.add("is-pressed");
      }
      row.appendChild(node);
    });
    if (entry.pick && entry.pick.show) {
      var pickKey = ["check", entry.section, "pick"].join(":");
      row.appendChild(dom.button(entry.pick.text, "text-button pick-button", entry.pick.action, send, pickKey, entry.picked === true));
    }
    return row;
  }

  function listOf(entries, send, detailsHeading, openRows) {
    var list = dom.el("ul", "check-list");
    entries.forEach(function (entry) {
      list.appendChild(item(entry, send, detailsHeading, openRows));
    });
    return list;
  }

  views.checkfirst = function (screen, send) {
    var mount = dom.mount("view-checkfirst");
    if (!mount) {
      return;
    }
    var view = screen.check_first;
    // "Check first" is a result of the calculation: without one, nothing is listed.
    if (!dom.showMount(mount, view.show)) {
      return;
    }
    // A fold that the user opened stays open over a redraw of the same list
    // (an answer taken back, an option chosen): whether it is open is how the
    // block is drawn, not a choice, and is read from the block itself. The
    // number of folded sections tells one list from another (another date).
    var oldFold = typeof mount.querySelector === "function" ? mount.querySelector(".check-fold") : null;
    var wasOpen = oldFold !== null && oldFold !== undefined && oldFold.open === true
      && oldFold.getAttribute("data-count") === String(view.more.length);
    // The same holds for the "Details" of a row: the rows whose fold is open
    // are remembered by the id of their section.
    var openRows = [];
    if (typeof mount.querySelectorAll === "function") {
      Array.prototype.forEach.call(mount.querySelectorAll(".check-details"), function (node) {
        if (node.open === true) {
          openRows.push(node.getAttribute("data-section"));
        }
      });
    }
    var oldList = typeof mount.querySelector === "function" ? mount.querySelector(".check-list-fold") : null;
    var listWasOpen = oldList !== null && oldList !== undefined && oldList.open === true;
    dom.clear(mount);

    mount.appendChild(dom.el("h2", "section-heading", view.heading));
    if (view.intro) {
      mount.appendChild(dom.el("p", "section-intro", view.intro));
    }
    if (view.empty_text) {
      mount.appendChild(dom.el("p", "note", view.empty_text));
    }

    // No answer changes a number: one summary line, and the sections as
    // compact rows in one fold, in place of a card each.
    if (view.summary) {
      var summaryBox = dom.el("div", "check-summary");
      summaryBox.appendChild(dom.el("p", "check-summary-text", view.summary.text));
      var rows = dom.el("ul", "check-rows");
      view.items.concat(view.more).forEach(function (entry) { rows.appendChild(compactRow(entry, send, view.summary)); });
      var listFold = dom.folded("check-list check-list-fold", view.summary.fold, rows);
      listFold.open = view.summary.open || listWasOpen;
      summaryBox.appendChild(listFold);
      mount.appendChild(summaryBox);
      return;
    }

    mount.appendChild(listOf(view.items, send, view.details_heading, openRows));

    // The further sections, folded behind one line. The fold stays open
    // while one of them carries an answer.
    if (view.more.length) {
      var fold = dom.folded("check-fold", view.more_heading, listOf(view.more, send, view.details_heading, openRows));
      fold.open = view.more_open || wasOpen;
      fold.setAttribute("data-count", String(view.more.length));
      mount.appendChild(fold);
    }
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
