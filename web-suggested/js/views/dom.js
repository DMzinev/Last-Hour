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
//   figure(fig, className, field)     -> a number of the screen object as text,
//                                        with its label and source as hover text
//   line(className, name, fig, field) -> "<name>: <number>" as one paragraph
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

  // "<name>: <number>" on one line: one fact per line.
  function line(className, name, fig, field) {
    var node = el("p", className);
    node.appendChild(el("span", "line-name", [name, ": "].join("")));
    node.appendChild(figure(fig, "", field || "full"));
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
    node.addEventListener("click", function () {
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
    figure: figure,
    line: line,
    button: button
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
