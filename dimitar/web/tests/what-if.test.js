// What it does: tests what the view state prepares for a what-if date (a date
//   of the results file that states a river rise, requirement P4 of
//   our requirements) and the last raw ids and loose wording of the screen: the
//   line of the case under an answer, a modelled line whose main figure lies
//   outside its own range, and the roads of a step of an option.
// What it reads: contracts/worked-example.results.json and its map (copies,
//   changed inside each test); dimitar/web/tests/what-if.before.json (the parts
//   of the screen that the what-if change touches, written from the unchanged
//   contract file BEFORE that change was made); dimitar/web/js/model.js and
//   dimitar/web/js/viewstate.js.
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

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, "utf8"));
}

function freshData() {
  const data = { order: [WORKED], results: {}, maps: {} };
  data.results[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example.results.json"));
  data.maps[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example", "map.json"));
  return data;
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

function stateOf(results, id) {
  return results.states.find((state) => state.id === id);
}

function sectionOf(results, stateId, sectionId) {
  return stateOf(results, stateId).sections.find((section) => section.id === sectionId);
}

const PREMISE = "Owner's what-if: the Yantra 2 m above its usual level (no forecast behind it)";
function withWhatIf(block) {
  return (results) => { results.scenario.dates[0].what_if = block; };
}
const WHAT_IF = { river_rise_m: 2.0, label: "Assumed", source: PREMISE };
const ANSWER_X2_CLOSED = { type: "answer_check_first", section: "X2", answer: "closed" };

// ---------------------------------------------------------------------------
// Task 1: the what-if date
// ---------------------------------------------------------------------------

test("a what-if date carries the mark 'What-if' on its date button", () => {
  const screen = screenWith(withWhatIf(WHAT_IF));
  assert.equal(screen.dates.items[0].what_if, true);
  assert.equal(screen.dates.items[0].mark, "What-if");
});

test("the premise is one sentence in sight under the lead, built from the file's number", () => {
  const sentence = (rise) => screenWith(withWhatIf({ river_rise_m: rise, label: "Assumed", source: PREMISE })).lead.what_if.text;
  assert.equal(sentence(2.0), "What-if: the river stands 2 m above its usual level. Not a forecast, and not a flood that happened.");
  assert.equal(sentence(2.5), "What-if: the river stands 2.5 m above its usual level. Not a forecast, and not a flood that happened.");
  assert.equal(sentence(1), "What-if: the river stands 1 m above its usual level. Not a forecast, and not a flood that happened.");
  const rise = screenWith(withWhatIf(WHAT_IF)).lead.what_if.value;
  assert.equal(rise.computed, true);
  assert.equal(rise.full, "2 m");
  assert.equal(rise.label, "Assumed");
  assert.equal(rise.source, PREMISE);
});

// Changed on purpose by the UI pass of 29 Nov: the premise stands as the
// stamp at the lead number, with its label and source as hover text, and is
// no longer repeated in "rests on".
test("'What this number rests on' no longer repeats the premise; the stamp's hover holds its label and source", () => {
  const screen = screenWith(withWhatIf(WHAT_IF));
  assert.equal(screen.rests_on.notes.some((text) => text.indexOf(PREMISE) !== -1), false);
  assert.match(screen.lead.what_if.value.title, /Assumed/);
  assert.ok(screen.lead.what_if.value.title.indexOf(PREMISE) !== -1);
});

test("the hover text of the lead number does not change on a what-if date", () => {
  assert.equal(screenWith(withWhatIf(WHAT_IF)).lead.value.title, screenWith(null).lead.value.title);
});

test("a malformed premise reads 'not computed', never a default", () => {
  const bad = [
    { label: "Assumed", source: PREMISE },
    { river_rise_m: "2", label: "Assumed", source: PREMISE },
    { river_rise_m: 0, label: "Assumed", source: PREMISE },
    { river_rise_m: -1, label: "Assumed", source: PREMISE },
    { river_rise_m: null, label: "Assumed", source: PREMISE },
    "the river two metres up"
  ];
  bad.forEach((block) => {
    const screen = screenWith(withWhatIf(block));
    assert.equal(screen.dates.items[0].mark, "What-if", JSON.stringify(block));
    assert.equal(screen.lead.what_if.value.computed, false, JSON.stringify(block));
    assert.equal(screen.lead.what_if.text,
      "What-if: the river rise of this date: not computed. Not a forecast, and not a flood that happened.");
    assert.doesNotMatch(screen.lead.what_if.text, /\d/);
  });
});

test("a date without the block looks exactly as before the change (dates, lead, rests_on)", () => {
  const before = readJson(path.join(__dirname, "what-if.before.json"));
  // The fix pass of 29 Nov added the lead's figure from before an answer; it
  // is pinned here and kept out of the comparison with the older snapshot.
  const beforeText = { plain: "", "X2:open": "700 people cut off before your answer", "X2:closed": "" };
  // The older snapshot predates the bar of the people in doubt: drop its block so the unclear note stays in rests_on.
  const withoutInDoubt = (results) => { delete stateOf(results, "S0").totals.lead_in_doubt; };
  Object.keys(before).forEach((view) => {
    const screen = screenWith(withoutInDoubt, before[view].actions);
    const lead = JSON.parse(JSON.stringify(screen.lead));
    assert.equal(lead.before_text, beforeText[view], view);
    delete lead.before_text;
    // Under an answer the sentence of the lead names the roads (task 2a,
    // tested below); every other part is pinned as it was.
    if (view !== "plain") { delete lead.sentence; }
    assert.deepEqual(screen.dates, before[view].dates, view);
    assert.deepEqual(lead, before[view].lead, view);
    assert.deepEqual(screen.rests_on, before[view].rests_on, view);
  });
});

// ---------------------------------------------------------------------------
// Task 2a: the line of the case under an answer
// ---------------------------------------------------------------------------

// The worked example with X2 unnamed, and the state of the answer "X2
// confirmed closed" named as the engine names it when its listing is too long.
function unnamedX2(results) {
  delete sectionOf(results, "S0", "X2").name;
  const entry = results.check_first.find((one) => one.section === "X2");
  stateOf(results, entry.if_closed.state).name = "the unnamed section X2: confirmed closed";
}

test("the line of the case names the unnamed road as its row does, with the id in the hover only", () => {
  const screen = screenWith(unnamedX2, [ANSWER_X2_CLOSED]);
  assert.equal(screen.case_line.text, "On show: your answer, 'Unnamed road' confirmed closed. "
    + "This is a result prepared by the calculation for that answer, not a field report.");
  assert.match(screen.case_line.title, /X2/);
  assert.doesNotMatch(screen.lead.sentence, /X2|unnamed section/);
});

test("the line of the case says the answer once, also for a named road", () => {
  const screen = screenWith(null, [ANSWER_X2_CLOSED]);
  assert.equal(screen.case_line.text, "On show: your answer, 'Road A - C (crossing X2)' confirmed closed. "
    + "This is a result prepared by the calculation for that answer, not a field report.");
  assert.equal(screen.lead.sentence,
    "The day after the flood. Road A - B (crossing X1) confirmed closed, Road A - C (crossing X2) confirmed closed.");
});

// ---------------------------------------------------------------------------
// Task 2b: a modelled line whose main figure lies outside its own range
// ---------------------------------------------------------------------------

function withModelled(likely) {
  return (results) => {
    stateOf(results, "S0").totals.modelled = {
      detour_cost_eur_per_day: { likely: likely, p10: 2251, p90: 4027 },
      label: "Modelled", source: "the gravity model"
    };
  };
}

test("a main figure outside its range is not called 'low to high'", () => {
  const line = screenWith(withModelled(4688)).lead.modelled;
  assert.equal(line.name, "Modelled estimate from the gravity model, from the most likely inputs");
  assert.equal(line.range_name, "in the runs of the calculation");
  assert.equal(line.value.text, "4,688");
  assert.equal(line.range.text, "2,251 to 4,027");
  assert.match(line.value.title, /most likely/);
  assert.match(line.range.title, /most likely/);
});

test("a main figure inside its range keeps the line as it was", () => {
  const line = screenWith(withModelled(3000)).lead.modelled;
  assert.deepEqual(Object.keys(line).sort(), ["name", "note", "range", "range_name", "show", "value"]);
  assert.equal(line.name, "Modelled estimate from the gravity model");
  assert.equal(line.range_name, "low to high");
  assert.equal(line.value.title, "Modelled. Source: the gravity model");
});

// ---------------------------------------------------------------------------
// Task 2c: the roads of a step of an option
// ---------------------------------------------------------------------------

function firstPlan(screen) {
  return screen.options.rows.find((row) => row.id === "O1").plan;
}

test("a step names its roads by the names of the date, with the engine's text in the hover", () => {
  const step = firstPlan(screenWith(null))[0];
  assert.equal(step.sets_text, "Roads in this step: Road A - B (crossing X1) closed, Road A - C (crossing X2) closed.");
  assert.match(step.sets_title, /X1 closed, X2 closed/);
});

test("a road without a name is 'an unnamed road section'; no name is guessed", () => {
  // The engine writes null for a road without a name.
  const step = firstPlan(screenWith((results) => { sectionOf(results, "S0", "X1").name = null; }))[0];
  assert.equal(step.sets_text, "Roads in this step: an unnamed road section closed, Road A - C (crossing X2) closed.");
  assert.doesNotMatch(step.sets_text, /X1 closed/);
  // A row of the date that carries no name field at all: the page does not
  // know the name, so the engine's words stay.
  const unknown = firstPlan(screenWith((results) => { delete sectionOf(results, "S0", "X1").name; }))[0];
  assert.equal(unknown.sets_text, "Roads in this step: X1 closed, X2 closed.");
});

test("a state name that is not a listing of the date's sections stays as written", () => {
  const plan = firstPlan(screenWith((results) => {
    // The option O1 has the steps of the states S1 and S2.
    stateOf(results, "S1").name = "76 sections affected: 15 closed, 4 slow, 57 unclear";
    stateOf(results, "S2").name = "X1 slow, Y9 closed";
  }));
  assert.equal(plan[0].sets_text, "Roads in this step: 76 sections affected: 15 closed, 4 slow, 57 unclear.");
  assert.equal(plan[1].sets_text, "Roads in this step: X1 slow, Y9 closed.");
});

test("two sections of one name and status are said once, with their count", () => {
  const step = firstPlan(screenWith((results) => {
    sectionOf(results, "S0", "X1").name = "Road A - C (crossing X2)";
  }))[0];
  assert.equal(step.sets_text, "Roads in this step: Road A - C (crossing X2) closed (2 sections).");
});
