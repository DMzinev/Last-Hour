// What it does: draws the options. With a results file: in the order the
//   engine ranked them (fewest vehicle-days with no route first, then lowest
//   detour cost), one row per option: its rank and name (a text button; the
//   chosen one is underlined) and how many days it is counted for; then its
//   vehicle-days with no route with a bar of their own, its person-days cut
//   off, its output exposed (an upper bound), and its detour cost with a
//   stacked bar of the two cost types (lost time, extra kilometres) and a thin
//   line for the range. The numbers of an option stand beside each other and
//   are never added. The chosen option also shows its steps, how sure the
//   choice is, what it avoids per day and the "pays for itself" sentence.
//   Without a results file (a scenario whose calculation has not run): every
//   option shows its steps in order, each with its days as the scenario folder
//   gives them, and the detour cost reads "not computed". There is no bar and
//   no button, and nothing is added up here.
// What it reads: screen.options of js/viewstate.js (dimitar/web/SCREEN.md,
//   section 8). Every width of a bar arrives ready as a text ("78.06%").
// What it gives: NextHour.views.options(screen, send). It draws into the
//   element "view-options" and sends the action of an option on a click.
//   It holds no arithmetic and never reads the results file.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};
  var views = NextHour.views = NextHour.views || {};
  var dom = NextHour.dom;

  // The width that the view state gives to a part that has nothing to draw.
  var NO_WIDTH = "0%";

  function legend(items) {
    var list = dom.el("ul", "key-list");
    items.forEach(function (item) {
      var entry = dom.el("li", "key-item");
      entry.appendChild(dom.el("span", ["key", item.css_class].join(" ")));
      entry.appendChild(dom.el("span", "", item.name));
      list.appendChild(entry);
    });
    return list;
  }

  // One piece of a bar, with its words and its label and source under the pointer.
  function piece(part) {
    var node = dom.el("span", ["bar-part", part.css_class].join(" "));
    node.style.width = part.width;
    node.title = [part.name, ": ", part.value.full, ". ", part.value.title].join("");
    return node;
  }

  // The bar of the vehicle-days with no route: one piece, a count.
  function countBar(part) {
    var box = dom.el("div", "bar bar-count");
    box.setAttribute("role", "img");
    box.setAttribute("aria-label", [part.name, part.value.full].join(": "));
    var track = dom.el("div", "bar-track");
    if (part.width !== NO_WIDTH) {
      track.appendChild(piece(part));
    }
    box.appendChild(track);
    return box;
  }

  // The stacked bar of the detour cost and, under it, the thin line from its
  // low to its high value.
  function costBar(row) {
    var box = dom.el("div", "bar");
    box.setAttribute("role", "img");
    box.setAttribute("aria-label", row.parts.map(function (part) {
      return [part.name, part.value.full].join(": ");
    }).join("; "));

    var track = dom.el("div", "bar-track");
    row.parts.forEach(function (part) {
      if (part.width !== NO_WIDTH) {
        track.appendChild(piece(part));
      }
    });
    box.appendChild(track);

    var rangeTrack = dom.el("div", "range-track");
    if (row.range_line.computed) {
      var line = dom.el("span", "range-line");
      line.style.left = row.range_line.left;
      line.style.width = row.range_line.width;
      line.title = ["Low to high: ", row.range_line.text, ". ", row.range.title].join("");
      rangeTrack.appendChild(line);
    }
    box.appendChild(rangeTrack);
    return box;
  }

  // The steps of an option: the name of each step, the days it is counted for, the
  // roads in that step and, where it has no days, why.
  function plan(steps) {
    var list = dom.el("ol", "steps plan");
    steps.forEach(function (step) {
      var entry = dom.el("li", "plan-step");
      entry.appendChild(dom.el("span", "plan-name", step.name));
      entry.appendChild(dom.line("plan-line", step.days_name, step.days, "full"));
      if (step.sets_text) {
        var sets = dom.el("p", "plan-line plan-sets", step.sets_text);
        // The engine's own words (which name the sections by id): hover only.
        if (step.sets_title) {
          sets.title = step.sets_title;
        }
        // A long list of roads sits behind one line; a short one is in sight.
        entry.appendChild(step.sets_folded ? dom.folded("plan-roads", step.sets_heading, sets) : sets);
      }
      if (step.note) {
        entry.appendChild(dom.el("p", "plan-line plan-note", step.note));
      }
      list.appendChild(entry);
    });
    return list;
  }

  // What an open option shows under its numbers.
  function more(row) {
    var box = dom.el("div", "option-more");

    if (row.plan.length) {
      box.appendChild(dom.el("p", "more-name", "Steps, in order"));
      box.appendChild(plan(row.plan));
    }

    // The lines of a result: only where a results file stands behind the option.
    if (row.result_lines) {
      // One line per other option: a fold, so that eight such lines do not
      // push the numbers out of sight.
      var sure = dom.el("ul", "plain-list");
      row.sureness.forEach(function (fig) {
        var entry = dom.el("li", "");
        entry.appendChild(dom.figure(fig, "", "text"));
        sure.appendChild(entry);
      });
      box.appendChild(dom.folded("options-sure", "How sure the choice is", sure));

      // A line the file holds no figure or sentence for is left out: "not
      // computed" under every option reads as a fault of the page.
      // The range of what it avoids is written here only where the engine
      // gave no sentence: the sentence under the name holds the same range.
      var hasSentence = row.pays_for_itself && row.pays_for_itself.computed !== false;
      if (!hasSentence && row.avoided && row.avoided.computed !== false) {
        box.appendChild(dom.line("more-line", row.avoided_name, row.avoided, "full"));
      }
      // The modelled estimate of the option: its own line, never part of the numbers above.
      if (row.modelled && row.modelled.show) {
        box.appendChild(dom.modelledLine("more-line", row.modelled));
        box.appendChild(dom.el("p", "note", row.modelled.note));
      }
    }
    return box;
  }

  // The numbers of an option of a results file, each on its own line.
  function numbers(row) {
    var box = dom.el("div", "option-numbers");

    // First what the engine ranks by first: the vehicle-days with no route.
    // A count the file does not hold for this option is left out: a line of
    // "not computed" opening each block says nothing to a reader.
    if (row.no_route.value.computed !== false) {
      box.appendChild(dom.line("option-line option-line-first", row.no_route.name, row.no_route.value, "full"));
      box.appendChild(countBar(row.no_route));
    }
    [row.cut_off, row.exposed].forEach(function (part) {
      if (part.value.computed !== false) {
        box.appendChild(dom.line("option-line", part.name, part.value, "full"));
      }
    });

    // Then the detour cost, with its two parts as a bar.
    box.appendChild(dom.line("option-line option-line-cost", row.total_name, row.total, "full"));
    if (row.computed) {
      box.appendChild(costBar(row));
    }
    box.appendChild(dom.line("option-range", "Low to high", row.range, "full"));
    return box;
  }

  function optionRow(row, send) {
    var box = dom.el("li", "option");
    if (row.chosen) {
      box.classList.add("option-chosen");
    }
    // The pointer over an option shows on the map the roads it would change,
    // before any press; the wiring asks the view state which they are.
    var wiring = root.NextHour && root.NextHour.player;
    if (wiring && typeof wiring.preview === "function" && row.selectable !== false) {
      box.addEventListener("mouseenter", function () { wiring.preview(row.id); });
      box.addEventListener("mouseleave", function () { wiring.preview(null); });
    }

    var head = dom.el("div", "option-head");
    var title = dom.el("div", "option-title");
    // The rank is the engine's; a row without one shows none.
    dom.add(title, [dom.figure(row.rank, "option-rank", "text")]);
    if (row.selectable) {
      var name = dom.button(row.name, "text-button option-name", row.action, send, ["option", row.id].join(":"), row.chosen);
      if (row.chosen) {
        name.classList.add("is-current");
      }
      title.appendChild(name);
    } else {
      // Nothing to choose between yet: the name is plain text.
      head.classList.add("option-head-plain");
      title.appendChild(dom.el("h3", "option-name option-name-plain", row.name));
    }
    head.appendChild(title);
    dom.add(head, [dom.figure(row.period, "option-period", "full")]);
    box.appendChild(head);
    // The engine's sentence on the state the option starts from: in sight
    // without opening the row.
    if (row.starts_from_note) {
      box.appendChild(dom.el("p", "option-line", row.starts_from_note));
    }
    // What the option saves, in the engine's sentence, under its name: it is
    // the answer the row is read for (seen on 29 Nov 2026: it was the last
    // muted line of the block).
    if (row.result_lines && row.pays_for_itself && row.pays_for_itself.computed !== false) {
      var saves = dom.el("p", "option-saves");
      saves.appendChild(dom.figure(row.pays_for_itself, "", "text"));
      box.appendChild(saves);
    }

    if (row.result_lines) {
      box.appendChild(numbers(row));
    } else {
      // No results file: one line says that the cost is not computed.
      box.appendChild(dom.line("option-line", row.total_name, row.total, "full"));
    }

    if (row.expanded) {
      box.appendChild(more(row));
    }
    return box;
  }

  views.options = function (screen, send) {
    var mount = dom.mount("view-options");
    if (!mount) {
      return;
    }
    dom.clear(mount);
    var options = screen.options;

    mount.appendChild(dom.el("h2", "section-heading", options.heading));
    if (options.note) {
      mount.appendChild(dom.el("p", "options-note", options.note));
    }
    if (options.legend.length) {
      mount.appendChild(legend(options.legend));
    }

    // The options that the engine says change nothing are gathered in one
    // fold after the list; each keeps its button, so that it can be chosen.
    var same = options.same || null;
    var list = dom.el("ol", "option-list");
    options.rows.forEach(function (row) {
      if (same === null || same.ids.indexOf(row.id) === -1) {
        list.appendChild(optionRow(row, send));
      }
    });
    mount.appendChild(list);
    if (same !== null) {
      var sameList = dom.el("ul", "options-same-list");
      options.rows.forEach(function (row) {
        if (same.ids.indexOf(row.id) !== -1) {
          var entry = dom.el("li", "");
          entry.appendChild(dom.button(row.name, "text-button option-name", row.action, send, ["option", row.id].join(":"), row.chosen));
          sameList.appendChild(entry);
        }
      });
      mount.appendChild(dom.folded("options-same", same.text + ": " + same.names.join(", "), sameList));
    }

    if (options.scale_note) {
      mount.appendChild(dom.el("p", "note", options.scale_note));
    }
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
