// What it does: nothing yet. It is the place of a link between the page and a
//   local server, which was planned and then put off (decision 030, 29 Nov
//   2026). The page makes no request of any kind, served or opened from disk
//   (requirement S1).
// What it reads: nothing.
// What it gives: NextHour.live.start(app), called once by js/app.js after the
//   first drawing, so that the page starts the same way with or without a
//   link. "app" is the small interface that js/app.js offers for such a link
//   (see "What the link to the server may use" there).

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};

  NextHour.live = {
    start: function () {
      // No server is asked.
    }
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
