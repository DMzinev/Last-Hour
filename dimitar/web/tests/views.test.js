// What it does: tests the views of the page without a browser. It loads the
//   scripts that index.html names, in the order index.html names them, into a
//   small stand-in for the page (a few dozen lines that behave like the
//   elements the views use), lets js/app.js draw, presses buttons, and checks
//   that no view fails and that the numbers of the worked example are in the
//   drawn text. It is no browser: it proves that every view runs on what the
//   view state prepares, not how the page looks.
//   The map view is NOT drawn here: it needs the map tool (vendor/leaflet.js),
//   which needs a real browser. It is checked only for the fields it reads.
// What it reads: dimitar/web/index.html, the scripts it names (except
//   vendor/leaflet.js and data/data.js), contracts/worked-example.results.json
//   with its map, the test data in dimitar/web/fixtures/ and, if it was packed,
//   dimitar/web/data/data.js.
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
const WORKED = "worked-example";
const FOLDER_ID = "after-flood-example";

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, "utf8").replace(/^/, ""));
}

// The document of the page opened last: a button that takes the focus becomes
// its active element, as in a browser.
let currentDocument = null;

// ---------------------------------------------------------------------------
// The stand-in for the page. Like a browser, it refuses to append something
// that is not an element, and it refuses a hover text that is not a text.

class FakeNode {
  constructor(tag, text) {
    this.tagName = tag;
    this.children = [];
    this.parent = null;
    this.attributes = {};
    this.style = {};
    this.listeners = {};
    this.hidden = false;
    this.ownText = text === undefined ? "" : String(text);
    this.classes = [];
    this.hover = "";
    const node = this;
    this.classList = {
      add(name) { if (!node.classes.includes(name)) { node.classes.push(name); } },
      remove(name) { node.classes = node.classes.filter((one) => one !== name); },
      contains(name) { return node.classes.includes(name); },
      toggle(name, on) { if (on) { this.add(name); } else { this.remove(name); } }
    };
  }
  get className() { return this.classes.join(" "); }
  set className(value) { this.classes = String(value).split(/\s+/).filter(Boolean); }
  get title() { return this.hover; }
  set title(value) {
    if (typeof value !== "string") { throw new TypeError("a hover text that is not a text: " + String(value)); }
    this.hover = value;
  }
  get firstChild() { return this.children.length > 0 ? this.children[0] : null; }
  get textContent() { return this.ownText + this.children.map((child) => child.textContent).join(""); }
  set textContent(value) {
    this.children = [];
    this.ownText = String(value);
  }
  appendChild(child) {
    if (!(child instanceof FakeNode)) { throw new TypeError("appendChild was given something that is not an element: " + String(child)); }
    child.parent = this;
    this.children.push(child);
    return child;
  }
  removeChild(child) {
    this.children = this.children.filter((one) => one !== child);
    return child;
  }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  getAttribute(name) { return Object.prototype.hasOwnProperty.call(this.attributes, name) ? this.attributes[name] : null; }
  addEventListener(type, listener) { (this.listeners[type] = this.listeners[type] || []).push(listener); }
  click() { (this.listeners.click || []).forEach((listener) => listener({})); }
  // A user who opens or closes a fold: the browser sets "open", then tells "toggle".
  toggle(open) { this.open = open; (this.listeners.toggle || []).forEach((listener) => listener({})); }
  focus() { if (currentDocument) { currentDocument.activeElement = this; } }
  // Only the two selectors the views use: ".class" and "[data-key]".
  querySelectorAll(selector) {
    return this.all().filter((node) => (selector.charAt(0) === "."
      ? node.classes.includes(selector.slice(1))
      : selector === "[data-key]" && node.getAttribute("data-key") !== null));
  }
  querySelector(selector) { return this.querySelectorAll(selector)[0] || null; }
  all(found) {
    const list = found || [];
    this.children.forEach((child) => { list.push(child); child.all(list); });
    return list;
  }
}

// The scripts of index.html, in its order.
function scriptsOfThePage() {
  const html = fs.readFileSync(path.join(WEB, "index.html"), "utf8");
  const scripts = [];
  html.replace(/<script src="([^"]+)"><\/script>/g, (whole, src) => { scripts.push(src); return whole; });
  const mounts = [];
  html.replace(/id="(view-[a-z]+)"/g, (whole, id) => { mounts.push(id); return whole; });
  return { scripts: scripts, mounts: mounts };
}

// Loads the page with the given packed data and lets js/app.js draw it.
// "prepare" may add to the stand-in before the scripts run (a timer, a
// listener of keys): what a browser has and most tests do not need.
function openPage(data, prepare) {
  const page = scriptsOfThePage();
  const mounts = {};
  page.mounts.forEach((id) => { mounts[id] = new FakeNode("section"); });
  const errors = [];
  const sandbox = {
    NEXT_HOUR_DATA: data,
    console: { error: (...pieces) => errors.push(pieces.map((piece) => (piece && piece.stack) || String(piece)).join(" ")), log() {}, warn() {} },
    document: {
      readyState: "complete",
      activeElement: null,
      title: "",
      createElement: (tag) => new FakeNode(tag),
      createTextNode: (text) => new FakeNode("#text", text),
      getElementById: (id) => (Object.prototype.hasOwnProperty.call(mounts, id) ? mounts[id] : null),
      querySelectorAll: (selector) => {
        assert.equal(selector, "[data-key]");
        const found = [];
        Object.keys(mounts).forEach((id) => mounts[id].all().forEach((node) => {
          if (node.getAttribute("data-key") !== null) { found.push(node); }
        }));
        return found;
      },
      addEventListener() {}
    }
  };
  currentDocument = sandbox.document;
  if (typeof prepare === "function") { prepare(sandbox); }
  vm.createContext(sandbox);
  page.scripts.forEach((src) => {
    // The map tool needs a real browser; the data are handed in above.
    if (src === "vendor/leaflet.js" || src === "data/data.js") { return; }
    vm.runInContext(fs.readFileSync(path.join(WEB, src), "utf8"), sandbox, { filename: src });
  });
  const texts = () => {
    const all = {};
    Object.keys(mounts).forEach((id) => { all[id] = mounts[id].hidden ? "" : mounts[id].textContent; });
    return all;
  };
  const button = (key) => {
    const found = sandbox.document.querySelectorAll("[data-key]").filter((node) => node.getAttribute("data-key") === key);
    assert.equal(found.length, 1, "one button with the key " + key);
    return found[0];
  };
  return { sandbox: sandbox, mounts: mounts, errors: errors, texts: texts, button: button };
}

function testData() {
  const data = { order: [WORKED, FOLDER_ID], results: {}, maps: {}, folders: {}, stories: {} };
  data.results[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example.results.json"));
  data.maps[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example", "map.json"));
  const folder = path.join(WEB, "fixtures", FOLDER_ID + ".folder");
  data.folders[FOLDER_ID] = {};
  ["scenario", "records", "options", "counts", "places"].forEach((kind) => {
    data.folders[FOLDER_ID][kind] = readJson(path.join(folder, kind + ".json"));
  });
  data.maps[FOLDER_ID] = readJson(path.join(folder, "map.json"));
  data.stories[WORKED] = readJson(path.join(WEB, "fixtures", "worked-example.story.json"));
  // The page opens with the worked example, as after "publish.py --first".
  data.packed = { mode: "fixtures", first_given: true };
  return data;
}

function noRubbish(page, what) {
  assert.deepEqual(page.errors, [], what + ": no view failed");
  const texts = page.texts();
  Object.keys(texts).forEach((id) => {
    assert.doesNotMatch(texts[id], /undefined|NaN|\[object|null/, what + ", " + id);
    assert.doesNotMatch(texts[id], /cannot be made|unmade|cheapest|travel cost|\bFitted\b/i, what + ", " + id);
  });
}

// ---------------------------------------------------------------------------

test("index.html loads every script of the page, each after what it needs", () => {
  const page = scriptsOfThePage();
  page.scripts.forEach((src) => assert.ok(fs.existsSync(path.join(WEB, src)), src + " exists"));
  const at = (src) => {
    const index = page.scripts.indexOf(src);
    assert.ok(index !== -1, src + " is loaded by index.html");
    return index;
  };
  const views = fs.readdirSync(path.join(WEB, "js", "views")).map((name) => "js/views/" + name);
  assert.ok(views.length >= 9);
  // The data and the map tool first; then the model, the view state, the drawing helpers, the views, the wiring.
  assert.ok(at("data/data.js") < at("js/model.js"));
  assert.ok(at("vendor/leaflet.js") < at("js/views/map.js"));
  assert.ok(at("js/model.js") < at("js/viewstate.js"));
  assert.ok(at("js/viewstate.js") < at("js/views/dom.js"));
  views.forEach((src) => {
    assert.ok(at(src) < at("js/app.js"), src + " is loaded before js/app.js");
    if (src !== "js/views/dom.js") {
      assert.ok(at("js/views/dom.js") < at(src), "js/views/dom.js is loaded before " + src);
    }
  });
  assert.equal(at("js/app.js"), page.scripts.length - 1, "js/app.js is the last script");
  // Every view that js/app.js draws has its file, and every place a view draws into is in index.html.
  const app = fs.readFileSync(path.join(WEB, "js", "app.js"), "utf8");
  const names = JSON.parse(app.match(/VIEW_NAMES = (\[[^\]]+\])/)[1]);
  names.forEach((name) => {
    const file = name === "headline" ? "js/views/headline.js" : "js/views/" + name + ".js";
    assert.ok(views.includes(file), file + " exists for the view " + name);
    const code = fs.readFileSync(path.join(WEB, file), "utf8");
    assert.ok(code.includes("views." + name + " = function"), file + " gives the view " + name);
    (code.match(/dom\.mount\("([^"]+)"\)/g) || []).forEach((call) => {
      const id = call.slice("dom.mount(\"".length, -2);
      assert.ok(page.mounts.includes(id), "index.html has the place " + id + " of " + file);
    });
  });
});

test("the worked example is drawn by every view: the people cut off lead, the options stand in the engine's order with their numbers", () => {
  const page = openPage(testData());
  noRubbish(page, "the worked example");
  const texts = page.texts();
  assert.equal(page.sandbox.document.title, "Worked example, The Next Hour");
  // The top: the scenario switch with the pillar words, the banner.
  assert.match(texts["view-top"], /Hypothetical scenario: worked example/);
  assert.match(texts["view-top"], /Future Worked example/);
  assert.doesNotMatch(texts["view-top"], /Test data:/, "the engine's own output is not marked as test data");
  // The lead: 700 people, then the numbers beside it.
  const lead = texts["view-lead"];
  assert.match(lead, /^People cut off700people/);
  assert.match(lead, /500 vehicles per day/);
  // The short words stand beside the number; the ceiling and "never added" stay in sight (requirement H5).
  assert.match(lead, /21,000 EUR per dayof output at risk, at most: a ceiling, never added to the detour cost/);
  assert.match(lead, /0 EUR per daydetour cost: lost time and extra kilometres/);
  // The file holds no extra minutes for this date: no such line, and no "not computed" in headline type.
  assert.doesNotMatch(lead, /busiest corridor/);
  assert.doesNotMatch(lead, /not computed/);
  assert.match(lead, /detour cost, one part of the indirect loss/);
  // The options, in the order O3, O1, O2.
  const options = texts["view-options"];
  const order = ["Temporary X1, then X2, then repair X1", "X2 first", "X1 first"].map((name) => options.indexOf(name));
  assert.ok(order[0] !== -1 && order[0] < order[1] && order[1] < order[2], "O3, then O1, then O2");
  ["Vehicles with no route: 500 vehicle-days", "People cut off: 700 person-days",
    "Output at risk, at most: 21,000 EUR", "Detour cost: 12,360 EUR", "over 10 days",
    "Detour cost: 14,220 EUR", "Detour cost: 2,460 EUR", "Vehicles with no route: 3,000 vehicle-days",
    "Ranks ahead of 'X2 first' in 100 % of the runs of the calculation.",
    // Changed by Ivan's side on 28 Nov 2026 (decision 034): the engine now writes the sentence of requirement O6.
    // In the example an option also changes the vehicles with no route, so it gives no euros and says why.
    "No saving in euros is given: this action also changes how many vehicles have no route at all",
    "Build a temporary bypass at X1", "Counted for: 1 day"]
    .forEach((piece) => assert.ok(options.includes(piece), "the options show: " + piece));
  // The example gives no avoided cost per day: options.js leaves the line out instead of "not computed" under every option.
  assert.doesNotMatch(options, /Avoided per day/);
  // The two bars of the first option: one piece for the count, two for the cost.
  const bars = page.mounts["view-options"].all().filter((node) => node.classList.contains("bar-part"));
  assert.deepEqual(bars.slice(0, 3).map((node) => [node.className, node.style.width]),
    [["bar-part part-noroute", "16.67%"], ["bar-part part-time", "78.06%"], ["bar-part part-km", "8.86%"]]);
  bars.forEach((node) => assert.match(node.title, /Assumed\. Source: Engine/));
  // The table.
  const table = texts["view-table"];
  ["Vehicles with no route", "People cut off", "Output at risk, at most", "Lost time", "Extra kilometres",
    "Detour cost: lost time and extra kilometres", "12,360", "126,000", "never added"]
    .forEach((piece) => assert.ok(table.includes(piece), "the table shows: " + piece));
  const cells = page.mounts["view-table"].all().filter((node) => node.tagName === "td").map((node) => node.textContent);
  assert.deepEqual(cells, [
    "500", "500", "1,500", "3,000",
    "700", "700", "2,100", "4,200",
    "21,000", "21,000", "63,000", "126,000",
    "0", "11,100", "7,200", "1,200",
    "0", "1,260", "7,020", "1,260",
    "0", "12,360", "14,220", "2,460"
  ]);
  // "Check first", the field report, the sources.
  const check = texts["view-checkfirst"];
  ["Road A - C (crossing X2)", "Checking Road A - C (crossing X2) changes the cost of the best plan",
    "If it is closed: 0 EUR per day of detour cost; 700 people cut off; 500 vehicles a day with no route at all",
    "If it is open: 2,370 EUR per day of detour cost; 0 people cut off; 0 vehicles a day with no route at all",
    "If we treat it as closed and it is open:", "Confirmed open", "Confirmed closed", "Details"]
    .forEach((piece) => assert.ok(check.includes(piece), "check first shows: " + piece));
  // The two unpressed buttons say that there is no answer yet; the line is written only for a given answer.
  assert.ok(!check.includes("No answer yet."));
  const reports = texts["view-reports"];
  ["Road A - B (crossing X1)", "Simulated report", "Reported position error: 8 m", "Galileo satellites: 7",
    "Verdict of the calculation: accepted", "Position error 8 m is below half the 8053 m",
    "How we know it: not given", "Nothing here says that a satellite signal was checked as genuine"]
    .forEach((piece) => assert.ok(reports.includes(piece), "the reports show: " + piece));
  const sources = texts["view-sources"];
  ["Sources of the data", "The team", "Licence: MIT (this repository)", "Inputs of the calculation",
    "Value of one hour of one person's travel", "12 EUR per person-hour", "Traffic of each corridor",
    "Traffic of each corridorABVehicles per day", "Vehicles per day: 300 vehicles per day", "Kind of value: given"]
    .forEach((piece) => assert.ok(sources.includes(piece), "the sources show: " + piece));
  // The node ids of a corridor are its hover text, not its name (fix pass of 29 Nov).
  assert.ok(!sources.includes("AB: A to B"));
  assert.equal(page.mounts["view-sources"].querySelector(".count-name").title, "AB: A to B");
  assert.equal(page.mounts["view-records"].hidden, true, "the records of a folder are not drawn for a results file");
  // Every number that is drawn as a figure carries its label and source as hover text.
  let figures = 0;
  Object.keys(page.mounts).forEach((id) => page.mounts[id].all().forEach((node) => {
    if (node.classList.contains("fig") && node.tagName === "span" && !node.classList.contains("verdict-word")) {
      figures += 1;
      assert.ok(node.title.length > 0, "a number without a hover text in " + id + ": " + node.textContent);
    }
  }));
  assert.ok(figures > 80, "the walk found the numbers (" + figures + ")");
});

test("pressing the buttons redraws the page: an answer to \"check first\", taking it back, another option, another scenario, another date", () => {
  const page = openPage(testData());
  const before = page.texts();
  // "Confirmed open" on X2: the detour cost leads, and the options are those of the answer.
  page.button("check:X2:open").click();
  noRubbish(page, "after the answer open");
  let texts = page.texts();
  assert.match(texts["view-lead"], /^Detour cost per day2,370EUR per day/);
  assert.match(texts["view-lead"], /Low to high: 2,370 to 2,370 EUR per day/);
  assert.match(texts["view-lead"], /20 minutesextra on the busiest corridor/);
  assert.match(texts["view-lead"], /your answer, 'Road A - C \(crossing X2\)' confirmed open/);
  assert.ok(texts["view-options"].includes("Detour cost: 10,470 EUR"));
  assert.ok(texts["view-checkfirst"].includes("Your answer: confirmed open."));
  assert.equal(page.button("check:X2:open").getAttribute("aria-pressed"), "true");
  // "Take the answer back": the page of before.
  page.button("check:X2:undo").click();
  noRubbish(page, "after taking the answer back");
  assert.deepEqual(page.texts(), before);
  // Another option: its details open, the order of the rows stays.
  page.button("option:O2").click();
  noRubbish(page, "after choosing O2");
  texts = page.texts();
  assert.ok(texts["view-options"].includes("Ranks ahead of 'X2 first' in 0 % of the runs of the calculation."));
  assert.equal(page.button("option:O2").getAttribute("aria-pressed"), "true");
  assert.equal(page.button("option:O3").getAttribute("aria-pressed"), "false");
  // The scenario folder without a results file: no cost, the records, the options with their days.
  page.button("Scenario:" + FOLDER_ID).click();
  noRubbish(page, "the scenario folder");
  texts = page.texts();
  assert.match(texts["view-top"], /Test data: these numbers only try the page out/);
  assert.match(texts["view-lead"], /not computed/);
  assert.match(texts["view-lead"], /No cost is shown: this scenario has not been through the calculation yet\./);
  assert.doesNotMatch(texts["view-lead"] + texts["view-options"], /EUR/);
  ["Counted for: 12 days", "Counted for: 30 days", "Road status in this step: closed.", "Detour cost: not computed",
    "No number of days is given for this step."]
    .forEach((piece) => assert.ok(texts["view-options"].includes(piece), "the options of the folder show: " + piece));
  ["The main bridge of the town", "A written record, replayed", "Date or time: day-1",
    "Closed until temporary crossing: 12 days", "A further number of days: not computed"]
    .forEach((piece) => assert.ok(texts["view-records"].includes(piece), "the records show: " + piece));
  assert.equal(page.mounts["view-table"].hidden, true);
  assert.equal(page.mounts["view-checkfirst"].hidden, true);
  assert.equal(page.mounts["view-reports"].hidden, true);
  assert.equal(page.mounts["view-story"].hidden, false);
  assert.match(texts["view-story"], /^Past\. After the flood/);
  assert.ok(texts["view-sources"].includes("Traffic counts"));
  assert.ok(texts["view-sources"].includes("Labels and sources"));
  // Its second date.
  page.button("Date:day-3").click();
  noRubbish(page, "the second date of the folder");
  assert.match(page.texts()["view-lead"], /From day 3 until the temporary crossing\./);
  // And back to the worked example: the page of the start, with O3 chosen again.
  page.button("Scenario:" + WORKED).click();
  noRubbish(page, "back on the worked example");
  assert.deepEqual(page.texts(), before);
});

test("what the file leaves empty is drawn as \"not computed\", and a record or a report without a label is drawn without a failure", () => {
  const data = testData();
  const results = data.results[WORKED];
  results.options = null;
  results.field_reports = null;
  results.check_first[0].sentence = null;
  results.check_first[0].loss_if_wrong = null;
  results.traffic = [];
  // A record of the folder without a label and without a name; a date that says what is not placed.
  delete data.folders[FOLDER_ID].records[0].label;
  delete data.folders[FOLDER_ID].records[2].what;
  data.folders[FOLDER_ID].scenario.dates[0].closed_but_not_placed = ["west-road"];
  data.folders[FOLDER_ID].scenario.screen_notes = ["One note for the reader.", "Two.", "Three.", "Four."];
  data.folders[FOLDER_ID].traffic = [{ id: "road-1", from: "T", to: "E", vehicles_per_day: { value: null, low: null, high: null },
    upper_limit: { low: 100, high: 200 }, kind: "unknown", label: "Assumed", source: "made up inside the test" }];
  const page = openPage(data);
  assert.deepEqual(page.errors, []);
  let texts = page.texts();
  assert.ok(texts["view-options"].includes("Options: not computed."));
  assert.ok(texts["view-reports"].includes("Field reports: not computed."));
  // Fix pass of 29 Nov: a loss the file does not hold is one muted line, with no number in it.
  assert.ok(texts["view-checkfirst"].includes("Cost of a wrong guess: not worked out for this date."));
  assert.ok(!texts["view-checkfirst"].includes("not costed on this date"));
  assert.ok(texts["view-sources"].includes("No traffic in the calculation."));
  page.button("Scenario:" + FOLDER_ID).click();
  assert.deepEqual(page.errors, []);
  texts = page.texts();
  ["How we know it: not given", "Date or time: day-1",
    "Closed on this date, without a place on the map: west-road."]
    .forEach((piece) => assert.ok(texts["view-records"].includes(piece), "the records show: " + piece));
  ["Notes of the scenario", "One note for the reader.", "Traffic of each corridor", "Vehicles per day: not computed",
    "At most (counted on a neighbouring stretch of the same road; it prices nothing): 100 to 200 vehicles per day"]
    .forEach((piece) => assert.ok(texts["view-sources"].includes(piece), "the sources show: " + piece));
  assert.ok(!texts["view-sources"].includes("Traffic counts"), "the traffic file takes the place of the counts file");
});

test("many sections to check: the further ones are folded behind one line, and an answer to one of them keeps the fold open", () => {
  const data = testData();
  const results = data.results[WORKED];
  const state = results.states.find((one) => one.id === "S0");
  for (let i = 1; i <= 6; i += 1) {
    const more = JSON.parse(JSON.stringify(results.check_first[0]));
    more.section = "Y" + i;
    results.check_first.push(more);
    state.sections.push({ id: "Y" + i, name: "Road Y" + i, status: "unclear", evidence: "observed", depth_class: null,
      flooded_m: 30, bridge: true, importance: null, label: "Assumed", source: "a test" });
  }
  const page = openPage(data);
  assert.deepEqual(page.errors, []);
  // The fold of the further sections; every row also has a fold of its own, "Details".
  const folds = () => page.mounts["view-checkfirst"].all()
    .filter((node) => node.tagName === "details" && /check-fold/.test(node.className));
  assert.equal(folds().length, 1);
  assert.equal(folds()[0].open, false);
  assert.match(folds()[0].textContent, /^More unclear road sectionsRoad Y5/);
  page.button("check:Y6:closed").click();
  assert.deepEqual(page.errors, []);
  assert.equal(folds()[0].open, true);
  assert.equal(page.button("check:Y6:closed").getAttribute("aria-pressed"), "true");
});

test("every scenario of the packed data.js is drawn without a failure, on each of its dates", { skip: !fs.existsSync(path.join(WEB, "data", "data.js")) }, () => {
  const holder = { window: {} };
  vm.createContext(holder);
  vm.runInContext(fs.readFileSync(path.join(WEB, "data", "data.js"), "utf8"), holder, { filename: "data.js" });
  const data = JSON.parse(JSON.stringify(holder.window.NEXT_HOUR_DATA));
  const page = openPage(data);
  assert.deepEqual(page.errors, [], "the opening screen");
  data.order.forEach((id) => {
    page.button("Scenario:" + id).click();
    assert.deepEqual(page.errors, [], id);
    const texts = page.texts();
    Object.keys(texts).forEach((mount) => {
      assert.doesNotMatch(texts[mount], /undefined|NaN|\[object/, id + ", " + mount);
    });
    const dates = page.sandbox.document.querySelectorAll("[data-key]")
      .map((node) => node.getAttribute("data-key")).filter((key) => key.startsWith("Date:"));
    dates.forEach((key) => {
      page.button(key).click();
      assert.deepEqual(page.errors, [], id + ", " + key);
    });
  });
});

// The first move of the demonstration. The stand-in gets what a browser has
// and the other tests do not need: a timer that runs when the test says so,
// and the listener of keys.
test("the player and the keys: Space plays the dates of Evros to the last one and stops; the arrows and the digits work; a press with the pointer leaves no focus behind", { skip: !fs.existsSync(path.join(WEB, "data", "data.js")) }, () => {
  const holder = { window: {} };
  vm.createContext(holder);
  vm.runInContext(fs.readFileSync(path.join(WEB, "data", "data.js"), "utf8"), holder, { filename: "data.js" });
  const data = JSON.parse(JSON.stringify(holder.window.NEXT_HOUR_DATA));
  if (!data.order.includes("evros-2026")) { return; }
  const timers = [];
  const keyListeners = [];
  const page = openPage(data, (sandbox) => {
    sandbox.setTimeout = (run) => { timers.push(run); return timers.length; };
    sandbox.clearTimeout = (id) => { timers[id - 1] = null; };
    sandbox.document.addEventListener = (type, listener) => { if (type === "keydown") { keyListeners.push(listener); } };
  });
  const press = (key, target) => keyListeners.forEach((listener) => listener({
    key: key, code: key === " " ? "Space" : key, target: target || {}, preventDefault() {}
  }));
  // Runs the timers that wait, as the clock would: the short ones of the
  // views first (the glide of a tab), then the one step of the player.
  const ofPlayer = () => timers.map((run, at) => [run, at]).filter((pair) => pair[0] && pair[0].name === "playerTick");
  const tick = () => {
    timers.forEach((run, at) => { if (run && run.name !== "playerTick") { timers[at] = null; run(); } });
    const waiting = ofPlayer();
    assert.equal(waiting.length, 1, "one step of the player waits");
    timers[waiting[0][1]] = null;
    waiting[0][0]();
  };
  const lead = () => page.texts()["view-lead"];
  const player = () => page.sandbox.NextHour.player;
  assert.equal(keyListeners.length, 1, "the page listens to the keys");

  page.button("Scenario:evros-2026").click();
  const dates = page.sandbox.document.querySelectorAll("[data-key]")
    .map((node) => node.getAttribute("data-key")).filter((key) => key.startsWith("Date:"));
  assert.equal(dates.length, 4);
  page.button(dates[0]).click();
  assert.match(lead(), /at most 2,665/);

  press(" ");
  assert.equal(player().playing, true, "Space starts the player");
  assert.match(lead(), /at most 2,665/, "the first date stays until the first step");
  ["at most 46,634", "at most 36,265", "at most 46,634"].forEach((figure) => {
    tick();
    assert.ok(lead().includes(figure), "the next date shows " + figure);
    assert.equal(player().playing, true);
  });
  tick();
  assert.equal(player().playing, false, "the player stops after the last date");
  assert.ok(lead().includes("at most 46,634"), "and the last date stays on show");
  assert.equal(ofPlayer().length, 0, "no step of the player is left waiting");

  press("ArrowLeft");
  assert.ok(lead().includes("at most 36,265"), "the left arrow: the date before");
  press("ArrowRight");
  assert.ok(lead().includes("at most 46,634"), "the right arrow: the date after");
  press("2");
  assert.equal(page.mounts["view-main"].getAttribute("data-panel"), "check", "the digit 2: the second tab");
  press(" ", { tagName: "BUTTON" });
  assert.equal(player().playing, false, "Space on a button is the button's own, not the player's");

  // A press with the pointer (a click count above 0) takes the focus off the
  // button, so that Space does not press it a second time; a press from the
  // keyboard (count 0) keeps the focus.
  let blurred = 0;
  const byKeyboard = page.button(dates[1]);
  byKeyboard.blur = () => { blurred += 1; };
  byKeyboard.listeners.click.forEach((listener) => listener({ detail: 0 }));
  assert.equal(blurred, 0);
  const byPointer = page.button(dates[2]);
  byPointer.blur = () => { blurred += 1; };
  byPointer.listeners.click.forEach((listener) => listener({ detail: 1 }));
  assert.equal(blurred, 1);
  assert.deepEqual(page.errors, []);
});

test("the map view reads only what the view state prepares for the map", () => {
  // The map view cannot be drawn without a browser. This check is weaker than drawing it: every
  // field that js/views/map.js reads from the map of the screen object must be there.
  const vs = require(path.join(WEB, "js", "viewstate.js"));
  const modelApi = require(path.join(WEB, "js", "model.js"));
  const model = modelApi.create(testData());
  const code = fs.readFileSync(path.join(WEB, "js", "views", "map.js"), "utf8");
  const read = Array.from(new Set((code.match(/\bview\.[a-z_]+(\.[a-z_]+)*/g) || []).map((one) => one.slice("view.".length))));
  assert.ok(read.length >= 10, "the fields that the map view reads were found (" + read.length + ")");
  model.order.forEach((id) => {
    const screen = vs.prepare(model, vs.reduce(vs.initial(model), { type: "choose_scenario", id: id }));
    read.forEach((trail) => {
      let held = screen.map;
      trail.split(".").forEach((key) => {
        // A method of a list or of a text (forEach, length) is not a field of the screen object.
        if (held !== undefined && held !== null && typeof held === "object" && !Array.isArray(held)) {
          assert.ok(Object.prototype.hasOwnProperty.call(held, key), id + ": screen.map has no \"" + trail + "\"");
          held = held[key];
        } else {
          held = undefined;
        }
      });
    });
  });
});

// ---- After the critique by outside rule sets (28 Nov 2026, 23:25) ----

test("the lead block of a cost: under the range what the euros are, then the label; the cost by date before the second numbers", () => {
  const data = testData();
  const results = data.results[WORKED];
  // A second date on state S2, which cuts nobody off: its lead number is the detour cost.
  results.scenario.dates.push({ id: "day-1", label: "A later day", state: "S2" });
  // The strip counts what the leads count: no people cut off on the first date either, so the cost.
  results.states.find((one) => one.id === "S0").totals.people_cut_off = 0;
  const page = openPage(data);
  page.button("Date:day-1").click();
  noRubbish(page, "the worked example on its second date");
  const lead = page.texts()["view-lead"];
  assert.match(lead, /^Detour cost per day/);
  const at = (words) => { const index = lead.indexOf(words); assert.ok(index !== -1, "the lead block holds: " + words); return index; };
  const order = [
    // What the number counts comes before how we know it (the look of 29 Nov 2026).
    at("Low to high"), at("detour cost, one part of the indirect loss"), at("How we know it: Assumed"),
    at("Detour cost per day, date by date"), at("cut off from the main town")
  ];
  assert.deepEqual(order.slice().sort((a, b) => a - b), order, "the parts stand in this order");
  assert.equal(lead.split("detour cost, one part of the indirect loss").length, 2, "the scope sentence is written once");
});

test("the lead block of people cut off keeps the scope sentence at its end, and a row of \"check first\" names its section in two parts", () => {
  const page = openPage(testData());
  const lead = page.texts()["view-lead"];
  assert.ok(lead.indexOf("detour cost, one part of the indirect loss") > lead.indexOf("500 vehicles per day"));
  assert.match(lead, /How we know it: /);
  const check = page.texts()["view-checkfirst"];
  assert.match(check, /Road A - C \(crossing X2\)/, "the name of the section is in the row");
});

test("check first: two equal prepared results are written as one line", () => {
  const data = testData();
  const results = data.results[WORKED];
  const own = results.check_first.find((entry) => entry.section === "X2");
  const same = JSON.parse(JSON.stringify(own));
  same.section = "Y1";
  same.if_open = JSON.parse(JSON.stringify(same.if_closed));
  results.check_first = [same, own];
  const page = openPage(data);
  noRubbish(page, "the worked example with a second section to check");
  const text = page.texts()["view-checkfirst"];
  assert.equal(text.split("Open or closed: ").length, 2, "one line for the section with equal results");
  assert.equal(text.split("If it is open: ").length, 2, "two lines only for the section whose results differ");
  assert.ok(text.indexOf("Road A - C (crossing X2)") < text.indexOf("More unclear road sections"), "the section that changes a number stands first");
});

test("field reports that hold on another date are not drawn, and one sentence says so", () => {
  const data = testData();
  const results = data.results[WORKED];
  results.field_reports[0].id = "R1";
  results.scenario.dates[0].records_that_hold = [];
  const page = openPage(data);
  assert.deepEqual(page.errors, []);
  const text = page.texts()["view-reports"];
  assert.ok(text.includes("Field reports that hold on another date are not shown for this one."));
  assert.ok(!text.includes("Simulated report"), "the card of the other date is not drawn");
  assert.ok(!text.includes("No field report."));
});

test("traffic of the gravity estimate is folded, closed, and its rows are made only when the fold opens; it stays open over a redraw", () => {
  const data = testData();
  const results = data.results[WORKED];
  results.traffic[1].kind = "gravity";
  results.traffic[2].kind = "gravity";
  const page = openPage(data);
  assert.deepEqual(page.errors, []);
  const fold = () => page.mounts["view-sources"].querySelector(".traffic-fold");
  assert.ok(fold(), "the fold is drawn");
  assert.notEqual(fold().open, true);
  assert.equal(fold().textContent, "Roads with modelled traffic (the gravity estimate)", "a closed fold holds only its line");
  assert.equal(fold().querySelectorAll(".count").length, 0);
  // The counted row stands outside the fold: its name is its id, "AB" (fix pass of 29 Nov).
  const outside = page.mounts["view-sources"].querySelectorAll(".count-name").filter((node) => !fold().all().includes(node));
  assert.deepEqual(outside.map((node) => node.textContent), ["AB"]);
  fold().toggle(true);
  assert.equal(fold().querySelectorAll(".count").length, 2);
  assert.ok(fold().textContent.includes("200 vehicles per day"));
  // Another click on the page redraws every view: the fold stays open with its rows.
  page.button("option:O2").click();
  assert.deepEqual(page.errors, []);
  assert.equal(fold().open, true);
  assert.equal(fold().querySelectorAll(".count").length, 2);
});

test("check first: an opened \"Details\" stays open over the redraw of a click, and taking the answer back keeps the keyboard focus on the row", () => {
  const page = openPage(testData());
  const details = () => page.mounts["view-checkfirst"].querySelectorAll(".check-details")
    .filter((node) => node.getAttribute("data-section") === "X2")[0];
  details().toggle(true);
  page.button("check:X2:open").click();
  assert.deepEqual(page.errors, []);
  assert.equal(details().open, true, "the fold is open after the redraw of the answer");
  const undo = page.button("check:X2:undo");
  undo.focus();
  undo.click();
  assert.deepEqual(page.errors, []);
  assert.equal(details().open, true, "and after the redraw of taking it back");
  const active = page.sandbox.document.activeElement;
  assert.ok(active && active.getAttribute("data-key"), "a button holds the focus");
  assert.match(active.getAttribute("data-key"), /^check:X2:/, "the focus stays on the row of the answer taken back");
});

test("the modelled estimate is drawn as its own line under the lead and in the open option; a note on where an option starts is in sight", () => {
  const data = testData();
  const results = data.results[WORKED];
  const block = (key) => {
    const made = { label: "Assumed", traffic_label: "Modelled", source: "a test" };
    made[key] = { likely: 131.2, p10: 64.6, p50: 87.5, p90: 110.9 };
    return made;
  };
  results.states.find((state) => state.id === results.scenario.dates[0].state).totals.modelled = block("detour_cost_eur_per_day");
  results.options.forEach((option) => { option.modelled = block("detour_cost_eur"); });
  results.options[1].starts_from_note = "Starts from the state of a test day.";
  results.scenario.dates[0].closed_but_not_placed = ["west-road"];
  const page = openPage(data);
  assert.deepEqual(page.errors, []);
  noRubbish(page, "with the modelled blocks");
  const texts = page.texts();
  // 131 lies outside 65 to 111: the two are named for what they are (29 Nov).
  assert.ok(texts["view-lead"].includes("Modelled estimate from the gravity model, from the most likely inputs: 131 EUR per day; in the runs of the calculation: 65 to 111 EUR per day"));
  assert.ok(texts["view-lead"].includes("so the figures are a lower bound: west-road."));
  // The chosen (open) option shows its modelled line; every row shows its note, open or not.
  assert.ok(texts["view-options"].includes("Modelled estimate from the gravity model, from the most likely inputs: 131 EUR; in the runs of the calculation: 65 to 111 EUR"));
  assert.ok(texts["view-options"].includes("Starts from the state of a test day."));
  // The hover text of the modelled number gives its label and its source.
  const hovers = page.mounts["view-lead"].all().filter((node) => node.textContent === "131 EUR per day").map((node) => node.title);
  assert.deepEqual(hovers.map((title) => title.split(" The first number")[0]), ["Modelled. Source: a test."]);
  assert.match(hovers[0], /most likely value of each input/);
});

// ---- The lead number rolls also after the words "at most" (code audit of 29 Nov 2026, finding 15; the
// change and this test are gpenchev's, from the branch finish-plan) ----

test("roll: digits move after words that stay; other texts do not roll; the last frame is the prepared text", () => {
  const frames = [];
  const root = {
    document: { getElementById() { return null; } },
    requestAnimationFrame(callback) { frames.push(callback); },
    matchMedia() { return { matches: false }; }
  };
  vm.runInNewContext(fs.readFileSync(path.join(WEB, "js", "views", "dom.js"), "utf8"), root, { filename: "dom.js" });
  const NextHour = root.NextHour || {};
  assert.ok(NextHour.dom && typeof NextHour.dom.roll === "function", "dom.js gives roll");
  const roll = NextHour.dom.roll;
  const run = (from, to) => {
    const node = { textContent: to };
    frames.length = 0;
    roll(node, from, to);
    if (frames.length === 0) { return { started: false, node }; }
    const seen = [];
    let now = 0;
    while (frames.length > 0) {
      const next = frames.shift();
      next(now);
      seen.push(node.textContent);
      now += 100;
    }
    return { started: true, node, seen };
  };
  const words = run("at most 2,665", "at most 46,634");
  assert.equal(words.started, true, "a number after words rolls");
  assert.ok(words.seen.every((text) => /^at most \d{1,3}(,\d{3})*$/.test(text)), "the words stay: " + words.seen.join(" | "));
  assert.equal(words.node.textContent, "at most 46,634", "the last frame is the prepared text");
  assert.equal(run("2,665", "46,634").node.textContent, "46,634");
  assert.equal(run("at most 2,665", "46,634").started, false, "different words: no roll");
  assert.equal(run("at most 2,665", "at most 2,665").started, false, "no change: no roll");
  assert.equal(run("2,665 to 3,000", "4,000 to 5,000").started, false, "a range does not roll");
});
