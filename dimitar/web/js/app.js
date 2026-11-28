// What it does: the WIRING of the page. It loads the packed data into the
//   model, holds the choices in ONE variable, and after every action asks the
//   view state for a new screen object and lets every view redraw.
// What it reads: the global NEXT_HOUR_DATA (data/data.js) through js/model.js;
//   NextHour.viewstate (js/viewstate.js); NextHour.views (js/views/*.js).
// What it gives: a drawn page. It keeps no copy of a choice anywhere else,
//   holds no arithmetic and never reads the results file itself.
//   After a redraw it puts the keyboard focus back on the button that was
//   pressed (found by the name the view gave it), because the views draw
//   their buttons anew.

(function (root) {
  "use strict";

  var NextHour = root.NextHour;
  var doc = root.document;
  var state = NextHour.viewstate;
  var views = NextHour.views;

  // The order in which the views draw.
  var VIEW_NAMES = ["headline", "story", "map", "options", "table", "checkfirst", "records", "reports", "sources", "help"];

  var model = NextHour.model.fromGlobal();
  var choices = state.initial(model);   // the one and only place of the choices

  function focusedKey() {
    var active = doc.activeElement;
    return active && active.getAttribute ? active.getAttribute("data-key") : null;
  }

  function focusKey(key) {
    if (!key) {
      return;
    }
    Array.prototype.some.call(doc.querySelectorAll("[data-key]"), function (node) {
      if (node.getAttribute("data-key") !== key) {
        return false;
      }
      node.focus({ preventScroll: true });
      return true;
    });
  }

  function draw() {
    var screen = state.prepare(model, choices);
    var key = focusedKey();
    doc.title = [screen.banner.name, screen.page.title].filter(Boolean).join(", ");
    VIEW_NAMES.forEach(function (name) {
      try {
        views[name](screen, send);
      } catch (error) {
        // One view that fails must not blank the others; the error stays visible in the log.
        root.console.error(["View '", name, "' failed:"].join(""), error);
      }
    });
    focusKey(key);
  }

  function send(action) {
    choices = state.reduce(choices, action);
    draw();
  }

  if (doc.readyState === "loading") {
    doc.addEventListener("DOMContentLoaded", draw);
  } else {
    draw();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
