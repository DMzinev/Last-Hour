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

  // The screen object that is on show: the player and the keys read the dates
  // and the tabs from it, so that they send only actions that it gave.
  var lastScreen = null;

  function draw() {
    var screen = state.prepare(model, choices);
    lastScreen = screen;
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
    // Whoever asked to hear of a drawing (the link to the server) is told.
    drawListeners.forEach(function (listener) {
      try {
        listener(screen);
      } catch (error) {
        root.console.error("A listener of the drawing failed:", error);
      }
    });
  }

  // The listeners of the page's own events: after a drawing, and after an
  // action that a person or the player sent (not one that came in from the
  // server, so that an answer is never echoed back to where it came from).
  var drawListeners = [];
  var sendListeners = [];

  // A person who asked the system for less motion gets none of the page's own.
  var REDUCED_MOTION = typeof root.matchMedia === "function"
    && root.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // "byPlayer" is true when the player sent the action: any other choice of
  // a date or a scenario stops the player, so that it never fights the hand.
  function send(action, byPlayer, fromServer) {
    var type = action ? action.type : "";
    if (byPlayer !== true && (type === "choose_date" || type === "choose_scenario")) {
      stopPlayer();
    }
    choices = state.reduce(choices, action);
    if (fromServer !== true) {
      sendListeners.forEach(function (listener) {
        try {
          listener(action);
        } catch (error) {
          root.console.error("A listener of the actions failed:", error);
        }
      });
    }
    // Another tab or scenario: where the browser can, the old view glides
    // into the new one (the map column is kept out of it by the stylesheet).
    if (!REDUCED_MOTION && doc.hidden !== true && typeof doc.startViewTransition === "function"
        && (type === "choose_panel" || type === "choose_scenario")) {
      doc.documentElement.classList.add("has-view-transitions");
      // The browser may give the glide up (a hidden window, a second press
      // before the first ended): the drawing is done either way, and the
      // refusal is not an error of the page. Should the call itself fail,
      // the page is drawn at once.
      var drawn = false;
      var drawOnce = function () { if (!drawn) { drawn = true; draw(); } };
      try {
        var glide = doc.startViewTransition(drawOnce);
        ["ready", "finished", "updateCallbackDone"].forEach(function (name) {
          if (glide && glide[name] && typeof glide[name].catch === "function") {
            glide[name].catch(function () {});
          }
        });
      } catch (error) {
        drawOnce();
      }
    } else {
      draw();
    }
    if (action && action.type === "pick_section" && choices.picked !== undefined) {
      showMapIfHidden();
    }
  }

  // ---- The player: the dates of a scenario shown one after another ----
  // It presses nothing of its own: each step is the action of the next date
  // button, as the screen object gives it. The views read "playing" to draw
  // the button; a view never starts or stops the timer itself.
  var PLAYER_STEP_MS = 1400;
  var playerTimer = null;
  var player = NextHour.player = { playing: false, toggle: togglePlayer, step: stepDate };

  function dateIndex() {
    var items = lastScreen && lastScreen.dates.show ? lastScreen.dates.items : [];
    var at = -1;
    items.forEach(function (item, index) { if (item.chosen) { at = index; } });
    return { items: items, at: at };
  }

  // One date forward or back. Says whether there was a date to go to.
  function stepDate(delta, byPlayer) {
    var dates = dateIndex();
    var next = dates.items[dates.at + delta];
    if (dates.at === -1 || !next) {
      return false;
    }
    send(next.action, byPlayer === true);
    return true;
  }

  function stopPlayer() {
    if (playerTimer !== null) {
      root.clearTimeout(playerTimer);
      playerTimer = null;
    }
    player.playing = false;
  }

  function playerTick() {
    playerTimer = null;
    if (!player.playing) {
      return;
    }
    if (!stepDate(1, true)) {
      stopPlayer();
      draw();
      return;
    }
    playerTimer = root.setTimeout(playerTick, PLAYER_STEP_MS);
  }

  function togglePlayer() {
    if (player.playing) {
      stopPlayer();
      draw();
      return;
    }
    var dates = dateIndex();
    if (dates.items.length < 2) {
      return;
    }
    player.playing = true;
    // From the last date the story starts again at the first.
    if (dates.at === dates.items.length - 1) {
      send(dates.items[0].action, true);
    } else {
      draw();
    }
    playerTimer = root.setTimeout(playerTick, PLAYER_STEP_MS);
  }

  // ---- The preview of an option ----
  // The roads that an option would change are a result of the view state:
  // the wiring asks it (the same pure function, with that option chosen) and
  // hands the ids to the map view. Asked once per option and state, after a
  // short wait, so that a pointer that only passes costs nothing.
  var previewKnown = {};
  var previewTimer = null;
  player.preview = function (optionId) {
    if (previewTimer !== null) {
      root.clearTimeout(previewTimer);
      previewTimer = null;
    }
    if (!views.map || typeof views.map.preview !== "function") {
      return;
    }
    if (optionId === null || optionId === undefined || !lastScreen) {
      views.map.preview([]);
      return;
    }
    previewTimer = root.setTimeout(function () {
      previewTimer = null;
      var key = JSON.stringify([choices.scenario, lastScreen.chosen.date, choices.check_first, optionId]);
      if (!Object.prototype.hasOwnProperty.call(previewKnown, key)) {
        var asIf = state.prepare(model, state.reduce(choices, { type: "choose_option", id: optionId }));
        previewKnown[key] = asIf.map.option_marks.map(function (mark) { return mark.id; });
      }
      views.map.preview(previewKnown[key]);
    }, 140);
  };

  // ---- Keys for a live demo ----
  // Space: play or pause the dates. Left and right: the date before and
  // after. 1 to 6: the tabs in their order. A key typed into a field, a key
  // with Ctrl or Alt, and the arrows inside the map are left alone.
  if (typeof doc.addEventListener === "function") {
    doc.addEventListener("keydown", function (event) {
      var target = event.target || {};
      var tag = target.tagName ? String(target.tagName).toLowerCase() : "";
      if (event.ctrlKey || event.metaKey || event.altKey || !lastScreen) {
        return;
      }
      if (tag === "input" || tag === "textarea" || tag === "select" || target.isContentEditable) {
        return;
      }
      var inMap = typeof target.closest === "function" && target.closest(".leaflet-container") !== null;
      if (event.key === " " || event.code === "Space") {
        if (tag === "button" || tag === "a" || tag === "summary") {
          return;
        }
        event.preventDefault();
        togglePlayer();
      } else if ((event.key === "ArrowRight" || event.key === "ArrowLeft") && !inMap) {
        if (stepDate(event.key === "ArrowRight" ? 1 : -1)) {
          event.preventDefault();
        }
      } else if (/^[1-9]$/.test(event.key)) {
        var item = lastScreen.panels.items[Number(event.key) - 1];
        if (item) {
          send(item.action);
        }
      }
    });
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
      // The address names one view: a run of the dates that is under way
      // would leave it again at the next step.
      stopPlayer();
      choices = openingChoices();
      draw();
    });
  }

  // ---- What the link to the server may use (js/live.js) ----
  // The page works without it: opened from disk there is no server, and the
  // link then does nothing. With a server, the link may hear of drawings and
  // actions, send an action that came from the server, and ask the page to
  // read the packed data again after the server packed it anew. It never
  // reaches the choices or the model directly.
  NextHour.app = {
    // An action of a person on this page.
    send: function (action) { send(action); },
    // An action that came in from the server: applied, and not sent back.
    apply: function (action) { send(action, false, true); },
    // The screen object on show, for reading (scenario, date, tabs).
    screen: function () { return lastScreen; },
    onDraw: function (listener) { drawListeners.push(listener); },
    onSend: function (listener) { sendListeners.push(listener); },
    // The global NEXT_HOUR_DATA was replaced by a fresh pack: build the model
    // again and redraw. The choices stay; one that the new data do not hold
    // falls back as on any other drawing.
    reloadData: function () {
      model = NextHour.model.fromGlobal();
      previewKnown = {};
      draw();
    }
  };

  function start() {
    draw();
    if (NextHour.live && typeof NextHour.live.start === "function") {
      try {
        NextHour.live.start(NextHour.app);
      } catch (error) {
        root.console.error("The link to the server did not start:", error);
      }
    }
  }

  if (doc.readyState === "loading") {
    doc.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
