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
  var LINE_SAMPLE_MARKUP = "<svg class=\"sample\" viewBox=\"0 0 40 12\" width=\"40\" height=\"12\" aria-hidden=\"true\" focusable=\"false\"><line x1=\"3\" y1=\"6\" x2=\"37\" y2=\"6\"></line></svg>";
  var WATER_SAMPLE_MARKUP = "<svg class=\"sample\" viewBox=\"0 0 24 14\" width=\"24\" height=\"14\" aria-hidden=\"true\" focusable=\"false\"><rect x=\"0\" y=\"0\" width=\"24\" height=\"14\" rx=\"2\"></rect></svg>";
  var RING_SAMPLE_MARKUP = "<svg class=\"sample\" viewBox=\"0 0 24 24\" width=\"24\" height=\"24\" aria-hidden=\"true\" focusable=\"false\"><circle class=\"record-mark record-mark-sample\" cx=\"12\" cy=\"12\" r=\"9\"></circle></svg>";

  // Fixed sizes of things on the map that show no number.
  var PLACE_DOT_RADIUS = 4;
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
  // window's height less 350, at most 720).
  var LEGEND_OPEN_FROM_HEIGHT = 1180;

  var kept = null;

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
    var legend = dom.el("div", "map-legend");
    // The legend sits behind one line, so that the map with it is never
    // taller than the window: open on a tall window, closed on a low one.
    // It is decided once, here; after that the fold is the user's.
    var legendFold = dom.folded("map-legend-fold", "", legend);
    legendFold.open = !(root.innerHeight < LEGEND_OPEN_FROM_HEIGHT);
    var defs = dom.el("div", "map-defs-holder");
    defs.innerHTML = DEFS_MARKUP;

    var map = L.map(canvas, {
      attributionControl: false,
      zoomControl: true,
      scrollWheelZoom: false,
      dragging: !L.Browser.mobile,
      // No fading: a name that is taken away is gone at once, so that a redraw
      // never finds the names of the drawing before it.
      fadeAnimation: false,
      zoomSnap: 0.25,
      zoomDelta: 0.5
    });

    var renderers = {};
    ["water", "roads", "sections", "marks", "places"].forEach(function (name) {
      var pane = ["nh", name].join("-");
      map.createPane(pane).classList.add("map-pane", pane);
      renderers[name] = L.svg({ pane: pane });
    });

    var k = {
      L: L,
      map: map,
      canvas: canvas,
      empty: empty,
      legend: legend,
      legendFold: legendFold,
      renderers: renderers,
      group: L.layerGroup().addTo(map),
      named: [],        // the dots of the places whose names are drawn, in the order of the screen object
      bounds: null,     // the area of the screen object that was drawn last
      fitted: null,     // the area and the size of the field at the last fit
      send: null,       // where the fit button sends its action
      fitAction: null,  // the action of the fit button, as the screen object gave it
      info: info,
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
    dom.add(field, [canvas, k.fitButton, empty, info, legendFold, defs]);
    mount.appendChild(field);

    // After a zoom the names sit elsewhere: decide again which ones have room.
    map.on("zoomend", function () {
      declutter(k);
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
    }
    return k;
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
  function fit(k, bounds) {
    var size = k.map.getSize();
    if (size.x < FIT_SMALLEST_FIELD[0] || size.y < FIT_SMALLEST_FIELD[1]) {
      // The map tool remembers the size it measured and, until it has shown
      // an area once, does not measure again by itself. So a page first
      // loaded into a window of no size would keep an empty map for good.
      // "_sizeChanged" is the map tool's own mark (Leaflet 1.9.4, the copy in
      // vendor/) that makes its next getSize() measure the field anew.
      k.map._sizeChanged = true;
      return;
    }
    var wanted = JSON.stringify([bounds, size.x, size.y]);
    if (k.fitted === wanted) {
      return;
    }
    if (bounds) {
      k.map.fitBounds(swap(bounds), {
        paddingTopLeft: FIT_ROOM_TOP_LEFT,
        paddingBottomRight: FIT_ROOM_BOTTOM_RIGHT,
        maxZoom: FIT_CLOSEST_ZOOM,
        animate: false
      });
    } else {
      k.map.fitWorld({ animate: false });
    }
    k.fitted = wanted;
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

  function hoverText(text) {
    return dom.el("span", "", text);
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
    plainOrder.forEach(function (key) {
      k.L.polyline(plain[key].lines, lineOptions(k, plain[key].style, "roads")).addTo(k.group);
    });

    // The line as prepared, and a wide unseen line over it that carries the hover text.
    named.forEach(function (section) {
      var line = swap(section.line);
      k.L.polyline(line, lineOptions(k, section.style, "sections")).addTo(k.group);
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
      k.map.panTo(at, { animate: false });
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
        radius: PLACE_DOT_RADIUS,
        stroke: false,
        fillOpacity: 1,
        className: place.named ? "place-dot" : "place-dot place-unnamed",
        interactive: place.named
      });
      dot.addTo(k.group);
      if (!place.named) {
        return;
      }
      dot.bindTooltip(dom.el("span", "", place.name), {
        permanent: true,
        direction: "right",
        offset: PLACE_LABEL_OFFSET,
        className: "place-label",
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
    k.legend.appendChild(states);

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
    [view.option_marks_note, view.widths_text, view.water.note, view.fit.note, view.not_drawn_text].forEach(function (note) {
      if (note) {
        k.legend.appendChild(dom.el("p", "legend-note", note));
      }
    });
  }

  views.map = function (screen, send) {
    var mount = dom.mount("view-map");
    if (!mount || !root.L) {
      return;
    }
    var view = screen.map;
    var k = kept || (kept = build(mount));

    k.group.clearLayers();
    dom.clear(k.legend);
    k.empty.textContent = view.empty_text;
    k.empty.hidden = view.available;
    k.canvas.hidden = !view.available;
    k.legendFold.hidden = !view.available;
    k.info.hidden = !view.available;
    k.info.textContent = view.picked ? view.picked.text : view.info_empty_text;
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
    fit(k, view.fit.bounds);
    drawOutline(k, view.area_outline);
    drawWater(k, view.water);
    drawSections(k, view.sections);
    drawMarkers(k, view.markers);
    drawOptionMarks(k, view.option_marks);
    drawPicked(k, view.picked);
    drawPlaces(k, view.places);
    drawLegend(k, view);
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
