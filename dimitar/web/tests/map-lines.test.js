// What it does: tests the widths, dash patterns and casings of the road
//   sections on the map (the screen object's map.sections[].style, map.legend
//   and map.widths), after the review of 29 Nov 2026 found that the roads that
//   matter were the thinnest lines on the map.
// What it reads: contracts/worked-example.results.json and
//   contracts/worked-example/map.json, and copies of them changed inside a test.
// What it gives: a pass or a fail per test. Run from the project folder:
//   node --test dimitar/web/tests/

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

// The helpers below are copied from viewstate.test.js, so that this file stands on its own.
function readJson(file) {
  return JSON.parse(fs.readFileSync(file, "utf8").replace(/^\uFEFF/, ""));
}

function freshData() {
  const data = { order: [WORKED], results: {}, maps: {} };
  data.results[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example.results.json"));
  data.maps[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example", "map.json"));
  return data;
}

function screenWith(change, actions) {
  const data = freshData();
  if (change) { change(data.results[WORKED], data); }
  const model = modelApi.create(data);
  let choices = vs.initial(model);
  (actions || []).forEach((action) => { choices = vs.reduce(choices, action); });
  return vs.prepare(model, choices);
}

// Every section of every state of the copy, so that a change holds whichever state is on show.
function eachSection(results, fn) {
  (results.sections || []).forEach(fn);
  results.states.forEach((state) => (state.sections || []).forEach(fn));
}

// The two sections of the contract file in state S0: X1 and X2.
function setSections(results, x1, x2) {
  eachSection(results, (section) => {
    const want = section.id === "X1" ? x1 : section.id === "X2" ? x2 : null;
    if (want) { Object.assign(section, want); }
  });
}

const OPEN = ["open", "confirmed_open"];
const marked = (map) => map.sections.filter((section) => section.in_results || section.from_record);
const cut = (map) => marked(map).filter((section) => !OPEN.includes(section.status));
const open = (map) => marked(map).filter((section) => OPEN.includes(section.status));

// A map holds a cut section and an open one: the cut one is never the thinner.
function assertCutNotThinner(map, label) {
  const cuts = cut(map);
  const opens = open(map);
  assert.ok(cuts.length > 0 && opens.length > 0, label + ": the case has both kinds");
  const thinnestCut = Math.min(...cuts.map((section) => section.style.weight));
  const widestOpen = Math.max(...opens.map((section) => section.style.weight));
  assert.ok(thinnestCut >= widestOpen, label + ": a cut section (" + thinnestCut + " px) is never thinner than an open one (" + widestOpen + " px)");
}

test("map lines: a cut or unclear section is never drawn thinner than an open one, whatever the importances", () => {
  const cases = [
    ["cut low, open high", { status: "closed", importance: "low" }, { status: "open", importance: "high" }],
    ["unclear low, open with no importance", { status: "unclear", importance: "low" }, { status: "open", importance: null }],
    ["slow with no importance, open high", { status: "slow", importance: null }, { status: "confirmed_open", importance: "high" }],
    ["confirmed closed with no importance, open low", { status: "confirmed_closed", importance: null }, { status: "open", importance: "low" }]
  ];
  cases.forEach(([label, x1, x2]) => {
    assertCutNotThinner(screenWith((results) => setSections(results, x1, x2)).map, label);
  });
});

test("map lines: an open section of the results is drawn no wider than the lowest importance, and a cut one at low is wide enough for a projector", () => {
  const map = screenWith((results) => setSections(results,
    { status: "closed", importance: "low" }, { status: "open", importance: "high" })).map;
  const x1 = map.sections.find((section) => section.id === "X1");
  const x2 = map.sections.find((section) => section.id === "X2");
  assert.ok(x1.style.weight >= 4, "a cut section of low importance is at least 4 px");
  assert.ok(x2.style.weight <= x1.style.weight, "an open section of high importance is no wider than low");
  // The importance itself is still said where it is read, in the words under the pointer.
  assert.match(x2.hover, /Importance: high\./);
});

test("map lines: low, medium and high differ by a visible step on the cut sections", () => {
  const weightOf = (importance) => screenWith((results) => setSections(results,
    { status: "closed", importance: importance }, { status: "unclear", importance: "low" })).map
    .sections.find((section) => section.id === "X1").style.weight;
  const low = weightOf("low");
  const medium = weightOf("medium");
  const high = weightOf("high");
  assert.ok(medium - low >= 1.5, "medium is visibly wider than low");
  assert.ok(high - medium >= 1.5, "high is visibly wider than medium");
});

test("map lines: a section with no importance gets a width of its own and a legend entry, where other sections carry one", () => {
  const map = screenWith((results) => setSections(results,
    { status: "closed", importance: null }, { status: "unclear", importance: "high" })).map;
  const x1 = map.sections.find((section) => section.id === "X1");
  const classWidths = map.widths.filter((item) => item.importance !== null).map((item) => item.weight);
  assert.equal(x1.importance, null);
  assert.ok(!classWidths.includes(x1.style.weight), "no importance is never drawn in the width of a class");
  assert.doesNotMatch(x1.style.css_class, /road-w-(low|medium|high)\b/);
  const entry = map.widths.find((item) => item.importance === null);
  assert.ok(entry, "the legend names the width of no importance");
  assert.equal(entry.text, "Importance not computed");
  assert.equal(entry.weight, x1.style.weight);
});

test("map lines: the legend of widths lists exactly the widths of the cut sections on the map", () => {
  const legendMatches = (map, label) => {
    const drawn = [...new Set(cut(map).map((section) => section.style.weight))].sort((a, b) => a - b);
    const listed = map.widths.map((item) => item.weight).sort((a, b) => a - b);
    assert.deepEqual(listed, drawn, label);
  };
  // The contract file as it is: X1 high (confirmed closed), X2 medium (unclear).
  const plain = screenWith(null).map;
  legendMatches(plain, "contract file");
  assert.deepEqual(plain.widths.map((item) => item.importance), ["medium", "high"]);
  legendMatches(screenWith((results) => setSections(results,
    { status: "closed", importance: null }, { status: "slow", importance: "low" })).map, "no importance and low");
  // Every importance on the map is on an open section: no width is in use, so no legend of widths.
  const openOnly = screenWith((results) => setSections(results,
    { status: "open", importance: "high" }, { status: "confirmed_open", importance: "low" })).map;
  assert.deepEqual(openOnly.widths, []);
});

test("map lines: the legend sample of a status is drawn in a width that is on the map", () => {
  const map = screenWith(null).map;
  map.legend.forEach((item) => {
    if (item.status === "open") { return; }
    const drawn = marked(map).filter((section) => section.status === item.status).map((section) => section.style.weight);
    assert.ok(drawn.includes(item.style.weight), item.status + ": the sample is " + item.style.weight + " px, the map draws " + drawn.join(", "));
  });
});

test("map lines: slow, closed and unclear are three different patterns, and unclear reads as a line", () => {
  const styles = {};
  ["slow", "closed", "unclear"].forEach((status) => {
    styles[status] = screenWith((results) => setSections(results,
      { status: status, importance: "low" }, { status: "open", importance: null })).map
      .sections.find((section) => section.id === "X1").style;
  });
  assert.notEqual(styles.slow.dash, styles.closed.dash);
  assert.notEqual(styles.slow.dash, styles.unclear.dash);
  assert.notEqual(styles.closed.dash, styles.unclear.dash);
  // Unclear: round dots so close that the gap between two is smaller than a dot.
  const unclear = styles.unclear;
  assert.equal(unclear.line_cap, "round");
  const [on, off] = unclear.dash.split(" ").map(Number);
  const painted = on + unclear.weight;          // a round cap adds half the width at each end
  const gap = off - unclear.weight;
  assert.ok(gap > 0, "the dots stay apart, so unclear is not taken for a solid line");
  assert.ok(gap < painted, "the gap is smaller than a dot: a line, not a row of specks");
  // Closed has square ends, so a dot is never taken for a dash.
  assert.equal(styles.closed.line_cap, "butt");
  // The legend draws the same patterns.
  const legend = screenWith((results) => setSections(results,
    { status: "unclear", importance: "low" }, { status: "closed", importance: "low" })).map.legend;
  assert.equal(legend.find((item) => item.status === "unclear").style.dash, unclear.dash);
});

test("map lines: a yellow line has a dark casing, a white one has none", () => {
  const map = screenWith((results) => setSections(results,
    { status: "closed", importance: "low" }, { status: "open", importance: null })).map;
  const x1 = map.sections.find((section) => section.id === "X1");
  const x2 = map.sections.find((section) => section.id === "X2");
  assert.equal(x1.style.colour_token, "sign-yellow");
  assert.ok(x1.style.casing, "the yellow line has a casing");
  assert.equal(x1.style.casing.colour_token, "land");
  assert.ok(x1.style.casing.weight > x1.style.weight, "the casing is wider than the line");
  assert.match(x1.style.casing.css_class, /road-casing-status/);
  assert.equal(x2.style.casing, null);
  // A plain road of the map file keeps its own casing in the view: the screen object gives none.
  map.sections.filter((section) => !section.in_results && !section.from_record)
    .forEach((section) => assert.equal(section.style.casing, null));
  // The sample of the legend has the same casing.
  assert.deepEqual(map.legend.find((item) => item.status === "closed").style.casing, x1.style.casing);
});

test("map lines: statuses, focus and dimming are as before", () => {
  const map = screenWith(null, [{ type: "focus_status", status: "unclear" }]).map;
  const x1 = map.sections.find((section) => section.id === "X1");
  const x2 = map.sections.find((section) => section.id === "X2");
  assert.equal(x1.status, "confirmed_closed");
  assert.equal(x2.status, "unclear");
  assert.equal(map.focus, "unclear");
  assert.equal(x1.dimmed, true);
  assert.equal(x2.dimmed, false);
});
