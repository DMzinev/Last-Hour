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

  function item(entry, send) {
    var box = dom.el("li", "check-item");
    if (entry.answer) {
      box.classList.add("check-answered");
    }

    box.appendChild(dom.el("h3", "item-heading", entry.name));
    // The engine's own sentence, as written; "not computed" where it gave none.
    var sentence = dom.el("p", "check-sentence");
    sentence.appendChild(dom.figure(entry.sentence, "", "text"));
    box.appendChild(sentence);
    box.appendChild(dom.el("p", "note", entry.shown_as_text));

    box.appendChild(branch(entry.if_closed));
    box.appendChild(branch(entry.if_open));
    box.appendChild(loss(entry.loss));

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

    box.appendChild(dom.el("p", "answer-text", entry.answer_text));
    return box;
  }

  function listOf(entries, send) {
    var list = dom.el("ul", "check-list");
    entries.forEach(function (entry) {
      list.appendChild(item(entry, send));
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
    dom.clear(mount);

    mount.appendChild(dom.el("h2", "section-heading", view.heading));
    if (view.intro) {
      mount.appendChild(dom.el("p", "section-intro", view.intro));
    }
    if (view.empty_text) {
      mount.appendChild(dom.el("p", "note", view.empty_text));
    }

    mount.appendChild(listOf(view.items, send));

    // The further sections, folded behind one line. The fold stays open
    // while one of them carries an answer.
    if (view.more.length) {
      var fold = dom.folded("check-fold", view.more_heading, listOf(view.more, send));
      fold.open = view.more_open || wasOpen;
      fold.setAttribute("data-count", String(view.more.length));
      mount.appendChild(fold);
    }
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
