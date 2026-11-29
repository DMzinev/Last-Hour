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

  // The prepared numbers of one answer.
  function branch(view) {
    return several("check-line", view.name, [view.total, view.people, view.no_route]);
  }

  // What we lose if we act on the wrong status: the engine's two sides.
  function loss(view) {
    var box = dom.el("div", "check-loss");
    if (!view.computed) {
      box.appendChild(dom.line("check-line", view.name, view.missing, "full"));
      return box;
    }
    box.appendChild(dom.el("p", "check-line line-name", [view.name, ":"].join("")));
    var list = dom.el("ul", "check-sides");
    view.sides.forEach(function (side) {
      var entry = dom.el("li", "check-side");
      entry.appendChild(dom.el("p", "check-side-name", side.name));
      if (side.plan_text) {
        entry.appendChild(dom.el("p", "check-line", side.plan_text));
      }
      entry.appendChild(dom.line("check-line", side.added_name, side.added, "full"));
      entry.appendChild(dom.line("check-line", side.change_name, side.change, "full"));
      list.appendChild(entry);
    });
    box.appendChild(list);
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
      facts.appendChild(branch(entry.if_either));
    } else {
      facts.appendChild(branch(entry.if_closed));
      facts.appendChild(branch(entry.if_open));
    }
    box.appendChild(facts);

    var details = dom.el("div", "check-details-body");
    // The engine's own sentence, as written; "not computed" where it gave none.
    var sentence = dom.el("p", "check-sentence");
    sentence.appendChild(dom.figure(entry.sentence, "", "text"));
    details.appendChild(sentence);
    details.appendChild(dom.el("p", "note", entry.shown_as_text));
    details.appendChild(loss(entry.loss));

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
    dom.clear(mount);

    mount.appendChild(dom.el("h2", "section-heading", view.heading));
    if (view.intro) {
      mount.appendChild(dom.el("p", "section-intro", view.intro));
    }
    if (view.empty_text) {
      mount.appendChild(dom.el("p", "note", view.empty_text));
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
