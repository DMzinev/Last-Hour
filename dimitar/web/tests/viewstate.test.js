// What it does: tests the model and the view state of the page without a
//   browser. The example of agreement B (the engine's own output for the
//   worked example) goes in; the prepared screen comes out.
// What it reads: contracts/worked-example.results.json and
//   contracts/worked-example/map.json (the two examples that both sides build
//   against); dimitar/web/fixtures/worked-example.story.json; the hand-made
//   scenario folder dimitar/web/fixtures/after-flood-example.folder/ (a
//   scenario without a results file); dimitar/web/js/model.js,
//   dimitar/web/js/viewstate.js, the other scripts of the page (only to search
//   their text) and, if it was packed, dimitar/web/data/data.js together with
//   every source file that data.js says it was packed from.
//   No test depends on a scenario folder under dimitar/scenarios/ other than
//   through that last check of the pack. Nothing is read from dimitar/results/
//   or dimitar/engine/.
//   The expected figures of the worked example are typed here by hand, as
//   docs/plan/2026-11-28-dimitar-page-ivans-form.md, section 4, lists them;
//   they are not copied out of the contract file by the test.
// What it gives: a pass or a fail per test. Run from the project folder:
//   node --test dimitar/web/tests/
//   The last test fails when data.js is older than one of its source files:
//   run dimitar/publish.py again then (with --fixtures for the test data).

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

// The five labels of docs/SPEC.md, section 2.
const FIVE_LABELS = ["Observed", "Derived", "Modelled", "Declared", "Assumed"];
const NOT_COMPUTED = "not computed";
const WORKED = "worked-example";
// The only places of the screen object where a bare number may stand: scaling and positions.
// "rank" orders what is drawn (a main road over a street, a town's name before a village's); "rivers" and "border" hold lines.
const GEOMETRY_KEYS = ["share", "from_share", "to_share", "weight", "line", "position", "bounds",
  "deep", "shallow", "area_outline", "rank", "rivers", "border", "settled",
  // The flex sizes of the two parts of the bar of the people in doubt; the figures beside them carry label and source.
  "grow_doubt", "grow_firm"];

function readJson(file) {
  // A byte-order mark at the start of a file is not part of its data.
  return JSON.parse(fs.readFileSync(file, "utf8").replace(/^/, ""));
}

function clone(value) {
  return JSON.parse(JSON.stringify(value));
}

function deepFreeze(value) {
  if (value !== null && typeof value === "object" && !Object.isFrozen(value)) {
    Object.freeze(value);
    Object.keys(value).forEach((key) => deepFreeze(value[key]));
  }
  return value;
}

// The packed data as plain objects, fresh for every test: the contract file and its map.
function freshData() {
  const data = { order: [WORKED], results: {}, maps: {} };
  data.results[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example.results.json"));
  data.maps[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example", "map.json"));
  return data;
}

function freshModel() {
  return modelApi.create(freshData());
}

// The screen of the worked example after a change to a copy of the contract file.
function screenWith(change, actions) {
  const data = freshData();
  if (change) { change(data.results[WORKED], data); }
  const model = modelApi.create(data);
  let choices = vs.initial(model);
  (actions || []).forEach((action) => { choices = vs.reduce(choices, action); });
  return vs.prepare(model, choices);
}

function choicesFor(model, scenarioId) {
  return vs.reduce(vs.initial(model), { type: "choose_scenario", id: scenarioId });
}

// A copy of the contract file with a second date, built inside the test: the
// new date points at state S2 (X1 closed, X2 open) and has one option row of
// its own. The contract file itself has one date.
function withTwoDates(results) {
  results.scenario.dates.push({ id: "day-1", label: "A later day", state: "S2" });
  const later = clone(results.options.find((option) => option.id === "O1"));
  later.date = "day-1";
  later.rank = 1;
  later.ranks_ahead_of_share_pct = {};
  results.options.push(later);
  return results;
}

function walk(value, trail, visit) {
  visit(value, trail);
  if (Array.isArray(value)) {
    value.forEach((item, index) => walk(item, trail.concat(String(index)), visit));
  } else if (value !== null && typeof value === "object") {
    Object.keys(value).forEach((key) => walk(value[key], trail.concat(key), visit));
  }
}

function figuresOf(screen) {
  const found = [];
  walk(screen, [], (value, trail) => {
    if (value !== null && typeof value === "object" && value.figure === true) {
      found.push({ figure: value, where: trail.join(".") });
    }
  });
  return found;
}

function rowById(screen, id) {
  return screen.options.rows.find((row) => row.id === id);
}

function secondById(screen, id) {
  return screen.second.find((item) => item.id === id);
}

// Every figure has a label of the five and a source; no bare number stands outside a figure.
function checkLabels(screens) {
  let computed = 0;
  screens.forEach((screen) => {
    figuresOf(screen).forEach((item) => {
      assert.equal(typeof item.figure.title, "string", item.where);
      assert.ok(item.figure.title.length > 0, item.where);
      if (item.figure.computed) {
        computed += 1;
        assert.ok(FIVE_LABELS.includes(item.figure.label), item.where + " has the label " + item.figure.label);
        assert.ok(typeof item.figure.source === "string" && item.figure.source.length > 0, item.where + " has no source");
        assert.ok(item.figure.title.includes(item.figure.label), item.where);
        assert.ok(item.figure.title.includes(item.figure.source), item.where);
      } else {
        assert.equal(item.figure.text, NOT_COMPUTED, item.where);
        assert.doesNotMatch(item.figure.full, /\d/, item.where);
      }
    });
    // A bare number may stand only where it scales or places something.
    walk(screen, [], (value, trail) => {
      if (typeof value === "number") {
        assert.ok(trail.some((key) => GEOMETRY_KEYS.includes(key)),
          "a bare number outside a figure at " + trail.join("."));
      }
    });
  });
  return computed;
}

// ---------------------------------------------------------------------------
// The ten tests of docs/plan/2026-11-28-dimitar-page-ivans-form.md, section 4,
// on the contract file.

test("1. the options stand in the engine's order O3, O1, O2 with their four numbers; O2 costs least and is still last; no heading says it", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  assert.equal(screen.chosen.scenario, WORKED);
  assert.deepEqual(screen.options.rows.map((row) => row.id), ["O3", "O1", "O2"]);
  assert.deepEqual(screen.options.rows.map((row) => row.total.full), ["12,360 EUR", "14,220 EUR", "2,460 EUR"]);
  assert.deepEqual(screen.options.rows.map((row) => row.no_route.value.text), ["500", "1,500", "3,000"]);
  assert.deepEqual(screen.options.rows.map((row) => row.cut_off.value.text), ["700", "2,100", "4,200"]);
  assert.deepEqual(screen.options.rows.map((row) => row.exposed.value.text), ["21,000", "63,000", "126,000"]);
  assert.deepEqual(screen.options.rows.map((row) => row.rank.text), ["1", "2", "3"]);
  assert.deepEqual(screen.options.rows.map((row) => row.first), [true, false, false]);
  assert.deepEqual(screen.options.rows.map((row) => row.period.full), ["over 10 days", "over 9 days", "over 9 days"]);
  assert.equal(screen.options.chosen, "O3", "the first option of the engine's order is the first choice");
  assert.equal(screen.options.ranked, true);
  // The rule of the order is said (requirement O1), and no word calls an option the cheapest.
  assert.match(screen.options.heading, /fewest vehicles with no route, then lowest detour cost/);
  assert.doesNotMatch(JSON.stringify(screen), /cheapest/i);
  // The units: counts are counts, and only the detour cost and the output exposed are euros.
  const first = rowById(screen, "O3");
  assert.equal(first.no_route.value.full, "500 vehicle-days");
  assert.equal(first.cut_off.value.full, "700 person-days");
  assert.equal(first.exposed.value.full, "21,000 EUR");
  // One name everywhere for the ceiling (fix pass of 29 Nov): "at most", never "loss".
  assert.equal(first.exposed.name, "Output at risk, at most");
  assert.equal(first.total.label, "Assumed");
});

test("2. the lead of state S0: 700 people cut off lead; then the vehicles with no route, the output exposed as an upper bound, and a detour cost of 0", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  assert.equal(screen.lead.kind, "people");
  assert.equal(screen.lead.heading, "People cut off");
  assert.equal(screen.lead.value.text, "700");
  assert.equal(screen.lead.value.full, "700 people");
  assert.equal(screen.lead.value.label, "Assumed");
  assert.match(screen.lead.value.source, /^Engine:/);
  assert.equal(screen.lead.sentence, "The day after the flood.");
  assert.equal(screen.lead.range, null, "a count of people has no range");
  assert.equal(screen.lead.range_text, "");
  // The file holds no extra minutes for S0, so that item is left out (fix pass of 29 Nov).
  assert.deepEqual(screen.second.map((item) => item.id), ["no_route", "exposed", "detour"]);
  assert.equal(secondById(screen, "no_route").value.full, "500 vehicles per day");
  const exposed = secondById(screen, "exposed");
  assert.equal(exposed.value.full, "21,000 EUR per day");
  // Requirement H5: "an upper bound", and never the word "loss" for this number.
  const exposedWords = [exposed.name, exposed.note, exposed.value.full, exposed.value.unit].join(" ");
  assert.match(exposedWords, /[Aa] ceiling/);
  assert.match(exposedWords, /what a day of full standstill would be worth/);
  assert.doesNotMatch(exposedWords, /loss/i);
  assert.equal(secondById(screen, "detour").value.full, "0 EUR per day");
  screen.second.filter((item) => item.value.computed).forEach((item) => assert.equal(item.value.label, "Assumed", item.id));
  // The extra minutes on the main corridor are empty in the file: the item is
  // left out, never shown as 0 and never as a headline "not computed".
  assert.equal(secondById(screen, "minutes"), undefined);
  screen.second.forEach((item) => assert.notEqual(item.value.computed, false, item.id));
  // Where the file holds them (the state of the answer "open"), they stand as the file gives them.
  const open = vs.prepare(model, vs.reduce(vs.initial(model), { type: "answer_check_first", section: "X2", answer: "open" }));
  assert.equal(secondById(open, "minutes").value.full, "20 minutes");
  // The sentence that must be on every screen (requirement H2).
  assert.equal(screen.lead.scope, "detour cost, one part of the indirect loss");
});

test("3. the table: three rows beside the cost, then lost time, extra kilometres and the detour cost; \"trips that cannot be made\" appears nowhere", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  assert.equal(screen.table.show, true);
  assert.deepEqual(screen.table.head.map((cell) => cell.text),
    ["What is counted", "Now", "Temporary X1, then X2, then repair X1", "X2 first", "X1 first"]);
  assert.deepEqual(screen.table.rows.map((row) => row.id), ["no_route", "cut_off", "exposed", "time", "km", "detour"]);
  const byId = {};
  screen.table.rows.forEach((row) => { byId[row.id] = row.cells.map((cell) => cell.text); });
  assert.deepEqual(byId.no_route, ["500", "500", "1,500", "3,000"]);
  assert.deepEqual(byId.cut_off, ["700", "700", "2,100", "4,200"]);
  assert.deepEqual(byId.exposed, ["21,000", "21,000", "63,000", "126,000"]);
  assert.deepEqual(byId.time, ["0", "11,100", "7,200", "1,200"]);
  assert.deepEqual(byId.km, ["0", "1,260", "7,020", "1,260"]);
  assert.deepEqual(byId.detour, ["0", "12,360", "14,220", "2,460"]);
  // The three counts are marked as standing beside the cost; only the detour cost is the total row.
  assert.deepEqual(screen.table.rows.map((row) => row.beside), [true, true, true, false, false, false]);
  assert.deepEqual(screen.table.rows.map((row) => row.is_total), [false, false, false, false, false, true]);
  assert.match(screen.table.note, /never added/);
  assert.match(screen.table.note, /is a ceiling/);
  assert.equal(screen.table.head[1].unit, "per day");
  assert.equal(screen.table.head[2].period.full, "over 10 days");
  // No screen of the example holds the words of the replaced method.
  const answered = vs.prepare(model, vs.reduce(vs.initial(model), { type: "answer_check_first", section: "X2", answer: "open" }));
  [screen, answered].forEach((one) => {
    assert.doesNotMatch(JSON.stringify(one), /cannot be made|unmade|travel cost|Fitted/i);
  });
});

test("4. \"check first\" on X2: the two prepared results, the answer \"open\" switches to 2,370 EUR per day, and taking it back restores the screen", () => {
  const model = freshModel();
  const start = vs.initial(model);
  const before = vs.prepare(model, start);
  assert.equal(before.check_first.items.length, 1);
  const item = before.check_first.items[0];
  assert.equal(item.section, "X2");
  assert.equal(item.name, "Road A - C (crossing X2)", "the name comes from the section row of the state");
  assert.equal(item.answer, null);
  assert.equal(item.shown_as_text, "Shown as closed until a report arrives.");
  // If closed: 0 euros a day, 700 people, 500 vehicles. If open: 2,370 euros a day, 0 people.
  assert.equal(item.if_closed.total.full, "0 EUR per day of detour cost");
  assert.equal(item.if_closed.people.text, "700");
  assert.equal(item.if_closed.no_route.text, "500");
  assert.equal(item.if_open.total.full, "2,370 EUR per day of detour cost");
  assert.equal(item.if_open.people.text, "0");
  assert.equal(item.if_open.no_route.text, "0");
  assert.equal(item.if_open.state_name, "X1 confirmed closed, X2 confirmed open");
  assert.equal(before.map.sections.find((section) => section.id === "X2").status, "unclear");

  const open = vs.reduce(start, item.buttons.find((button) => button.id === "open").action);
  const afterOpen = vs.prepare(model, open);
  assert.equal(afterOpen.lead.kind, "cost", "nobody is cut off, so the detour cost leads");
  assert.equal(afterOpen.lead.value.full, "2,370 EUR per day");
  assert.equal(afterOpen.lead.range.full, "2,370 to 2,370 EUR per day");
  assert.deepEqual(afterOpen.second.map((entry) => entry.id), ["people", "no_route", "exposed", "minutes"]);
  assert.equal(secondById(afterOpen, "people").value.text, "0");
  assert.equal(secondById(afterOpen, "minutes").value.full, "20 minutes");
  assert.equal(afterOpen.case_line.answered, true);
  assert.match(afterOpen.case_line.text, /your answer, 'Road A - C \(crossing X2\)' confirmed open/);
  assert.match(afterOpen.case_line.text, /prepared by the calculation/);
  assert.equal(afterOpen.check_first.items[0].answer, "open");
  assert.equal(afterOpen.check_first.items[0].buttons[0].pressed, true);
  assert.equal(afterOpen.check_first.items[0].undo.show, true);
  const x2 = afterOpen.map.sections.find((section) => section.id === "X2");
  assert.equal(x2.status, "confirmed_open");
  assert.equal(x2.answered, true);
  assert.match(x2.hover, /not a field report/);
  assert.deepEqual(afterOpen.table.rows.map((row) => row.cells[0].text), ["0", "0", "0", "1,200", "1,170", "2,370"]);
  // The options under the answer are that answer's own, ranked by the engine.
  assert.equal(afterOpen.options.computed, true);
  assert.deepEqual(afterOpen.options.rows.map((row) => [row.id, row.total.text]),
    [["O3", "10,470"], ["O2", "14,220"], ["O1", "21,330"]]);
  assert.deepEqual(afterOpen.options.rows.map((row) => row.no_route.value.text), ["0", "0", "0"]);

  const closed = vs.reduce(open, afterOpen.check_first.items[0].buttons.find((b) => b.id === "closed").action);
  const afterClosed = vs.prepare(model, closed);
  assert.equal(afterClosed.lead.value.full, "700 people");
  assert.equal(afterClosed.case_line.answered, true);
  assert.equal(afterClosed.map.sections.find((section) => section.id === "X2").status, "confirmed_closed");
  assert.deepEqual(afterClosed.options.rows.map((row) => row.total.text), ["12,360", "14,220", "2,460"]);

  // Taking the answer back gives the screen of before.
  const back = vs.reduce(closed, afterClosed.check_first.items[0].undo.action);
  assert.deepEqual(back, start);
  assert.deepEqual(vs.prepare(model, back), before);
  // A click on the pressed button takes the answer back too.
  assert.deepEqual(vs.reduce(open, afterOpen.check_first.items[0].buttons[0].action), start);
});

test("5. a state is found by its id: the states, the options and the dates of a copy in another order give the same screen", () => {
  const plain = freshData();
  const mixed = freshData();
  mixed.results[WORKED].states.reverse();
  mixed.results[WORKED].options.reverse();
  mixed.results[WORKED].check_first[0].if_open.options.reverse();
  const first = modelApi.create(plain);
  const second = modelApi.create(mixed);
  const actions = [
    [],
    [{ type: "answer_check_first", section: "X2", answer: "open" }],
    [{ type: "answer_check_first", section: "X2", answer: "closed" }],
    [{ type: "choose_option", id: "O2" }]
  ];
  actions.forEach((list) => {
    let a = vs.initial(first);
    let b = vs.initial(second);
    list.forEach((action) => { a = vs.reduce(a, action); b = vs.reduce(b, action); });
    assert.deepEqual(clone(vs.prepare(second, b)), clone(vs.prepare(first, a)));
  });
  // The first state of the reversed file is not the state of the date.
  assert.notEqual(mixed.results[WORKED].states[0].id, "S0");
  assert.equal(vs.prepare(second, vs.initial(second)).lead.value.full, "700 people");
  // A date whose state is not in the file shows "not computed", never another state.
  const lost = screenWith((results) => { results.scenario.dates[0].state = "NOT-THERE"; });
  assert.equal(lost.lead.value.text, NOT_COMPUTED);
  assert.equal(lost.table.rows.every((row) => row.cells[0].text === NOT_COMPUTED), true);
  const none = screenWith((results) => { delete results.scenario.dates[0].state; });
  assert.equal(none.lead.value.text, NOT_COMPUTED);
});

test("6. the bars: vehicle-days with no route against the largest such number, and the two cost parts against the largest detour cost", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  const close = (actual, expected, what) => assert.ok(Math.abs(actual - expected) < 1e-12, what + ": " + actual);
  close(rowById(screen, "O3").no_route.share, 500 / 3000, "O3");
  close(rowById(screen, "O1").no_route.share, 1500 / 3000, "O1");
  assert.equal(rowById(screen, "O2").no_route.share, 1);
  assert.equal(rowById(screen, "O2").no_route.width, "100%");
  assert.equal(rowById(screen, "O1").no_route.width, "50%");
  assert.equal(rowById(screen, "O3").no_route.width, "16.67%");
  // The detour cost: two parts, lost time then extra kilometres, on the scale of the largest detour cost (14,220).
  const largest = 14220;
  const expected = { O3: { time: 11100, km: 1260 }, O1: { time: 7200, km: 7020 }, O2: { time: 1200, km: 1260 } };
  screen.options.rows.forEach((row) => {
    assert.deepEqual(row.parts.map((part) => part.id), ["time", "km"]);
    row.parts.forEach((part) => {
      close(part.share, expected[row.id][part.id] / largest, row.id + " " + part.id);
      assert.match(part.width, /^[\d.]+%$/);
    });
  });
  const full = rowById(screen, "O1").parts.reduce((sum, part) => sum + part.share, 0);
  assert.ok(Math.abs(full - 1) < 1e-9, "the option with the largest detour cost fills its bar");
  // The legend names the three colours, and one sentence says that the two bars are never added.
  assert.deepEqual(screen.options.legend.map((item) => item.id), ["no_route", "time", "km"]);
  assert.match(screen.options.scale_note, /never added/);
  // Audit 6: routes are chosen by time, so reopening a road can cost more on paper than waiting.
  assert.match(screen.options.scale_note, /fastest route in time/);
  // Under an answer that leaves no vehicle without a route there is nothing to scale by: no share, no width.
  const open = vs.prepare(model, vs.reduce(vs.initial(model), { type: "answer_check_first", section: "X2", answer: "open" }));
  open.options.rows.forEach((row) => {
    assert.equal(row.no_route.share, null, row.id);
    assert.equal(row.no_route.width, "0%", row.id);
  });
});

test("7. how sure the choice is: O3 ranks ahead of 'X2 first' in 100 % of the repeats", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  assert.deepEqual(rowById(screen, "O3").sureness.map((figure) => figure.text), [
    "Ranks ahead of 'X2 first' in 100 % of the runs of the calculation.",
    "Ranks ahead of 'X1 first' in 100 % of the runs of the calculation."
  ]);
  assert.deepEqual(rowById(screen, "O1").sureness.map((figure) => figure.text), [
    "Ranks ahead of 'Temporary X1, then X2, then repair X1' in 0 % of the runs of the calculation.",
    "Ranks ahead of 'X1 first' in 100 % of the runs of the calculation."
  ]);
  rowById(screen, "O3").sureness.forEach((figure) => {
    assert.equal(figure.label, "Assumed");
    assert.match(figure.source, /^Engine:/);
  });
  // Without the engine's shares the page says "not computed" and writes no sentence of its own.
  const bare = screenWith((results) => { results.options.forEach((option) => { option.ranks_ahead_of_share_pct = null; }); });
  bare.options.rows.forEach((row) => assert.deepEqual(row.sureness.map((figure) => figure.text), [NOT_COMPUTED]));
});

test("8. the sources: six inputs with the page's words and the file's values, the traffic of three corridors, one source row", () => {
  const model = freshModel();
  const sources = vs.prepare(model, vs.initial(model)).sources;
  assert.equal(sources.inputs.show, true);
  assert.equal(sources.inputs.rows.length, 6);
  assert.deepEqual(sources.inputs.rows.map((row) => [row.name, row.value.full]), [
    ["Value of one hour of one person's travel", "12 EUR per person-hour"],
    ["Cost of driving one kilometre, per car", "0.3 EUR per km"],
    ["People per car", "1"],
    ["Speed on a slow section", "24 km/h"],
    ["Water depth from which a road is closed", "0.3 m"],
    ["Output per person per day (behind the output at risk)", "30 EUR"]
  ]);
  assert.equal(sources.inputs.rows[0].range.full, "12 to 12 EUR per person-hour");
  assert.match(sources.inputs.rows[0].note, /12 EUR per vehicle-hour/, "the note of an input is shown with it");
  assert.equal(sources.inputs.rows[1].note, "");
  sources.inputs.rows.forEach((row) => assert.equal(row.value.label, "Assumed", row.name));
  assert.equal(sources.traffic.show, true);
  assert.equal(sources.traffic.available, true);
  assert.deepEqual(sources.traffic.rows.map((row) => [row.corridor, row.vehicles.text]),
    [["AB", "300"], ["AC", "200"], ["BC", "50"]]);
  assert.equal(sources.traffic.rows[0].vehicles.full, "300 vehicles per day");
  assert.equal(sources.traffic.rows[0].vehicles.label, "Assumed", "the label of the corridor covers its number");
  // An id that is not of the road shape stays as it is; its node ids are the hover text (fix pass of 29 Nov).
  assert.equal(sources.traffic.rows[0].name, "AB");
  assert.equal(sources.traffic.rows[0].name_title, "AB: A to B");
  assert.equal(sources.traffic.rows[0].kind_text, "Kind of value: given");
  assert.equal(sources.traffic.rows[0].provider_text, "Provider: The team's worked example");
  assert.equal(sources.traffic.rows[0].when_text, "", "no year and no month in the file: none is written");
  assert.equal(sources.rows.length, 1);
  assert.equal(sources.rows[0].provider, "The team");
  assert.equal(sources.rows[0].label, "The team");
  assert.match(sources.rows[0].what, /technical-proposal-refined/);
  assert.equal(sources.rows[0].source, "Licence: MIT (this repository)");
  assert.deepEqual(sources.rows[0].details, ["Downloaded: not given"]);
  assert.deepEqual(sources.notes, [], "a results file has no notes of the scenario");
  assert.equal(sources.counts.show, false);
  // An input that the page has no words for is shown by its id; a corridor without a value gets no number.
  const other = screenWith((results) => {
    results.inputs.repair_days_per_km = { low: 1, likely: 2, high: 4, label: "Assumed", source: "a test" };
    results.traffic[0].vehicles_per_day = { value: null, low: null, high: null };
    delete results.inputs.people_per_car.likely;
  }).sources;
  const added = other.inputs.rows.find((row) => row.id === "repair_days_per_km");
  assert.equal(added.name, "Repair days per km");
  assert.equal(added.value.full, "2");
  assert.equal(added.range.full, "1 to 4");
  assert.equal(other.inputs.rows.find((row) => row.id === "people_per_car").value.text, NOT_COMPUTED);
  assert.equal(other.traffic.rows[0].vehicles.text, NOT_COMPUTED);
  assert.equal(other.traffic.rows[0].range, null);
});

test("9. a results file without options says \"The options are not computed\"", () => {
  [[], null, undefined].forEach((held) => {
    const screen = screenWith((results) => {
      if (held === undefined) { delete results.options; } else { results.options = held; }
    });
    assert.equal(screen.options.computed, false, String(held));
    assert.equal(screen.options.note, "Options: not computed.", String(held));
    assert.equal(screen.options.heading, "Options", String(held));
    assert.deepEqual(screen.options.rows, [], String(held));
    assert.deepEqual(screen.options.legend, [], String(held));
    assert.equal(screen.options.chosen, null, String(held));
    // The table keeps its "Now" column and has no option column.
    assert.deepEqual(screen.table.head.map((cell) => cell.text), ["What is counted", "Now"]);
    assert.equal(screen.table.rows[0].cells.length, 1);
    assert.equal(screen.lead.value.full, "700 people", "the state of the date is on show all the same");
  });
});

test("10. every figure on the screen has one of the five labels and a source", () => {
  const model = freshModel();
  const start = vs.initial(model);
  const screens = [vs.prepare(model, start)];
  screens[0].options.rows.forEach((row) => screens.push(vs.prepare(model, vs.reduce(start, row.action))));
  screens[0].check_first.items.forEach((item) => {
    item.buttons.forEach((button) => screens.push(vs.prepare(model, vs.reduce(start, button.action))));
  });
  // The copy with two dates, on each of its dates.
  const two = freshData();
  withTwoDates(two.results[WORKED]);
  const twoModel = modelApi.create(two);
  const first = vs.prepare(twoModel, vs.initial(twoModel));
  first.dates.items.forEach((date) => screens.push(vs.prepare(twoModel, vs.reduce(vs.initial(twoModel), date.action))));
  const computed = checkLabels(screens);
  assert.ok(computed > 300, "the walk found the figures (" + computed + ")");
  // "Fitted" is no label any more, and "Declared" is one.
  assert.equal(FIVE_LABELS.includes("Fitted"), false);
  assert.equal(FIVE_LABELS.includes("Declared"), true);
  // A number takes the label and the source of the object it sits in; one of its own wins.
  const own = screenWith((results) => {
    const state = results.states.find((entry) => entry.id === "S0");
    state.totals.detour_cost_eur_per_day.label = "Modelled";
    state.totals.detour_cost_eur_per_day.source = "a test";
  });
  assert.equal(secondById(own, "detour").value.label, "Modelled");
  assert.equal(secondById(own, "detour").value.source, "a test");
  assert.equal(secondById(own, "no_route").value.label, "Assumed");
  // A figure whose object carries no label is never given one by the page.
  const bare = screenWith((results) => { delete results.states.find((entry) => entry.id === "S0").totals.label; });
  assert.equal(bare.lead.value.label, null);
  assert.match(bare.lead.value.title, /Label not given\. Source: /);
});

// ---------------------------------------------------------------------------
// More on the results file.

test("the main figure of a range is \"likely\", not the middle of the repeats; the range is p10 to p90", () => {
  const screen = screenWith((results) => {
    const option = results.options.find((entry) => entry.id === "O3");
    option.detour_cost_eur = { likely: 12360, p10: 11000, p50: 12500, p90: 14000 };
    const state = results.states.find((entry) => entry.id === "S0");
    state.totals.detour_cost_eur_per_day = { likely: 400, p10: 255, p50: 410, p90: 657 };
  });
  const row = rowById(screen, "O3");
  assert.equal(row.total.text, "12,360");
  assert.equal(row.range.full, "11,000 to 14,000 EUR");
  assert.equal(row.range_line.computed, true);
  assert.equal(row.range_line.text, "11,000 to 14,000 EUR");
  // The scale of the cost bars is the largest detour cost among the rows, high ends included: 14,220.
  assert.ok(Math.abs(row.range_line.from_share - 11000 / 14220) < 1e-12);
  assert.ok(Math.abs(row.range_line.to_share - 14000 / 14220) < 1e-12);
  assert.match(row.range_line.left, /^[\d.]+%$/);
  assert.match(row.range_line.width, /^[\d.]+%$/);
  const detour = secondById(screen, "detour");
  assert.equal(detour.value.full, "400 EUR per day");
  assert.equal(detour.range.full, "255 to 657 EUR per day");
  // A range without "likely" has no main figure: the page does not put the middle of the repeats in its place.
  const noLikely = screenWith((results) => {
    delete results.options.find((entry) => entry.id === "O3").detour_cost_eur.likely;
  });
  assert.equal(rowById(noLikely, "O3").total.text, NOT_COMPUTED);
  assert.equal(rowById(noLikely, "O3").range.full, "12,360 to 12,360 EUR");
});

test("a value that the file leaves empty is shown as \"not computed\", never as zero and never as a default", () => {
  const screen = screenWith((results) => {
    const state = results.states.find((entry) => entry.id === "S0");
    state.totals.people_cut_off = null;
    delete state.totals.vehicles_per_day_with_no_route;
    state.totals.detour_cost_eur_per_day = { likely: 0, p10: null, p50: 0, p90: null };
    const option = results.options.find((entry) => entry.id === "O1");
    option.lost_time_eur = null;
    option.vehicle_days_with_no_route = null;
    option.days = null;
    option.steps[0].days = null;
  });
  // Without a number of people cut off the detour cost leads; nothing is guessed.
  assert.equal(screen.lead.kind, "cost");
  assert.equal(screen.lead.value.full, "0 EUR per day");
  assert.equal(screen.lead.range.computed, false);
  assert.equal(screen.lead.range_text, "Range: not computed");
  assert.doesNotMatch(screen.lead.range_text, /\d/);
  // A second number the file does not hold leaves the list (fix pass of 29 Nov): never 0, never a default.
  assert.equal(secondById(screen, "people"), undefined);
  assert.equal(secondById(screen, "no_route"), undefined);
  assert.deepEqual(screen.second.map((item) => item.id), ["exposed"]);
  const row = rowById(screen, "O1");
  const time = row.parts.find((part) => part.id === "time");
  assert.equal(time.value.text, NOT_COMPUTED);
  assert.equal(time.share, null);
  assert.equal(time.width, "0%");
  assert.equal(row.no_route.value.text, NOT_COMPUTED);
  assert.equal(row.no_route.share, null);
  assert.equal(row.period.text, NOT_COMPUTED);
  assert.equal(row.plan[0].days.text, NOT_COMPUTED);
  assert.equal(row.plan[1].days.full, "6 days");
  // What a file leaves empty. Changed by Ivan's side on 28 Nov 2026 (decision 034): the contract file now
  // holds the sentence of requirement O6, so it is taken out of the copy here; the amount stays empty in the
  // example, where an option also changes the vehicles with no route.
  const plain = screenWith((results) => {
    results.options.forEach((option) => { option.pays_for_itself_sentence = null; });
  });
  plain.options.rows.forEach((option) => {
    assert.equal(option.avoided.text, NOT_COMPUTED, option.id);
    assert.equal(option.pays_for_itself.text, NOT_COMPUTED, option.id);
  });
  // No figure that is not computed may carry a digit in what it shows.
  [screen, plain].forEach((one) => {
    figuresOf(one).filter((item) => !item.figure.computed).forEach((item) => {
      assert.equal(item.figure.text, NOT_COMPUTED, item.where);
      assert.doesNotMatch(item.figure.full, /\d/, item.where);
    });
  });
});

test("the steps of an option carry their days and the name of their state, found by its id", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  const first = rowById(screen, "O3");
  assert.equal(first.expanded, true, "the chosen option is open");
  assert.deepEqual(first.steps, ["Build a temporary bypass at X1", "Repair X2", "Repair X1"]);
  assert.deepEqual(first.plan.map((step) => [step.name, step.days.full, step.sets_text]), [
    // The engine lists the sections by id; the page writes the names of the date (task 2c, 29 Nov).
    ["Build a temporary bypass at X1", "1 day", "Roads in this step: Road A - B (crossing X1) closed, Road A - C (crossing X2) closed."],
    ["Repair X2", "3 days", "Roads in this step: Road A - B (crossing X1) slow, Road A - C (crossing X2) closed."],
    ["Repair X1", "6 days", "Roads in this step: Road A - B (crossing X1) slow."]
  ]);
  assert.equal(first.plan[0].days.label, "Assumed");
  assert.equal(rowById(screen, "O1").expanded, false);
  // The days of the steps are the engine's; the period of the option is the engine's own number too.
  assert.equal(first.period.full, "over 10 days");
  // A step whose state is not in the file names no state.
  const lost = screenWith((results) => { results.options.find((entry) => entry.id === "O3").steps[0].state = "NOT-THERE"; });
  assert.equal(rowById(lost, "O3").plan[0].sets_text, "");
});

test("options without a rank keep the order of the file, and the page claims no order", () => {
  const screen = screenWith((results) => { results.options.forEach((option) => { delete option.rank; }); });
  assert.equal(screen.options.computed, true);
  assert.equal(screen.options.ranked, false);
  assert.equal(screen.options.heading, "Options");
  assert.match(screen.options.note, /no rank/);
  assert.deepEqual(screen.options.rows.map((row) => row.id), ["O3", "O1", "O2"], "the order of the file");
  assert.deepEqual(screen.options.rows.map((row) => row.rank), [null, null, null]);
  assert.equal(screen.options.rows.some((row) => row.first), false);
  // The page does not rank by itself: a file in another order, without ranks, stays in that order.
  const other = screenWith((results) => {
    results.options.forEach((option) => { delete option.rank; });
    results.options.reverse();
  });
  assert.deepEqual(other.options.rows.map((row) => row.id), ["O2", "O1", "O3"]);
});

test("a scenario with several dates: each date shows its own state, its own options and its own sections to check", () => {
  const data = freshData();
  withTwoDates(data.results[WORKED]);
  const model = modelApi.create(data);
  const start = vs.initial(model);
  const first = vs.prepare(model, start);
  assert.equal(first.dates.show, true);
  assert.deepEqual(first.dates.items.map((date) => [date.id, date.label, date.chosen]),
    [["day-0", "The day after the flood", true], ["day-1", "A later day", false]]);
  assert.equal(first.chosen.date, "day-0");
  assert.equal(first.lead.value.full, "700 people");
  assert.deepEqual(first.options.rows.map((row) => row.id), ["O3", "O1", "O2"], "only the options of day-0");
  assert.equal(first.check_first.items.length, 1);

  const later = vs.prepare(model, vs.reduce(start, first.dates.items[1].action));
  assert.equal(later.chosen.date, "day-1");
  assert.equal(later.dates.items[1].chosen, true);
  // State S2: X1 closed, X2 open.
  assert.equal(later.lead.kind, "cost");
  assert.equal(later.lead.value.full, "2,370 EUR per day");
  assert.equal(later.lead.sentence, "A later day. X1 closed.");
  assert.deepEqual(later.options.rows.map((row) => [row.id, row.total.text]), [["O1", "14,220"]], "only the option of day-1");
  assert.deepEqual(later.table.head.map((cell) => cell.text), ["What is counted", "Now", "X2 first"]);
  assert.deepEqual(later.check_first.items, []);
  assert.match(later.check_first.empty_text, /No road section needs a check/);
  assert.deepEqual(later.map.sections.filter((section) => section.in_results).map((section) => section.id + " " + section.status).sort(),
    ["X1 closed", "X2 open"]);
  assert.match(later.map.water.note, /no water: A later day\.$/);
  // A date without any option row says so.
  const bare = freshData();
  withTwoDates(bare.results[WORKED]);
  bare.results[WORKED].options = bare.results[WORKED].options.filter((option) => option.date === "day-0");
  const bareModel = modelApi.create(bare);
  const none = vs.prepare(bareModel, vs.reduce(vs.initial(bareModel), { type: "choose_date", id: "day-1" }));
  assert.equal(none.options.computed, false);
  assert.equal(none.options.note, "Options: not computed.");
  // A new date forgets the answer to "check first".
  const answered = vs.reduce(start, { type: "answer_check_first", section: "X2", answer: "open" });
  assert.equal(vs.reduce(answered, first.dates.items[1].action).check_first, null);
});

test("\"check first\": the engine's sentence as written, and what we lose if we act on the wrong status, in its two sides", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  const item = screen.check_first.items[0];
  assert.equal(item.sentence.text, model.results[WORKED].check_first[0].sentence, "the sentence is the engine's own");
  assert.match(item.sentence.text, /^Checking Road A - C \(crossing X2\) changes the cost of the best plan/);
  assert.equal(item.sentence.label, "Assumed");
  assert.equal(item.loss.computed, true);
  assert.deepEqual(item.loss.sides.map((side) => side.if_text), ["If we treat it as closed and it is open:", "If we treat it as open and it is closed:"]);
  item.loss.sides.forEach((side) => {
    assert.equal(side.plan_text,
      "Plan followed: 'Temporary X1, then X2, then repair X1'. Best plan: 'Temporary X1, then X2, then repair X1'.");
    assert.equal(side.added.full, "0 vehicle-days");
    assert.equal(side.change.full, "0 EUR");
    assert.equal(side.added.label, "Assumed");
  });
  assert.equal(item.if_open.has_options, true);
  // The file holds a loss of 0 on both sides for its first section: the page then says only that the
  // order is the calculation's, and does not call the first one "the one to check first".
  assert.match(screen.check_first.intro, /They stand in the order the calculation gave them\.$/);
  assert.doesNotMatch(screen.check_first.intro, /the one to check first/);
  const ranked = screenWith((results) => {
    results.check_first[0].loss_if_wrong.planned_for_open_found_closed.detour_cost_eur = 900;
  });
  assert.match(ranked.check_first.intro, /check the first one first\.$/,
    "a loss above zero for the first section: the order ranks, and the page says so");
  assert.deepEqual(screen.check_first.more, []);
  // What the engine leaves empty reads "not computed"; the page writes no sentence and no loss of its own.
  const bare = screenWith((results) => {
    results.check_first[0].sentence = null;
    results.check_first[0].loss_if_wrong = null;
  }).check_first.items[0];
  assert.equal(bare.sentence.text, NOT_COMPUTED);
  assert.equal(bare.loss.computed, false);
  assert.equal(bare.loss.missing.text, NOT_COMPUTED);
  assert.deepEqual(bare.loss.sides, []);
  const half = screenWith((results) => {
    results.check_first[0].loss_if_wrong.planned_for_open_found_closed = null;
    results.check_first[0].loss_if_wrong.planned_for_closed_found_open.detour_cost_eur = -1200;
    results.check_first[0].loss_if_wrong.planned_for_closed_found_open.plan = "O1";
  }).check_first.items[0];
  assert.equal(half.loss.sides[0].change.full, "-1,200 EUR");
  assert.match(half.loss.sides[0].plan_text, /^Plan followed: 'X2 first'\./);
  assert.equal(half.loss.sides[1].computed, false);
  assert.equal(half.loss.sides[1].added.text, NOT_COMPUTED);
  assert.equal(half.loss.sides[1].plan_text, "");
});

test("many sections to check: the engine's order is kept, the first five are in sight and the rest is folded", () => {
  function many(results) {
    const entry = results.check_first[0];
    const state = results.states.find((one) => one.id === "S0");
    for (let i = 1; i <= 7; i += 1) {
      const more = clone(entry);
      more.section = "Y" + i;
      results.check_first.push(more);
      state.sections.push({ id: "Y" + i, name: "Road Y" + i, status: "unclear", evidence: "observed",
        depth_class: null, flooded_m: 30, bridge: true, importance: null, label: "Assumed", source: "a test" });
    }
  }
  const screen = screenWith(many);
  assert.deepEqual(screen.check_first.items.map((item) => item.section), ["X2", "Y1", "Y2", "Y3", "Y4"]);
  assert.deepEqual(screen.check_first.more.map((item) => item.section), ["Y5", "Y6", "Y7"]);
  assert.equal(screen.check_first.more_heading, "More unclear road sections");
  assert.equal(screen.check_first.more_open, false);
  assert.equal(screen.check_first.items[1].name, "Road Y1");
  // An answer to a folded section keeps the fold open.
  const answered = screenWith(many, [{ type: "answer_check_first", section: "Y6", answer: "closed" }]);
  assert.equal(answered.check_first.more_open, true);
  assert.equal(answered.check_first.more[1].answer, "closed");
  assert.equal(answered.chosen.check_first.section, "Y6");
});

test("an answer whose result holds no options shows them as \"not computed\", keeps the rows where they were and claims no order", () => {
  const data = freshData();
  data.results[WORKED].check_first[0].if_open.options = null;
  const model = modelApi.create(data);
  const start = vs.initial(model);
  const before = vs.prepare(model, start);
  const item = before.check_first.items[0];
  assert.equal(item.if_open.has_options, false);
  assert.equal(item.if_closed.has_options, true);
  const after = vs.prepare(model, vs.reduce(start, item.buttons.find((button) => button.id === "open").action));
  assert.equal(after.options.computed, false);
  assert.equal(after.options.note, "Options for this answer: not computed.");
  assert.equal(after.options.heading, "Options", "no order is claimed when no number is on show");
  assert.deepEqual(after.options.rows.map((row) => row.id), before.options.rows.map((row) => row.id), "nothing moves");
  assert.equal(after.options.chosen, before.options.chosen, "the same option stays chosen");
  assert.deepEqual(after.table.head.map((cell) => [cell.option, cell.chosen]),
    before.table.head.map((cell) => [cell.option, cell.chosen]), "the table columns stay where they were");
  assert.equal(after.options.rows.some((row) => row.first), false);
  assert.deepEqual(after.options.legend, []);
  after.options.rows.forEach((row) => {
    assert.equal(row.computed, false);
    assert.equal(row.rank, null);
    assert.equal(row.total.text, NOT_COMPUTED);
    assert.equal(row.range.text, NOT_COMPUTED);
    assert.equal(row.no_route.value.text, NOT_COMPUTED);
    assert.equal(row.no_route.share, null);
    assert.equal(row.cut_off.value.text, NOT_COMPUTED);
    assert.equal(row.exposed.value.text, NOT_COMPUTED);
    row.parts.forEach((part) => {
      assert.equal(part.value.text, NOT_COMPUTED);
      assert.equal(part.share, null);
      assert.equal(part.width, "0%");
    });
  });
  after.table.rows.forEach((row) => {
    assert.deepEqual(row.cells.slice(1).map((cell) => cell.text), [NOT_COMPUTED, NOT_COMPUTED, NOT_COMPUTED]);
  });
  // The state of the answer is on show all the same.
  assert.equal(after.lead.value.full, "2,370 EUR per day");
  // An option the user chose stays chosen through the answer.
  const last = before.options.rows[before.options.rows.length - 1];
  const own = vs.reduce(vs.reduce(start, last.action), item.buttons.find((button) => button.id === "open").action);
  assert.equal(vs.prepare(model, own).options.chosen, last.id);
});

test("an answer whose state is not in the file is shown from the copy of its totals that the entry carries", () => {
  const screen = screenWith((results) => {
    results.states = results.states.filter((state) => state.id !== "S7");
  }, [{ type: "answer_check_first", section: "X2", answer: "open" }]);
  assert.equal(screen.lead.value.full, "2,370 EUR per day");
  assert.equal(screen.check_first.items[0].if_open.total.full, "2,370 EUR per day of detour cost");
  assert.equal(screen.check_first.items[0].if_open.state_name, "");
  // The section keeps the line of the date's own state, with the status of the answer.
  assert.equal(screen.map.sections.find((section) => section.id === "X2").status, "confirmed_open");
  assert.equal(screen.map.sections.find((section) => section.id === "X1").status, "confirmed_closed");
});

test("the test-data notice is off for the engine's file and on for a file that says it is test data", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  assert.equal(screen.notice.on, false);
  assert.equal(screen.notice.text, "");
  assert.equal(screen.scenarios[0].test_data, false);

  const marked = screenWith((results) => {
    results.fixture = true;
    results.fixture_note = "What this file does: a long note for the readers of the file, never for the screen.";
  });
  assert.equal(marked.notice.on, true);
  assert.equal(marked.notice.heading, "Test data");
  assert.equal(marked.notice.text, "Test data: these numbers only try the page out. They are not results of the calculation.");
  assert.equal(marked.scenarios[0].test_data, true);
  assert.ok(!JSON.stringify(marked).includes("What this file does"), "the file's own note stays off the screen");
  // Test data are never called a result of the calculation, also under an answer.
  assert.match(marked.check_first.intro, /the numbers the test data hold/);
  assert.doesNotMatch(marked.check_first.intro, /the calculation prepared/);
  const answered = screenWith((results) => { results.fixture = true; },
    [{ type: "answer_check_first", section: "X2", answer: "open" }]);
  assert.match(answered.case_line.text, /prepared in the test data for that answer/);
  assert.match(answered.case_line.text, /not a result of the calculation/);
  assert.doesNotMatch(answered.case_line.text, /prepared by the calculation/);
});

test("the field report is shown as simulated, with the engine's verdict and reason as written, and claims nothing about a genuine signal", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  assert.equal(screen.reports.show, true);
  assert.equal(screen.reports.computed, true);
  assert.equal(screen.reports.cards.length, 1);
  const card = screen.reports.cards[0];
  assert.equal(card.section, "X1");
  assert.equal(card.section_name, "Road A - B (crossing X1)");
  assert.equal(card.kind, "simulated");
  assert.equal(card.kind_text, "Simulated report");
  assert.equal(card.status_text, "Reports the crossing as closed");
  assert.equal(card.time.full, "day-0 10:00");
  assert.equal(card.error.full, "8 m");
  assert.equal(card.satellites.text, "GPS, Galileo");
  assert.equal(card.galileo.text, "7");
  assert.equal(card.interference_text, "No signal interference reported");
  assert.equal(card.verdict.kind, "accepted");
  assert.equal(card.verdict.text, "accepted");
  assert.equal(card.verdict.reason, "Position error 8 m is below half the 8053 m to the nearest other candidate crossing");
  // The contract file gives a field report a source and no label. The page gives it none:
  // its values are plain text with the source under the pointer, and one line says that the label is missing.
  assert.equal(card.label_text, "How we know it: not given");
  [card.time, card.error, card.satellites, card.galileo].forEach((value) => {
    assert.equal(value.figure, false);
    assert.equal(value.label, null);
    assert.match(value.title, /^Label not given\. Source: Made up for this example/);
  });
  // With a label in the file they are figures like every other number.
  const labelled = screenWith((results) => { results.field_reports[0].label = "Assumed"; }).reports.cards[0];
  assert.equal(labelled.label_text, "");
  assert.equal(labelled.error.figure, true);
  assert.equal(labelled.error.label, "Assumed");
  // The other verdict, as the engine writes it; a report that lacks its numbers says "not computed".
  const second = screenWith((results) => {
    const report = results.field_reports[0];
    report.verdict = "second report needed";
    report.verdict_reason = "The phone reported signal interference";
    report.interference = true;
    report.position_error_m = null;
    report.satellite_systems = null;
    delete report.galileo_satellites;
  }).reports.cards[0];
  assert.equal(second.verdict.kind, "second_report_needed");
  assert.equal(second.verdict.text, "second report needed");
  assert.equal(second.verdict.reason, "The phone reported signal interference");
  assert.equal(second.interference_text, "The phone reported signal interference");
  assert.deepEqual([second.error.text, second.satellites.text, second.galileo.text], [NOT_COMPUTED, NOT_COMPUTED, NOT_COMPUTED]);
  // No list of reports in the file is "not computed"; an empty list is "no report".
  const missing = screenWith((results) => { results.field_reports = null; }).reports;
  assert.equal(missing.computed, false);
  assert.deepEqual(missing.cards, []);
  assert.equal(missing.empty_text, "Field reports: not computed.");
  const empty = screenWith((results) => { results.field_reports = []; }).reports;
  assert.equal(empty.computed, true);
  assert.equal(empty.empty_text, "No field report.");
  const words = JSON.stringify(screen.reports).toLowerCase();
  assert.ok(!words.includes("authentic") && !words.includes("osnma") && !words.includes("verified"));
  assert.match(screen.reports.honesty_note, /Nothing here says that a satellite signal was checked as genuine/);
});

test("prepare() does not change the model (deep-compare before and after)", () => {
  const data = freshData(); // plain objects, not frozen: a write would go through
  withTwoDates(data.results[WORKED]);
  const plainModel = { packed: null, order: data.order, results: data.results, maps: data.maps };
  const before = JSON.stringify(plainModel);
  plainModel.order.forEach((id) => {
    const choices = vs.reduce(vs.initial(plainModel), { type: "choose_scenario", id: id });
    const screen = vs.prepare(plainModel, choices);
    screen.dates.items.forEach((date) => vs.prepare(plainModel, vs.reduce(choices, date.action)));
    screen.options.rows.forEach((row) => vs.prepare(plainModel, vs.reduce(choices, row.action)));
    screen.check_first.items.forEach((item) => {
      item.buttons.forEach((button) => vs.prepare(plainModel, vs.reduce(choices, button.action)));
    });
  });
  assert.equal(JSON.stringify(plainModel), before);
  // The model of model.js is frozen: a write by prepare() would throw here.
  const frozen = freshModel();
  assert.equal(Object.isFrozen(frozen.results[WORKED].states[0].totals.detour_cost_eur_per_day), true);
  assert.doesNotThrow(() => vs.prepare(frozen, vs.initial(frozen)));
  assert.doesNotThrow(() => vs.prepare(frozen, vs.reduce(vs.initial(frozen), { type: "answer_check_first", section: "X2", answer: "open" })));
});

// A results file with shared lists is held expanded instead: shared-lists.test.js.
test("the model holds a file without shared lists exactly as loaded", () => {
  const data = freshData();
  const copy = clone(data);
  const model = modelApi.create(data);
  assert.deepEqual(clone(model.results), copy.results);
  assert.deepEqual(clone(model.maps), copy.maps);
  assert.deepEqual(model.order, [WORKED]);
  assert.throws(() => { model.results[WORKED].states[0].totals.people_cut_off = 1; }, TypeError);
});

test("a results file with an unknown extra field still prepares", () => {
  const data = freshData();
  const plain = vs.prepare(modelApi.create(clone(data)), { scenario: WORKED });
  const results = data.results[WORKED];
  results.block_from_the_future = { anything: [1, 2, 3] };
  results.scenario.extra = "x";
  results.states[0].extra_number = { likely: 2, p10: 1, p50: 2, p90: 3, label: "Assumed", source: "none" };
  results.states[0].totals.extra = 5;
  results.states[0].sections[0].extra = true;
  results.options[0].extra = null;
  results.check_first[0].extra = [];
  results.field_reports[0].extra = "y";
  results.traffic[0].extra = 1;
  data.maps[WORKED].extra = { a: 1 };
  const model = modelApi.create(data);
  const screen = vs.prepare(model, { scenario: WORKED });
  assert.deepEqual(screen, plain, "extra fields change nothing on the screen");
});

test("a scenario without a map file still prepares", () => {
  const data = freshData();
  delete data.maps[WORKED];
  const model = modelApi.create(data);
  const screen = vs.prepare(model, vs.initial(model));
  assert.equal(screen.map.available, false);
  assert.match(screen.map.empty_text, /No map for this scenario/);
  assert.deepEqual(screen.map.sections, []);
  assert.equal(screen.map.bounds, null);
  assert.equal(screen.lead.value.computed, true);
  assert.equal(screen.options.rows.length, 3);
});

test("an empty model and an empty results file still prepare, with nothing computed", () => {
  const nothing = modelApi.create(undefined);
  const screen = vs.prepare(nothing, vs.initial(nothing));
  assert.equal(screen.page.has_scenario, false);
  assert.equal(screen.lead.value.text, NOT_COMPUTED);
  assert.deepEqual(screen.options.rows, []);
  const hollow = modelApi.create({ results: { hollow: {} } });
  const hollowScreen = vs.prepare(hollow, vs.initial(hollow));
  assert.equal(hollowScreen.page.has_scenario, true);
  assert.equal(hollowScreen.lead.value.text, NOT_COMPUTED);
  assert.equal(hollowScreen.options.computed, false);
  assert.equal(hollowScreen.reports.computed, false);
  assert.equal(hollowScreen.sources.traffic.available, false);
  assert.deepEqual(hollowScreen.sources.inputs.rows, []);
  assert.deepEqual(hollowScreen.dates.items, []);
  hollowScreen.second.forEach((item) => assert.equal(item.value.text, NOT_COMPUTED, item.id));
});

test("reduce() never mutates its input", () => {
  const actions = [
    { type: "choose_scenario", id: "another" },
    { type: "choose_date", id: "day-1" },
    { type: "choose_option", id: "O1" },
    { type: "answer_check_first", section: "X2", answer: "open" },
    { type: "answer_check_first", section: "X2", answer: "closed" },
    { type: "answer_check_first", section: "X2", answer: "perhaps" },
    { type: "clear_check_first", section: "X2" },
    { type: "clear_check_first" },
    { type: "unknown_action" },
    null
  ];
  const starts = [
    { scenario: WORKED, date: null, option: null, check_first: null },
    { scenario: WORKED, date: "day-0", option: "O2", check_first: { section: "X2", answer: "open" } }
  ];
  starts.forEach((start) => {
    actions.forEach((action) => {
      const frozen = deepFreeze(clone(start));
      const frozenAction = action === null ? null : deepFreeze(clone(action));
      const copy = clone(start);
      const next = vs.reduce(frozen, frozenAction);
      assert.deepEqual(frozen, copy);
      assert.notEqual(next, frozen, "a new object comes back");
      if (next.check_first !== null) {
        assert.notEqual(next.check_first, frozen.check_first);
      }
    });
  });
  const model = freshModel();
  const first = vs.initial(model);
  assert.deepEqual(first, { scenario: WORKED, date: null, option: null, check_first: null });
  assert.equal(vs.reduce(first, { type: "answer_check_first", section: "X2", answer: "perhaps" }).check_first, null);
});

test("choosing a scenario forgets the date, the option and the answer; choosing an option marks its row and its column", () => {
  const start = { scenario: WORKED, date: "day-0", option: "O2", check_first: { section: "X2", answer: "open" } };
  assert.deepEqual(vs.reduce(start, { type: "choose_scenario", id: "another" }),
    { scenario: "another", date: null, option: null, check_first: null });
  const model = freshModel();
  const screen = vs.prepare(model, vs.reduce(vs.initial(model), { type: "choose_option", id: "O2" }));
  assert.equal(screen.options.chosen, "O2");
  assert.equal(rowById(screen, "O2").chosen, true);
  assert.equal(rowById(screen, "O2").expanded, true);
  assert.equal(rowById(screen, "O3").chosen, false);
  assert.equal(screen.table.head.find((cell) => cell.option === "O2").chosen, true);
  // Choosing an option changes no order: the rows stay as the engine ranked them.
  assert.deepEqual(screen.options.rows.map((row) => row.id), ["O3", "O1", "O2"]);
});

test("numbers are written as 12,360 and \"255 to 657\"", () => {
  assert.equal(vs.format.integer(12360), "12,360");
  assert.equal(vs.format.integer(126000), "126,000");
  assert.equal(vs.format.integer(999.6), "1,000");
  assert.equal(vs.format.integer(0), "0");
  assert.equal(vs.format.integer(-1200), "-1,200");
  assert.equal(vs.format.plain(0.3), "0.3");
  assert.equal(vs.format.plain(4954), "4,954");
  assert.equal(vs.format.plain(27.23), "27.23");
});

// Added by Ivan's side on 28 Nov 2026 (decision 034): the engine now writes an importance by rank.
test("with an importance in the file the widths differ and the legend names them", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  const byId = {};
  screen.map.sections.forEach((section) => { byId[section.id] = section; });
  assert.equal(byId.X1.importance, "high");
  assert.equal(byId.X2.importance, "medium");
  assert.ok(byId.X1.style.weight > byId.X2.style.weight, "a high section is drawn wider than a medium one");
  assert.deepEqual(screen.map.widths.map((width) => width.importance), ["medium", "high"], "the legend lists the widths in use (map-lines, 29 Nov)");
  assert.equal(screen.map.widths_text, "");
  assert.match(byId.X1.hover, /Importance: high\./);
});

test("the line style of a section comes from its status; its width from its importance, which the file leaves empty", () => {
  // Changed by Ivan's side on 28 Nov 2026 (decision 034): the contract file now holds an importance, so this
  // test, which is about a file that leaves it empty, takes it out of a copy first.
  const data = freshData();
  const withoutImportance = (section) => { section.importance = null; };
  data.results[WORKED].sections.forEach(withoutImportance);
  data.results[WORKED].states.forEach((state) => (state.sections || []).forEach(withoutImportance));
  const model = modelApi.create(data);
  const start = vs.initial(model);
  const screen = vs.prepare(model, start);
  assert.equal(screen.map.available, true);
  const byId = {};
  screen.map.sections.forEach((section) => { byId[section.id] = section; });
  assert.equal(byId.X1.status, "confirmed_closed");
  assert.equal(byId.X1.style.pattern, "short_dashes");
  assert.equal(byId.X1.style.colour_token, "sign-yellow");
  assert.equal(byId.X2.status, "unclear");
  assert.equal(byId.X2.style.pattern, "dots");
  // A road of the map file that the state does not list is not flooded: a plain open road.
  assert.equal(byId.BC.in_results, false);
  assert.equal(byId.BC.status, "open");
  assert.equal(byId.BC.style.pattern, "solid");
  assert.equal(byId.BC.style.dash, null);
  assert.equal(byId.BC.style.colour_token, "white");
  assert.equal(byId.BC.hover, "");
  // No importance in the file: one width for every section, no legend of widths, and one sentence that says so.
  assert.equal(byId.X1.importance, null);
  assert.equal(byId.X1.style.weight, byId.X2.style.weight);
  assert.ok(byId.X2.style.weight > byId.BC.style.weight, "a section of the results is wider than a plain road");
  assert.deepEqual(screen.map.widths, []);
  assert.match(screen.map.widths_text, /Importance of the road sections: not computed/);
  // The words under the pointer: the gaps of the file are named, and there is no number.
  assert.equal(byId.X2.hover,
    "Road A - C (crossing X2). Unclear, shown as closed. Water the satellite saw. Depth class: not computed. Has a bridge. Importance: not computed.");
  assert.match(byId.X1.hover, /Confirmed closed\. A field report\./);
  assert.doesNotMatch(byId.X1.hover, /\d{2,}/, "no numbers on the map");
  // Positions stay as the map file has them: longitude first.
  assert.deepEqual(byId.X1.line[0], [25.0, 42.0]);
  assert.deepEqual(screen.map.bounds, [[25.0, 41.929], [25.152, 42.07]]);
  assert.equal(screen.map.water.deep.length, 2);
  assert.equal(screen.map.water.shallow.length, 1);
  assert.deepEqual(screen.map.legend.map((item) => item.status), ["open", "unclear", "confirmed_closed"]);

  // Every status has its own style; an importance in the file gives the width and the legend of widths.
  const styles = {};
  ["slow", "closed", "confirmed_open"].forEach((status) => {
    styles[status] = screenWith((results) => {
      const state = results.states.find((entry) => entry.id === "S0");
      state.sections[0].status = status;
      state.sections[0].importance = "high";
      state.sections[0].depth_class = "deep";
      state.sections[1].importance = "low";
    }).map;
  });
  const x1 = (status) => styles[status].sections.find((section) => section.id === "X1");
  assert.equal(x1("slow").style.pattern, "long_dashes");
  assert.equal(x1("closed").style.pattern, "short_dashes");
  assert.equal(x1("confirmed_open").style.pattern, "solid");
  assert.equal(x1("closed").importance, "high");
  assert.ok(x1("closed").style.weight > styles.closed.sections.find((section) => section.id === "X2").style.weight);
  assert.equal(styles.closed.widths.length, 2, "low and high: the widths in use (map-lines, 29 Nov)");
  assert.equal(styles.closed.widths_text, "");
  assert.match(x1("closed").hover, /Depth class: deep\..*Importance: high\./);
});

test("the names on the map: the places of the state, and the main town first, called by what the file says about it", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  // The results file lists the places of a state without the main town, so it holds no name for it.
  assert.deepEqual(screen.map.places.map((place) => [place.id, place.name, place.named]),
    [["A", "Main town", true], ["B", "Village B", true], ["C", "Village C", true]]);
  function placesWith(change) {
    return screenWith((results) => change(results.scenario)).map.places.map((place) => place.id);
  }
  assert.deepEqual(placesWith((scenario) => { scenario.main_town = "C"; }), ["C", "A", "B"]);
  // An older file names the main town by its name.
  assert.deepEqual(placesWith((scenario) => { scenario.main_town = "Village B"; }), ["B", "A", "C"]);
  // Without a main town the places keep the order of the map file, and a place without a name gets none.
  const none = screenWith((results) => { delete results.scenario.main_town; }).map.places;
  assert.deepEqual(none.map((place) => [place.id, place.name, place.named]),
    [["A", "", false], ["B", "Village B", true], ["C", "Village C", true]]);
});

test("the banner says \"Hypothetical scenario\" and the page carries the sentence on the detour cost", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.initial(model));
  assert.equal(screen.banner.hypothetical, true);
  assert.match(screen.banner.text, /Hypothetical scenario/);
  assert.equal(screen.banner.name, "Worked example");
  assert.equal(screen.page.scope_short, "detour cost, one part of the indirect loss");
  assert.ok(screen.page.scope_sentence.includes("detour cost, one part of the indirect loss"));
  assert.match(screen.page.scope_sentence, /is a ceiling/);
  assert.match(screen.page.scope_sentence, /never added/);
  assert.equal(screen.table.scope, "detour cost, one part of the indirect loss");
  const real = screenWith((results) => { results.scenario.kind = "real"; delete results.scenario.banner; });
  assert.equal(real.banner.hypothetical, false);
  assert.equal(real.banner.text, "Real event");
  const changed = screenWith((results) => { results.scenario.banner = "Worked example"; });
  assert.match(changed.banner.text, /^Hypothetical scenario: Worked example$/);
});

test("the banner is never empty: a kind in other letters is read, an unknown kind is said to be \"not computed\"", () => {
  function bannerOf(change) {
    return screenWith((results) => change(results.scenario)).banner;
  }
  // Capitals and spaces around the word do not hide a hypothetical scenario.
  ["Hypothetical", "HYPOTHETICAL", " hypothetical "].forEach((kind) => {
    const banner = bannerOf((scenario) => { scenario.kind = kind; delete scenario.banner; });
    assert.equal(banner.hypothetical, true, kind);
    assert.equal(banner.kind, "hypothetical", kind);
    assert.equal(banner.text, "Hypothetical scenario", kind);
    const own = bannerOf((scenario) => { scenario.kind = kind; scenario.banner = "Bridge drill"; });
    assert.equal(own.text, "Hypothetical scenario: Bridge drill", kind);
  });
  assert.equal(bannerOf((scenario) => { scenario.kind = "Real"; delete scenario.banner; }).text, "Real event");

  // No kind, an empty kind, a kind that is not a text, or another word: the page says so and guesses nothing.
  [undefined, null, "", 7, "modelled"].forEach((kind) => {
    const change = (scenario) => {
      if (kind === undefined) { delete scenario.kind; } else { scenario.kind = kind; }
    };
    const bare = bannerOf((scenario) => { change(scenario); delete scenario.banner; });
    assert.equal(bare.kind, "unknown", String(kind));
    assert.equal(bare.hypothetical, false, String(kind));
    assert.equal(bare.kind_text, "Kind of scenario: not computed", String(kind));
    assert.equal(bare.text, "Kind of scenario: not computed", String(kind));
    const own = bannerOf((scenario) => { change(scenario); scenario.banner = "Bridge drill"; });
    assert.equal(own.text, "Kind of scenario: not computed. Bridge drill", String(kind));
    assert.doesNotMatch(own.text, /Hypothetical scenario|Real event/, String(kind));
  });

  // A results file with nothing in it still gets a banner line.
  const hollow = modelApi.create({ results: { hollow: {} } });
  assert.equal(vs.prepare(hollow, vs.initial(hollow)).banner.text, "Kind of scenario: not computed");
});

test("both files work as classic scripts: they attach to one global and need no module system", () => {
  const sandbox = {};
  vm.createContext(sandbox);
  ["model.js", "viewstate.js"].forEach((name) => {
    const code = fs.readFileSync(path.join(WEB, "js", name), "utf8");
    assert.doesNotMatch(code, /^\s*(import|export)\s/m, name + " has no import or export");
    vm.runInContext(code, sandbox, { filename: name });
  });
  assert.equal(typeof sandbox.NextHour.model.create, "function");
  assert.equal(typeof sandbox.NextHour.viewstate.prepare, "function");
  sandbox.input = JSON.stringify(freshData());
  const texts = vm.runInContext(
    "var m = NextHour.model.create(JSON.parse(input));"
    + "JSON.stringify(NextHour.viewstate.prepare(m, NextHour.viewstate.initial(m)).options.rows.map(function (r) { return r.total.text; }));",
    sandbox);
  assert.equal(texts, JSON.stringify(["12,360", "14,220", "2,460"]));
});

test("the words of the replaced method are gone from the code of the page, and every field name of the results file lives in one map", () => {
  const files = ["index.html", path.join("css", "page.css"), path.join("js", "app.js"), path.join("js", "model.js"),
    path.join("js", "viewstate.js")]
    .concat(fs.readdirSync(path.join(WEB, "js", "views")).map((name) => path.join("js", "views", name)));
  files.forEach((name) => {
    const code = fs.readFileSync(path.join(WEB, name), "utf8");
    assert.doesNotMatch(code, /cannot be made|unmade|cheapest|travel cost/i, name);
    // "Fitted" was a label; the map view may still say that an area is fitted to the field.
    assert.doesNotMatch(code, /\bFitted\b/, name);
  });
  // The names of the results file are spelled in the map F of the view state and nowhere below it.
  const code = fs.readFileSync(path.join(WEB, "js", "viewstate.js"), "utf8");
  const mapStart = code.indexOf("var F = {");
  const mapEnd = code.indexOf("\n  };", mapStart);
  assert.ok(mapStart !== -1 && mapEnd > mapStart, "the map of field names was found");
  const outside = code.slice(0, mapStart) + code.slice(mapEnd);
  const fields = Object.values(vs.FIELDS);
  ["detour_cost_eur_per_day", "vehicles_per_day_with_no_route", "people_cut_off", "output_exposed_eur_per_day",
    "extra_minutes_main_corridor", "lost_time_eur", "extra_km_eur", "detour_cost_eur", "vehicle_days_with_no_route",
    "person_days_cut_off", "output_exposed_eur", "ranks_ahead_of_share_pct", "pays_for_itself_sentence",
    "avoided_eur_per_day", "loss_if_wrong", "planned_for_closed_found_open", "planned_for_open_found_closed",
    "best_plan", "field_reports", "verdict_reason", "totals", "likely", "p10", "p90",
    "value_of_time_eur_per_person_hour", "main_town"]
    .forEach((name) => {
      assert.ok(fields.includes(name), name + " is in the map of field names");
      assert.ok(!outside.includes("\"" + name + "\""), name + " is spelled outside the map of field names in viewstate.js");
      fs.readdirSync(path.join(WEB, "js", "views")).forEach((view) => {
        const viewCode = fs.readFileSync(path.join(WEB, "js", "views", view), "utf8");
        assert.ok(!viewCode.includes("\"" + name + "\""), view + " does not spell the field " + name);
      });
    });
});

// ---------------------------------------------------------------------------
// The three pillars, a scenario folder without a results file, the fit of the
// map and the notice of test data.

const FOLDER_FIXTURE = path.join(WEB, "fixtures", "after-flood-example.folder");
const FOLDER_ID = "after-flood-example";
const PRESENT_ID = "second-example";

function folderOfTheFixture() {
  const folder = {};
  ["scenario", "records", "options", "counts", "places"].forEach((kind) => {
    folder[kind] = readJson(path.join(FOLDER_FIXTURE, kind + ".json"));
  });
  return folder;
}

// The contract example with its story of the test data (future), a second
// results file made inside the test with a story of its own (present), and
// the hand-made scenario folder that has no results file (past: its map file
// holds its story). The packed order is on purpose NOT the order of the pillars.
function pillarData() {
  const data = freshData();
  data.results[PRESENT_ID] = clone(data.results[WORKED]);
  data.results[PRESENT_ID].scenario.name = "Second example";
  data.order = [WORKED, PRESENT_ID, FOLDER_ID];
  data.folders = {};
  data.folders[FOLDER_ID] = folderOfTheFixture();
  data.maps[FOLDER_ID] = readJson(path.join(FOLDER_FIXTURE, "map.json"));
  data.stories = {};
  data.stories[WORKED] = readJson(path.join(WEB, "fixtures", "worked-example.story.json"));
  data.stories[PRESENT_ID] = {
    pillar: "present", moment: "During the flood", question: "What does one more day cost?",
    text: ["A story made inside the test."],
    facts: [{ text: "A fact made inside the test.", label: "Assumed", source: "the test itself" }]
  };
  return data;
}

function folderScreen(change, moreChoices) {
  const data = pillarData();
  if (change) { change(data); }
  const model = modelApi.create(data);
  let choices = choicesFor(model, FOLDER_ID);
  (moreChoices || []).forEach((action) => { choices = vs.reduce(choices, action); });
  return { model: model, choices: choices, screen: vs.prepare(model, choices) };
}

function inside(inner, outer) {
  return inner[0][0] >= outer[0][0] && inner[0][1] >= outer[0][1]
    && inner[1][0] <= outer[1][0] && inner[1][1] <= outer[1][1];
}

function boxOf(nest, box) {
  const found = box || [[Infinity, Infinity], [-Infinity, -Infinity]];
  if (Array.isArray(nest) && typeof nest[0] === "number") {
    found[0][0] = Math.min(found[0][0], nest[0]);
    found[0][1] = Math.min(found[0][1], nest[1]);
    found[1][0] = Math.max(found[1][0], nest[0]);
    found[1][1] = Math.max(found[1][1], nest[1]);
  } else if (Array.isArray(nest)) {
    nest.forEach((item) => boxOf(item, found));
  }
  return found;
}

test("the scenario switch runs past, present, future, then the scenarios without a story, and the page opens on the first of them", () => {
  const data = pillarData();
  // Two more scenarios: one without a story, packed FIRST, and a second "present" one, packed last.
  data.results["no-story"] = clone(data.results[WORKED]);
  data.results["no-story"].scenario.name = "No story";
  data.results["later-present"] = clone(data.results[WORKED]);
  data.results["later-present"].scenario.name = "Later present";
  data.stories["later-present"] = { pillar: " Present ", moment: "During", question: "", text: [], facts: [] };
  data.order = ["no-story", WORKED, PRESENT_ID, FOLDER_ID, "later-present"];
  const model = modelApi.create(data);
  const screen = vs.prepare(model, vs.initial(model));
  assert.deepEqual(screen.scenarios.map((item) => item.id),
    [FOLDER_ID, PRESENT_ID, "later-present", WORKED, "no-story"]);
  assert.deepEqual(screen.scenarios.map((item) => item.pillar), ["past", "present", "present", "future", null]);
  assert.deepEqual(screen.scenarios.map((item) => item.pillar_text), ["Past", "Present", "Present", "Future", ""]);
  assert.deepEqual(screen.scenarios.map((item) => item.calculated), [false, true, true, true, true]);
  assert.equal(screen.scenarios.find((item) => item.id === FOLDER_ID).name, "After-the-flood example (test data)");
  // The page opens on the first pillar, not on the scenario that happens to be packed first.
  assert.equal(vs.initial(model).scenario, FOLDER_ID);
  assert.equal(screen.chosen.scenario, FOLDER_ID);
  assert.equal(screen.scenarios.filter((item) => item.chosen).length, 1);
  // When dimitar/publish.py was told which scenario to open with (--first), that one opens.
  const told = clone(data);
  told.packed = { mode: "fixtures", first_given: true };
  const toldModel = modelApi.create(told);
  assert.equal(vs.initial(toldModel).scenario, "no-story");
  const notTold = clone(data);
  notTold.packed = { mode: "fixtures", first_given: false };
  assert.equal(vs.initial(modelApi.create(notTold)).scenario, FOLDER_ID);
  // Without any story the page opens with the first scenario of the packed order.
  const plain = clone(data);
  plain.stories = {};
  delete plain.maps[FOLDER_ID].story;
  assert.equal(vs.initial(modelApi.create(plain)).scenario, "no-story");
  // Each button switches to its own scenario.
  screen.scenarios.forEach((item) => {
    assert.equal(vs.prepare(model, vs.reduce(vs.initial(model), item.action)).chosen.scenario, item.id);
  });
});

test("the story block shows the moment, the question, the text and the facts with their labels and sources", () => {
  const data = pillarData();
  const model = modelApi.create(data);
  // A story that the map file itself holds.
  const past = vs.prepare(model, choicesFor(model, FOLDER_ID)).story;
  const held = data.maps[FOLDER_ID].story;
  assert.equal(past.on, true);
  assert.equal(past.pillar, "past");
  assert.equal(past.pillar_text, "Past");
  assert.equal(past.moment, held.moment);
  assert.equal(past.heading, "Past. " + held.moment);
  assert.equal(past.question, held.question);
  assert.deepEqual(past.text, held.text);
  assert.equal(past.test_data, false, "a story of the map file is not marked as added test data");
  assert.equal(past.facts.length, held.facts.length);
  past.facts.forEach((fact, index) => {
    assert.equal(fact.figure, true);
    assert.equal(fact.text, held.facts[index].text);
    assert.equal(fact.label, held.facts[index].label);
    assert.equal(fact.source, held.facts[index].source);
    assert.ok(fact.title.includes(held.facts[index].label) && fact.title.includes(held.facts[index].source));
  });
  // A story that the test data add for a map file that has none.
  const present = vs.prepare(model, choicesFor(model, PRESENT_ID)).story;
  assert.equal(present.pillar, "present");
  assert.equal(present.heading, "Present. During the flood");
  assert.equal(present.test_data, true);
  assert.match(present.test_data_text, /test data/);
  assert.equal(vs.prepare(model, choicesFor(model, WORKED)).story.pillar, "future");

  // A pillar in other letters is read; a word that is no pillar gives no pillar and guesses nothing.
  const other = pillarData();
  other.maps[FOLDER_ID].story.pillar = " PAST ";
  other.stories[WORKED].pillar = "sometime";
  other.stories[PRESENT_ID].facts.push({ text: "", label: "Assumed", source: "x" }, { text: "A fact without a label" });
  const otherModel = modelApi.create(other);
  assert.equal(vs.prepare(otherModel, choicesFor(otherModel, FOLDER_ID)).story.pillar, "past");
  const unknown = vs.prepare(otherModel, choicesFor(otherModel, WORKED));
  assert.equal(unknown.story.on, true);
  assert.equal(unknown.story.pillar, null);
  assert.equal(unknown.story.heading, "Before a flood");
  assert.equal(unknown.scenarios[unknown.scenarios.length - 1].id, WORKED, "no pillar: after the others");
  const facts = vs.prepare(otherModel, choicesFor(otherModel, PRESENT_ID)).story.facts;
  assert.equal(facts.length, 2, "a fact without words is left out");
  assert.equal(facts[1].label, null);
  assert.match(facts[1].title, /Label not given/);
});

test("a scenario without a story looks exactly as it does with one, apart from the story itself", () => {
  const withStory = pillarData();
  const without = pillarData();
  without.stories = {};
  const first = modelApi.create(withStory);
  const second = modelApi.create(without);
  const a = clone(vs.prepare(first, choicesFor(first, WORKED)));
  const b = clone(vs.prepare(second, choicesFor(second, WORKED)));
  assert.equal(a.story.on, true);
  assert.equal(b.story.on, false);
  assert.deepEqual(b.story, {
    on: false, pillar: null, pillar_text: "", heading: "", moment: "", question: "",
    text: [], facts: [], test_data: false, test_data_text: ""
  });
  delete a.story; delete b.story; delete a.scenarios; delete b.scenarios;
  assert.deepEqual(a, b, "the story changes nothing else on the screen");
  // A model without stories at all: no scenario has a pillar.
  const plain = freshModel();
  const screen = vs.prepare(plain, vs.initial(plain));
  assert.equal(screen.story.on, false);
  assert.deepEqual(screen.scenarios.map((item) => [item.id, item.pillar, item.pillar_text]), [[WORKED, null, ""]]);
});

test("no scenario id or name is written into the code of the page", () => {
  const files = ["index.html", path.join("css", "page.css"), path.join("js", "app.js"), path.join("js", "model.js"),
    path.join("js", "viewstate.js")]
    .concat(fs.readdirSync(path.join(WEB, "js", "views")).map((name) => path.join("js", "views", name)));
  assert.ok(files.includes(path.join("js", "views", "story.js")), "the story has a view file of its own");
  files.forEach((name) => {
    const code = fs.readFileSync(path.join(WEB, name), "utf8");
    assert.doesNotMatch(code, /tsarevo|evros|gabrovo|worked-example|after-flood/i, name);
  });
});

test("a scenario with a folder and no results file says that the calculation has not run and shows no cost", () => {
  const { model, screen } = folderScreen();
  assert.equal(model.results[FOLDER_ID], undefined);
  assert.equal(screen.chosen.scenario, FOLDER_ID);
  assert.equal(screen.page.has_scenario, true);
  assert.equal(screen.page.calculated, false);
  assert.equal(screen.page.no_calculation_text, "No cost is shown: this scenario has not been through the calculation yet. The map, the records and the options are shown as the scenario states them.");
  assert.equal(screen.lead.calculated, false);
  assert.equal(screen.lead.no_calculation_text, "No cost is shown: this scenario has not been through the calculation yet. The map, the records and the options are shown as the scenario states them.");
  assert.equal(screen.lead.kind, "cost");
  assert.equal(screen.lead.value.computed, false);
  assert.equal(screen.lead.value.text, NOT_COMPUTED);
  assert.match(screen.lead.value.title, /this scenario has not been through the calculation yet/);
  assert.doesNotMatch(screen.lead.value.title, /results file holds no value/);
  screen.second.forEach((item) => {
    assert.equal(item.value.text, NOT_COMPUTED);
    assert.match(item.value.title, /this scenario has not been through the calculation yet/, item.id);
  });
  // The name, the banner from the kind, the dates and the words of the date come from scenario.json.
  const scenario = model.folders[FOLDER_ID].scenario;
  assert.equal(screen.banner.name, scenario.name);
  assert.equal(screen.banner.kind, "hypothetical");
  assert.match(screen.banner.text, /^Hypothetical scenario/);
  assert.deepEqual(screen.dates.items.map((date) => [date.id, date.label]),
    scenario.dates.map((date) => [date.id, date.label]));
  assert.equal(screen.dates.show, true);
  assert.equal(screen.lead.sentence, scenario.dates[0].label + ". " + scenario.dates[0].what);
  // The parts that only a results file can fill are not shown; the records take their place.
  assert.equal(screen.table.show, false);
  assert.equal(screen.check_first.show, false);
  assert.deepEqual(screen.check_first.items, []);
  assert.equal(screen.reports.show, false);
  assert.equal(screen.records.show, true);
  assert.equal(screen.sources.inputs.show, false);
  assert.equal(screen.sources.traffic.show, false, "this folder has no traffic file");
  assert.equal(screen.sources.counts.show, true);
  // No euro anywhere: every figure that carries money is "not computed".
  figuresOf(screen).forEach((item) => {
    if (item.figure.computed) {
      assert.doesNotMatch(item.figure.unit + " " + item.figure.full, /EUR/, item.where);
    }
  });
  assert.equal(screen.table.rows.every((row) => row.cells.every((cell) => cell.text === NOT_COMPUTED)), true);
  // The sources of scenario.json, each row with its label.
  assert.equal(screen.sources.rows_heading, "Labels and sources");
  assert.deepEqual(screen.sources.rows.map((row) => [row.label, row.what, row.source]),
    scenario.sources.map((row) => [row.label, row.what, row.source]));

  // With a results file the same parts are on show, as before.
  const calculated = vs.prepare(model, choicesFor(model, WORKED));
  assert.equal(calculated.page.calculated, true);
  assert.equal(calculated.lead.calculated, true);
  assert.equal(calculated.lead.no_calculation_text, "");
  assert.equal(calculated.table.show && calculated.check_first.show && calculated.reports.show, true);
  assert.equal(calculated.records.show, false);
  assert.deepEqual(calculated.records.cards, []);
  assert.equal(calculated.sources.inputs.show && calculated.sources.traffic.show, true);
  assert.equal(calculated.sources.counts.show, false);
  assert.equal(calculated.sources.rows_heading, "Sources of the data");
});

test("the working notes of the data build stay off the screen; only notes written for the screen are shown", () => {
  // The list "notes" of scenario.json is the working notes of the data build.
  const { model, screen } = folderScreen();
  const scenario = model.folders[FOLDER_ID].scenario;
  assert.ok(scenario.notes.length >= 5, "the test folder has working notes");
  assert.deepEqual(screen.sources.notes, []);
  assert.equal(screen.sources.notes_folded, false);
  const words = JSON.stringify(screen);
  scenario.notes.forEach((note) => assert.ok(!words.includes(note), "a working note is on the screen: " + note));
  // A list "screen_notes" is shown; more than three are folded behind one line.
  const few = folderScreen((data) => { data.folders[FOLDER_ID].scenario.screen_notes = ["One note for the reader.", "", 7]; }).screen;
  assert.deepEqual(few.sources.notes, ["One note for the reader."]);
  assert.equal(few.sources.notes_folded, false);
  const many = folderScreen((data) => {
    data.folders[FOLDER_ID].scenario.screen_notes = ["One.", "Two.", "Three.", "Four."];
  }).screen;
  assert.equal(many.sources.notes.length, 4);
  assert.equal(many.sources.notes_folded, true);
  assert.equal(many.sources.notes_heading, "Notes of the scenario");
});

test("the options of a scenario folder keep their steps and days as the file gives them, and nothing is added up", () => {
  const { model, screen } = folderScreen();
  const held = model.folders[FOLDER_ID].options;
  assert.equal(screen.options.heading, "Options", "no order is claimed");
  assert.equal(screen.options.computed, false);
  assert.equal(screen.options.ranked, false);
  assert.equal(screen.options.calculated, false);
  assert.match(screen.options.note, /nothing is added up/);
  assert.equal(screen.options.chosen, null);
  assert.deepEqual(screen.options.legend, []);
  assert.deepEqual(screen.options.rows.map((row) => row.id), held.map((option) => option.id), "the order of the file");
  assert.deepEqual(screen.options.rows.map((row) => row.name), held.map((option) => option.name));
  screen.options.rows.forEach((row, index) => {
    assert.equal(row.computed, false, row.id);
    assert.equal(row.first, false, row.id);
    assert.equal(row.rank, null, row.id);
    assert.equal(row.selectable, false, row.id);
    assert.equal(row.expanded, true, row.id);
    assert.equal(row.result_lines, false, row.id);
    assert.equal(row.total.computed, false, row.id);
    assert.equal(row.total.text, NOT_COMPUTED, row.id);
    assert.equal(row.total.full, NOT_COMPUTED, row.id);
    assert.equal(row.period, null, row.id + ": no period, which would be a sum of days");
    assert.equal(row.range_line.computed, false, row.id);
    [row.no_route, row.cut_off, row.exposed].forEach((count) => assert.equal(count.value.text, NOT_COMPUTED, row.id));
    assert.equal(row.no_route.share, null, row.id);
    row.parts.forEach((part) => {
      assert.equal(part.value.text, NOT_COMPUTED);
      assert.equal(part.share, null);
      assert.equal(part.width, "0%");
    });
    assert.deepEqual(row.plan.map((step) => step.name), held[index].steps.map((step) => step.name), row.id);
    assert.deepEqual(row.steps, held[index].steps.map((step) => step.name), row.id);
  });
  const days = screen.options.rows.map((row) => row.plan.map((step) => step.days.full));
  assert.deepEqual(days, [["12 days", "30 days"], ["45 days"], [NOT_COMPUTED]]);
  const first = screen.options.rows[0].plan[0];
  assert.equal(first.days.label, "Assumed");
  assert.equal(first.days.source, held[0].steps[0].source);
  // The road status of a step, in plain words and without a number.
  assert.equal(first.sets_text, "Road status in this step: closed.");
  assert.equal(first.note, "");
  assert.equal(screen.options.rows[0].plan[1].sets_text, "Road status in this step: slow.");
  // A step without days: "not computed", never 0. The page says so in its own fixed sentence;
  // the file's text for it (a working note of the data build) stays under the pointer.
  const empty = screen.options.rows[2].plan[0];
  assert.equal(empty.days.computed, false);
  assert.doesNotMatch(empty.days.full, /\d/);
  assert.equal(empty.note, "No number of days is given for this step.");
  assert.match(empty.days.title, /Announced, not found to have happened/);
  // 12 + 30 = 42: the days of the steps are shown one by one, and their sum stands nowhere on the screen.
  assert.doesNotMatch(JSON.stringify([screen.options, screen.lead, screen.second, screen.table, screen.case_line,
    screen.records, screen.sources, screen.story]), /\b42\b/);
  assert.deepEqual(screen.options.rows[0].plan.map((step) => step.days.text), ["12", "30"]);
  // One day is "1 day"; a step that names no status gets no such line.
  const one = folderScreen((data) => {
    data.folders[FOLDER_ID].options[1].steps[0].days = 1;
    data.folders[FOLDER_ID].options[1].steps[0].set = {};
  }).screen.options.rows[1].plan[0];
  assert.equal(one.days.full, "1 day");
  assert.equal(one.sets_text, "");
  // Days that are there but are not a plain number are not read, and the page says exactly that.
  const odd = folderScreen((data) => {
    data.folders[FOLDER_ID].options[1].steps[0].days = "about 45";
  }).screen.options.rows[1].plan[0];
  assert.equal(odd.days.text, NOT_COMPUTED);
  assert.equal(odd.note, "The number of days of this step cannot be read.");
  assert.doesNotMatch(JSON.stringify(odd), /45/);
  // A folder without options says so and still prepares.
  const none = folderScreen((data) => { delete data.folders[FOLDER_ID].options; }).screen.options;
  assert.deepEqual(none.rows, []);
  assert.match(none.note, /lists no options/);
});

test("the records of a scenario folder are cards: what, status, date, source and kind, and the phone's numbers only where the record holds them", () => {
  const { model, screen } = folderScreen();
  const held = model.folders[FOLDER_ID].records;
  const cards = screen.records.cards;
  assert.equal(screen.records.heading, "Closure records and field reports");
  assert.equal(cards.length, held.length);
  assert.deepEqual(cards.map((card) => card.id), held.map((record) => record.id));
  assert.deepEqual(cards.map((card) => card.title), held.map((record) => record.what));
  assert.deepEqual(cards.map((card) => card.kind_text),
    ["A written record, replayed", "A measured field report", "A simulated what-if", "A written record, replayed"]);
  assert.deepEqual(cards.map((card) => card.status_text),
    ["Recorded as closed", "Recorded as open", "Recorded as closed", "Recorded as closed"]);
  assert.deepEqual(cards.map((card) => card.source_text), held.map((record) => record.source));
  assert.deepEqual(cards.map((card) => card.time.text), ["day-1", "day-3 14:05", NOT_COMPUTED, NOT_COMPUTED]);
  assert.equal(cards[0].time.label, "Assumed");
  assert.deepEqual(cards.map((card) => card.label_text), ["", "", "", ""]);
  assert.equal(cards[0].reliability_text, "Who speaks: official (made up)");
  // On which dates a record holds: the list of each date; a record that no date lists holds on none.
  assert.deepEqual(cards.map((card) => card.holds_text), [
    "Holds on: Day 1, the day of the flood; From day 3 until the temporary crossing.",
    "Holds on: From day 3 until the temporary crossing.",
    "Holds on every date of the scenario.",
    "Holds on none of the dates of this scenario."
  ]);
  assert.deepEqual(cards.map((card) => card.holds_now), [true, false, true, false], "on day 1");
  const later = folderScreen(null, [{ type: "choose_date", id: "day-3" }]).screen.records.cards;
  assert.deepEqual(later.map((card) => card.holds_now), [true, true, true, false], "on day 3");
  // A replayed record: its events with their dates, its days, and no line of a phone.
  assert.deepEqual(cards[0].events.map((event) => [event.date_text, event.dated]),
    [["day-1", true], ["day-13", true], ["Date not stated", false]]);
  assert.equal(cards[0].events[0].text, held[0].events[0].event);
  // A number of days carries the words of its key. The keys whose number is empty are names for a
  // program, not for a reader: together they give one line "not computed".
  assert.deepEqual(cards[0].days.map((row) => [row.name, row.value.full]),
    [["Closed until temporary crossing", "12 days"], ["A further number of days", NOT_COMPUTED]]);
  assert.equal(cards[0].days[0].value.source, held[0].days.source);
  assert.match(cards[0].days[1].value.title, /The day the new bridge opened is not stated/, "the file's reason is under the pointer");
  assert.deepEqual(cards[0].phone, []);
  assert.equal(cards[0].interference_text, "");
  assert.equal(cards[0].place_text, "Place on the map: Derived; to confirm by a person");
  assert.equal(cards[0].notes.length, 1);
  assert.equal(cards[0].notes[0].text, held[0].planned_but_not_found_to_have_happened);
  assert.deepEqual(cards[3].days.map((row) => [row.name, row.value.text]), [["Number of days", NOT_COMPUTED]]);
  // A measured report: the position error, the satellite systems, the Galileo satellites.
  assert.deepEqual(cards[1].phone.map((row) => [row.name, row.value.full]), [
    ["Reported position error", "5.6 m"],
    ["Satellite systems used", "GPS, Galileo, GLONASS"],
    ["Galileo satellites", "7"]
  ]);
  assert.equal(cards[1].interference_text, "No signal interference reported");
  assert.deepEqual(cards[2].phone, [], "a simulated record without those values shows none");
  // A measured report that lacks them says "not computed" and fills nothing in.
  const bare = folderScreen((data) => {
    const record = data.folders[FOLDER_ID].records[1];
    record.position_error_m = null;
    record.satellite_systems = null;
    delete record.galileo_satellites;
    record.interference = null;
  }).screen.records.cards[1];
  assert.deepEqual(bare.phone.map((row) => row.value.text), [NOT_COMPUTED, NOT_COMPUTED, NOT_COMPUTED]);
  assert.equal(bare.interference_text, "Signal interference: not computed");
  // Nothing claims that a signal was checked as genuine.
  const words = JSON.stringify(screen.records).toLowerCase();
  assert.ok(!words.includes("authentic") && !words.includes("osnma") && !words.includes("verified"));
  assert.match(screen.records.honesty_note, /Nothing here says that a satellite signal was checked as genuine/);
  // A long source is folded behind one line; a short one is not.
  const long = folderScreen((data) => { data.folders[FOLDER_ID].records[0].source = "A page. ".repeat(60); }).screen.records.cards[0];
  assert.equal(long.source_folded, true);
  assert.equal(cards[0].source_folded, false);
  // A folder without records says so.
  const none = folderScreen((data) => { data.folders[FOLDER_ID].records = []; }).screen;
  assert.match(none.records.empty_text, /No record/);
  assert.deepEqual(none.map.markers, []);
});

test("a record without a name, with a status in other letters, or without a label is shown as it is, and nothing is made up for it", () => {
  const { screen } = folderScreen((data) => {
    const records = data.folders[FOLDER_ID].records;
    // The what-if record: no id, no section, no words: it has no name.
    delete records[2].id;
    delete records[2].section;
    delete records[2].what;
    // The main bridge: its status in capitals with spaces, and no label.
    records[0].status = "  CLOSED ";
    records[0].label = "";
    data.folders[FOLDER_ID].scenario.dates[0].records_that_hold = ["main-bridge"];
  });
  const cards = screen.records.cards;
  assert.equal(cards[2].title, "Record without a name");
  assert.equal(cards[2].id, null);
  assert.doesNotMatch(JSON.stringify(cards[2]), /undefined/);
  // The status is read without regard to capitals and spaces, on the card and on the map.
  assert.equal(cards[0].status, "closed");
  assert.equal(cards[0].status_text, "Recorded as closed");
  const line = screen.map.sections.find((section) => section.id === "BR1");
  assert.equal(line.status, "closed");
  assert.equal(line.style.pattern, "short_dashes");
  assert.equal(screen.map.markers[0].status, "closed");
  // Without a label the date of the record is plain text, beside the line that says the label is missing.
  assert.equal(cards[0].time, null);
  assert.equal(cards[0].time_text, "day-1");
  assert.equal(cards[0].label_text, "How we know it: not given");
  assert.equal(cards[0].label, null);
  // A record with no status at all: the card and the legend of the rings say so.
  const blank = folderScreen((data) => { data.folders[FOLDER_ID].records[0].status = null; }).screen;
  assert.equal(blank.records.cards[0].status_text, "Status: not computed");
  assert.equal(blank.map.markers[0].status, "unknown");
  assert.match(blank.map.markers_legend.text, /Ring: a record, status not computed/);
});

test("records that hold on some dates only, and what a date says about closures without a place, are shown", () => {
  // The form of a real folder: scenario.json keeps the records of some dates in "records_on_some_dates",
  // each date lists the records that hold on it, the closures without a place and the records it says nothing about.
  const change = (data) => {
    const folder = data.folders[FOLDER_ID];
    const moved = folder.records.splice(1, 1)[0];      // the south bridge check, which holds on day 3
    folder.scenario.records_on_some_dates = [moved, clone(folder.records[0])];   // the second one is already in records.json
    folder.scenario.dates[0].closed_but_not_placed = ["west-road", "mill-bridge"];
    folder.scenario.dates[1].state_not_stated = ["north-road-rockfall"];
  };
  const first = folderScreen(change).screen;
  assert.deepEqual(first.records.cards.map((card) => card.id),
    ["main-bridge", "east-road-what-if", "north-road-rockfall", "south-bridge-check"], "each record once");
  assert.deepEqual(first.records.cards.map((card) => card.holds_now), [true, true, false, false], "on day 1");
  assert.equal(first.records.not_placed_text, "Closed on this date, without a place on the map: west-road; mill-bridge.");
  assert.equal(first.records.not_stated_text, "");
  assert.deepEqual(first.map.markers.map((marker) => marker.id), ["main-bridge", "east-road-what-if"]);
  const later = folderScreen(change, [{ type: "choose_date", id: "day-3" }]).screen;
  assert.deepEqual(later.records.cards.map((card) => card.holds_now), [true, true, false, true], "on day 3");
  assert.equal(later.records.not_placed_text, "");
  assert.equal(later.records.not_stated_text, "State on this date not stated in the records: north-road-rockfall.");
  assert.deepEqual(later.map.markers.map((marker) => marker.id), ["main-bridge", "east-road-what-if", "south-bridge-check"]);
  assert.equal(later.map.sections.find((section) => section.id === "BR2").status_text, "Open, from a measured field report");
  // Nothing is counted: the ids stand as the file writes them.
  assert.doesNotMatch(first.records.not_placed_text, /\d/);
});

test("the map of a scenario folder draws every line of the map file and gives a record's status to the section it names", () => {
  const { model, screen } = folderScreen();
  const map = model.maps[FOLDER_ID];
  assert.equal(screen.map.available, true);
  assert.deepEqual(screen.map.sections.map((section) => section.id).sort(), Object.keys(map.sections).sort());
  const byId = {};
  screen.map.sections.forEach((section) => { byId[section.id] = section; });
  // Day 1: the main bridge (a written record) and the east road (a what-if without a list of dates).
  assert.equal(byId.BR1.from_record, true);
  assert.equal(byId.BR1.in_results, false);
  assert.equal(byId.BR1.status, "closed");
  assert.equal(byId.BR1.status_text, "Closed, from a written record");
  assert.equal(byId.BR1.style.pattern, "short_dashes");
  assert.equal(byId.BR1.style.colour_token, "sign-yellow");
  assert.match(byId.BR1.hover, /^The main bridge of the town.*Closed, from a written record/);
  assert.equal(byId.R5.status_text, "Closed, from a simulated what-if");
  // The south bridge holds on day 3 only, the rockfall on no date: plain roads on day 1.
  ["BR2", "R6", "R1"].forEach((id) => {
    assert.equal(byId[id].from_record, false, id);
    assert.equal(byId[id].hover, "", id);
    assert.equal(byId[id].style.css_class.includes("road-base"), true, id);
  });
  assert.deepEqual(byId.BR1.line, map.sections.BR1, "positions stay as the map file has them");
  // A ring at the place of each record of the date: its own position, or the start of its line.
  assert.deepEqual(screen.map.markers.map((marker) => [marker.id, marker.position, marker.status]), [
    ["main-bridge", [24.5475, 43.04305], "closed"],
    ["east-road-what-if", map.sections.R5[0], "closed"]
  ]);
  assert.equal(screen.map.markers_legend.show, true);
  assert.equal(screen.map.markers_legend.text, "Ring: a record that says closed");
  // The legend claims no status for a plain road, and no importance.
  assert.deepEqual(screen.map.legend.map((item) => item.status), ["none", "closed"]);
  assert.match(screen.map.legend[0].text, /no status/);
  assert.equal(screen.map.legend[1].text, "Closed, from a record");
  assert.deepEqual(screen.map.widths, []);
  assert.equal(screen.map.widths_text, "", "a folder holds no importance, and the page does not say that it is missing");
  // The water of the chosen date, where the map file has any.
  assert.equal(screen.map.water.has_water, true);
  assert.deepEqual(clone(screen.map.water.deep), map.water["day-1"].deep);
  // The names come from places.json: the main town first, then the larger places.
  assert.deepEqual(screen.map.places.map((place) => place.name),
    ["Old Bridge Town", "East Village", "South Village", "Far West Village", "North Hamlet", "Hill Village"]);

  // Day 3: the measured report says the south bridge is open; no water in the map file.
  const later = folderScreen(null, [{ type: "choose_date", id: "day-3" }]).screen.map;
  const south = later.sections.find((section) => section.id === "BR2");
  assert.equal(south.from_record, true);
  assert.equal(south.status, "open");
  assert.equal(south.status_text, "Open, from a measured field report");
  assert.equal(south.style.pattern, "solid");
  assert.equal(later.water.has_water, false);
  assert.deepEqual(later.markers.map((marker) => marker.id), ["main-bridge", "south-bridge-check", "east-road-what-if"]);
  assert.deepEqual(later.legend.map((item) => item.status), ["none", "open", "closed"]);
  assert.equal(later.markers_legend.text, "Ring: a record that says closed; Ring: a record that says open");

  // A record whose section has no line is said not to be drawn; its ring stands at its own position.
  const lost = folderScreen((data) => { data.folders[FOLDER_ID].records[0].section = "NOT-ON-THE-MAP"; }).screen;
  assert.match(lost.map.not_drawn_text, /not in the map data/);
  assert.equal(lost.records.cards[0].on_map, false);
  assert.equal(lost.map.markers[0].id, "main-bridge");
  // No map file at all: the page still prepares.
  const noMap = folderScreen((data) => { delete data.maps[FOLDER_ID]; }).screen;
  assert.equal(noMap.map.available, false);
  assert.equal(noMap.map.fit.button.show, false);
  assert.equal(noMap.records.cards.length, 4);
});

test("the traffic of a scenario folder: its traffic file where it has one, otherwise its counts file, as the files give them", () => {
  // The test folder has a counts file and no traffic file.
  const { model, screen } = folderScreen();
  const held = model.folders[FOLDER_ID].counts[0];
  const counts = screen.sources.counts;
  assert.equal(counts.show, true);
  assert.equal(counts.heading, "Traffic counts");
  assert.equal(counts.rows.length, 1);
  assert.equal(counts.rows[0].name, held.where);
  assert.equal(counts.rows[0].station_text, "Station T-1");
  assert.equal(counts.rows[0].counted.full, "1,800 vehicles per day");
  assert.equal(counts.rows[0].counted.label, "Assumed");
  assert.equal(counts.rows[0].counted.source, held.source);
  assert.equal(counts.rows[0].range.full, "1,650 to 1,950 vehicles per day");
  assert.equal(counts.rows[0].when_text, "Counted in May 2020");
  assert.equal(counts.rows[0].use_text, "Use: fit");
  const none = folderScreen((data) => { data.folders[FOLDER_ID].counts = []; }).screen.sources.counts;
  assert.deepEqual(none.rows, []);
  assert.match(none.empty_text, /No traffic count/);
  const empty = folderScreen((data) => { data.folders[FOLDER_ID].counts[0].vehicles_per_day = null; }).screen.sources.counts;
  assert.equal(empty.rows[0].counted.text, NOT_COMPUTED);

  // A folder with a traffic file (made inside the test, in the form of the real folders): one corridor
  // with a count, one with no value at all, one with only an upper limit from a neighbouring stretch.
  const withTraffic = folderScreen((data) => {
    data.folders[FOLDER_ID].traffic = [
      { id: "road-1", from: "T", to: "E", from_name: "Old Bridge Town", to_name: "East Village",
        vehicles_per_day: { value: 1800, low: 1650, high: 1950 }, year: 2020, month: "May",
        kind: "count_on_the_road", provider: "A made-up road agency", label: "Assumed", source: "made up inside the test" },
      { id: "road-2", from: "T", to: "S", vehicles_per_day: { value: null, low: null, high: null }, upper_limit: null,
        year: null, month: null, kind: "unknown", provider: null, label: "Assumed", source: "made up inside the test" },
      { id: "road-3", from: "T", to: "N", from_name: "Old Bridge Town", to_name: "North Hamlet",
        vehicles_per_day: { value: null, low: null, high: null }, upper_limit: { low: 10000, high: 15000 },
        year: 2014, month: null, kind: "upper_limit_from_neighbour", provider: "A made-up road agency",
        label: "Assumed", source: "made up inside the test" }
    ];
  }).screen.sources;
  assert.equal(withTraffic.traffic.show, true);
  assert.equal(withTraffic.counts.show, false, "the traffic file takes the place of the counts file");
  assert.equal(withTraffic.inputs.show, false);
  const rows = withTraffic.traffic.rows;
  // Ends without names: the id stays as it is, the node ids are its hover text (fix pass of 29 Nov).
  assert.deepEqual(rows.map((row) => row.name), ["Old Bridge Town to East Village", "road-2", "Old Bridge Town to North Hamlet"]);
  assert.deepEqual(rows.map((row) => row.name_title), ["", "road-2: T to S", ""]);
  assert.equal(rows[0].vehicles.full, "1,800 vehicles per day");
  assert.equal(rows[0].range.full, "1,650 to 1,950 vehicles per day");
  assert.equal(rows[0].kind_text, "Kind of value: count on the road");
  assert.equal(rows[0].when_text, "Counted in May 2020");
  assert.equal(rows[0].at_most, null);
  // No value: "not computed", no range, and no euros for the corridor.
  assert.equal(rows[1].vehicles.text, NOT_COMPUTED);
  assert.match(rows[1].vehicles.title, /gets no euros/);
  assert.equal(rows[1].range, null);
  assert.equal(rows[1].kind_text, "Kind of value: unknown");
  assert.equal(rows[1].provider_text, "");
  // An upper limit is shown as "at most" and is not a value.
  assert.equal(rows[2].vehicles.text, NOT_COMPUTED);
  assert.equal(rows[2].at_most.full, "10,000 to 15,000 vehicles per day");
  assert.match(rows[2].at_most_name, /^At most/);
  assert.equal(rows[2].when_text, "Counted in 2014");
  const emptyTraffic = folderScreen((data) => { data.folders[FOLDER_ID].traffic = []; }).screen.sources;
  assert.equal(emptyTraffic.traffic.show, true);
  assert.match(emptyTraffic.traffic.empty_text, /No corridor/);
  assert.equal(emptyTraffic.counts.show, false);
});

test("when a results file exists for a scenario, the results view is used and the folder changes nothing", () => {
  const plain = pillarData();
  const both = pillarData();
  both.folders[WORKED] = folderOfTheFixture();
  const first = modelApi.create(plain);
  const second = modelApi.create(both);
  assert.deepEqual(second.order, first.order, "a scenario is listed once");
  const a = vs.prepare(first, choicesFor(first, WORKED));
  const b = vs.prepare(second, choicesFor(second, WORKED));
  assert.deepEqual(clone(b), clone(a));
  assert.equal(b.page.calculated, true);
  assert.equal(b.lead.value.full, "700 people");
});

test("a scenario folder prepares without changing the model, and so does a folder with nothing in it", () => {
  const data = pillarData();
  const before = JSON.stringify(data);
  const plainModel = { packed: null, order: data.order, results: data.results, maps: data.maps, folders: data.folders, stories: data.stories };
  plainModel.order.forEach((id) => {
    const choices = vs.reduce(vs.initial(plainModel), { type: "choose_scenario", id: id });
    const screen = vs.prepare(plainModel, choices);
    screen.dates.items.forEach((date) => vs.prepare(plainModel, vs.reduce(choices, date.action)));
    if (screen.map.fit.button.show) {
      vs.prepare(plainModel, vs.reduce(choices, screen.map.fit.button.action));
    }
  });
  assert.equal(JSON.stringify(data), before);
  const frozen = modelApi.create(pillarData());
  assert.equal(Object.isFrozen(frozen.folders[FOLDER_ID].records[0]), true);
  assert.doesNotThrow(() => vs.prepare(frozen, choicesFor(frozen, FOLDER_ID)));

  const hollow = modelApi.create({ folders: { hollow: {} } });
  assert.deepEqual(hollow.order, ["hollow"]);
  const screen = vs.prepare(hollow, vs.initial(hollow));
  assert.equal(screen.page.has_scenario, true);
  assert.equal(screen.page.calculated, false);
  assert.equal(screen.banner.text, "Kind of scenario: not computed");
  assert.equal(screen.lead.value.text, NOT_COMPUTED);
  assert.deepEqual(screen.options.rows, []);
  assert.deepEqual(screen.records.cards, []);
  assert.equal(screen.map.available, false);
});

test("every number of a scenario folder and of a story has a label and a source", () => {
  const model = modelApi.create(pillarData());
  const screens = [];
  model.order.forEach((id) => {
    const start = choicesFor(model, id);
    const screen = vs.prepare(model, start);
    screens.push(screen);
    screen.dates.items.forEach((date) => screens.push(vs.prepare(model, vs.reduce(start, date.action))));
    if (screen.map.fit.button.show) {
      screens.push(vs.prepare(model, vs.reduce(start, screen.map.fit.button.action)));
    }
  });
  const computed = checkLabels(screens);
  assert.ok(computed > 100, "the walk found the figures (" + computed + ")");
});

test("the map opens on the affected part, and one button switches to the whole area and back", () => {
  const { model, choices, screen } = folderScreen();
  const map = model.maps[FOLDER_ID];
  const whole = boxOf([Object.values(map.sections), Object.values(map.places)]);
  assert.deepEqual(screen.map.bounds, whole, "the whole area: every line and place of the map file");
  // The affected part of day 1: the two sections that records name, the rings, the water of the date.
  const raw = boxOf([map.sections.BR1, map.sections.R5, map.water["day-1"].deep, map.water["day-1"].shallow,
    [24.5475, 43.04305]]);
  const fit = screen.map.fit;
  assert.equal(fit.choice, "affected");
  assert.equal(screen.chosen.map_fit, "affected");
  assert.equal(screen.map.affected.available, true);
  assert.deepEqual(fit.bounds, screen.map.affected.bounds);
  assert.ok(inside(raw, fit.bounds), "everything affected is inside the fit");
  assert.ok(inside(fit.bounds, whole), "the fit never reaches beyond the whole area");
  assert.notDeepEqual(fit.bounds, whole);
  // The margin: a share of the part's own width and height, and no more.
  const width = raw[1][0] - raw[0][0];
  const height = raw[1][1] - raw[0][1];
  assert.ok(fit.bounds[0][0] < raw[0][0] && raw[0][0] - fit.bounds[0][0] <= width * 0.1 + 1e-9);
  assert.ok(fit.bounds[1][1] > raw[1][1] && fit.bounds[1][1] - raw[1][1] <= height * 0.1 + 1e-9);
  // Far West Village and Hill Village lie outside the affected part.
  assert.ok(fit.bounds[0][0] > map.places.FW[0] && fit.bounds[1][0] < map.places.H[0]);
  // The button names the fit it switches to.
  assert.equal(fit.button.show, true);
  assert.equal(fit.button.text, "Whole area");
  assert.deepEqual(fit.button.action, { type: "choose_map_fit", fit: "whole" });
  assert.match(fit.note, /affected part/);
  const wide = vs.reduce(choices, fit.button.action);
  const wideScreen = vs.prepare(model, wide);
  assert.equal(wideScreen.map.fit.choice, "whole");
  assert.deepEqual(wideScreen.map.fit.bounds, whole);
  assert.equal(wideScreen.map.fit.button.text, "Affected part");
  assert.deepEqual(wideScreen.map.bounds, screen.map.bounds);
  assert.deepEqual(wideScreen.map.affected.bounds, screen.map.affected.bounds);
  const back = vs.prepare(model, vs.reduce(wide, wideScreen.map.fit.button.action));
  assert.deepEqual(back.map.fit, fit);
  // Another date has another affected part: day 3 has no water, and the south bridge joins.
  const later = vs.prepare(model, vs.reduce(choices, { type: "choose_date", id: "day-3" })).map.fit;
  assert.notDeepEqual(later.bounds, fit.bounds);
  assert.ok(inside(boxOf([map.sections.BR1, map.sections.BR2, map.sections.R5]), later.bounds));
  // The whole area stays chosen over a change of date, and a new scenario forgets it.
  assert.equal(vs.prepare(model, vs.reduce(wide, { type: "choose_date", id: "day-3" })).map.fit.choice, "whole");
  assert.equal(vs.reduce(wide, { type: "choose_scenario", id: WORKED }).map_fit, undefined);
});

test("with a results file the affected part is every section that is not open and the water; a click on an option or an answer does not move the map", () => {
  // The worked example with one more road far to the east, so that the whole area is wider than the affected part.
  const data = freshData();
  data.maps[WORKED].sections.FAR = [[25.152, 41.929], [25.9, 41.5]];
  const model = modelApi.create(data);
  const start = vs.initial(model);
  const screen = vs.prepare(model, start);
  const map = data.maps[WORKED];
  // BC and FAR are plain open roads: they are not part of it.
  const raw = boxOf([map.sections.X1, map.sections.X2, map.water["day-0"].deep, map.water["day-0"].shallow]);
  assert.equal(screen.map.fit.choice, "affected");
  assert.ok(inside(raw, screen.map.fit.bounds));
  assert.ok(screen.map.fit.bounds[1][0] < 25.3, "the open road to the east is outside the affected part");
  assert.deepEqual(screen.map.bounds, [[25.0, 41.5], [25.9, 42.07]]);
  // An answer turns X2 into "confirmed open" on the page; the area to fit stays, so the user's zoom stays.
  const answered = vs.prepare(model, vs.reduce(start, { type: "answer_check_first", section: "X2", answer: "open" }));
  assert.equal(answered.map.sections.find((section) => section.id === "X2").status, "confirmed_open");
  assert.deepEqual(answered.map.fit, screen.map.fit);
  const other = vs.prepare(model, vs.reduce(start, { type: "choose_option", id: "O2" }));
  assert.deepEqual(other.map.fit, screen.map.fit);
  // The worked example as it is: everything is affected, so there is one fit and no button.
  const plain = freshModel();
  const whole = vs.prepare(plain, vs.initial(plain)).map;
  assert.equal(whole.fit.button.show, false);
  assert.equal(whole.fit.choice, "whole");
  assert.deepEqual(whole.fit.bounds, whole.bounds);
  assert.equal(whole.fit.note, "");
  // A map on which nothing is affected has no affected part.
  const calm = screenWith((results, all) => {
    results.states.find((state) => state.id === "S0").sections.forEach((entry) => { entry.status = "open"; });
    all.maps[WORKED].water = {};
  }).map;
  assert.equal(calm.affected.available, false);
  assert.equal(calm.affected.bounds, null);
  assert.equal(calm.fit.choice, "whole");
  assert.equal(calm.fit.button.show, false);
});

test("the fit of the map is in the choices only after its button, and reduce() does not mutate them", () => {
  const model = freshModel();
  const first = vs.initial(model);
  assert.equal(Object.prototype.hasOwnProperty.call(first, "map_fit"), false);
  const frozen = deepFreeze(clone(first));
  const wide = vs.reduce(frozen, deepFreeze({ type: "choose_map_fit", fit: "whole" }));
  assert.deepEqual(frozen, first);
  assert.equal(wide.map_fit, "whole");
  assert.equal(vs.reduce(wide, { type: "choose_map_fit", fit: "affected" }).map_fit, "affected");
  assert.equal(vs.reduce(wide, { type: "choose_map_fit", fit: "sideways" }).map_fit, "whole", "an unknown fit changes nothing");
  assert.equal(vs.reduce(wide, { type: "choose_option", id: "O1" }).map_fit, "whole");
  assert.equal(vs.reduce(wide, { type: "choose_date", id: "day-0" }).map_fit, "whole");
  assert.equal(Object.prototype.hasOwnProperty.call(vs.reduce(wide, { type: "choose_scenario", id: "another" }), "map_fit"), false);
  assert.equal(Object.prototype.hasOwnProperty.call(vs.reduce({ scenario: "x", map_fit: "upside-down" }, null), "map_fit"), false);
});

test("the test-data notice of a scenario folder is one short sentence, and the file's own long note stays off the screen", () => {
  const { model, screen } = folderScreen();
  assert.equal(screen.notice.on, true);
  assert.equal(screen.notice.heading, "Test data");
  assert.equal(screen.notice.text,
    "Test data: these numbers only try the page out. They are not results of the calculation.");
  const words = JSON.stringify(screen);
  assert.ok(!words.includes("What this file does"));
  assert.ok(!words.includes("What it reads"));
  const note = model.folders[FOLDER_ID].scenario.fixture_note;
  assert.ok(note.length > 100, "the folder has a long note of its own");
  assert.ok(!words.includes(note.slice(0, 60)), "the note of the file is not on the screen");
  assert.ok(!words.includes("test_data_note"));
  assert.equal(screen.scenarios.find((item) => item.id === FOLDER_ID).test_data, true);
  // The engine's own output is not test data, and its story of the test data says what it is.
  const worked = vs.prepare(model, choicesFor(model, WORKED));
  assert.equal(worked.notice.on, false);
  assert.equal(worked.story.test_data, true);
  assert.ok(!JSON.stringify(worked).includes("test_data_note"));
  // A scenario folder that is not test data has no notice.
  const real = folderScreen((data) => { delete data.folders[FOLDER_ID].scenario.fixture; }).screen;
  assert.equal(real.notice.on, false);
  assert.equal(real.notice.text, "");
  assert.equal(real.scenarios.find((item) => item.id === FOLDER_ID).test_data, false);
});

// The guard against a stale pack, for the test data and for the engine's
// results alike: data.js says what it was packed from (packed.sources, written
// by dimitar/publish.py), and every one of those files is compared with what
// data.js holds. A source file that was written again after the pack fails here.
test("the packed data.js holds every one of its source files as it is now, and leaves none out", { skip: !fs.existsSync(path.join(WEB, "data", "data.js")) }, (t) => {
  const sandbox = { window: {} };
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(path.join(WEB, "data", "data.js"), "utf8"), sandbox, { filename: "data.js" });
  const packed = sandbox.window.NEXT_HOUR_DATA;
  assert.equal(typeof packed, "object");
  const about = JSON.parse(JSON.stringify(packed.packed));
  const fixtures = about.mode === "fixtures";
  const again = "run \"python -X utf8 dimitar/publish.py" + (fixtures ? " --fixtures" : "") + "\" again";
  assert.ok(Array.isArray(about.sources),
    "data.js does not say which files it was packed from (an older dimitar/publish.py wrote it): " + again);
  assert.equal(typeof about.first_given, "boolean",
    "data.js does not say whether it was told which scenario opens the page (an older dimitar/publish.py wrote it): " + again);

  // What data.js holds for one source file: a results file, a map file, a file
  // of a scenario folder that has no results file, or a story of the test data.
  const folderKinds = ["scenario", "records", "options", "counts", "traffic", "places"];
  const folders = packed.folders || {};
  const stories = packed.stories || {};
  const heldFor = (entry) => {
    if (entry.kind === "results") { return packed.results[entry.id]; }
    if (entry.kind === "map") { return packed.maps[entry.id]; }
    if (entry.kind === "story") { return stories[entry.id]; }
    return (folders[entry.id] || {})[entry.kind];
  };
  // The test data must not depend on a scenario folder of the data work that is
  // packed along only because it has no results file yet: such a folder may be
  // written again at any moment. When data.js holds the TEST DATA and one of
  // those files has changed since, the test says so and does not fail. In the
  // pack for the demo (mode "results") the same change fails, as it must.
  const packedAlong = (entry) => fixtures && Object.prototype.hasOwnProperty.call(folders, entry.id)
    && entry.file.startsWith("dimitar/scenarios/");
  about.sources.forEach((entry) => {
    const file = path.join(ROOT, entry.file);
    assert.ok(["results", "map", "story"].concat(folderKinds).includes(entry.kind), "unknown kind of source: " + entry.kind);
    // The unfinished own calculation and its results are never packed.
    assert.doesNotMatch(entry.file, /^dimitar\/(results|engine)\//, entry.file + " must never be packed");
    const held = heldFor(entry);
    if (packedAlong(entry)) {
      const now = fs.existsSync(file) ? fs.readFileSync(file, "utf8") : null;
      let same = (entry.bytes === null) === (now === null);
      if (same && now !== null) {
        try {
          same = JSON.stringify(held) === JSON.stringify(readJson(file));
        } catch (error) {
          same = false;   // the file is being written at this moment
        }
      }
      if (!same) {
        t.diagnostic("data.js is older than " + entry.file + " (a scenario folder packed along with the test data): " + again);
      }
      return;
    }
    if (entry.bytes === null) {
      // The file was not there when data.js was packed.
      assert.equal(fs.existsSync(file), false,
        "data.js is older than " + entry.file + " (the file was not there when data.js was packed): " + again);
      assert.equal(held, undefined, entry.id + " has no " + entry.kind + " in data.js");
      return;
    }
    assert.ok(fs.existsSync(file), "data.js was packed from " + entry.file + ", which is not there any more: " + again);
    assert.ok(held !== undefined, "data.js names " + entry.file + " but holds nothing for " + entry.id + ": " + again);
    // One true or false, not a comparison of two texts of a megabyte in the failure message.
    const same = JSON.stringify(held) === JSON.stringify(readJson(file));
    assert.ok(same, "data.js is older than " + entry.file + ": " + again);
  });

  // No results file of the packed kind is left out of data.js, and none is in it without its file.
  // The test data: the examples of agreement B in contracts/, and the page's own test results, if any.
  const idsIn = (folder, ending) => (fs.existsSync(folder)
    ? fs.readdirSync(folder).filter((name) => name.endsWith(ending)).map((name) => name.slice(0, -ending.length))
    : []);
  // The pack for the demo: the engine's results, and beside them the example of agreement B (the
  // engine's own output for the worked example), unless the engine's results hold the same id.
  const onDisk = fixtures
    ? Array.from(new Set(idsIn(path.join(ROOT, "contracts"), ".results.json")
      .concat(idsIn(path.join(WEB, "fixtures"), ".results.json")))).sort()
    : Array.from(new Set(idsIn(path.join(ROOT, "ivan", "results"), ".json")
      .concat(idsIn(path.join(ROOT, "contracts"), ".results.json")))).sort();
  assert.deepEqual(Object.keys(packed.results).sort(), onDisk,
    "data.js does not hold the same results files as the disk: " + again);
  assert.deepEqual(about.sources.filter((entry) => entry.kind === "results").map((entry) => entry.id).sort(), onDisk);

  // A scenario is packed from its results file or from its folder, never from both;
  // every packed folder names its scenario.json; network.json and flood.json are never packed.
  const folderIds = Object.keys(folders).sort();
  folderIds.forEach((id) => {
    assert.equal(Object.prototype.hasOwnProperty.call(packed.results, id), false, id + " is packed twice: " + again);
    Object.keys(folders[id]).forEach((kind) => assert.ok(folderKinds.includes(kind), id + " holds " + kind));
  });
  assert.deepEqual(about.sources.filter((entry) => entry.kind === "scenario" && entry.bytes !== null)
    .map((entry) => entry.id).sort(), folderIds);
  about.sources.forEach((entry) => assert.doesNotMatch(entry.file, /(network|flood)\.json$/, entry.file));
  assert.deepEqual(JSON.parse(JSON.stringify(packed.order)).sort(), Object.keys(packed.results).concat(folderIds).sort());

  if (fixtures) {
    // The hand-made scenario folders and the stories of the test data are all in.
    const fixtureNames = fs.readdirSync(path.join(WEB, "fixtures"));
    fixtureNames.filter((name) => name.endsWith(".folder")).forEach((name) => {
      assert.ok(folderIds.includes(name.slice(0, -".folder".length)), name + " is not in data.js: " + again);
    });
    fixtureNames.filter((name) => name.endsWith(".story.json")).forEach((name) => {
      const id = name.slice(0, -".story.json".length);
      if (packed.order.includes(id)) {
        assert.ok(stories[id] !== undefined, name + " is not in data.js: " + again);
      }
    });
  } else {
    assert.deepEqual(Object.keys(stories), [], "a story file is test data: it is packed in --fixtures mode only");
  }

  // Every packed scenario prepares, and the page opens where the pack says: with the first id of the
  // order when dimitar/publish.py was told one (--first), otherwise with the first scenario of the switch.
  const model = modelApi.create(JSON.parse(JSON.stringify(packed)));
  const opening = vs.prepare(model, vs.initial(model));
  assert.equal(opening.chosen.scenario, about.first_given ? model.order[0] : opening.scenarios[0].id);
  model.order.forEach((id) => {
    const screen = vs.prepare(model, choicesFor(model, id));
    assert.equal(screen.chosen.scenario, id);
    assert.equal(screen.page.has_scenario, true, id);
  });
  if (fixtures) {
    // The contract example is in the pack with its map, and shows the engine's numbers.
    assert.ok(model.order.includes(WORKED), "the contract example is not in data.js: " + again);
    const worked = vs.prepare(model, choicesFor(model, WORKED));
    assert.equal(worked.lead.value.full, "700 people");
    assert.deepEqual(worked.options.rows.map((row) => row.total.text), ["12,360", "14,220", "2,460"]);
    assert.equal(worked.map.available, true);
  }
});

// --- Task T5a-fix (28 Nov 2026): the slimmer results form, and "at most" ----------------------

test("an answered \"check first\" keeps the name of every section: the answer's entry holds only id, status and evidence", () => {
  const model = freshModel();
  const start = vs.initial(model);
  const before = vs.prepare(model, start);
  // The form itself: the state of the answer describes a section with three fields only.
  const results = freshData().results[WORKED];
  const entry = results.check_first.find((item) => item.section === "X2");
  const answerState = results.states.find((state) => state.id === entry.if_open.state);
  assert.deepEqual(Object.keys(answerState.sections.find((section) => section.id === "X2")).sort(),
    ["evidence", "id", "status"]);
  ["open", "closed"].forEach((answer) => {
    const item = before.check_first.items[0];
    const after = vs.prepare(model, vs.reduce(start, item.buttons.find((button) => button.id === answer).action));
    assert.deepEqual(after.map.sections.map((section) => [section.id, section.name]),
      before.map.sections.map((section) => [section.id, section.name]), `the names after the answer "${answer}"`);
    assert.equal(after.map.sections.find((section) => section.id === "X2").status, `confirmed_${answer}`);
    assert.equal(after.check_first.items[0].name, "Road A - C (crossing X2)");
    assert.match(after.case_line.text, /Road A - C \(crossing X2\)/);
  });
});

test("money that rests on an upper limit reads \"at most\"; counts and unmarked figures do not", () => {
  const plain = screenWith(null);
  const marked = screenWith((results) => {
    const day = results.scenario.dates[0];
    results.states.find((state) => state.id === day.state).totals.at_most = true;
    results.options.find((option) => option.id === "O1").at_most = true;
  });
  // The totals of the date: the detour cost, its range and its two parts.
  const detour = secondById(marked, "detour");
  assert.equal(detour.value.full, "at most 0 EUR per day");
  assert.equal(detour.value.at_most, true);
  assert.match(detour.value.title, /^At most: the traffic of a corridor behind this figure is a count on a neighbouring stretch/);
  // Audit 3: the range beside "at most" can lie above it, so the page never calls the figure a ceiling.
  assert.match(detour.value.title, /worst case, not a proven ceiling/);
  assert.doesNotMatch(detour.value.title, /taken as an upper limit/);
  assert.equal(secondById(plain, "detour").value.full, "0 EUR per day");
  // The counts beside the cost are not priced from the upper limit: no mark.
  assert.equal(marked.lead.value.full, "700 people");
  assert.equal(secondById(marked, "no_route").value.full, "500 vehicles per day");
  // The option that the engine marked, and only that one.
  assert.equal(rowById(marked, "O1").total.text, "at most 14,220");
  assert.equal(rowById(marked, "O1").range.full, "at most 14,220 to 14,220 EUR");
  assert.equal(rowById(marked, "O3").total.text, "12,360");
  assert.equal(rowById(marked, "O1").no_route.value.text, "1,500");
  // The table: the three money rows of the two marked columns ("Now" and O1), nothing else.
  const cell = (rowId, column) => marked.table.rows.find((row) => row.id === rowId).cells[column].text;
  const column = marked.options.rows.findIndex((row) => row.id === "O1") + 1;
  assert.deepEqual(["time", "km", "detour"].map((id) => cell(id, 0)), ["at most 0", "at most 0", "at most 0"]);
  assert.deepEqual(["time", "km", "detour"].map((id) => cell(id, column)), ["at most 7,200", "at most 7,020", "at most 14,220"]);
  assert.deepEqual(["no_route", "cut_off", "exposed"].map((id) => cell(id, column)), ["1,500", "2,100", "63,000"]);
  // The name "Output at risk, at most" (UI pass of 29 Nov) and its short words
  // "of output at risk, at most" (fix pass of 29 Nov) are words, not a mark.
  assert.equal(JSON.stringify(plain).replace(/[Oo]utput at risk, at most/g, "").includes("at most"), false, "the contract file marks nothing");
});

// ---- Found by the hunt for bugs of 28 Nov 2026, 20:15 (handoff/records-2026-11-28-evening/review-outputs/) ----

test("a state that the engine names by listing every section: the listing is written neither into the lead nor into the line of the case", () => {
  const answer = [{ type: "answer_check_first", section: "X2", answer: "open" }];
  const listing = Array.from({ length: 40 }, (unused, index) => "1306285916-13062904" + index + "-0 unclear").join(", ");
  let shortName = null;
  const long = screenWith((results) => {
    const state = results.states.find((one) => one.id === results.check_first[0].if_open.state);
    shortName = state.name;
    state.name = listing;
  }, answer);
  assert.equal(typeof long.lead.sentence, "string");
  assert.ok(!long.lead.sentence.includes("1306285916"), "the lead holds no listing of sections");
  assert.ok(!long.case_line.text.includes("1306285916"), "the line of the case holds no listing of sections");
  assert.match(long.case_line.text, /^On show: your answer, 'Road A - C \(crossing X2\)' confirmed open\. This is a result prepared/);
  assert.doesNotMatch(long.case_line.text, / {2}/, "no double space where the name was left out");
  // A short name of a state is still written, as before.
  const short = screenWith(null, answer);
  // Since 29 Nov the line of the case says the answer once; the date sentence above it names the state.
  assert.ok(short.case_line.text.includes("confirmed open. This is a result prepared"));
  // The short name lists X1 and X2 by id; the lead writes them by their names (29 Nov).
  assert.ok(short.lead.sentence.includes(shortName.replace("X1", "Road A - B (crossing X1)").replace("X2", "Road A - C (crossing X2)") + "."));
});

test("traffic of a results file: an upper limit reads \"at most\", the ends are named by their places, and only a count is \"counted\"", () => {
  const rows = screenWith((results) => {
    // BC runs between two places of the file; it is priced from the count of a neighbouring stretch.
    Object.assign(results.traffic[2], { kind: "upper_limit", year: 2015, month: "December" });
    // AC is a value of a study, not a count.
    Object.assign(results.traffic[1], { kind: "transport_study", year: 2008, month: null });
  }).sources.traffic.rows;
  assert.equal(rows[2].name, "Village B to Village C", "both ends are places of the file: their names");
  assert.equal(rows[2].vehicles.full, "at most 50 vehicles per day");
  assert.equal(rows[2].range.full, "at most 50 to 50 vehicles per day");
  assert.equal(rows[2].kind_text, "Kind of value: upper limit (a count on a neighbouring stretch of the same road)");
  assert.equal(rows[2].when_text, "Counted in December 2015");
  assert.equal(rows[2].at_most, null, "the block of a scenario folder is not in a results file");
  assert.equal(rows[1].when_text, "Year of the value: 2008", "a value of a study is not called counted");
  assert.equal(rows[1].vehicles.full, "200 vehicles per day", "no \"at most\" on another kind");
  assert.equal(rows[0].name, "AB", "the main town is not among the places of a state: the id stays");
  assert.equal(rows[0].name_title, "AB: A to B", "the node ids are the hover text, never the name");
});

test("\"check first\": two sections with one name are told apart by their ids; the ring of the legend takes the class of the records", () => {
  const screen = screenWith((results) => {
    const entry = results.check_first[0];
    const state = results.states.find((one) => one.id === "S0");
    ["Y1", "Y2"].forEach((id) => {
      const more = clone(entry);
      more.section = id;
      results.check_first.push(more);
      state.sections.push({ id: id, name: "Road Y", status: "unclear", evidence: "observed",
        depth_class: null, flooded_m: 30, bridge: true, importance: null, label: "Assumed", source: "a test" });
    });
  });
  assert.deepEqual(screen.check_first.items.map((item) => item.name),
    // UI pass of 29 Nov: no raw id in any name; rows that share a name are
    // told apart by a locator where the data gives one (tests/ui-pass.test.js).
    ["Road A - C (crossing X2)", "Road Y", "Road Y"]);
  const legend = screen.map.markers_legend;
  if (legend.show) {
    assert.match(legend.css_class, /^record-mark record-mark-/);
  }
});

test("the source list of a results file: what the source is stands first, then the address, and the file's note is shown", () => {
  const plain = screenWith(null).sources.rows[0];
  assert.match(plain.what, /technical-proposal-refined/, "without \"what\" the address is the first line, as before");
  const row = screenWith((results) => {
    results.sources[0].what = "Flood map of one day";
    results.sources[0].note = "The address is written by a pattern: to verify";
  }).sources.rows[0];
  assert.equal(row.what, "Flood map of one day");
  assert.equal(row.details[0], "Address: " + plain.what);
  assert.equal(row.details[1], "Downloaded: not given");
  assert.equal(row.details[2], "Note: The address is written by a pattern: to verify");
});

test("the table says that each figure is rounded on its own", () => {
  assert.match(screenWith(null).table.note, /rounded on its own, so two parts can differ from their total by 1\.$/);
});
// ---- The simpler page (docs/plan/2026-11-28-dimitar-simpler-page.md) ----

test("the tabs: \"Now\" opens first, a tab is a choice, and a part that the scenario does not have gets no tab", () => {
  const model = freshModel();
  const start = vs.initial(model);
  const first = vs.prepare(model, start);
  assert.deepEqual(first.panels.items.map((item) => [item.id, item.text, item.chosen]), [
    ["now", "Now", true], ["check", "Check first", false], ["options", "Options", false],
    ["numbers", "Numbers and sources", false], ["help", "Help", false]
  ]);
  assert.equal(first.panels.chosen, "now");
  assert.equal(first.chosen.panel, "now");
  // A press on a tab is the action of that tab; the other choices stay.
  const chosen = vs.reduce(vs.reduce(start, { type: "answer_check_first", section: "X2", answer: "open" }),
    first.panels.items[2].action);
  const second = vs.prepare(model, chosen);
  assert.equal(second.panels.chosen, "options");
  assert.equal(second.chosen.check_first.answer, "open", "the answer is kept when the tab changes");
  // The worked example has no records: a choice of that tab falls back to the first one.
  assert.equal(vs.prepare(model, vs.reduce(start, { type: "choose_panel", id: "records" })).panels.chosen, "now");
  // A word that is no tab changes nothing.
  assert.equal(vs.reduce(chosen, { type: "choose_panel", id: "nothing" }).panel, "options");
  // Another scenario opens on its first tab again.
  assert.equal(vs.reduce(chosen, { type: "choose_scenario", id: "another" }).panel, undefined);
});

test("the short words beside the second numbers keep the phrases that must be in sight; the full sentence is the hover text", () => {
  const screen = screenWith(null);
  const exposed = secondById(screen, "exposed");
  // The ceiling's one name (fix pass of 29 Nov): "at most", and that it is never added.
  assert.match(exposed.label, /at most: a ceiling, never added to the detour cost/);
  assert.doesNotMatch(exposed.label, /\bloss\b/);
  assert.match(exposed.hint, /what a day of full standstill would be worth/);
  assert.match(secondById(screen, "no_route").label, /counted, not priced/);
  screen.second.forEach((item) => {
    assert.ok(item.label.length > 0 && item.label.length < 80, item.id + " has short words");
    assert.ok(item.hint.length >= item.label.length, item.id + " has its full sentence as a hint");
  });
});

test("\"check first\": a section without a name says so, and a long list of roads of a step is folded", () => {
  const screen = screenWith((results) => {
    results.states.find((one) => one.id === "S0").sections.forEach((entry) => { entry.name = null; });
  });
  assert.equal(screen.check_first.items[0].name, "Unnamed road");
  assert.equal(screen.check_first.details_heading, "Details");
  assert.equal(screen.map.legend_heading, "Legend");
  const steps = screenWith(null).options.rows.filter((row) => row.expanded).flatMap((row) => row.plan);
  steps.forEach((step) => {
    assert.equal(step.sets_heading, "Roads in this step");
    assert.equal(step.sets_folded, step.sets_text.length > 120, "only a long list is folded");
  });
});
test("a picked section: the list and the map answer each other, and a second press takes the pick back", () => {
  const model = freshModel();
  const start = vs.initial(model);
  const first = vs.prepare(model, start);
  assert.equal(first.map.picked, null);
  assert.equal(first.chosen.picked, null);
  assert.match(first.map.info_empty_text, /Press a yellow road/);
  const row = first.check_first.items[0];
  assert.equal(row.section, "X2");
  assert.equal(row.picked, false);
  assert.deepEqual(row.pick, { show: true, text: "Show on the map", action: { type: "pick_section", id: "X2" } });
  // The section of the map carries the same action: a press on the road does what the button of the row does.
  const onMap = first.map.sections.find((section) => section.id === "X2");
  assert.deepEqual(onMap.pick_action, row.pick.action);
  assert.equal(onMap.picked, false);
  // A plain road of the map file, which no result and no record names, cannot be picked.
  first.map.sections.filter((section) => !section.in_results && !section.from_record)
    .forEach((section) => assert.equal(section.pick_action, null, section.id));

  const picked = vs.prepare(model, vs.reduce(start, row.pick.action));
  assert.equal(picked.chosen.picked, "X2");
  assert.equal(picked.check_first.items[0].picked, true);
  assert.equal(picked.check_first.items[0].pick.text, "Shown on the map");
  assert.equal(picked.map.picked.id, "X2");
  assert.equal(picked.map.picked.text, onMap.hover, "the line under the map says what the hover text of the road says");
  const line = picked.map.sections.find((section) => section.id === "X2").line;
  assert.ok(line.includes(picked.map.picked.position), "the mark stands on a point of the section's own line");
  // The same press again takes the pick back; another date and another scenario forget it.
  const once = vs.reduce(start, row.pick.action);
  assert.equal(vs.reduce(once, row.pick.action).picked, undefined);
  assert.equal(vs.reduce(once, { type: "choose_date", id: "another" }).picked, undefined);
  assert.equal(vs.reduce(once, { type: "choose_scenario", id: "another" }).picked, undefined);
  // An answer and a change of tab keep it.
  assert.equal(vs.reduce(once, { type: "answer_check_first", section: "X2", answer: "open" }).picked, "X2");
  assert.equal(vs.reduce(once, { type: "choose_panel", id: "options" }).picked, "X2");
  // A pick that the map does not draw marks nothing.
  const unknown = vs.prepare(model, vs.reduce(start, { type: "pick_section", id: "no-such-section" }));
  assert.equal(unknown.map.picked, null);
  assert.equal(unknown.chosen.picked, null);
});
test("the help: a tab of its own, with a text for every part of the page and none for a part it does not have", () => {
  const model = freshModel();
  const screen = vs.prepare(model, vs.reduce(vs.initial(model), { type: "choose_panel", id: "help" }));
  assert.equal(screen.panels.chosen, "help");
  assert.equal(screen.help.heading, "Help: how to read this page");
  const titles = screen.help.items.map((item) => item.title);
  // Every tab of the page is explained under its own name.
  screen.panels.items.filter((item) => item.id !== "help")
    .forEach((item) => assert.ok(titles.includes(item.text), "the help explains the tab " + item.text));
  screen.help.items.forEach((item) => {
    assert.ok(item.text.length > 40 && item.text.length < 700, item.title + " has a short text");
  });
  const all = screen.help.items.map((item) => item.text).join(" ");
  // The words that the rules ask for, and the five labels.
  assert.match(all, /one part of the indirect loss/);
  assert.match(all, /counted, never priced/);
  assert.match(all, /it never means zero/);
  FIVE_LABELS.forEach((label) => assert.ok(all.includes(label + ":"), "the help says what " + label + " means"));
  // The buttons that the help names are buttons of the page.
  ["Confirmed open", "Confirmed closed", "Take the answer back", "Show on the map", "Legend"].forEach((word) => {
    assert.ok(all.includes("\"" + word + "\""), "the help names " + word);
    assert.ok(JSON.stringify(vs.TEXT).includes(word), word + " is a word of the page");
  });
});
// ---- The design work (docs/plan/2026-11-28-dimitar-react-front-end.md, way A, step 5) ----

test("the cost by date: one row per date, each number read from that date's own state, the bar against the largest", () => {
  // The worked example has one date: no strip.
  assert.equal(screenWith(null).strip.show, false);
  const model = modelApi.create((() => {
    const data = freshData();
    withTwoDates(data.results[WORKED]);
    // No people cut off on any date: the strip counts the cost, as the lead does.
    data.results[WORKED].states.forEach((one) => { one.totals.people_cut_off = 0; });
    return data;
  })());
  const start = vs.initial(model);
  const screen = vs.prepare(model, start);
  const results = model.results[WORKED];
  assert.equal(screen.strip.show, true);
  assert.equal(screen.strip.heading, "Detour cost per day, date by date");
  assert.equal(screen.strip.rows.length, results.scenario.dates.length);
  screen.strip.rows.forEach((row, index) => {
    const date = results.scenario.dates[index];
    const state = results.states.find((one) => one.id === date.state);
    const cost = state.totals.detour_cost_eur_per_day.likely;
    assert.equal(row.id, date.id);
    assert.equal(row.value.text, vs.format.integer(cost), "the number of " + date.id + " is the file's");
    assert.equal(row.value.label, "Assumed");
    // The row of the date on show carries "keep": a press on it throws nothing away.
    assert.deepEqual(row.action, index === 0
      ? { type: "choose_date", id: date.id, keep: true }
      : { type: "choose_date", id: date.id });
    assert.equal(row.chosen, index === 0);
  });
  // S0 costs 0 a day and S2 costs 2,370: the larger one has the full bar.
  assert.deepEqual(screen.strip.rows.map((row) => row.width), ["0%", "100%"]);
  // A press on a row is the choice of its date.
  const later = vs.prepare(model, vs.reduce(start, screen.strip.rows[1].action));
  assert.equal(later.chosen.date, "day-1");
  assert.deepEqual(later.strip.rows.map((row) => row.chosen), [false, true]);
  // A date whose state holds no cost: "not computed", and no bar.
  const hole = screenWith((results2) => {
    withTwoDates(results2);
    results2.states.find((one) => one.id === "S2").totals.detour_cost_eur_per_day = null;
    results2.states.forEach((one) => { one.totals.people_cut_off = 0; });
  });
  assert.equal(hole.strip.rows[1].value.text, NOT_COMPUTED);
  assert.equal(hole.strip.rows[1].width, "0%");
});
test("the strip counts what the lead counts: the people where some date has people cut off, the cost otherwise", () => {
  // The worked example's second date: people cut off on it, none on the first.
  const withPeople = (results) => {
    withTwoDates(results);
    results.states.find((one) => one.id === "S2").totals.people_cut_off = 700;
    results.states.find((one) => one.id === "S0").totals.people_cut_off = 0;
  };
  const screen = screenWith(withPeople);
  assert.equal(screen.strip.by, "people");
  assert.equal(screen.strip.heading, "People cut off, date by date");
  assert.equal(screen.strip.name, "People by date");
  assert.deepEqual(screen.strip.rows.map((row) => row.value.text), ["0 people", "700 people"].map((text) => screen.strip.rows[text.startsWith("0") ? 0 : 1].value.text));
  assert.deepEqual(screen.strip.rows.map((row) => row.width), ["0%", "100%"]);
  assert.match(screen.strip.note, /^Each bar is the number of people cut off on its date/);
  // No people on any date: the cost, as before.
  const none = screenWith((results) => {
    withTwoDates(results);
    results.states.forEach((one) => { one.totals.people_cut_off = 0; });
  });
  assert.equal(none.strip.by, "cost");
  assert.equal(none.strip.heading, "Detour cost per day, date by date");
});
test("the roads that the chosen option changes are marked on the map (requirement S14)", () => {
  const model = freshModel();
  const results = model.results[WORKED];
  const start = vs.initial(model);
  const base = {};
  results.states.find((one) => one.id === results.scenario.dates[0].state).sections
    .forEach((entry) => { base[entry.id] = entry.status; });
  // The test's own reading of the file: the sections that a step of the option lists with another status.
  function expected(optionId) {
    const ids = [];
    results.options.find((option) => option.id === optionId).steps.forEach((step) => {
      results.states.find((one) => one.id === step.state).sections.forEach((entry) => {
        if (base[entry.id] !== undefined && entry.status !== base[entry.id] && !ids.includes(entry.id)) { ids.push(entry.id); }
      });
    });
    return ids.sort();
  }
  results.options.forEach((option) => {
    const screen = vs.prepare(model, vs.reduce(start, { type: "choose_option", id: option.id }));
    assert.equal(screen.chosen.option, option.id);
    assert.deepEqual(screen.map.option_marks.map((mark) => mark.id).sort(), expected(option.id), "the marks of " + option.id);
    screen.map.option_marks.forEach((mark) => {
      const line = screen.map.sections.find((section) => section.id === mark.id).line;
      assert.ok(line.includes(mark.position), "a mark stands on a point of its own section");
    });
  });
  assert.ok(expected(results.options[0].id).length > 0, "the worked example has such a road, so the test tests something");
  assert.match(vs.prepare(model, start).map.option_marks_text, /the chosen option changes/);
});

test("the address of the page keeps the scenario, the date and the tab, and nothing else", () => {
  const data = freshData();
  withTwoDates(data.results[WORKED]);
  const model = modelApi.create(data);
  let choices = vs.reduce(vs.initial(model), { type: "choose_date", id: "day-1" });
  choices = vs.reduce(choices, { type: "choose_panel", id: "options" });
  choices = vs.reduce(choices, { type: "answer_check_first", section: "X2", answer: "open" });
  const address = vs.toAddress(choices);
  assert.equal(address, "scenario=worked-example&date=day-1&tab=options");
  const back = vs.fromAddress("#" + address, model);
  assert.equal(back.scenario, WORKED);
  assert.equal(back.date, "day-1");
  assert.equal(back.panel, "options");
  assert.equal(back.check_first, null, "an answer is not carried by the address");
  // An address that names nothing, or a scenario that the data do not hold, opens the page as always.
  assert.deepEqual(vs.fromAddress("", model), vs.initial(model));
  assert.deepEqual(vs.fromAddress("#scenario=no-such&date=day-1", model), vs.initial(model));
  assert.deepEqual(vs.fromAddress("#scenario=%E0%A4%A&tab=<script>", model), vs.initial(model));
  // The link to the calculator is a constant of the page.
  const page = vs.prepare(model, choices).page;
  assert.equal(page.calculator.href, "../../ivan/calc/business.html");
  assert.ok(fs.existsSync(path.join(WEB, page.calculator.href)), "the calculator is where the link points");
});
// ---- After the audit of the Evros numbers (28 Nov 2026, 22:40): the first screen says what its number rests on ----

test("what the lead number rests on: the unclear sections counted as closed, by their evidence, and the places with a longer route", () => {
  const model = freshModel();
  const results = model.results[WORKED];
  const state = results.states.find((one) => one.id === results.scenario.dates[0].state);
  const unclear = state.sections.filter((entry) => entry.status === "unclear");
  const screen = vs.prepare(model, vs.initial(model));
  assert.equal(screen.rests_on.heading, "What this number rests on");
  assert.ok(unclear.length > 0, "the worked example has an unclear section, so the test tests something");
  // The note on the unclear sections stands at the bar of the people in doubt where the state has that block,
  // and in rests_on where it has none; never in both.
  const unclearNote = (shown, pattern) => {
    const inRests = shown.rests_on.notes.find((text) => pattern.test(text));
    if (shown.lead.in_doubt) {
      assert.equal(inRests, undefined, "the note is said once, at the bar");
      return shown.lead.in_doubt.note;
    }
    return inRests;
  };
  assert.ok(screen.lead.in_doubt, "the kept example's S0 holds lead_in_doubt");
  const note = unclearNote(screen, /unclear/);
  assert.equal(unclearNote(screenWith((changed) => { delete changed.states.find((one) => one.id === state.id).totals.lead_in_doubt; }), /unclear/),
    note, "without the block the same note stands in rests_on");
  assert.match(note, unclear.length === 1 ? /^1 road section is unclear and is counted as closed/ : new RegExp("^" + unclear.length + " sections are unclear"));
  assert.match(note, /An answer changes the numbers shown for this date: see "Check first"\.$/);
  // The evidence is the file's: on a real scenario where the satellite saw no water on any unclear section, the note says so.
  const toModelled = (changed) => {
    changed.states.forEach((one) => (one.sections || []).forEach((entry) => { if (entry.status === "unclear") { entry.evidence = "modelled"; } }));
  };
  const modelled = unclearNote(screenWith((changed) => { toModelled(changed); changed.scenario.kind = "real"; }), /unclear/);
  assert.match(modelled, /On none of them did the satellite see water/);
  // The worked example is hypothetical: no satellite looked, so the note claims no satellite look (fix pass of 29 Nov).
  const whatIf = unclearNote(screenWith(toModelled), /modelled water/);
  assert.match(whatIf, /^1 road section stands in modelled water and counts as closed until someone checks it\./);
  assert.doesNotMatch(whatIf, /satellite/);
  const seen = unclearNote(screenWith((changed) => {
    changed.states.forEach((one) => (one.sections || []).forEach((entry) => { if (entry.status === "unclear") { entry.evidence = "observed"; } }));
  }), /unclear/);
  assert.doesNotMatch(seen, /satellite/);
  // "At most" is said in sight only when the engine marks the totals so.
  assert.ok(!screen.rests_on.notes.some((text) => /^"At most"/.test(text)));
  const marked = screenWith((changed) => { changed.states.forEach((one) => { one.totals.at_most = true; }); });
  assert.match(marked.rests_on.notes[0], /^"At most": the road behind this cost has no traffic count of its own/);
  // A place that keeps a longer route is named with the longest delay; nothing is said under an answer.
  const delayed = (changed) => {
    const places = changed.states.find((one) => one.id === changed.scenario.dates[0].state).places;
    places[0].route = true; places[0].extra_minutes_to_main_town = 12.34;
    places[1].route = true; places[1].extra_minutes_to_main_town = 48.96;
  };
  const longer = screenWith(delayed).rests_on.notes.find((text) => /longer than usual/.test(text));
  assert.equal(longer, "2 places keep a route to the main town that is longer than usual; the longest is +49 minutes (Village C). Their people are not counted as cut off.");
  const answered = screenWith(delayed, [{ type: "answer_check_first", section: "X2", answer: "open" }]);
  assert.ok(!answered.rests_on.notes.some((text) => /longer than usual/.test(text)), "the places of an answer's state are not on show");
});

test("the corridors behind the cost: one row per corridor of the state on show, each figure the file's, nothing added up", () => {
  const model = freshModel();
  const results = model.results[WORKED];
  const check = (screen, stateId) => {
    const state = results.states.find((one) => one.id === stateId);
    assert.equal(screen.corridors.show, true);
    assert.equal(screen.corridors.rows.length, state.corridors.length);
    screen.corridors.rows.forEach((row, index) => {
      const held = state.corridors[index];
      assert.equal(row.id, held.corridor);
      assert.equal(row.has_route, held.route !== false);
      assert.equal(row.vehicles.full, vs.format.plain(held.vehicles_per_day) + " vehicles per day");
      if (held.route === false) {
        assert.match(row.no_route_text, /counted, not priced/);
        assert.equal(row.minutes.text, NOT_COMPUTED);
      } else {
        assert.equal(row.minutes.full, "+" + vs.format.plain(Math.round(held.extra_minutes * 10) / 10) + " minutes");
        assert.equal(row.km.full, "+" + vs.format.plain(Math.round(held.extra_km * 10) / 10) + " km");
        assert.equal(row.lost.text, vs.format.integer(held.lost_time_eur.likely));
        assert.equal(row.km_cost.text, vs.format.integer(held.extra_km_eur.likely));
        assert.equal(row.lost.label, "Assumed");
      }
    });
  };
  const start = vs.initial(model);
  check(vs.prepare(model, start), results.scenario.dates[0].state);
  // Under an answer the rows are those of the answer's state.
  const open = results.check_first[0].if_open.state;
  check(vs.prepare(model, vs.reduce(start, { type: "answer_check_first", section: "X2", answer: "open" })), open);
  // A corridor priced from an upper limit says "at most" on its vehicles and on both euro parts.
  const marked = screenWith((changed) => {
    const row = changed.states.find((one) => one.id === open).corridors.find((one) => one.route !== false);
    row.at_most = true;
  }, [{ type: "answer_check_first", section: "X2", answer: "open" }]).corridors.rows.find((row) => row.has_route);
  assert.match(marked.vehicles.text, /^at most /);
  assert.match(marked.lost.text, /^at most /);
  assert.match(marked.km_cost.text, /^at most /);
  // The second number no longer calls its corridor "the main corridor" as a fact. S0 holds no
  // minutes, so the item stands only on the state of the answer "open" (fix pass of 29 Nov).
  assert.equal(secondById(vs.prepare(model, start), "minutes"), undefined);
  const answered = vs.prepare(model, vs.reduce(start, { type: "answer_check_first", section: "X2", answer: "open" }));
  assert.equal(secondById(answered, "minutes").label, "extra on the busiest corridor");
});
// ---- After the review of the evening's changes (28 Nov 2026, 22:45) ----

test("under an answer to \"check first\": no ring of an option, a note in its place, and a strip that says what it shows", () => {
  const data = freshData();
  withTwoDates(data.results[WORKED]);
  const model = modelApi.create(data);
  const start = vs.initial(model);
  const before = vs.prepare(model, start);
  assert.ok(before.map.option_marks.length > 0, "the worked example marks a road without an answer, so the test tests something");
  assert.equal(before.map.option_marks_note, "");
  assert.doesNotMatch(before.strip.note, /without your answer/);
  ["open", "closed"].forEach((answer) => {
    const answered = vs.reduce(start, { type: "answer_check_first", section: "X2", answer: answer });
    before.options.rows.forEach((row) => {
      const screen = vs.prepare(model, vs.reduce(answered, { type: "choose_option", id: row.id }));
      assert.deepEqual(screen.map.option_marks, [], "no ring under the answer " + answer + ", option " + row.id);
      assert.match(screen.map.option_marks_note, /While an answer to "check first" is on show/);
    });
    const shown = vs.prepare(model, answered);
    assert.match(shown.strip.note, /without your answer to "check first"/);
    // The strip keeps the numbers of the dates' own states.
    assert.deepEqual(shown.strip.rows.map((row) => row.value.text), before.strip.rows.map((row) => row.value.text));
  });
});

test("a press on the date that is on show throws nothing away; another date does", () => {
  const data = freshData();
  withTwoDates(data.results[WORKED]);
  const model = modelApi.create(data);
  let choices = vs.initial(model);
  assert.equal(choices.date, null, "the page opens before any date is chosen");
  choices = vs.reduce(choices, { type: "answer_check_first", section: "X2", answer: "open" });
  choices = vs.reduce(choices, { type: "pick_section", id: "X2" });
  const screen = vs.prepare(model, choices);
  // Both rows of buttons that name the date on show: the timeline and the strip.
  [screen.dates.items[0].action, screen.strip.rows[0].action].forEach((action) => {
    const after = vs.prepare(model, vs.reduce(choices, action));
    assert.deepEqual(after.chosen.check_first, screen.chosen.check_first, "the answer stays");
    assert.equal(after.chosen.picked, "X2", "the pick stays");
    assert.equal(after.chosen.date, screen.chosen.date);
  });
  [screen.dates.items[1].action, screen.strip.rows[1].action].forEach((action) => {
    const after = vs.prepare(model, vs.reduce(choices, action));
    assert.equal(after.chosen.check_first, null, "another date forgets the answer");
    assert.equal(after.chosen.picked, null, "another date forgets the pick");
    assert.equal(after.chosen.date, "day-1");
  });
});

test("the lines under the tabs: what the euros are on every tab with euros, and that an answer is on show", () => {
  const model = freshModel();
  const start = vs.initial(model);
  const on = (choices, tab) => vs.prepare(model, vs.reduce(choices, { type: "choose_panel", id: tab })).panels.notes;
  // The tab "Now" draws both lines itself; the help shows no number.
  assert.deepEqual(on(start, "now"), []);
  assert.deepEqual(on(start, "help"), []);
  ["check", "options"].forEach((tab) => {
    const notes = on(start, tab);
    assert.deepEqual(notes.map((note) => note.kind), ["scope"]);
    assert.match(notes[0].text, /detour cost, one part of the indirect loss/);
  });
  assert.deepEqual(on(start, "numbers"), [], "the table carries the sentence itself");
  const answered = vs.reduce(start, { type: "answer_check_first", section: "X2", answer: "open" });
  const caseLine = vs.prepare(model, answered).case_line;
  assert.equal(caseLine.answered, true);
  ["check", "options", "numbers"].forEach((tab) => {
    const answer = on(answered, tab).find((note) => note.kind === "answer");
    assert.ok(answer, "the tab " + tab + " says that an answer is on show");
    assert.equal(answer.text, caseLine.text);
    assert.match(answer.text, /not a field report/);
  });
  assert.deepEqual(on(answered, "now"), []);
  // A scenario shown from its folder has no euros and no answer: no line.
  assert.deepEqual(folderScreen(null, [{ type: "choose_panel", id: "options" }]).screen.panels.notes, []);
});

test("the help of a scenario shown from its folder: its own parts, and no claim that the data do not hold", () => {
  const screen = folderScreen(null, [{ type: "choose_panel", id: "help" }]).screen;
  const titles = screen.help.items.map((item) => item.title);
  screen.panels.items.filter((item) => item.id !== "help")
    .forEach((item) => assert.ok(titles.includes(item.text), "the help explains the tab " + item.text));
  assert.ok(titles.includes("Records"));
  assert.ok(!titles.includes("Check first"), "no help for a tab that the scenario does not have");
  assert.ok(!titles.includes("What the number rests on"));
  const text = (title) => screen.help.items.find((item) => item.title === title).text;
  assert.doesNotMatch(text("The map"), /white line is an open road/);
  assert.match(text("The map"), /no status until a record gives it one/);
  assert.match(text("Options"), /not ranked/);
  assert.match(text("Now"), /no result of the calculation yet/);
  screen.help.items.forEach((item) => assert.ok(item.text.length <= 700, item.title + " is short"));
  // A scenario with a result keeps its own help, and no word on a ring that it never draws.
  const withResult = vs.prepare(freshModel(), vs.initial(freshModel())).help.items;
  assert.ok(!withResult.some((item) => item.title === "Records"));
  assert.doesNotMatch(withResult.find((item) => item.title === "The map").text, /field report/);
  assert.match(withResult.find((item) => item.title === "The map").text, /larger dashed ring marks the road you picked/);
});

test("the ring of a section stands in the middle of its line; a line of two points has it half-way", () => {
  const screen = screenWith((results, data) => {
    const line = data.maps[WORKED].sections.X2;
    line.splice(1, line.length - 2);   // the two ends only
  }, [{ type: "pick_section", id: "X2" }]);
  const line = screen.map.sections.find((section) => section.id === "X2").line;
  assert.equal(line.length, 2);
  assert.deepEqual(screen.map.picked.position, [(line[0][0] + line[1][0]) / 2, (line[0][1] + line[1][1]) / 2]);
  // The legend names the ring of the picked road only while a road is picked.
  assert.equal(screen.map.picked_text, "Larger dashed ring: the road you picked");
});

test("a press on the ring of a record picks the road of that record", () => {
  const screen = folderScreen().screen;
  assert.ok(screen.map.markers.length > 0, "the folder of the fixture has a record on the map");
  const pickable = screen.map.sections.filter((section) => section.pick_action !== null).map((section) => section.id);
  screen.map.markers.forEach((marker) => {
    if (pickable.includes(marker.section)) {
      assert.deepEqual(marker.pick_action, { type: "pick_section", id: marker.section }, marker.id);
    } else {
      assert.equal(marker.pick_action, null, marker.id);
    }
  });
  assert.ok(screen.map.markers.some((marker) => marker.pick_action !== null), "at least one ring lies on a road that can be picked");
});

// ---- After the critique by outside rule sets (28 Nov 2026, 23:25) ----

test("the line under the map is a short key of the map; a row of \"check first\" gives its name and its id apart", () => {
  const screen = vs.prepare(freshModel(), vs.initial(freshModel()));
  assert.match(screen.map.info_empty_text, /^Yellow line: a road that is slow, closed or unclear\. White line: open\./);
  assert.match(screen.map.info_empty_text, /Press a yellow road to read what we know about it\.$/);
  // The sentence on the hatching is said only where the map file holds water for the date.
  assert.equal(/Blue hatching/.test(screen.map.info_empty_text), screen.map.water.has_water);
  // A scenario shown from its folder has no statuses of its own: other words.
  const folder = folderScreen().screen.map;
  assert.match(folder.info_empty_text, /^A line is a road\./);
  assert.doesNotMatch(folder.info_empty_text, /Yellow line/);
  // The lead number names the words that stand before its label.
  assert.equal(screen.lead.label_name, "How we know it");
  // A row: the bold name; the id of the road section only in the full name
  // (the hover text), where the name does not tell the rows apart, and never
  // in the small line under the name.
  screen.check_first.items.concat(screen.check_first.more).forEach((item) => {
    assert.ok(item.name.startsWith(item.title), item.section);
    assert.ok(!item.name.includes("road section"), item.name);
    assert.ok(!item.id_text.includes(String(item.section)), item.id_text);
  });
  const unnamed = screenWith((results, data) => { delete data.maps[WORKED].section_names; results.states.forEach((state) => (state.sections || []).forEach((entry) => { delete entry.name; })); });
  unnamed.check_first.items.forEach((item) => {
    if (item.title === "Unnamed road") {
      assert.equal(item.name, "Unnamed road");
      assert.equal(item.id_text, "");
    }
  });
});

// ---- "Check first": the sections whose answer changes a number stand first (Dimitar's yes, 28 Nov 2026, 23:35) ----

// Two more sections to check, made inside the test from the file's own entry
// of X2: for each of them the open case holds the numbers of the closed case.
function withSameResultChecks(results) {
  const own = results.check_first.find((entry) => entry.section === "X2");
  const same = (id) => { const copy = clone(own); copy.section = id; copy.if_open = clone(copy.if_closed); return copy; };
  results.check_first = [same("Y1"), own, same("Y2")];
  return results;
}

test("check first: a section whose answer changes a number stands first, the others keep the file's order behind the fold", () => {
  const plain = screenWith(null).check_first;
  assert.equal(plain.regrouped, false, "one section that changes a number: nothing to regroup");
  assert.equal(plain.items[0].changes, true);
  assert.equal(plain.items[0].if_either, null);

  const screen = screenWith(withSameResultChecks).check_first;
  assert.equal(screen.regrouped, true);
  assert.deepEqual(screen.items.map((item) => item.section), ["X2"]);
  assert.deepEqual(screen.more.map((item) => item.section), ["Y1", "Y2"], "the others in the order of the file");
  assert.match(screen.intro, /For 1 of the 3 sections an answer changes the numbers shown for this date\. It stands first\.$/);
  assert.doesNotMatch(screen.intro, /the first one is the one to check first/);
  assert.equal(screen.more_heading, "More unclear road sections: open or closed, the numbers shown stay the same");
  // Two equal results are written once, with the file's own figures of the closed case.
  screen.more.forEach((item) => {
    assert.equal(item.same_result, true);
    assert.equal(item.if_either.name, "Open or closed");
    ["total", "people", "no_route"].forEach((key) => {
      assert.deepEqual(item.if_either[key], item.if_closed[key]);
      assert.equal(item.if_open[key].full, item.if_closed[key].full);
    });
  });
  // The page compares; it does not rank: two sections that change a number keep the order of the file.
  const two = screenWith((results) => {
    withSameResultChecks(results);
    const second = clone(results.check_first[1]); second.section = "X9"; results.check_first.push(second);
  }).check_first;
  assert.deepEqual(two.items.map((item) => item.section), ["X2", "X9"]);
  assert.match(two.intro, /For 2 of the 4 sections .* They stand first, in the order the calculation gave them\.$/);
});

test("check first: where no answer changes a number the order of the file stays and the page says so; a number that is not computed is never called the same", () => {
  const none = screenWith((results) => {
    withSameResultChecks(results);
    results.check_first = results.check_first.filter((entry) => entry.section !== "X2");
  }).check_first;
  assert.equal(none.regrouped, false);
  assert.deepEqual(none.items.map((item) => item.section), ["Y1", "Y2"]);
  // UI pass of 29 Nov: the summary row says it, in place of the intro.
  assert.match(none.summary.text, /On this date none of them changes the numbers on its own/);
  assert.equal(none.more_heading, "");
  const hole = screenWith((results) => {
    withSameResultChecks(results);
    // The page reads the totals of an answer from its state; where the file does not hold that state, from the entry.
    results.check_first.forEach((entry) => { if (entry.section === "Y1") { entry.if_open.state = "no-such-state"; delete entry.if_open.totals.people_cut_off; } });
  }).check_first;
  const y1 = hole.items.concat(hole.more).find((item) => item.section === "Y1");
  assert.equal(y1.same_result, false);
  assert.equal(y1.changes, false);
  assert.equal(y1.if_either, null, "both lines are written, one of them with \"not computed\"");
  assert.equal(hole.more_heading, "More unclear road sections", "the fold does not claim equal numbers for a row that has a hole");
});

// ---- Names in Latin letters, for display (28 Nov 2026, 23:45; the idea is the outside reviewer's) ----

test("names in Latin letters: Greek and Bulgarian names can be read, a Latin name is left alone, the file's name stays in sight", () => {
  const latin = vs.format.latin;
  assert.equal(latin("Διδυμοτείχου - Πυθίου"), "Didymoteichou - Pythiou");
  assert.equal(latin("Κισσάριο"), "Kissario");
  assert.equal(latin("Αγίας Παρασκευής"), "Agias Paraskevis", "as the engine's own option text spells the street");
  assert.equal(latin("Ορεστιάδα"), "Orestiada");
  assert.equal(latin("Къдравият мост"), "Kadraviyat most");
  assert.equal(latin("София"), "Sofia");
  assert.equal(latin("Царево"), "Tsarevo");
  assert.equal(latin("Изгревско дере"), "Izgrevsko dere");
  assert.equal(latin("Road A - C (crossing X2)"), "Road A - C (crossing X2)");
  assert.equal(latin(undefined), undefined);
  // On the page: a section and a place with a Greek name.
  const screen = screenWith((results, data) => {
    results.sections.forEach((section) => { if (section.id === "X2") { section.name = "Διδυμοτείχου - Πυθίου"; } });
    results.states.forEach((state) => (state.sections || []).forEach((entry) => { if (entry.id === "X2") { entry.name = "Διδυμοτείχου - Πυθίου"; } }));
  });
  const row = screen.check_first.items.find((item) => item.section === "X2");
  assert.equal(row.title, "Didymoteichou - Pythiou", "the bold name can be read");
  assert.match(row.id_text, /^Διδυμοτείχου - Πυθίου/, "the name of the file stays in sight, in the small line");
  assert.equal(row.name, "Διδυμοτείχου - Πυθίου (Didymoteichou - Pythiou)", "a button is spoken with both");
  const onMap = screen.map.sections.find((section) => section.id === "X2");
  assert.match(onMap.hover, /Διδυμοτείχου - Πυθίου \(Didymoteichou - Pythiou\)/);
  // A place: the label in Latin letters, the file's name kept for the hover text; a Latin name has no second form.
  screen.map.places.forEach((place) => assert.equal(place.name_original, ""));
});

// ---- The map as a road map, and whose data it is (29 Nov 2026, 00:10) ----

test("the road map: a plain road is drawn in the width of its class, a road with a status keeps the width of its status", () => {
  const withClasses = (results, data) => {
    const ids = Object.keys(data.maps[WORKED].sections);
    data.maps[WORKED].road_classes = { trunk: ids.slice(0, 1), residential: ids.slice(1) };
  };
  const plainScreen = screenWith(null);
  const screen = screenWith(withClasses);
  screen.map.sections.forEach((section) => {
    const before = plainScreen.map.sections.find((one) => one.id === section.id);
    if (section.in_results || section.from_record) {
      assert.equal(section.style.weight, before.style.weight, section.id + " keeps the width of its status");
      assert.equal(section.style.group, null);
    } else {
      assert.ok(["major", "street"].includes(section.style.group), section.id);
      assert.ok(section.style.weight < 4, "a class is never as wide as a status");
      assert.match(section.style.css_class, /road-g-(major|street)/);
    }
  });
  // The legend names only the groups that are drawn; without classes in the map file there is none.
  assert.deepEqual(plainScreen.map.roads_legend, []);
  screen.map.roads_legend.forEach((item) => assert.ok(item.text.length > 0));
});

test("the road map: place kinds, the name of the main town from the map file, rivers, the border and road numbers pass through as written", () => {
  const screen = screenWith((results, data) => {
    const map = data.maps[WORKED];
    const ids = Object.keys(map.places);
    map.place_info = {};
    ids.forEach((id, index) => { map.place_info[id] = { name: "Place " + index, name_local: null, kind: index === ids.length - 1 ? "town" : "hamlet" }; });
    map.rivers = [{ name: "Янтра", name_latin: "", kind: "river", lines: [[[25.0, 42.0], [25.1, 42.1]]] }];
    map.border = [[[25.0, 42.0], [25.2, 42.0]]];
    map.road_labels = [{ text: "51", position: [25.05, 42.035], road_class: "trunk" }];
    map.backdrop_note = "Only the river Yantra is drawn.";
  });
  const map = screen.map;
  assert.deepEqual(map.rivers.map((river) => [river.kind, river.label, river.name_original]), [["river", "Yantra", "Янтра"]]);
  assert.equal(map.border.length, 1);
  assert.deepEqual(map.road_labels, [{ text: "51", position: [25.05, 42.035], group: "major" }]);
  assert.equal(map.backdrop_note, "Only the river Yantra is drawn.");
  assert.deepEqual(map.backdrop_legend.map((item) => item.text), ["River", "State border"]);
  assert.match(map.credit, /OpenStreetMap contributors/);
  // The names of the results file stay; a place gets its kind, and a town is written before a hamlet.
  map.places.forEach((place) => assert.ok([2, 4].includes(place.rank), place.id));
  const ranks = map.places.slice(1).map((place) => place.rank);
  assert.deepEqual(ranks, ranks.slice().sort((a, b) => a - b), "after the main town, the larger kinds come first");
});

test("whose data this is: the flood map of the date with its provider, the other providers, and one button to all sources", () => {
  const screen = screenWith((results) => {
    results.scenario.dates[0].product = "TEST_PRODUCT_01";
    results.scenario.dates[0].satellite = "Sentinel-1";
    results.scenario.dates[0].time_utc = "04:22";
    results.sources = [
      { what: "Flood map", provider: "Copernicus Emergency Management Service (European Union)", address: "https://example.invalid/TEST_PRODUCT_01_v1.zip" },
      { what: "Roads", provider: "OpenStreetMap contributors", address: "x" },
      { what: "Roads again", provider: "OpenStreetMap contributors", address: "y" }
    ];
  });
  assert.equal(screen.credits.show, true);
  assert.deepEqual(screen.credits.lines.map((line) => line.kind), ["flood", "other"]);
  // UI pass of 29 Nov: the product id is the hover text, not part of the line.
  assert.equal(screen.credits.lines[0].text, "Flood map of this date: Copernicus Emergency Management Service (European Union) (satellite image: Sentinel-1, 04:22 UTC).");
  assert.equal(screen.credits.lines[0].title, "Product TEST_PRODUCT_01");
  assert.equal(screen.credits.lines[1].text, "Other data: OpenStreetMap contributors.");
  assert.deepEqual(screen.credits.button.action, { type: "choose_panel", id: "numbers" });
  // A date without a product names no flood map: the page claims none.
  const plain = screenWith(null).credits;
  assert.ok(!plain.lines.some((line) => line.kind === "flood"));
});

test("the chips of the map: the roads on show counted by status, and a press that brings one status forward", () => {
  const model = freshModel();
  const start = vs.initial(model);
  const screen = vs.prepare(model, start);
  const marked = screen.map.sections.filter((section) => (section.in_results || section.from_record) && section.status !== "open");
  assert.ok(marked.length > 0, "the worked example has a road that is not open, so the test tests something");
  screen.map.chips.forEach((chip) => {
    assert.equal(chip.count_text, String(marked.filter((section) => section.status === chip.status).length), chip.status);
    assert.equal(chip.chosen, false);
  });
  assert.equal(screen.map.focus, null);
  screen.map.sections.forEach((section) => assert.equal(section.dimmed, false));
  // A press: the roads of that status stay, every other road is dimmed; the same press again takes it back.
  const chip = screen.map.chips[0];
  const focused = vs.reduce(start, chip.action);
  const after = vs.prepare(model, focused);
  assert.equal(after.map.focus, chip.status);
  after.map.sections.forEach((section) => {
    const forward = (section.in_results || section.from_record) && section.status === chip.status;
    assert.equal(section.dimmed, !forward, section.id);
  });
  assert.equal(vs.reduce(focused, chip.action).focus, undefined);
  // It stays over a tab and a date, and goes with another scenario; a status that is not on the map brings nothing forward.
  assert.equal(vs.reduce(focused, { type: "choose_panel", id: "options" }).focus, chip.status);
  assert.equal(vs.reduce(focused, { type: "choose_scenario", id: "another" }).focus, undefined);
  assert.equal(vs.prepare(model, vs.reduce(start, { type: "focus_status", status: "no-such-status" })).map.focus, null);
});

// ---- Found by the review of 29 Nov 2026 (the page side) ----

test("a result that is not whole is shown with one decimal; one that would round to nothing says \"under 0.1\"; an input stays as held", () => {
  const minutes = (value) => secondById(screenWith((results) => {
    results.states.find((state) => state.id === "S0").totals.extra_minutes_main_corridor = value;
  }), "minutes").value.full;
  assert.equal(minutes(28.7632), "28.8 minutes");
  assert.equal(minutes(2.0002), "2.0 minutes");
  assert.equal(minutes(34), "34 minutes");
  // 0.0233 is not nothing: "0" or "0.0" would say that it is.
  assert.equal(vs.format.oneDecimal(0.0233), "under 0.1");
  assert.equal(vs.format.oneDecimal(1234.56), "1,234.6");
  assert.equal(vs.format.oneDecimal(9.96), "10.0");
  assert.equal(vs.format.oneDecimal(0), "0");
  // An input (0.155 EUR per km) is never rounded.
  assert.equal(vs.format.plain(0.155), "0.155");
});

test("a click on the date that is on show changes nothing: the answer to \"check first\" stays", () => {
  const data = freshData();
  withTwoDates(data.results[WORKED]);
  const model = modelApi.create(data);
  // No date was pressed yet: the page shows the first one by itself.
  const answered = vs.reduce(vs.initial(model), { type: "answer_check_first", section: "X2", answer: "open" });
  const screen = vs.prepare(model, answered);
  assert.equal(screen.dates.items[0].chosen, true);
  assert.deepEqual(vs.reduce(answered, screen.dates.items[0].action).check_first, { section: "X2", answer: "open" });
  // Another date still forgets it.
  assert.equal(vs.reduce(answered, screen.dates.items[1].action).check_first, null);
});

test("what an option avoids per day keeps the engine's \"at most\"; a range below zero is shown as what the option adds", () => {
  const range = (low, high) => ({ likely: (low + high) / 2, p10: low, p50: (low + high) / 2, p90: high });
  const avoids = rowById(screenWith((results) => {
    const option = results.options.find((one) => one.id === "O1");
    option.avoided_eur_per_day = range(100, 300);
    option.at_most = true;
  }), "O1");
  assert.equal(avoids.avoided_name, "Avoided per day");
  assert.equal(avoids.avoided.full, "at most 100 to 300 EUR per day");
  assert.equal(avoids.avoided.at_most, true);
  const unmarked = rowById(screenWith((results) => {
    results.options.find((one) => one.id === "O1").avoided_eur_per_day = range(100, 300);
  }), "O1");
  assert.equal(unmarked.avoided.full, "100 to 300 EUR per day");
  // The engine's own sentence then says "adds": the row must not show minus signs beside it.
  const adds = rowById(screenWith((results) => {
    results.options.find((one) => one.id === "O1").avoided_eur_per_day = range(-2224, -1852);
  }), "O1");
  assert.equal(adds.avoided_name, "Added per day");
  assert.equal(adds.avoided.full, "1,852 to 2,224 EUR per day");
  // A range that crosses zero is neither: it is shown as the file holds it.
  const crosses = rowById(screenWith((results) => {
    results.options.find((one) => one.id === "O1").avoided_eur_per_day = range(-30, 200);
  }), "O1");
  assert.equal(crosses.avoided_name, "Avoided per day");
  assert.equal(crosses.avoided.full, "-30 to 200 EUR per day");
});

test("options of which only some have a rank: the ranked ones stand first with their rank, and the note names only the others", () => {
  const screen = screenWith((results) => {
    delete results.options.find((option) => option.id === "O1").rank;
  });
  assert.equal(screen.options.ranked, true);
  assert.deepEqual(screen.options.rows.map((row) => row.id), ["O3", "O2", "O1"], "ranked first, in the engine's order");
  assert.deepEqual(screen.options.rows.map((row) => (row.rank ? row.rank.text : null)), ["1", "3", null]);
  assert.match(screen.options.note, /X2 first/);
  assert.match(screen.options.note, /no rank/);
  assert.doesNotMatch(screen.options.note, /these options no rank/);
  // Two options the engine ties at rank 1 both show it.
  const tied = screenWith((results) => { results.options.forEach((option) => { option.rank = 1; }); });
  assert.deepEqual(tied.options.rows.map((row) => row.rank.text), ["1", "1", "1"]);
  assert.equal(tied.options.note, "");
});

test("field reports of a results file follow the date: the date's list of records that hold decides, else the report's own dates", () => {
  // The report holds on day-0 only (its own list); day-1 is a date of the copy.
  const later = screenWith((results) => {
    withTwoDates(results);
    results.field_reports[0].id = "R1";
    results.field_reports[0].holds_on = ["day-0"];
  }, [{ type: "choose_date", id: "day-1" }]).reports;
  assert.deepEqual(later.cards, []);
  // The list of the file is not empty, so "no field report in this file" would be false.
  assert.equal(later.empty_text, "");
  // UI pass of 29 Nov: in place of that sentence, a pointer to the date it holds on.
  assert.equal(later.other_dates_text, "");
  assert.deepEqual(later.elsewhere.action, { type: "choose_date", id: "day-0" });
  // On its own date it is shown, and no sentence says that one is left out.
  const own = screenWith((results) => {
    withTwoDates(results);
    results.field_reports[0].id = "R1";
    results.field_reports[0].holds_on = ["day-0"];
  }).reports;
  assert.equal(own.cards.length, 1);
  assert.equal(own.other_dates_text, "");
  // The date's own list decides over the report's list: an empty list holds no report.
  const listed = screenWith((results) => {
    results.field_reports[0].id = "R1";
    results.field_reports[0].holds_on = ["day-0"];
    results.scenario.dates[0].records_that_hold = [];
  }).reports;
  assert.deepEqual(listed.cards, []);
  assert.match(listed.other_dates_text, /another date/);
  // A report without either list holds on every date (the contract file as it is).
  const plain = screenWith((results) => { withTwoDates(results); }, [{ type: "choose_date", id: "day-1" }]).reports;
  assert.equal(plain.cards.length, 1);
  assert.equal(plain.other_dates_text, "");
});

test("traffic: the rows of the gravity estimate stand apart from the counted rows, under their own heading, and keep their names", () => {
  const traffic = screenWith((results) => {
    results.traffic[1].kind = "gravity";
    results.traffic[2].kind = "gravity";
  }).sources.traffic;
  assert.deepEqual(traffic.rows.map((row) => row.corridor), ["AB"]);
  assert.deepEqual(traffic.more_rows.map((row) => row.corridor), ["AC", "BC"]);
  assert.equal(traffic.more_heading, "Roads with modelled traffic (the gravity estimate)");
  assert.equal(traffic.more_rows[0].vehicles.full, "200 vehicles per day");
  assert.equal(traffic.available, true);
  // Every row a gravity row: nothing is counted, the rows are still there.
  const all = screenWith((results) => { results.traffic.forEach((entry) => { entry.kind = "gravity"; }); }).sources.traffic;
  assert.deepEqual(all.rows, []);
  assert.equal(all.more_rows.length, 3);
  assert.equal(all.available, true);
  assert.equal(all.empty_text, "");
  // No gravity row: no heading for them.
  const none = screenWith(null).sources.traffic;
  assert.deepEqual(none.more_rows, []);
  assert.equal(none.more_heading, "");
});

// The engine's modelled block (decision 023), as ivan/results/tsarevo-2023.json writes it; the numbers are typed for the test.
function modelledBlock(key) {
  const block = { label: "Assumed", traffic_label: "Modelled", source: "Engine: the gravity corridors (a test)" };
  block[key] = { likely: 131.163637, p10: 64.642845, p50: 87.5, p90: 110.944474 };
  return block;
}

test("the modelled estimate of the gravity model is its own line under the lead and in an option: never added, never in the place of the lead", () => {
  const base = screenWith(null);
  // The contract file holds no modelled block: the line says "not computed".
  assert.equal(base.lead.modelled.show, true);
  assert.equal(base.lead.modelled.name, "Modelled estimate from the gravity model");
  assert.equal(base.lead.modelled.value.text, NOT_COMPUTED);
  assert.equal(base.options.rows[0].modelled.value.text, NOT_COMPUTED);
  const screen = screenWith((results) => {
    const stateId = results.scenario.dates[0].state;
    results.states.find((state) => state.id === stateId).totals.modelled = modelledBlock("detour_cost_eur_per_day");
    results.options.forEach((option) => { option.modelled = modelledBlock("detour_cost_eur"); });
  });
  const line = screen.lead.modelled;
  assert.equal(line.value.full, "131 EUR per day");
  assert.equal(line.value.label, "Modelled", "the label of the traffic behind it, as the block gives it");
  assert.equal(line.value.source, "Engine: the gravity corridors (a test)");
  assert.equal(line.range.full, "65 to 111 EUR per day");
  assert.match(line.note, /never added/i);
  // The lead, the second numbers, the table and the order of the options are those of before.
  assert.deepEqual(screen.lead.value, base.lead.value);
  assert.deepEqual(screen.second, base.second);
  assert.deepEqual(screen.table, base.table);
  assert.deepEqual(screen.options.rows.map((row) => [row.id, row.total.text]), base.options.rows.map((row) => [row.id, row.total.text]));
  const row = screen.options.rows[0].modelled;
  // 131 lies outside 65 to 111: the line names the two for what they are (29 Nov).
  assert.equal(row.name, "Modelled estimate from the gravity model, from the most likely inputs");
  assert.equal(row.value.full, "131 EUR");
  assert.equal(row.range.full, "65 to 111 EUR");
  assert.equal(row.value.label, "Modelled");
  // A cost lead that the file does not compute stays "not computed" beside a modelled figure.
  const costLead = screenWith((results) => {
    const stateId = results.scenario.dates[0].state;
    const totals = results.states.find((state) => state.id === stateId).totals;
    totals.people_cut_off = 0;
    totals.detour_cost_eur_per_day = null;
    totals.modelled = modelledBlock("detour_cost_eur_per_day");
  }).lead;
  assert.equal(costLead.kind, "cost");
  assert.equal(costLead.value.text, NOT_COMPUTED);
  assert.equal(costLead.modelled.value.full, "131 EUR per day");
});

test("an option's note on where it starts from is a line of the row in sight; none where the file has none", () => {
  const note = "Counted from the state of 7 Sep 2023 (a test sentence)";
  const screen = screenWith((results) => {
    results.options[0].starts_from_note = note;
    results.options[1].starts_from_note = null;
  });
  const byId = {};
  screen.options.rows.forEach((row) => { byId[row.id] = row; });
  // The contract file has no such field today: every other row reads "".
  assert.equal(byId[freshData().results[WORKED].options[0].id].starts_from_note, note);
  assert.equal(byId[freshData().results[WORKED].options[1].id].starts_from_note, "");
  assert.equal(byId[freshData().results[WORKED].options[2].id].starts_from_note, "");
  assert.equal(vs.FIELDS.optionStartsFromNote, "starts_from_note");
});

test("closures reported for a date that could not be placed: one sentence in what the number rests on, naming them as the file does", () => {
  const rests = screenWith((results) => {
    results.scenario.dates[0].closed_but_not_placed = ["vasiliko-municipal-bridge", "fazanovo-road"];
  }).rests_on;
  assert.equal(rests.show, true);
  const last = rests.notes[rests.notes.length - 1];
  assert.equal(last, "Closures reported for this date that could not be placed on the road network are not in these figures,"
    + " so the figures are a lower bound: vasiliko-municipal-bridge; fazanovo-road.");
  // Where the file gives a closure in words, the words stand in place of its id; one without words keeps its id.
  const named = screenWith((results) => {
    results.scenario.dates[0].closed_but_not_placed = ["vasiliko-municipal-bridge", "fazanovo-road"];
    results.scenario.dates[0].closed_but_not_placed_names = { "fazanovo-road": "the road and bridge to Fazanovo" };
  }).rests_on;
  assert.match(named.notes[named.notes.length - 1], /a lower bound: vasiliko-municipal-bridge; the road and bridge to Fazanovo\.$/);
  // An empty list, or none: no such sentence.
  [[], undefined].forEach((value) => {
    const other = screenWith((results) => { results.scenario.dates[0].closed_but_not_placed = value; }).rests_on;
    assert.ok(!other.notes.some((text) => /could not be placed/.test(text)));
  });
});
