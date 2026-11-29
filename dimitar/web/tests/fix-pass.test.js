// What it does: tests the fixes of the by-eye walk of 29 Nov 2026 in the
//   screen object: a corridor named in words and never by node ids; a second
//   number the file does not hold leaves the list; one name for the output
//   ceiling; the lead number keeps the figure from before an answer; on a
//   hypothetical scenario "What this number rests on" claims no satellite look;
//   the satellite plot of a field report carries a key.
// What it reads: contracts/worked-example.results.json and its map (copies,
//   changed inside each test); dimitar/web/js/model.js and viewstate.js.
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

function screenWith(change, actions) {
  const data = { order: [WORKED], results: {}, maps: {} };
  data.results[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example.results.json"));
  data.maps[WORKED] = readJson(path.join(ROOT, "contracts", "worked-example", "map.json"));
  if (change) { change(data.results[WORKED]); }
  const model = modelApi.create(data);
  let choices = vs.initial(model);
  (actions || []).forEach((action) => { choices = vs.reduce(choices, action); });
  return vs.prepare(model, choices);
}

test("a corridor whose ends are node ids is named in words from its road id; the ids are hover only", () => {
  const screen = screenWith((results) => {
    results.traffic[0].corridor = "road-i-5-gabrovo-shipka";
    results.traffic[0].from = "node-31058174";
    results.traffic[0].to = "node-323351236";
  });
  const rows = screen.sources.traffic.rows.concat(screen.sources.traffic.more_rows);
  const row = rows.find((entry) => entry.corridor === "road-i-5-gabrovo-shipka");
  assert.equal(row.name, "Road I-5, Gabrovo to Shipka");
  assert.match(row.name_title, /node-31058174 to node-323351236/);
});

test("a road id without a Roman class is named too; an id of another shape is kept as it is", () => {
  const screen = screenWith((results) => {
    results.traffic[0].corridor = "road-51-soufli-didymoteicho";
    results.traffic[0].from = "node-1";
    results.traffic[0].to = "node-2";
    results.traffic[1].corridor = "gravity-node-1-node-2";
    results.traffic[1].from = "node-1";
    results.traffic[1].to = "node-2";
  });
  const rows = screen.sources.traffic.rows.concat(screen.sources.traffic.more_rows);
  assert.equal(rows.find((entry) => entry.corridor === "road-51-soufli-didymoteicho").name, "Road 51, Soufli to Didymoteicho");
  const other = rows.find((entry) => entry.corridor === "gravity-node-1-node-2");
  assert.equal(other.name, "gravity-node-1-node-2");
  assert.doesNotMatch(other.name, /: node-/);
});

test("a second number the file does not hold for the date leaves the list", () => {
  const screen = screenWith((results) => {
    results.states.forEach((state) => { delete state.totals.vehicles_per_day_with_no_route; });
  });
  assert.equal(screen.second.some((item) => item.id === "no_route"), false);
  assert.equal(screen.second.some((item) => item.value.computed === false), false);
});

test("the output ceiling has one name in the second numbers, the options and the table", () => {
  const screen = screenWith();
  const exposed = screen.second.find((item) => item.id === "exposed");
  assert.equal(exposed.name, "Output at risk, at most");
  assert.equal(exposed.ceiling, true);
  const option = screen.options.rows.find((row) => row.exposed);
  assert.equal(option.exposed.name, "Output at risk, at most");
});

test("after an answer, the lead keeps the figure from before the answer beside it", () => {
  const before = screenWith();
  assert.equal(before.lead.before_text, "");
  const after = screenWith(null, [{ type: "answer_check_first", section: "X2", answer: "open" }]);
  assert.equal(after.lead.before_text, "700 people cut off before your answer");
  assert.equal(after.case_line.before_text, "700 people cut off before your answer");
});

test("on a hypothetical scenario the unclear-section note claims no satellite look", () => {
  const toModelled = (results) => {
    results.states.forEach((state) => {
      (state.sections || []).forEach((row) => { if (row.status === "unclear") { row.evidence = "modelled"; } });
    });
    (results.sections || []).forEach((row) => { if (row.status === "unclear") { row.evidence = "modelled"; } });
  };
  // With the bar of the people in doubt (S0 of the kept example), the note stands at the bar, not in rests_on.
  const screen = screenWith(toModelled);
  const note = screen.lead.in_doubt.note;
  assert.match(note, /^1 road section stands in modelled water and counts as closed until someone checks it\./);
  assert.doesNotMatch(note, /satellite/);
  assert.ok(!screen.rests_on.notes.some((text) => /modelled water/.test(text)), "the note is said once");
  // Without the block, the same note stands first in rests_on.
  const plain = screenWith((results) => { toModelled(results); results.states.forEach((state) => { if (state.totals) { delete state.totals.lead_in_doubt; } }); });
  assert.equal(plain.lead.in_doubt, undefined);
  assert.equal(plain.rests_on.notes[0], note);
});

test("the satellite plot of a field report has a key in words", () => {
  const screen = screenWith((results) => {
    results.field_reports[0].sky = {
      time: "10:00", complete: true, receiver_hdop: null, label: "Observed", source: "test",
      satellites: [{ system: "Galileo", id: 1, used: true, elevation_deg: 40, azimuth_deg: 90, frequency: "E1" }]
    };
  });
  const card = screen.reports.cards.find((entry) => entry.sky);
  assert.equal(card.sky.key_text, "◆ Galileo · ● other systems · hollow = not used");
});

// ---- The other end of the detour cost (the engine's state_all_unclear_open; first written by gpenchev) ----

function otherEnd(results, lower) {
  // The figures are set here, so that the test does not rest on which states the example happens to hold.
  const own = results.states.find((state) => state.id === results.scenario.dates[0].state);
  const other = results.states.find((state) => state.id !== own.id);
  own.totals.detour_cost_eur_per_day.likely = lower ? 4500 : 1200;
  other.totals.detour_cost_eur_per_day.likely = lower ? 1200 : 4500;
  results.scenario.dates[0].state_all_unclear_open = other.id;
  return { own: own.totals.detour_cost_eur_per_day.likely, other: other.totals.detour_cost_eur_per_day.likely };
}

test("the other end of the detour cost is said from the file's two figures; the page computes neither", () => {
  let figures = null;
  const screen = screenWith((results) => { figures = otherEnd(results, true); });
  const note = screen.rests_on.notes.find((text) => /every unclear section turned out to be open/.test(text));
  assert.ok(note, "the note is there: " + screen.rests_on.notes.join(" | "));
  const whole = (number) => String(Math.round(number)).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  assert.ok(note.includes("would be " + whole(figures.other) + " EUR per day, against " + whole(figures.own) + " EUR per day"), note);
  assert.match(note, /lies between the two/);
});

test("no other end is said when the file names none, when it is not the lower figure, or while an answer is on show", () => {
  const none = screenWith((results) => { delete results.scenario.dates[0].state_all_unclear_open; });
  const same = screenWith((results) => { otherEnd(results, false); });
  const said = (screen) => screen.rests_on.notes.some((text) => /turned out to be open/.test(text));
  assert.equal(said(none), false);
  assert.equal(said(same), false);
  let section = null;
  const answered = screenWith((results) => {
    otherEnd(results, true);
    section = results.check_first[0].section;
  });
  assert.equal(said(answered), true, "before the answer it is said");
  const after = vsAnswered(section);
  assert.equal(said(after), false, "with an answer on show it is not");
});

function vsAnswered(section) {
  return screenWith((results) => {
    otherEnd(results, true);
  }, [{ type: "answer_check_first", section: section, answer: "open" }]);
}

// ---- A scenario with what-if dates opens on the first of them (a reviewer of 29 Nov 2026 opened the
// ---- hypothetical scenario on its baseline, read 0 EUR, and took the whole scenario for zeros) ----

test("a scenario opens on its first what-if date where it has one; an address that names a date still wins", () => {
  const twoDates = (results) => {
    results.scenario.dates.push({
      id: "later", label: "A what-if day", state: results.scenario.dates[0].state,
      what_if: { kind: "flood-map", premise: "A stated what-if.", label: "Assumed", source: "the test" }
    });
  };
  assert.equal(screenWith(twoDates).chosen.date, "later");
  const first = screenWith(null).chosen.date;
  assert.equal(screenWith(twoDates, [{ type: "choose_date", id: first }]).chosen.date, first);
  // No what-if date: the first date, as before.
  assert.equal(screenWith((results) => {
    results.scenario.dates.push({ id: "later", label: "Another day", state: results.scenario.dates[0].state });
  }).chosen.date, first);
});
