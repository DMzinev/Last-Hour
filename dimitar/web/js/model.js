// What it does: the MODEL layer of the page. It holds the results files, the
//   map files and, for a scenario without a results file, the files of its
//   scenario folder, exactly as they were loaded, and lets nobody change them.
// What it reads: the global NEXT_HOUR_DATA that dimitar/publish.py packs into
//   data/data.js ({ packed, order, results: {<id>: ...}, maps: {<id>: ...},
//   folders: {<id>: {scenario, records, options, counts, places}},
//   stories: {<id>: ...} }), or any object of that shape handed to create().
// What it gives: NextHour.model.create(data) -> a frozen model
//   { packed, order: [ids], results: {<id>: results file}, maps: {<id>: map file},
//     folders: {<id>: the files of a scenario folder without a results file},
//     stories: {<id>: a "story" block of the test data} }.
//   "order" holds every scenario: those with a results file and those with a
//   folder only. A scenario without a map file has no entry in "maps".
//   It computes nothing and it never touches the page.
// Works as a classic browser script and in Node.js.

(function (root) {
  "use strict";

  var NextHour = root.NextHour = root.NextHour || {};

  // Freezes an object and everything inside it, so that a later write is refused.
  // Freezing changes no value.
  function deepFreeze(value) {
    if (value === null || typeof value !== "object" || Object.isFrozen(value)) {
      return value;
    }
    Object.freeze(value);
    var keys = Object.keys(value);
    for (var i = 0; i < keys.length; i += 1) {
      deepFreeze(value[keys[i]]);
    }
    return value;
  }

  function isPlainObject(value) {
    return value !== null && typeof value === "object" && !Array.isArray(value);
  }

  // Builds the model from the packed data. Unknown blocks and fields are kept as they are.
  function create(data) {
    var source = isPlainObject(data) ? data : {};
    var results = isPlainObject(source.results) ? source.results : {};
    var maps = isPlainObject(source.maps) ? source.maps : {};
    var folders = isPlainObject(source.folders) ? source.folders : {};
    var stories = isPlainObject(source.stories) ? source.stories : {};
    // Every scenario: first those with a results file, then those with a folder only.
    var ids = Object.keys(results);
    Object.keys(folders).forEach(function (id) {
      if (ids.indexOf(id) === -1) {
        ids.push(id);
      }
    });
    var order = [];
    var wanted = Array.isArray(source.order) ? source.order : [];
    var i;
    for (i = 0; i < wanted.length; i += 1) {
      if (ids.indexOf(wanted[i]) !== -1 && order.indexOf(wanted[i]) === -1) {
        order.push(wanted[i]);
      }
    }
    for (i = 0; i < ids.length; i += 1) {
      if (order.indexOf(ids[i]) === -1) {
        order.push(ids[i]);
      }
    }
    return deepFreeze({
      packed: isPlainObject(source.packed) ? source.packed : null,
      order: order,
      results: results,
      maps: maps,
      folders: folders,
      stories: stories
    });
  }

  // Builds the model from the global that data/data.js sets. An absent global gives an empty model.
  function fromGlobal() {
    return create(root.NEXT_HOUR_DATA);
  }

  var api = {
    create: create,
    fromGlobal: fromGlobal
  };

  NextHour.model = api;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
