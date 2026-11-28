// What it does: draws the story of the scenario above the lead number: which
//   of the three moments this scenario stands for (past, present or future)
//   and what that moment is called, the one question it answers, a few short
//   sentences, and the facts. A fact carries its label and its source as hover
//   text, like every other number. A scenario without a story shows nothing
//   here and the place takes no room.
// What it reads: screen.story of js/viewstate.js (dimitar/web/SCREEN.md,
//   section 16). The words come from the block "story" of the map file.
// What it gives: NextHour.views.story(screen, send). It draws into the
//   element "view-story". It sends no action, holds no arithmetic and never
//   reads a file.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};
  var views = NextHour.views = NextHour.views || {};
  var dom = NextHour.dom;

  views.story = function (screen) {
    var mount = dom.mount("view-story");
    if (!mount) {
      return;
    }
    var story = screen.story;
    if (!dom.showMount(mount, story.on)) {
      return;
    }
    dom.clear(mount);

    if (story.heading) {
      mount.appendChild(dom.el("h2", "section-heading", story.heading));
    }
    if (story.question) {
      mount.appendChild(dom.el("p", "story-question", story.question));
    }
    story.text.forEach(function (sentence) {
      mount.appendChild(dom.el("p", "story-text", sentence));
    });

    if (story.facts.length) {
      var facts = dom.el("ul", "story-facts");
      story.facts.forEach(function (fact) {
        var entry = dom.el("li", "story-fact");
        entry.appendChild(dom.figure(fact, "", "text"));
        facts.appendChild(entry);
      });
      mount.appendChild(facts);
    }

    if (story.test_data_text) {
      mount.appendChild(dom.el("p", "note", story.test_data_text));
    }
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
