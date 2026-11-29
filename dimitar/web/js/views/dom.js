// What it does: small drawing helpers that every view shares, so that a number,
//   a button and a line of text are made the same way everywhere.
// What it reads: nothing from the results file. It is handed ready texts,
//   figures and actions of the screen object (dimitar/web/SCREEN.md).
// What it gives: NextHour.dom with
//   mount(id)                         -> the element a view draws into
//   clear(node)                       -> empties it
//   el(tag, className, text)          -> a new element with plain text
//   add(parent, children)             -> appends every child that is not null
//   space()                           -> one blank between two elements of text
//   showMount(node, show)             -> shows or hides the place of a view
//   folded(className, summary, body)  -> a text folded behind one line
//   foldedLater(className, summary, makeBody, open) -> the same, but the body
//                                        is made only when the fold opens
//   figure(fig, className, field)     -> a number of the screen object as text,
//                                        with its label and source as hover text
//   line(className, name, fig, field) -> "<name>: <number>" as one paragraph
//   modelledLine(className, view)     -> "<name>: <number>; low to high: <range>"
//                                        for a modelled estimate of the screen object
//   button(text, className, action, send, key, pressed) -> a button that sends
//                                        its action on a click
//   It computes nothing. Classic browser script, loaded before the views.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};
  var doc = root.document;

  function mount(id) {
    return doc.getElementById(id);
  }

  function clear(node) {
    while (node.firstChild) {
      node.removeChild(node.firstChild);
    }
    return node;
  }

  // Text is always set as plain text, never as markup.
  function el(tag, className, text) {
    var node = doc.createElement(tag);
    if (className) {
      node.className = className;
    }
    if (text !== undefined && text !== null) {
      node.textContent = text;
    }
    return node;
  }

  function add(parent, children) {
    children.forEach(function (child) {
      if (child) {
        parent.appendChild(child);
      }
    });
    return parent;
  }

  // One blank between two pieces of text that stand in elements of their own.
  function space() {
    return doc.createTextNode(" ");
  }

  // Shows or hides the whole place of a view. A hidden place takes no room,
  // so a part that a scenario does not have leaves no gap on the page.
  // Returns true when the place is to be drawn.
  function showMount(node, show) {
    node.hidden = !show;
    if (!show) {
      clear(node);
    }
    return show;
  }

  // A text that is folded behind one line (the browser's own "details"): the
  // line is always in sight, the text opens on a click.
  function folded(className, summary, body) {
    var node = el("details", className);
    node.appendChild(el("summary", "fold-line", summary));
    node.appendChild(body);
    return node;
  }

  // A fold whose body is made only when it is first opened (or at once when
  // "open" is true): a long list then costs nothing while it stays closed.
  // makeBody() returns the element; it is called at most once.
  function foldedLater(className, summary, makeBody, open) {
    var node = el("details", className);
    node.appendChild(el("summary", "fold-line", summary));
    var made = false;
    function make() {
      if (!made) {
        made = true;
        node.appendChild(makeBody());
      }
    }
    if (open === true) {
      make();
      node.open = true;
    }
    node.addEventListener("toggle", function () {
      if (node.open === true) {
        make();
      }
    });
    return node;
  }

  // One number of the screen object. "field" is "text" (the number alone) or
  // "full" (the number with its unit). The hover text is the label and the
  // source, as the view state prepared it. A value the file does not hold
  // arrives as "not computed" and is drawn as such.
  function figure(fig, className, field) {
    if (!fig) {
      return null;
    }
    var node = el("span", ["fig", className].filter(Boolean).join(" "), fig[field || "text"]);
    if (fig.title) {
      node.title = fig.title;
    }
    if (fig.computed === false) {
      node.classList.add("fig-missing");
    }
    return node;
  }

  // A number that changed rolls to its new value instead of jumping. It is
  // motion only: the last frame writes exactly the text that the view state
  // prepared. A text rolls when it is a plain whole number (with commas),
  // alone or after words ("at most 46,634"): the words stay as they are and
  // only the digits move, and only when both texts begin with the same words.
  // Any other text does not roll at all. Nothing is rounded or recomputed.
  var ROLL_MS = 350;
  var WORDS_AND_NUMBER = /^(\D*?)(\d{1,3}(?:,\d{3})*|\d+)$/;
  function wordsOf(text) {
    var found = typeof text === "string" ? WORDS_AND_NUMBER.exec(text) : null;
    return found ? found[1] : null;
  }
  function wholeNumber(text) {
    var found = typeof text === "string" ? WORDS_AND_NUMBER.exec(text) : null;
    return found ? Number(found[2].replace(/,/g, "")) : null;
  }
  function roll(node, fromText, toText) {
    var from = wholeNumber(fromText);
    var to = wholeNumber(toText);
    var words = wordsOf(toText);
    var frameOf = root.requestAnimationFrame;
    var less = typeof root.matchMedia === "function" && root.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!node || from === null || to === null || from === to || words !== wordsOf(fromText) || typeof frameOf !== "function" || less) {
      return;
    }
    var began = null;
    node.textContent = fromText;
    frameOf(function frame(now) {
      if (began === null) { began = now; }
      var part = Math.min(1, (now - began) / ROLL_MS);
      var eased = 1 - Math.pow(1 - part, 3);
      if (part < 1) {
        node.textContent = words + String(Math.round(from + (to - from) * eased)).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
        frameOf(frame);
      } else {
        node.textContent = toText;
      }
    });
  }

  // "<name>: <number>" on one line: one fact per line.
  function line(className, name, fig, field) {
    var node = el("p", className);
    node.appendChild(el("span", "line-name", [name, ": "].join("")));
    node.appendChild(figure(fig, "", field || "full"));
    return node;
  }

  // The modelled estimate of the screen object (SCREEN.md, sections 7 and 8):
  // its name, its number and its range on one line. Both numbers carry their
  // own hover text; nothing is joined to another number.
  function modelledLine(className, view) {
    var node = line(className, view.name, view.value, "full");
    node.appendChild(el("span", "line-name", "; " + view.range_name + ": "));
    node.appendChild(figure(view.range, "", "full"));
    return node;
  }

  // A button that sends the action it was given. "key" names the button, so
  // that the page can put the keyboard focus back on it after a redraw.
  // "pressed" (true or false) marks a button that is on or off.
  function button(text, className, action, send, key, pressed) {
    var node = el("button", className, text);
    node.type = "button";
    if (key) {
      node.setAttribute("data-key", key);
    }
    if (pressed === true || pressed === false) {
      node.setAttribute("aria-pressed", String(pressed));
    }
    node.addEventListener("click", function (event) {
      // A press with the pointer leaves no focus on the button: Space then
      // plays the dates instead of pressing this button a second time. A
      // press from the keyboard (its count of clicks is 0) keeps the focus.
      if (event && event.detail > 0 && typeof node.blur === "function") {
        node.blur();
      }
      send(action);
    });
    return node;
  }

  NextHour.dom = {
    mount: mount,
    clear: clear,
    el: el,
    add: add,
    space: space,
    showMount: showMount,
    folded: folded,
    foldedLater: foldedLater,
    figure: figure,
    line: line,
    modelledLine: modelledLine,
    roll: roll,
    button: button
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
