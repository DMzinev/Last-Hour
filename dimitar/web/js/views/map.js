// What it does: draws the map on its dark panel with Leaflet and no background
//   map: the water of the chosen date in two hatches, the roads of our own map
//   file as plain lines, the sections of the results file (or, without one, the
//   sections that a record names) by their line style and width, a ring at the
//   place of each record, the places as dots with their names, and the legend.
//   The words of a section appear when the pointer is over it. A press on a
//   marked road picks it: a dashed ring marks it, and the line under the map
//   says what we know about it. No number is put on the map.
//   The map opens on the area that the screen object gives: the affected part
//   or the whole area. One button switches between the two.
//   Where two names of places would be written over each other, or a name
//   over the dot of a place whose name is written, the later one is hidden
//   until the user zooms in or points at its dot.
// What it reads: screen.map of js/viewstate.js (dimitar/web/SCREEN.md,
//   section 12). Every colour, dash pattern and line width arrives ready, and
//   so does the area to fit. The stylesheet sets the colour of a line again
//   by its class (css/page.css, "Road states"): the same white and yellow on
//   the screen, ink in the print view.
// What it gives: NextHour.views.map(screen, send). It draws into the element
//   "view-map" and sends the action of the fit button on a click. It holds no
//   arithmetic and never reads the results file.
// POSITIONS: the screen object keeps every position as [longitude, latitude],
//   as map.json does. Leaflet wants [latitude, longitude]. The swap is done in
//   the function swap() below and NOWHERE else on the page.
// The map tool itself (one Leaflet map, its panes and the fit button) is made
//   once and kept, together with the area and the size of the field it was
//   last fitted to, so that a click elsewhere on the page does not undo the
//   user's zoom. The area is fitted again only when the screen object gives
//   another area (another scenario, another date, the fit button) or when the
//   field changes size (a narrower window, a turned tablet). That is a
//   drawing surface, not a choice: every line, water area, place and legend
//   entry is drawn again from the screen object after each click.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};
  var views = NextHour.views = NextHour.views || {};
  var dom = NextHour.dom;

  // The two water hatches, drawn once as patterns; a water area is filled by name.
  var HATCH = {
    dense_hatch: "url(#nh-hatch-dense)",
    light_hatch: "url(#nh-hatch-light)"
  };
  var DEFS_MARKUP = [
    "<svg class=\"map-defs\" width=\"0\" height=\"0\" aria-hidden=\"true\" focusable=\"false\"><defs>",
    "<pattern id=\"nh-hatch-dense\" width=\"5\" height=\"5\" patternUnits=\"userSpaceOnUse\" patternTransform=\"rotate(35)\">",
    "<line class=\"hatch-line hatch-dense\" x1=\"0\" y1=\"0\" x2=\"0\" y2=\"5\"></line></pattern>",
    "<pattern id=\"nh-hatch-light\" width=\"9\" height=\"9\" patternUnits=\"userSpaceOnUse\" patternTransform=\"rotate(35)\">",
    "<line class=\"hatch-line hatch-light\" x1=\"0\" y1=\"0\" x2=\"0\" y2=\"9\"></line></pattern>",
    "</defs></svg>"
  ].join("");
  // 48 px long, so that one long dash of "slow" and its gap fit; 14 px high,
  // so that the widest line (9 px) with its casing (12 px) fits.
  var LINE_SAMPLE_MARKUP = "<svg class=\"sample\" viewBox=\"0 0 48 14\" width=\"48\" height=\"14\" aria-hidden=\"true\" focusable=\"false\"><line x1=\"4\" y1=\"7\" x2=\"44\" y2=\"7\"></line></svg>";
  var WATER_SAMPLE_MARKUP = "<svg class=\"sample\" viewBox=\"0 0 24 14\" width=\"24\" height=\"14\" aria-hidden=\"true\" focusable=\"false\"><rect x=\"0\" y=\"0\" width=\"24\" height=\"14\" rx=\"2\"></rect></svg>";
  var RING_SAMPLE_MARKUP = "<svg class=\"sample\" viewBox=\"0 0 24 24\" width=\"24\" height=\"24\" aria-hidden=\"true\" focusable=\"false\"><circle class=\"record-mark record-mark-sample\" cx=\"12\" cy=\"12\" r=\"9\"></circle></svg>";

  // Fixed sizes of things on the map that show no number.
  var PLACE_DOT_RADIUS = 4;
  // The dot of a place by the rank of its kind (1 city, 2 town, 3 village, 4 hamlet).
  var PLACE_DOT_BY_RANK = { 1: 6, 2: 5, 3: 3.5, 4: 2.5 };
  // The casing of a road: a line of the ground colour under it, this much wider.
  var CASING_EXTRA = 2;
  // The zoom from which the map counts as "middle" and as "near": the
  // stylesheet shows streets, small names and minor road numbers by them.
  var ZOOM_MIDDLE = 11;
  var ZOOM_NEAR = 13;
  var RECORD_RING_RADIUS = 11;
  var RECORD_RING_WIDTH = 3;
  var PICK_RING_RADIUS = 18;
  var OPTION_RING_RADIUS = 14;
  var HOVER_LINE_WIDTH = 16;
  // The name of a place: its box starts left of the dot, so that the box
  // covers the dot too; the stylesheet keeps the text right of the dot.
  var PLACE_LABEL_OFFSET = [-12, 0];
  // Room kept free around the fitted area, in px: on the left for the zoom
  // buttons, and more on the right, where the names of the places are written.
  var FIT_ROOM_TOP_LEFT = [60, 20];
  var FIT_ROOM_BOTTOM_RIGHT = [100, 24];
  // The map never opens closer than this zoom step of the map tool: an area
  // that is one short bridge still shows the streets around it.
  var FIT_CLOSEST_ZOOM = 14;
  // A field narrower or lower than this, in px, has no room left for the area
  // beside the room kept free (a window squeezed to nothing, a field that is
  // not laid out for a moment). The map tool cannot fit an area into no room,
  // so such a field is left as it is and fitted when it has room again.
  var FIT_SMALLEST_FIELD = [160, 64];
  // A window at least this high, in px, has room for the map, its open legend
  // and the timeline of the dates together (the stylesheet gives the map the
  // window's height less 468, at most 720).
  var LEGEND_OPEN_FROM_HEIGHT = 1180;

  // Layout A: on a window at least this wide and high the map fills the
  // window, and the top bar, the panel and the dock float over it. The same
  // words stand in the stylesheet (css/page.css, "Layout A").
  var COMMAND_QUERY = "screen and (min-width: 1200px) and (min-height: 700px)";
  function commandLayout() {
    return typeof root.matchMedia === "function" && root.matchMedia(COMMAND_QUERY).matches;
  }

  // The room that the floating parts of layout A take from the map, in px,
  // measured from their real boxes, so that the fit keeps the affected area
  // in what is left: right of the zoom buttons, under the top bar, left of
  // the panel, above the dock. It also tells the stylesheet how high the dock
  // is ("--dock-h"), so that the scale bar and the credit stand just above
  // it. In the stacked layout it gives null and the fixed room is used.
  function floatingRoom(k) {
    var doc = root.document;
    if (!commandLayout() || !doc || !doc.documentElement || typeof doc.getElementById !== "function") {
      return null;
    }
    function box(node) {
      return node && !node.hidden && typeof node.getBoundingClientRect === "function" ? node.getBoundingClientRect() : null;
    }
    var size = k.map.getSize();
    var top = box(doc.getElementById("view-top"));
    var first = box(k.chips) || box(k.info) || box(doc.getElementById("view-dates"));
    var side = doc.getElementById("view-side");
    var hidden = doc.documentElement.classList.contains("panel-hidden");
    var dock = first ? Math.max(0, size.y - first.top) : 0;
    doc.documentElement.style.setProperty("--dock-h", Math.round(dock) + "px");
    doc.documentElement.style.setProperty("--top-h", Math.round(top ? top.bottom : 0) + "px");
    // The dock's height is taken in steps, so that one more line of text in
    // it does not move the map.
    var room = {
      // The zoom buttons and the fit button stand at the left edge, right
      // under the top bar: the area starts right of the first and under the second.
      topLeft: [64, Math.round((top ? top.bottom : 0) + 60)],
      bottomRight: [(!hidden && side ? side.offsetWidth + 24 : 0) + 24, Math.ceil(dock / 48) * 48 + 12]
    };
    // A window in which the floating parts leave almost nothing: the map
    // takes the lower two thirds as they are, rather than a strip.
    if (size.x - room.topLeft[0] - room.bottomRight[0] < 220) {
      room.bottomRight[0] = 24;
    }
    if (size.y - room.topLeft[1] - room.bottomRight[1] < 160) {
      room.topLeft[1] = 20;
      room.bottomRight[1] = Math.round(size.y / 3);
    }
    return room;
  }

  var kept = null;
  // A person who asked the system for less motion gets no gliding map.
  var REDUCED_MOTION = typeof root.matchMedia === "function"
    && root.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // THE ONE SWAP: [longitude, latitude] -> [latitude, longitude], for one
  // position or for any nest of positions (a line, a ring, a list of rings).
  function swap(nest) {
    if (!Array.isArray(nest)) {
      return nest;
    }
    if (typeof nest[0] === "number") {
      return [nest[1], nest[0]];
    }
    return nest.map(swap);
  }

  // Makes the map field, the Leaflet map, its panes and the fit button. Runs once.
  function build(mount) {
    var L = root.L;
    dom.clear(mount);

    var field = dom.el("div", "map-field");
    var canvas = dom.el("div", "map-canvas");
    var empty = dom.el("p", "map-empty");
    // The line under the map: what we know about the picked road and how we
    // know it. A screen reader hears it when it changes.
    var info = dom.el("p", "map-info");
    info.setAttribute("aria-live", "polite");
    // The chips of the statuses: what is on the map, counted; a press brings
    // the roads of one status forward.
    var chips = dom.el("div", "map-chips");
    chips.setAttribute("role", "group");
    // How much road the products could judge: a bar under the chips.
    var coverage = dom.el("div", "coverage");
    coverage.hidden = true;
    var legend = dom.el("div", "map-legend");
    // The legend sits behind one line, so that the map with it is never
    // taller than the window: open on a tall window, closed on a low one.
    // It is decided once, here; after that the fold is the user's.
    var legendFold = dom.folded("map-legend-fold", "", legend);
    // In layout A the legend is part of the dock over the map: it starts closed.
    legendFold.open = !(root.innerHeight < LEGEND_OPEN_FROM_HEIGHT) && !commandLayout();
    // An opened or closed legend changes the height of the dock.
    if (typeof legendFold.addEventListener === "function") {
      legendFold.addEventListener("toggle", function () {
        if (kept) {
          floatingRoom(kept);
        }
      });
    }
    var defs = dom.el("div", "map-defs-holder");
    defs.innerHTML = DEFS_MARKUP;

    var map = L.map(canvas, {
      attributionControl: false,
      zoomControl: true,
      // The wheel zooms the map while the pointer is over it, as on the maps
      // people know; the page scrolls when the pointer is beside the map.
      scrollWheelZoom: true,
      wheelPxPerZoomLevel: 90,
      dragging: !L.Browser.mobile,
      // No fading: a name that is taken away is gone at once, so that a redraw
      // never finds the names of the drawing before it.
      fadeAnimation: false,
      zoomSnap: 0.25,
      zoomDelta: 0.5
    });

    // A scale bar: the plainest sign of a real map. The credit line names the
    // source of the roads, as its licence asks; its words come from the screen object.
    L.control.scale({ imperial: false, maxWidth: 120, position: "bottomleft" }).addTo(map);
    var credit = L.control.attribution({ prefix: false, position: "bottomright" }).addTo(map);

    var renderers = {};
    ["backdrop", "water", "roads", "sections", "marks", "places", "labels"].forEach(function (name) {
      var pane = ["nh", name].join("-");
      map.createPane(pane).classList.add("map-pane", pane);
      renderers[name] = L.svg({ pane: pane });
    });
    // The optional backdrop (relief, rivers, lakes, woods) lies under all of
    // these: a pane for the picture of the relief, one for the areas and lines.
    map.createPane("nh-relief").classList.add("map-pane", "nh-relief");
    map.createPane("nh-land").classList.add("map-pane", "nh-land");
    var landNote = dom.el("p", "map-land-note");
    landNote.hidden = true;

    var k = {
      L: L,
      map: map,
      canvas: canvas,
      empty: empty,
      legend: legend,
      legendFold: legendFold,
      renderers: renderers,
      group: L.layerGroup().addTo(map),
      previewGroup: L.layerGroup().addTo(map),   // the roads of an option under the pointer
      backdrop: L.layerGroup().addTo(map),        // the optional backdrop, when it is switched on
      backdropKey: null,                          // what the backdrop was last drawn for
      landRenderer: L.canvas({ pane: "nh-land" }),
      landNote: landNote,                         // whose data the backdrop is, under the map
      scenario: null,                             // the scenario on show, for the backdrop
      lastSections: [],                           // the sections of the last drawing, for that preview
      named: [],        // the dots of the places whose names are drawn, in the order of the screen object
      bounds: null,     // the area of the screen object that was drawn last
      fitted: null,     // the area and the size of the field at the last fit
      send: null,       // where the fit button sends its action
      fitAction: null,  // the action of the fit button, as the screen object gave it
      info: info,
      chips: chips,
      coverage: coverage,
      credit: credit,
      creditText: "",   // the words of the credit line that are on the map now
      fitting: false,   // true while the page itself moves the map (a fit, a move to a picked road)
      userView: false,  // true once the user has zoomed or dragged: the view is then theirs
      fitKey: null,     // the scenario and the kind of fit that the map was last fitted for
      pickedId: null    // the section that the map was last moved to
    };

    // The one button of the map: it switches between the two fits. It is made
    // once and kept, so the keyboard focus stays on it after a click. Its text
    // and its action are set anew from the screen object at every drawing.
    k.fitButton = dom.button("", "map-fit-button", null, function () {
      if (k.send && k.fitAction) {
        k.send(k.fitAction);
      }
    });
    dom.add(field, [canvas, k.fitButton, empty, chips, coverage, info, legendFold, landNote, defs]);
    mount.appendChild(field);

    // After a zoom the names sit elsewhere: decide again which ones have room.
    map.on("zoomend", function () {
      zoomClass(k);
      declutter(k);
    });
    // A zoom or a drag that the page did not start is the user's: from then
    // on the view is theirs, and a press on a tab, an option, an answer or a
    // date does not take it away. The fit button and another scenario do.
    map.on("zoomend dragend", function () {
      if (!k.fitting) {
        k.userView = true;
      }
    });
    map.on("moveend", function () {
      k.fitting = false;
    });
    // The field got another size (the window was made narrower or wider, the
    // tablet was turned): show the area again in the new field.
    map.on("resize", function () {
      if (k.canvas.hidden) {
        return;
      }
      fit(k, k.bounds);
      declutter(k);
    });
    // A map that was never fitted (the field had no room when the page was
    // drawn) gets no "resize" from the map tool. When the window changes
    // size, try the fit again; the lines drawn so far appear with it.
    if (typeof root.addEventListener === "function") {
      root.addEventListener("resize", function () {
        if (k.fitted === null && !k.canvas.hidden) {
          fit(k, k.bounds);
          declutter(k);
        }
      });
      // The panel of layout A was hidden or shown: the free area changed.
      // The map is fitted to it again, unless the view is the user's own.
      root.addEventListener("nexthour:layout", function () {
        if (!k.canvas.hidden) {
          fit(k, k.bounds);
          declutter(k);
        }
      });
      // The backdrop was switched on or off, or the look changed.
      root.addEventListener("nexthour:backdrop", function () {
        drawLand(k);
        floatingRoom(k);
      });
    }
    return k;
  }

  // ---- The optional backdrop: relief, rivers, lakes and woods ----
  // A suggestion of 29 Nov 2026, off when the page opens. Its data are not
  // in the packed results: they sit in data/backdrop.js and two pictures per
  // scenario (dimitar/data/backdrop.py writes them), and the file is asked
  // for only when the backdrop is switched on. It is a picture under the
  // map: no number of the page reads it.
  var LAND_LOADING = "Loading relief, rivers and woods.";
  var LAND_NONE = "No relief, rivers or woods are prepared for this scenario.";
  var LAND_MISSING = "The backdrop file (data/backdrop.js) is not beside the page.";
  var LAND_COLOURS = {
    dark: { wood: "#21402C", woodOpacity: 0.6, water: "#2B5078" },
    light: { wood: "#BFDDB0", woodOpacity: 0.55, water: "#9FD3EE" }
  };
  var backdropAsked = false;
  var backdropFailed = false;

  function askBackdrop(k) {
    var doc = root.document;
    if (backdropAsked || !doc || typeof doc.createElement !== "function") {
      return;
    }
    backdropAsked = true;
    var script = doc.createElement("script");
    script.src = "data/backdrop.js";
    script.onload = function () { drawLand(k); floatingRoom(k); };
    script.onerror = function () { backdropFailed = true; drawLand(k); };
    (doc.head || doc.documentElement).appendChild(script);
  }

  function drawLand(k) {
    var rootNode = root.document && root.document.documentElement;
    var has = function (name) { return !!(rootNode && rootNode.classList && rootNode.classList.contains(name)); };
    var on = has("backdrop-on");
    var look = has("look-light") ? "light" : "dark";
    var all = root.NEXT_HOUR_BACKDROP;
    if (on && !all && !backdropFailed) {
      askBackdrop(k);
    }
    var key = [on, look, k.scenario, !!all, backdropFailed].join("|");
    if (key === k.backdropKey) {
      return;
    }
    k.backdropKey = key;
    k.backdrop.clearLayers();
    k.landNote.hidden = !on;
    k.landNote.title = "";
    if (!on) {
      return;
    }
    if (!all) {
      k.landNote.textContent = backdropFailed ? LAND_MISSING : LAND_LOADING;
      return;
    }
    var data = k.scenario && Object.prototype.hasOwnProperty.call(all, k.scenario) ? all[k.scenario] : null;
    if (!data) {
      k.landNote.textContent = LAND_NONE;
      return;
    }
    k.landNote.textContent = data.credit;
    k.landNote.title = data.note;
    var L = k.L;
    var colours = LAND_COLOURS[look];
    // The data hold [longitude, latitude]; the map tool wants the other order.
    var turned = function (line) { return line.map(function (point) { return [point[1], point[0]]; }); };
    L.imageOverlay(data.relief[look], data.relief.bounds, { pane: "nh-relief", interactive: false }).addTo(k.backdrop);
    data.woods.forEach(function (ring) {
      L.polygon(turned(ring), { pane: "nh-land", renderer: k.landRenderer, stroke: false, fillColor: colours.wood, fillOpacity: colours.woodOpacity, interactive: false }).addTo(k.backdrop);
    });
    data.water_areas.forEach(function (ring) {
      L.polygon(turned(ring), { pane: "nh-land", renderer: k.landRenderer, stroke: false, fillColor: colours.water, fillOpacity: 1, interactive: false }).addTo(k.backdrop);
    });
    data.water_lines.forEach(function (line) {
      L.polyline(turned(line), { pane: "nh-land", renderer: k.landRenderer, color: colours.water, weight: 3, opacity: 1, interactive: false }).addTo(k.backdrop);
    });
  }

  // Writes on the map field whether the map is far, middle or near, so that
  // the stylesheet can show the streets, the small names and the numbers of
  // the minor roads only when there is room for them.
  function zoomClass(k) {
    var zoom = k.map.getZoom();
    var name = zoom >= ZOOM_NEAR ? "map-z-near" : (zoom >= ZOOM_MIDDLE ? "map-z-middle" : "map-z-far");
    ["map-z-far", "map-z-middle", "map-z-near"].forEach(function (one) {
      k.canvas.classList.toggle(one, one === name);
    });
  }

  function overlap(a, b) {
    return !(a.right < b.left || a.left > b.right || a.bottom < b.top || a.top > b.bottom);
  }

  // Hides the name of a place that would be written over a name drawn before
  // it. The dot stays, and the name shows when the pointer is over the dot.
  // The box of a name also covers its own dot and a little room around the
  // text (the stylesheet gives the name that room), so two names never touch
  // and no name is written over the dot of a name that is shown.
  // It compares the boxes of the names on the screen and computes nothing.
  // The dot of a place whose name is hidden is drawn fainter, so that the
  // names that are shown stay readable among many dots.
  function declutter(k) {
    var shown = [];
    k.named.forEach(function (dot) {
      var label = dot.getTooltip() && dot.getTooltip().getElement();
      var mark = dot.getElement();
      if (!label) {
        return;
      }
      var box = label.getBoundingClientRect();
      var covered = shown.some(function (other) {
        return overlap(box, other);
      });
      label.classList.toggle("label-hidden", covered);
      if (mark) {
        mark.classList.toggle("dot-quiet", covered);
      }
      if (!covered) {
        shown.push(box);
      }
    });
  }

  // Shows the area that the screen object gives. It fits again only when that
  // area is another one (another scenario or date, the fit button) or the
  // field has another size, so the user's zoom survives a click on an option
  // or on an answer: such a click changes neither.
  // Marks a move of the map as the page's own, so that it is not taken for
  // the user's. The mark goes when the move ends, and in any case after a
  // moment (a move to the place where the map already is ends without a sign).
  function pageMoves(k) {
    k.fitting = true;
    root.setTimeout(function () { k.fitting = false; }, 800);
  }

  function fit(k, bounds, fitKey) {
    var size = k.map.getSize();
    var room = floatingRoom(k);
    // Another scenario, or the fit button: the view starts anew.
    if (fitKey !== undefined && fitKey !== k.fitKey) {
      k.fitKey = fitKey;
      k.userView = false;
      k.fitted = null;
    }
    // The user's own zoom stays over a change of tab, of date, of option and
    // over a field that got a few pixels wider or narrower.
    if (k.userView && k.fitted !== null) {
      return;
    }
    if (size.x < FIT_SMALLEST_FIELD[0] || size.y < FIT_SMALLEST_FIELD[1]) {
      // The map tool remembers the size it measured and, until it has shown
      // an area once, does not measure again by itself. So a page first
      // loaded into a window of no size would keep an empty map for good.
      // "_sizeChanged" is the map tool's own mark (Leaflet 1.9.4, the copy in
      // vendor/) that makes its next getSize() measure the field anew.
      k.map._sizeChanged = true;
      return;
    }
    var wanted = JSON.stringify([bounds, size.x, size.y, room]);
    if (k.fitted === wanted) {
      return;
    }
    if (bounds) {
      // The first fit is set at once; a later one (another date, the fit
      // button) glides there, so that the eye can follow where the map goes.
      pageMoves(k);
      k.map.fitBounds(swap(bounds), {
        paddingTopLeft: room ? room.topLeft : FIT_ROOM_TOP_LEFT,
        paddingBottomRight: room ? room.bottomRight : FIT_ROOM_BOTTOM_RIGHT,
        maxZoom: FIT_CLOSEST_ZOOM,
        animate: k.fitted !== null && !REDUCED_MOTION,
        duration: 0.45
      });
      if (k.fitted === null || REDUCED_MOTION) {
        k.fitting = false;
      }
    } else {
      k.map.fitWorld({ animate: false });
    }
    k.fitted = wanted;
    zoomClass(k);
  }

  // The backdrop: rivers and the state border, under the water and the roads.
  // The name of a river is written once, at the middle of its longest line.
  function drawBackdrop(k, view) {
    // The built-up areas first, under everything: soft blocks, one shape.
    if (view.settled.length) {
      k.L.polygon(view.settled.map(function (ring) { return [swap(ring)]; }), {
        pane: "nh-backdrop", renderer: k.renderers.backdrop, stroke: false, fillOpacity: 1,
        className: "settled", interactive: false
      }).addTo(k.group);
    }
    view.border.forEach(function (line) {
      k.L.polyline(swap(line), {
        pane: "nh-backdrop", renderer: k.renderers.backdrop, weight: 1.5, className: "border-line", interactive: false
      }).addTo(k.group);
    });
    view.rivers.forEach(function (river) {
      if (!river.lines.length) {
        return;
      }
      k.L.polyline(swap(river.lines), {
        pane: "nh-backdrop", renderer: k.renderers.backdrop,
        weight: river.kind === "river" ? 2.5 : 1, className: "river river-" + river.kind, interactive: false
      }).addTo(k.group);
      if (!river.label || river.kind !== "river") {
        return;
      }
      var longest = river.lines.reduce(function (best, line) { return line.length > best.length ? line : best; }, river.lines[0]);
      var label = dom.el("span", "", river.label);
      if (river.name_original) {
        label.title = river.name_original;
      }
      k.L.marker(swap(longest[Math.floor(longest.length / 2)]), {
        pane: "nh-labels", interactive: false, keyboard: false,
        icon: k.L.divIcon({ className: "river-label", html: label, iconSize: null })
      }).addTo(k.group);
    });
  }

  // The middle of a line, for a mark: display work, as in the view state.
  function middle(line) {
    if (line.length === 2) {
      return [(line[0][0] + line[1][0]) / 2, (line[0][1] + line[1][1]) / 2];
    }
    return line[Math.floor(line.length / 2)];
  }

  // Beacons: a slow pulse on the unclear roads whose answer changes the
  // numbers of the date (the rows that "check first" puts first), and on the
  // place of each record of a scenario shown from its folder. They mark what
  // the screen object already says; they add no claim of their own.
  var BEACON_TEXT = "Pulsing ring: an unclear road whose answer changes the numbers of this date";
  function drawBeacons(k, screen, view) {
    var points = [];
    var check = screen.check_first;
    var fromCheck = 0;
    if (check && check.show && check.regrouped) {
      var byId = {};
      view.sections.forEach(function (section) { byId[section.id] = section; });
      check.items.forEach(function (item) {
        if (item.changes && byId[item.section]) {
          points.push(middle(byId[item.section].line));
          fromCheck += 1;
        }
      });
    }
    view.markers.forEach(function (marker) { points.push(marker.position); });
    points.forEach(function (point) {
      k.L.marker(swap(point), {
        pane: "nh-marks", interactive: false, keyboard: false,
        icon: k.L.divIcon({ className: "beacon", html: dom.el("span", "beacon-wave"), iconSize: null })
      }).addTo(k.group);
    });
    return fromCheck;
  }

  // Moving dashes along the roads that an option changes: for the chosen
  // option (on its tab), and as a preview for the option under the pointer.
  function drawFlow(k, sections, ids, group, extraClass) {
    sections.forEach(function (section) {
      if (ids.indexOf(section.id) === -1) {
        return;
      }
      k.L.polyline(swap(section.line), {
        pane: "nh-sections", renderer: k.renderers.sections, weight: 4, opacity: 1,
        className: "option-flow" + (extraClass ? " " + extraClass : ""), interactive: false
      }).addTo(group);
    });
  }

  // The numbers of the roads, as small plates on the roads.
  function drawRoadLabels(k, labels) {
    labels.forEach(function (label) {
      k.L.marker(swap(label.position), {
        pane: "nh-labels", interactive: false, keyboard: false,
        icon: k.L.divIcon({ className: "road-shield road-shield-" + label.group, html: dom.el("span", "", label.text), iconSize: null })
      }).addTo(k.group);
    });
  }

  function drawOutline(k, outline) {
    if (!outline) {
      return;
    }
    k.L.polygon(swap(outline), {
      pane: "nh-water",
      renderer: k.renderers.water,
      fill: false,
      className: "area-outline",
      interactive: false
    }).addTo(k.group);
  }

  function drawWater(k, water) {
    if (!water.has_water) {
      return;
    }
    water.classes.forEach(function (cls) {
      var rings = water[cls.id];
      if (!rings || !rings.length) {
        return;
      }
      // Each ring is its own area: [[ring], [ring], ...] for the map tool.
      var areas = rings.map(function (ring) {
        return [swap(ring)];
      });
      // The river in its channel: one solid fill, as the rivers are drawn,
      // and no hatch, so that it reads as river and not as flood.
      if (cls.id === "channel") {
        k.L.polygon(areas, {
          pane: "nh-water",
          renderer: k.renderers.water,
          stroke: false,
          fillOpacity: 1,
          className: "water-channel",
          interactive: false
        }).addTo(k.group);
        return;
      }
      // The water as colour, and its hatch over it: the hatch tells deep
      // from shallow also where colour is not seen (paper, a weak projector).
      k.L.polygon(areas, {
        pane: "nh-water",
        renderer: k.renderers.water,
        stroke: false,
        fillOpacity: 1,
        className: "water-wash water-wash-" + cls.id,
        interactive: false
      }).addTo(k.group);
      k.L.polygon(areas, {
        pane: "nh-water",
        renderer: k.renderers.water,
        stroke: false,
        fillColor: HATCH[cls.pattern],
        fillOpacity: 1,
        className: cls.css_class,
        interactive: false
      }).addTo(k.group);
    });
  }

  function lineOptions(k, style, paneName) {
    return {
      pane: ["nh", paneName].join("-"),
      renderer: k.renderers[paneName],
      color: style.colour,
      weight: style.weight,
      opacity: 1,
      dashArray: style.dash,
      lineCap: style.line_cap,
      lineJoin: "round",
      className: style.css_class,
      interactive: false
    };
  }

  // A hover text; a line break of the screen object starts a new line.
  function hoverText(text) {
    var node = dom.el("span", "");
    String(text).split("\n").forEach(function (line, index) {
      if (index > 0) {
        node.appendChild(dom.el("br", ""));
      }
      node.appendChild(dom.el("span", "", line));
    });
    return node;
  }

  function drawSections(k, sections) {
    // The plain roads of the map file: all lines of one style as one shape.
    var plain = {};
    var plainOrder = [];
    var named = [];
    sections.forEach(function (section) {
      // A section of the results file, or one that a record names, is drawn on its own.
      if (section.in_results || section.from_record) {
        named.push(section);
        return;
      }
      var key = section.style.css_class;
      if (!plain[key]) {
        plain[key] = { style: section.style, lines: [] };
        plainOrder.push(key);
      }
      plain[key].lines.push(swap(section.line));
    });
    // The streets first and the main roads last, so that a main road lies
    // over a street. Under each group of a known class lies its casing: the
    // same lines in the ground colour, a little wider, which parts a road
    // from the roads it crosses, as on a printed road map.
    plainOrder.sort(function (a, b) { return (plain[a].style.rank || 0) - (plain[b].style.rank || 0); });
    plainOrder.forEach(function (key) {
      var style = plain[key].style;
      if (style.group) {
        var casing = lineOptions(k, style, "roads");
        casing.weight = style.weight + CASING_EXTRA;
        casing.className = "road road-casing road-g-" + style.group;
        casing.dashArray = null;
        k.L.polyline(plain[key].lines, casing).addTo(k.group);
      }
      k.L.polyline(plain[key].lines, lineOptions(k, style, "roads")).addTo(k.group);
    });

    // The casings of the yellow lines first, all of them, so that no casing
    // covers the yellow of a road it meets. A casing is solid: in the gaps of
    // a dashed or dotted line it shows the ground, so the line still reads.
    named.forEach(function (section) {
      var casing = section.style.casing;
      if (!casing) {
        return;
      }
      var under = lineOptions(k, section.style, "sections");
      under.color = casing.colour;
      under.weight = casing.weight;
      under.dashArray = null;
      under.lineCap = "round";
      under.className = casing.css_class + (section.dimmed ? " is-dimmed" : "");
      k.L.polyline(swap(section.line), under).addTo(k.group);
    });

    // The line as prepared, and a wide unseen line over it that carries the hover text.
    named.forEach(function (section) {
      var line = swap(section.line);
      var look = lineOptions(k, section.style, "sections");
      // A road of another status than the one brought forward is drawn fainter.
      if (section.dimmed) {
        look.className += " is-dimmed";
      }
      k.L.polyline(line, look).addTo(k.group);
      if (!section.hover) {
        return;
      }
      var hit = k.L.polyline(line, {
        pane: "nh-sections",
        renderer: k.renderers.sections,
        weight: HOVER_LINE_WIDTH,
        opacity: 0,
        className: "road-hit",
        interactive: true
      });
      hit.bindTooltip(hoverText(section.hover), { sticky: true, className: "map-hover", opacity: 1 });
      // A press on the road picks it: the screen object gave the action.
      if (section.pick_action) {
        hit.on("click", function () {
          if (k.send) {
            k.send(section.pick_action);
          }
        });
      }
      hit.addTo(k.group);
    });
  }

  // A ring at the place of each record: a short bridge would be lost without it.
  function drawMarkers(k, markers) {
    markers.forEach(function (marker) {
      var ring = k.L.circleMarker(swap(marker.position), {
        pane: "nh-marks",
        renderer: k.renderers.marks,
        radius: RECORD_RING_RADIUS,
        color: marker.colour,
        weight: RECORD_RING_WIDTH,
        opacity: 1,
        fill: true,
        fillOpacity: 0,
        className: marker.css_class,
        interactive: true
      });
      ring.bindTooltip(hoverText(marker.hover), { sticky: true, className: "map-hover", opacity: 1 });
      // The ring lies over the road of its record and takes the press meant
      // for it: a press on the ring picks that road.
      if (marker.pick_action) {
        ring.options.className = marker.css_class + " is-pickable";
        ring.on("click", function () {
          if (k.send) {
            k.send(marker.pick_action);
          }
        });
      }
      ring.addTo(k.group);
    });
  }

  // The picked section: a dashed ring at the middle of its line. When another
  // section is picked, the map moves so that the ring is in its middle; the
  // zoom stays the user's.
  function drawPicked(k, picked) {
    if (!picked) {
      k.pickedId = null;
      return;
    }
    var at = swap(picked.position);
    k.L.circleMarker(at, {
      pane: "nh-marks",
      renderer: k.renderers.marks,
      radius: PICK_RING_RADIUS,
      weight: RECORD_RING_WIDTH,
      opacity: 1,
      fill: false,
      className: "pick-ring",
      interactive: false
    }).addTo(k.group);
    if (k.pickedId !== picked.id) {
      k.pickedId = picked.id;
      pageMoves(k);
      k.map.panTo(at, { animate: !REDUCED_MOTION, duration: 0.35 });
      if (REDUCED_MOTION) {
        k.fitting = false;
      }
    }
  }

  // A dashed yellow ring on every road whose status the chosen option changes.
  function drawOptionMarks(k, marks) {
    marks.forEach(function (mark) {
      k.L.circleMarker(swap(mark.position), {
        pane: "nh-marks",
        renderer: k.renderers.marks,
        radius: OPTION_RING_RADIUS,
        weight: 2,
        opacity: 1,
        fill: false,
        className: "option-ring",
        interactive: false
      }).addTo(k.group);
    });
  }

  function drawPlaces(k, places) {
    k.named = [];
    places.forEach(function (place) {
      var dot = k.L.circleMarker(swap(place.position), {
        pane: "nh-places",
        renderer: k.renderers.places,
        radius: PLACE_DOT_BY_RANK[place.rank] || PLACE_DOT_RADIUS,
        stroke: false,
        fillOpacity: 1,
        className: (place.named ? "place-dot" : "place-dot place-unnamed") + " place-r" + (place.rank || 3),
        interactive: place.named
      });
      dot.addTo(k.group);
      if (!place.named) {
        return;
      }
      // The label is in Latin letters; the name as the file writes it, where
      // it differs, is its hover text.
      var label = dom.el("span", "", place.name);
      if (place.name_original) {
        label.title = place.name_original;
      }
      dot.bindTooltip(label, {
        permanent: true,
        direction: "right",
        offset: PLACE_LABEL_OFFSET,
        className: "place-label place-r" + (place.rank || 3),
        opacity: 1
      });
      k.named.push(dot);
      // A name that had no room shows while the pointer is over its dot.
      dot.on("mouseover", function () {
        showLabel(dot, true);
      });
      dot.on("mouseout", function () {
        showLabel(dot, false);
      });
    });
    declutter(k);
  }

  function showLabel(dot, on) {
    var label = dot.getTooltip() && dot.getTooltip().getElement();
    if (label) {
      label.classList.toggle("label-show", on);
    }
  }

  // A short piece of line in the legend, in the style of the screen object.
  function lineSample(style) {
    var holder = dom.el("span", "sample-holder");
    holder.innerHTML = LINE_SAMPLE_MARKUP;
    var line = holder.querySelector("line");
    // The casing of a yellow line, as on the map: a copy of the line under it.
    if (style.casing) {
      var under = line.cloneNode(false);
      under.setAttribute("class", style.casing.css_class);
      under.setAttribute("stroke", style.casing.colour);
      under.setAttribute("stroke-width", style.casing.weight);
      under.setAttribute("stroke-linecap", "round");
      line.parentNode.insertBefore(under, line);
    }
    line.setAttribute("class", style.css_class);
    line.setAttribute("stroke", style.colour);
    line.setAttribute("stroke-width", style.weight);
    line.setAttribute("stroke-linecap", style.line_cap);
    if (style.dash) {
      line.setAttribute("stroke-dasharray", style.dash);
    }
    return holder;
  }

  function waterSample(cls) {
    // The river in its channel: a solid key, drawn by the stylesheet.
    if (cls.key_class) {
      return dom.el("span", "sample-holder " + cls.key_class);
    }
    var holder = dom.el("span", "sample-holder");
    holder.innerHTML = WATER_SAMPLE_MARKUP;
    var rect = holder.querySelector("rect");
    rect.setAttribute("class", cls.css_class);
    rect.setAttribute("fill", HATCH[cls.pattern]);
    return holder;
  }

  // The ring of the legend, in the class that the screen object gives: the
  // class of the status that all the records share, or the plain sample.
  function ringSample(cssClass) {
    var holder = dom.el("span", "sample-holder");
    holder.innerHTML = RING_SAMPLE_MARKUP;
    if (cssClass) {
      holder.querySelector("circle").setAttribute("class", cssClass);
    }
    return holder;
  }

  function legendEntry(sample, text) {
    var entry = dom.el("li", "legend-item");
    entry.appendChild(sample);
    entry.appendChild(dom.el("span", "", text));
    return entry;
  }

  function drawLegend(k, view) {
    var states = dom.el("ul", "legend-list");
    view.legend.forEach(function (item) {
      states.appendChild(legendEntry(lineSample(item.style), item.text));
    });
    if (view.markers_legend.show) {
      states.appendChild(legendEntry(ringSample(view.markers_legend.css_class), view.markers_legend.text));
    }
    if (view.option_marks.length) {
      states.appendChild(legendEntry(ringSample("option-ring option-ring-sample"), view.option_marks_text));
    }
    if (view.picked) {
      states.appendChild(legendEntry(ringSample("pick-ring pick-ring-sample"), view.picked_text));
    }
    if (k.beaconsFromCheck > 0) {
      states.appendChild(legendEntry(ringSample("beacon-sample"), BEACON_TEXT));
    }
    k.legend.appendChild(states);

    // The kinds of road, the rivers and the border: what is drawn under the statuses.
    if (view.roads_legend.length || view.backdrop_legend.length) {
      var base = dom.el("ul", "legend-list");
      view.roads_legend.forEach(function (item) {
        base.appendChild(legendEntry(lineSample({
          css_class: item.css_class, colour: "currentColor", weight: item.weight, line_cap: "round", dash: null
        }), item.text));
      });
      view.backdrop_legend.forEach(function (item) {
        // An area has a swatch, a line has a line.
        var sample = item.id === "settled"
          ? dom.el("span", "sample-holder " + item.css_class)
          : lineSample({ css_class: item.css_class, colour: "currentColor", weight: item.id === "stream" ? 1 : 2, line_cap: "round", dash: null });
        base.appendChild(legendEntry(sample, item.text));
      });
      k.legend.appendChild(base);
    }

    if (view.widths.length) {
      var widths = dom.el("ul", "legend-list");
      view.widths.forEach(function (item) {
        widths.appendChild(legendEntry(lineSample({
          css_class: "sample-width",
          colour: "currentColor",
          weight: item.weight,
          line_cap: "round",
          dash: null
        }), item.text));
      });
      k.legend.appendChild(widths);
    }

    if (view.water.has_water) {
      var water = dom.el("ul", "legend-list");
      view.water.classes.forEach(function (cls) {
        water.appendChild(legendEntry(waterSample(cls), cls.text));
      });
      k.legend.appendChild(water);
    }
    // The notes of the map, one row each, in one fold of the legend, so that
    // the open legend is a key and not a page of text.
    var notes = dom.el("ul", "legend-list legend-notes");
    [view.option_marks_note, view.widths_text, view.water.note, view.backdrop_note, view.settled_note, view.fit.note, view.not_drawn_text].forEach(function (note) {
      if (note) {
        notes.appendChild(dom.el("li", "legend-note", note));
      }
    });
    if (notes.children && notes.children.length) {
      k.legend.appendChild(dom.folded("legend-notes-fold", view.notes_heading || "About this map", notes));
    }
  }

  // A bridge over the river's channel: a small arch over the middle of its
  // line, so that "river under the bridge" is seen, not only read.
  var ARCH_MARKUP = '<svg viewBox="0 0 12 8" width="12" height="8" aria-hidden="true"><path class="bridge-arch-line" d="M1 7 Q6 0 11 7"/></svg>';
  function drawArches(k, sections) {
    sections.forEach(function (section) {
      if (!section.over_channel || !Array.isArray(section.arch_at)) {
        return;
      }
      k.L.marker(swap(section.arch_at), {
        pane: "nh-marks",
        interactive: false,
        keyboard: false,
        icon: k.L.divIcon({ className: "bridge-arch", html: ARCH_MARKUP, iconSize: [12, 8], iconAnchor: [6, 10] })
      }).addTo(k.group);
    });
  }

  // The coverage bar: three parts sized by the screen object's kilometres,
  // the line of the three numbers, and the engine's sentences in a fold.
  function drawCoverage(k, coverage) {
    dom.clear(k.coverage);
    k.coverage.hidden = !(coverage && coverage.show);
    if (k.coverage.hidden) {
      return;
    }
    k.coverage.appendChild(dom.el("span", "coverage-name", coverage.name));
    var bar = dom.el("div", "coverage-bar");
    bar.setAttribute("aria-hidden", "true");
    coverage.parts.forEach(function (part) {
      if (typeof part.grow === "number") {
        var piece = dom.el("span", "coverage-" + part.id);
        piece.style.flexGrow = String(part.grow);
        bar.appendChild(piece);
      }
    });
    k.coverage.appendChild(bar);
    var text = dom.el("span", "coverage-text", coverage.text);
    text.title = coverage.title;
    k.coverage.appendChild(text);
    if (coverage.sentences.length) {
      var list = dom.el("ul", "coverage-sentences");
      coverage.sentences.forEach(function (sentence) { list.appendChild(dom.el("li", "", sentence)); });
      k.coverage.appendChild(dom.folded("coverage-how", coverage.how, list));
    }
  }

  views.map = function (screen, send) {
    var mount = dom.mount("view-map");
    if (!mount || !root.L) {
      return;
    }
    var view = screen.map;
    var k = kept || (kept = build(mount));
    k.scenario = screen.chosen ? screen.chosen.scenario : null;
    drawLand(k);

    k.group.clearLayers();
    dom.clear(k.legend);
    k.empty.textContent = view.empty_text;
    k.empty.hidden = view.available;
    k.canvas.hidden = !view.available;
    k.legendFold.hidden = !view.available;
    k.info.hidden = !view.available;
    k.info.textContent = view.picked ? view.picked.text : view.info_empty_text;
    // The chips, drawn anew from the screen object; the map field knows
    // whether one status is brought forward, for the stylesheet.
    dom.clear(k.chips);
    k.chips.hidden = !(view.available && view.chips.length > 0);
    k.chips.setAttribute("aria-label", view.chips_name);
    view.chips.forEach(function (chip) {
      var button = dom.button("", "map-chip", chip.action, send, chip.key, chip.chosen);
      button.appendChild(dom.el("span", "chip-count", chip.count_text));
      button.appendChild(dom.space());
      button.appendChild(dom.el("span", "chip-text", chip.text));
      button.title = view.chips_name;
      if (chip.chosen) {
        button.classList.add("is-on");
      }
      k.chips.appendChild(button);
    });
    k.canvas.classList.toggle("map-focus", !!view.focus);
    k.info.classList.toggle("has-pick", !!view.picked);
    k.legendFold.firstChild.textContent = view.legend_heading;

    // The fit button: its words and its action come from the screen object.
    var button = view.fit.button;
    k.send = send;
    k.fitAction = button.action;
    k.fitButton.hidden = !(view.available && button.show);
    k.fitButton.textContent = button.text;
    k.fitButton.setAttribute("data-key", button.key);
    if (!view.available) {
      return;
    }

    k.bounds = view.fit.bounds;
    k.map.invalidateSize(false);
    fit(k, view.fit.bounds, [screen.chosen.scenario, view.fit.choice].join("|"));
    if (k.creditText !== view.credit) {
      if (k.creditText) { k.credit.removeAttribution(k.creditText); }
      if (view.credit) { k.credit.addAttribution(view.credit); }
      k.creditText = view.credit;
    }
    drawOutline(k, view.area_outline);
    drawBackdrop(k, view);
    drawWater(k, view.water);
    drawSections(k, view.sections);
    drawArches(k, view.sections);
    drawMarkers(k, view.markers);
    drawOptionMarks(k, view.option_marks);
    drawFlow(k, view.sections, view.option_marks.map(function (mark) { return mark.id; }), k.group, "");
    k.previewGroup.clearLayers();
    k.lastSections = view.sections;
    k.beaconsFromCheck = drawBeacons(k, screen, view);
    drawPicked(k, view.picked);
    drawPlaces(k, view.places);
    drawRoadLabels(k, view.road_labels);
    drawLegend(k, view);
    drawCoverage(k, view.coverage);
  };
  // The roads that an option would change, shown while the pointer is over
  // its row; an empty list takes the preview away. The ids come from the
  // wiring (js/app.js), which asks the view state for them.
  views.map.preview = function (ids) {
    if (!kept) {
      return;
    }
    kept.previewGroup.clearLayers();
    if (ids && ids.length) {
      drawFlow(kept, kept.lastSections, ids, kept.previewGroup, "option-preview");
    }
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
