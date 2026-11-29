// What it does: draws the help of the page: what each part is, how it is
//   reached, what its results mean and where its limits are. One heading and
//   one short text per part.
// What it reads: screen.help of js/viewstate.js (dimitar/web/SCREEN.md): the
//   heading and the list of titles and texts. The words are the view state's.
// What it gives: NextHour.views.help(screen). It draws into the element
//   "view-help". It holds no arithmetic, sends no action and never reads the
//   results file.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};
  var views = NextHour.views = NextHour.views || {};
  var dom = NextHour.dom;

  views.help = function (screen) {
    var mount = dom.mount("view-help");
    if (!mount) {
      return;
    }
    dom.clear(mount);
    var help = screen.help;
    mount.appendChild(dom.el("h2", "section-heading", help.heading));
    var list = dom.el("div", "help-list");
    help.items.forEach(function (item) {
      var part = dom.el("div", "help-item");
      part.appendChild(dom.el("h3", "item-heading", item.title));
      part.appendChild(dom.el("p", "help-text", item.text));
      list.appendChild(part);
    });
    mount.appendChild(list);
  };
})(typeof globalThis !== "undefined" ? globalThis : this);