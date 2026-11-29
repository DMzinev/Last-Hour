// What it does: tests that the page reads a results file with shared lists
//   (a top-level "shared" block and {"$shared": "<id>"} references inside
//   "states") exactly as it reads the same file written out in full.
// What it reads: contracts/worked-example.results.json and
//   contracts/worked-example/map.json; dimitar/web/js/model.js and
//   dimitar/web/js/viewstate.js.
// What it gives: a pass or a fail per test. Run from the project folder:
//   node --test dimitar/web/tests/
// The shared form: the results file MAY hold "shared": {<id>: value}; inside
//   "states" only, a state's "sections", "places", "corridors" and its
//   "totals.modelled" MAY be {"$shared": "<id>"}. A reader puts the value back
//   and drops "shared"; what it then holds equals the engine's own output.

"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const WEB = path.join(__dirname, "..");
const ROOT = path.join(WEB, "..", "..");
const modelApi = require(path.join(WEB, "js", "model.js"));
const vs = require(path.join(WEB, "js", "viewstate.js"));

const WORKED = "worked-example";
const STATE_FIELDS = ["sections", "places", "corridors"];

function readJson(file) {
  // A byte-order mark at the start of a file is not part of its data.
  return JSON.parse(fs.readFileSync(file, "utf8").replace(/^﻿/, ""));
}

function clone(value) {
  return JSON.parse(JSON.stringify(value));
}

function freshData() {
  const data = { order: [WORKED], results: {}, maps: {} };
  data.results[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example.results.json"));
  data.maps[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example", "map.json"));
  return data;
}

// Moves every value of a state's sections, places, corridors and
// totals.modelled into "shared", one id per distinct value (equal as JSON).
// It shares even a value that stands in one state only: a writer would not,
// but a reader must not depend on how many states point to an id.
function toShared(results) {
  const shared = {};
  const idOf = {};
  function share(value) {
    const key = JSON.stringify(value);
    if (!(key in idOf)) {
      idOf[key] = "b" + (Object.keys(idOf).length + 1);
      shared[idOf[key]] = value;
    }
    return { $shared: idOf[key] };
  }
  results.states.forEach((state) => {
    STATE_FIELDS.forEach((field) => {
      if (field in state) { state[field] = share(state[field]); }
    });
    if (state.totals && "modelled" in state.totals) {
      state.totals.modelled = share(state.totals.modelled);
    }
  });
  results.shared = shared;
  return results;
}

function sharedData() {
  const data = freshData();
  toShared(data.results[WORKED]);
  return data;
}

// Every action that the screen offers, found anywhere in it, once each.
function actionsOf(screen) {
  const found = {};
  (function walk(value) {
    if (Array.isArray(value)) {
      value.forEach(walk);
    } else if (value !== null && typeof value === "object") {
      if (value.action && typeof value.action.type === "string") {
        found[JSON.stringify(value.action)] = value.action;
      }
      Object.keys(value).forEach((key) => walk(value[key]));
    }
  })(screen);
  return Object.keys(found).map((key) => found[key]);
}

test("the copy with shared lists really points into 'shared' for all four fields", () => {
  const results = sharedData().results[WORKED];
  const state = results.states[0];
  STATE_FIELDS.forEach((field) => assert.equal(typeof state[field].$shared, "string", field));
  assert.equal(typeof state.totals.modelled.$shared, "string");
  assert.ok(Object.keys(results.shared).length > 0);
});

test("a file with shared lists is held as the engine's own output", () => {
  const model = modelApi.create(sharedData());
  assert.deepEqual(clone(model.results[WORKED]), freshData().results[WORKED]);
  assert.equal("shared" in model.results[WORKED], false);
});

test("a file with shared lists gives the same screen, first and after every one-step action", () => {
  const plain = modelApi.create(freshData());
  const shared = modelApi.create(sharedData());
  const start = vs.initial(plain);
  assert.deepEqual(vs.initial(shared), start);
  const first = vs.prepare(plain, start);
  assert.deepEqual(vs.prepare(shared, start), first);
  const actions = actionsOf(first);
  const types = actions.map((action) => action.type);
  ["choose_option", "answer_check_first"].forEach((type) => assert.ok(types.indexOf(type) !== -1, type));
  // Both answers of "check first", whatever buttons the screen shows.
  first.check_first.items.forEach((item) => {
    ["open", "closed"].forEach((answer) => {
      actions.push({ type: "answer_check_first", section: item.section, answer: answer });
    });
  });
  actions.forEach((action) => {
    const choices = vs.reduce(start, action);
    assert.deepEqual(vs.prepare(shared, choices), vs.prepare(plain, choices), JSON.stringify(action));
  });
});

test("two states that point to one id hold the very same object", () => {
  const data = freshData();
  const results = data.results[WORKED];
  const list = results.states[0].places;
  results.shared = { b1: list };
  results.states[0].places = { $shared: "b1" };
  results.states[1].places = { $shared: "b1" };
  const model = modelApi.create(data);
  const held = model.results[WORKED].states;
  assert.equal(held[0].places, held[1].places);
  assert.deepEqual(clone(held[0].places), clone(list));
  assert.equal(Object.isFrozen(held[1].places), true);
});

test("a file without shared lists is held as it was loaded", () => {
  const data = freshData();
  const loaded = data.results[WORKED];
  const before = clone(loaded);
  const model = modelApi.create(data);
  assert.equal(model.results[WORKED], loaded);
  assert.deepEqual(clone(model.results[WORKED]), before);
});

test("a reference outside the four fields is left as it is", () => {
  const data = freshData();
  const results = data.results[WORKED];
  results.shared = { b1: [] };
  results.states[0].name = { $shared: "b1" };
  results.options[0].note = { $shared: "b1" };
  const model = modelApi.create(data);
  assert.deepEqual(clone(model.results[WORKED].states[0].name), { $shared: "b1" });
  assert.deepEqual(clone(model.results[WORKED].options[0].note), { $shared: "b1" });
});

test("a reference to an id that 'shared' does not hold throws, naming the scenario and the id", () => {
  const data = freshData();
  const results = data.results[WORKED];
  results.shared = { b1: [] };
  results.states[2].corridors = { $shared: "b9" };
  assert.throws(() => modelApi.create(data), (error) => {
    assert.match(error.message, /worked-example/);
    assert.match(error.message, /b9/);
    return true;
  });
});

test("fromGlobal expands shared lists too", () => {
  const saved = globalThis.NEXT_HOUR_DATA;
  globalThis.NEXT_HOUR_DATA = sharedData();
  try {
    const model = modelApi.fromGlobal();
    assert.deepEqual(clone(model.results[WORKED]), freshData().results[WORKED]);
  } finally {
    globalThis.NEXT_HOUR_DATA = saved;
  }
});

test("expandShared is offered on its own, for the business calculator", () => {
  const plain = freshData().results[WORKED];
  assert.equal(modelApi.expandShared(plain, WORKED), plain);
  const expanded = modelApi.expandShared(sharedData().results[WORKED], WORKED);
  assert.deepEqual(clone(expanded), freshData().results[WORKED]);
});
