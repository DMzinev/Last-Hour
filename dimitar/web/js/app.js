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
  // The opening choices: those that the address of the page names (after "#"),
  // or else the first scenario. Reading the address must never stop the page.
  function openingChoices() {
    try {
      return state.fromAddress(root.location.hash, model);
    } catch (error) {
      return state.initial(model);
    }
  }

  // Writes the scenario, the date and the tab into the address, without a new
  // entry in the browser's history. Where the browser refuses (some do for a
  // page opened from disk), the page goes on without it.
  function writeAddress() {
    try {
      var wanted = "#" + state.toAddress(choices);
      if (root.location.hash !== wanted) {
        root.history.replaceState(null, "", wanted);
      }
    } catch (error) {
      // The address stays as it is.
    }
  }

  var choices = openingChoices();   // the one and only place of the choices

  function focusedKey() {
    var active = doc.activeElement;
    return active && active.getAttribute ? active.getAttribute("data-key") : null;
  }

  // Puts the focus on the button with this name. Where that button is gone
  // after the redraw (for example "Take the answer back", which exists only
  // while an answer stands), the focus goes to the first button of the same
  // group: the name of a button is "group:...:button".
  function focusKey(key) {
    if (!key) {
      return;
    }
    var nodes = Array.prototype.slice.call(doc.querySelectorAll("[data-key]"));
    var group = key.slice(0, key.lastIndexOf(":") + 1);
    var same = nodes.filter(function (node) { return node.getAttribute("data-key") === key; });
    var near = group ? nodes.filter(function (node) { return node.getAttribute("data-key").indexOf(group) === 0; }) : [];
    var target = same[0] || near[0];
    if (target) {
      target.focus({ preventScroll: true });
    }
  }

  // After "Show on the map": where the map is out of sight (a narrow window,
  // where it stands above the lists), bring it into sight.
  function showMapIfHidden() {
    var map = doc.getElementById("view-map");
    if (!map || typeof map.getBoundingClientRect !== "function" || typeof map.scrollIntoView !== "function") {
      return;
    }
    var box = map.getBoundingClientRect();
    if (box.bottom < 0 || box.top > root.innerHeight) {
      map.scrollIntoView({ block: "start" });
    }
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
    writeAddress();
  }

  function send(action) {
    choices = state.reduce(choices, action);
    draw();
    if (action && action.type === "pick_section" && choices.picked !== undefined) {
      showMapIfHidden();
    }
  }

  // Paper shows every part: a text that is folded behind one line on the
  // screen (the legend of the map, the "Details" of a row) is opened for the
  // print and closed again after it. Whether a fold is open is how the page
  // is drawn, not a choice.
  var openedForPrint = [];
  if (typeof root.addEventListener === "function") {
    root.addEventListener("beforeprint", function () {
      openedForPrint = Array.prototype.filter.call(doc.querySelectorAll("details"), function (fold) {
        return fold.open !== true;
      });
      openedForPrint.forEach(function (fold) { fold.open = true; });
    });
    root.addEventListener("afterprint", function () {
      openedForPrint.forEach(function (fold) { fold.open = false; });
      openedForPrint = [];
    });
  }

  // An address typed or pasted into the same window (only the part after "#"
  // changes, so the browser does not load the page again): open that view.
  // The page's own writing of the address does not come back here.
  if (typeof root.addEventListener === "function") {
    root.addEventListener("hashchange", function () {
      choices = openingChoices();
      draw();
    });
  }

  if (doc.readyState === "loading") {
    doc.addEventListener("DOMContentLoaded", draw);
  } else {
    draw();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
