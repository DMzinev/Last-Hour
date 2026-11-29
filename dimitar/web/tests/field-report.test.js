// What it does: tests the card of a field report (requirement X7): the two
//   sentences on Galileo that the engine is about to write into a field report
//   ("galileo_sentence", "galileo_limits"), and the card of a written closure
//   record that is replayed (no phone, no name of its road section).
// What it reads: contracts/worked-example.results.json and
//   contracts/worked-example/map.json (the contract files); dimitar/web/js/
//   model.js, viewstate.js, views/dom.js and views/reports.js.
//   The Galileo sentences below are made-up test data: they are copied from the
//   example of the task of 29 Nov 2026, not from a measurement.
// What it gives: a pass or a fail per test. Run from the project folder:
//   node --test dimitar/web/tests/

"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const WEB = path.join(__dirname, "..");
const ROOT = path.join(WEB, "..", "..");
const modelApi = require(path.join(WEB, "js", "model.js"));
const vs = require(path.join(WEB, "js", "viewstate.js"));
const WORKED = "worked-example";

// Made-up test data: the example sentences of the task, not engine output.
const SENTENCE = "5 of the 26 satellites used were Galileo; without them the satellite geometry would be "
  + "12 % weaker (horizontal dilution of precision 0.62 against 0.55).";
const LIMITS = "These figures show geometry, not accuracy in metres; nothing says a signal was checked as genuine.";

// Helpers copied from viewstate.test.js.
function readJson(file) {
  return JSON.parse(fs.readFileSync(file, "utf8").replace(/^﻿/, ""));
}

function freshData() {
  const data = { order: [WORKED], results: {}, maps: {} };
  data.results[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example.results.json"));
  data.maps[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example", "map.json"));
  return data;
}

function screenWith(change) {
  const data = freshData();
  if (change) { change(data.results[WORKED], data); }
  const model = modelApi.create(data);
  return vs.prepare(model, vs.initial(model));
}

// The reports part of the screen of the unchanged contract file, as the page
// built it on 29 Nov 2026 before the Galileo sentences were read (taken by
// running the page code of that moment). A change to the contract file's
// field report changes this too.
function valueBefore(text, unit) {
  const source = "Made up for this example: a report that agrees with the water map, so that it changes no number";
  return {
    figure: false, computed: true, text: text, unit: unit, full: text + (unit ? " " + unit : ""),
    label: null, source: source, title: "Label not given. Source: " + source
  };
}
const REPORTS_BEFORE = {
  show: true,
  computed: true,
  heading: "Field reports",
  honesty_note: "A report is marked as measured, replayed from a record, or simulated. "
    + "Nothing here says that a satellite signal was checked as genuine.",
  empty_text: "",
  other_dates_text: "",
  cards: [{
    section: "X1",
    section_name: "Road A - B (crossing X1)",
    kind: "simulated",
    kind_text: "Simulated report",
    status_text: "Reports the crossing as closed",
    label_text: "How we know it: not given",
    time: valueBefore("day-0 10:00", ""),
    error: valueBefore("8", "m"),
    error_name: "Reported position error",
    satellites: valueBefore("GPS, Galileo", ""),
    satellites_name: "Satellite systems used",
    galileo: valueBefore("7", ""),
    galileo_name: "Galileo satellites",
    interference_text: "No signal interference reported",
    verdict: {
      kind: "accepted",
      text: "accepted",
      reason: "Position error 8 m is below half the 8053 m to the nearest other candidate crossing",
      label: null,
      source: "Made up for this example: a report that agrees with the water map, so that it changes no number"
    }
  }]
};

// ---------------------------------------------------------------------------
// A small stand-in for the page, enough for js/views/dom.js and reports.js.
class FakeNode {
  constructor(tag, text) {
    this.tagName = tag;
    this.children = [];
    this.hidden = false;
    this.ownText = text === undefined ? "" : String(text);
    this.className = "";
    this.title = "";
    const node = this;
    this.classList = {
      add(name) { node.className = (node.className + " " + name).trim(); }
    };
  }
  get firstChild() { return this.children.length > 0 ? this.children[0] : null; }
  get textContent() { return this.ownText + this.children.map((child) => child.textContent).join(""); }
  set textContent(value) { this.children = []; this.ownText = String(value); }
  appendChild(child) {
    if (!(child instanceof FakeNode)) { throw new TypeError("not an element: " + String(child)); }
    this.children.push(child);
    return child;
  }
  removeChild(child) { this.children = this.children.filter((one) => one !== child); return child; }
  setAttribute() {}
  addEventListener() {}
}

// Draws screen.reports with the page's own view and gives the lines of each card.
function drawnCards(screen) {
  const mount = new FakeNode("section");
  const sandbox = {
    document: {
      createElement: (tag) => new FakeNode(tag),
      createTextNode: (text) => new FakeNode("#text", text),
      getElementById: (id) => (id === "view-reports" ? mount : null)
    }
  };
  vm.createContext(sandbox);
  ["js/views/dom.js", "js/views/reports.js"].forEach((src) => {
    vm.runInContext(fs.readFileSync(path.join(WEB, src), "utf8"), sandbox, { filename: src });
  });
  sandbox.NextHour.views.reports(screen);
  const list = mount.children.filter((node) => node.className === "report-list")[0];
  return list.children.map((card) => card.children.map((line) => ({ cls: line.className, text: line.textContent })));
}

// ---------------------------------------------------------------------------

test("a field report without the Galileo sentences is exactly as before (screen object and drawn card)", () => {
  const unchanged = screenWith().reports;
  assert.deepEqual(unchanged, REPORTS_BEFORE);
  const asNull = screenWith((results) => {
    results.field_reports[0].galileo_sentence = null;
    results.field_reports[0].galileo_limits = null;
  }).reports;
  assert.deepEqual(asNull, REPORTS_BEFORE);
  assert.deepEqual(drawnCards({ reports: asNull }), drawnCards({ reports: REPORTS_BEFORE }));
});

test("the engine's Galileo sentence stands on the card as written, right under the number of Galileo satellites, and its limits under it", () => {
  const screen = screenWith((results) => {
    results.field_reports[0].galileo_sentence = SENTENCE;
    results.field_reports[0].galileo_limits = LIMITS;
  });
  const card = screen.reports.cards[0];
  assert.equal(card.galileo_sentence, SENTENCE);
  assert.equal(card.galileo_limits, LIMITS);
  // Nothing else on the card moves.
  const rest = Object.assign({}, card);
  delete rest.galileo_sentence;
  delete rest.galileo_limits;
  assert.deepEqual(rest, REPORTS_BEFORE.cards[0]);

  const lines = drawnCards(screen)[0];
  const at = lines.findIndex((line) => line.text === "Galileo satellites: 7");
  assert.ok(at !== -1, "the line with the number of Galileo satellites is drawn");
  assert.deepEqual(lines[at + 1], { cls: "report-line", text: SENTENCE });
  assert.equal(lines[at + 2].text, LIMITS);
  assert.match(lines[at + 2].cls, /\bnote\b/, "the limits are in the muted style of a note");
  // Only the limits alone: it stands under the Galileo line, and no sentence is made up for it.
  const onlyLimits = screenWith((results) => { results.field_reports[0].galileo_limits = LIMITS; });
  assert.equal("galileo_sentence" in onlyLimits.reports.cards[0], false);
  const limitsLines = drawnCards(onlyLimits)[0];
  const atToo = limitsLines.findIndex((line) => line.text === "Galileo satellites: 7");
  assert.equal(limitsLines[atToo + 1].text, LIMITS);
});

test("a Galileo sentence that is not text is not shown, and nothing stands in for it", () => {
  [5, "", "   ", true, ["a sentence"], { text: "a sentence" }].forEach((bad) => {
    const reports = screenWith((results) => {
      results.field_reports[0].galileo_sentence = bad;
      results.field_reports[0].galileo_limits = bad;
    }).reports;
    assert.deepEqual(reports, REPORTS_BEFORE, "not shown: " + JSON.stringify(bad));
  });
});

test("a replayed closure record reads as a record: no raw section id, no phone lines it never had, no line about a missing label", () => {
  const raw = "6275678124-6275678125-0";
  const what = "The bridge of the state road at km 1+653, over the stream";
  const screen = screenWith((results) => {
    const report = results.field_reports[0];
    report.section = raw;
    // The engine names the place of a report where the network has a name for its section; this section has none.
    report.place = null;
    report.kind = "replay_of_record";
    report.what = what;
    report.position_error_m = null;
    report.satellite_systems = null;
    report.galileo_satellites = null;
    report.interference = null;
    report.verdict_reason = "A closure record; it names its section";
  });
  const card = screen.reports.cards[0];
  assert.equal(card.section, raw);
  assert.equal(card.section_name, "An unnamed road section");
  assert.equal(card.kind_text, "Replayed from a record");
  assert.equal(card.what_text, what);
  assert.equal(card.error, null);
  assert.equal(card.satellites, null);
  assert.equal(card.galileo, null);
  assert.equal(card.interference_text, "");
  assert.equal(card.label_text, "");
  // The verdict and its reason stay as the engine wrote them; the time keeps its source in the hover.
  assert.equal(card.verdict.text, "accepted");
  assert.equal(card.verdict.reason, "A closure record; it names its section");
  assert.match(card.time.title, /^Label not given\. Source: /);

  const text = drawnCards(screen)[0].map((line) => line.text).join("\n");
  assert.ok(!text.includes(raw), "no raw id in sight");
  assert.ok(!text.includes("not computed"), "no 'not computed' for a phone the record never had");
  assert.ok(!text.includes("How we know it"));
  ["An unnamed road section", "Replayed from a record", "Reports the crossing as closed", what,
    "Time: day-0 10:00", "Verdict of the calculation: accepted", "A closure record; it names its section"]
    .forEach((piece) => assert.ok(text.includes(piece), "the card shows: " + piece));
});

test("a measured or simulated report without phone values still says 'not computed', and a simulated one stays marked", () => {
  ["measured", "simulated"].forEach((kind) => {
    const card = screenWith((results) => {
      const report = results.field_reports[0];
      report.kind = kind;
      report.position_error_m = null;
      report.satellite_systems = null;
      report.galileo_satellites = null;
    }).reports.cards[0];
    assert.deepEqual([card.error.text, card.satellites.text, card.galileo.text],
      ["not computed", "not computed", "not computed"], kind);
  });
  assert.ok(drawnCards(screenWith())[0].some((line) => line.text === "Simulated report"));
});
