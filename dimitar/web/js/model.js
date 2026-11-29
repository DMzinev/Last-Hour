// What it does: the MODEL layer of the page. It holds the results files, the
//   map files and, for a scenario without a results file, the files of its
//   scenario folder, exactly as they were loaded, and lets nobody change them.
//   One exception: a results file with shared lists (a top-level "shared"
//   block) is held expanded, equal to the engine's own output (see expandShared).
// What it reads: the global NEXT_HOUR_DATA that dimitar/publish.py packs into
//   data/data.js ({ packed, order, results: {<id>: ...}, maps: {<id>: ...},
//   folders: {<id>: {scenario, records, options, counts, places}},
//   stories: {<id>: ...} }), or any object of that shape handed to create().
// What it gives: NextHour.model.expandShared(resultsFile, scenarioId) -> the
//   file with its shared lists put back; and NextHour.model.create(data) -> a frozen model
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

  // The fields of a state that may stand in "shared" (our requirements, the form of a
  // results file with shared lists); "modelled" of a state's "totals" may too.
  var SHARED_STATE_FIELDS = ["sections", "places", "corridors"];

  function hasOwn(object, key) {
    return Object.prototype.hasOwnProperty.call(object, key);
  }

  // A reference is {"$shared": "<id>"} and nothing else.
  function isReference(value) {
    return isPlainObject(value) && Object.keys(value).length === 1 && typeof value.$shared === "string";
  }

  // Input: a value of the file, the "shared" block, the scenario id (for the error).
  // Output: the value under the id if the value is a reference, else the value itself.
  // An id that "shared" does not hold is an error, never an empty list.
  function resolve(value, shared, scenarioId) {
    if (!isReference(value)) {
      return value;
    }
    if (!hasOwn(shared, value.$shared)) {
      throw new Error("Results file of scenario \"" + scenarioId + "\": shared list \""
        + value.$shared + "\" is not in its \"shared\" block.");
    }
    return shared[value.$shared];
  }

  // Input: one results file and its scenario id. Output: the file as the engine
  // wrote it, without "shared". A file without "shared" comes back as the very
  // same object. With "shared", the top level, the states array, each state and
  // a state's "totals" are new shallow copies; every other object is the one
  // loaded, and every state that points to one id gets the very same value,
  // so a large file is not copied in memory. The loaded file is not changed.
  function expandShared(results, scenarioId) {
    if (!isPlainObject(results) || !hasOwn(results, "shared")) {
      return results;
    }
    var shared = results.shared;
    if (!isPlainObject(shared)) {
      throw new Error("Results file of scenario \"" + scenarioId + "\": \"shared\" is not an object.");
    }
    var out = {};
    Object.keys(results).forEach(function (key) {
      if (key !== "shared") {
        out[key] = results[key];
      }
    });
    if (Array.isArray(results.states)) {
      out.states = results.states.map(function (state) {
        if (!isPlainObject(state)) {
          return state;
        }
        var copy = {};
        Object.keys(state).forEach(function (key) {
          copy[key] = state[key];
        });
        SHARED_STATE_FIELDS.forEach(function (field) {
          if (hasOwn(state, field)) {
            copy[field] = resolve(state[field], shared, scenarioId);
          }
        });
        if (isPlainObject(state.totals) && hasOwn(state.totals, "modelled")) {
          var totals = {};
          Object.keys(state.totals).forEach(function (key) {
            totals[key] = state.totals[key];
          });
          totals.modelled = resolve(state.totals.modelled, shared, scenarioId);
          copy.totals = totals;
        }
        return copy;
      });
    }
    return out;
  }

  // Builds the model from the packed data. Unknown blocks and fields are kept as they are.
  // A results file with shared lists is expanded first (expandShared), so that
  // nothing after the model ever sees a {"$shared": ...} reference.
  function create(data) {
    var source = isPlainObject(data) ? data : {};
    var loaded = isPlainObject(source.results) ? source.results : {};
    var results = {};
    Object.keys(loaded).forEach(function (id) {
      results[id] = expandShared(loaded[id], id);
    });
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
    fromGlobal: fromGlobal,
    // Offered on its own so that another page (ivan/calc) reads shared lists by the same rule.
    expandShared: expandShared
  };

  NextHour.model = api;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
