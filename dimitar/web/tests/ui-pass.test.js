// What it does: tests the screen object of the UI pass of 29 Nov (the design
//   plan of that day): the dates in labelled groups, the what-if stamp at the
//   lead number, the bar of the people in doubt, the field report shown on
//   another date, the plain rows of a wrong status in "check first", no raw
//   ids in the names of "check first", and the folds of the options. Each
//   part is guarded: without its field the screen stays as it was.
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

function stateOf(results, id) {
  return results.states.find((state) => state.id === id);
}

// Three dates in two groups: a baseline and two what-ifs of a flood map.
function withThreeDates(results) {
  const first = results.scenario.dates[0];
  first.short = "All open";
  first.group = "baseline";
  results.scenario.dates.push({ id: "f10", label: "What-if: the 10-year flood", short: "10-year", group: "flood-map", state: "S1" });
  results.scenario.dates.push({ id: "f100", label: "What-if: the 100-year flood", short: "100-year", group: "flood-map", state: "S6" });
  results.scenario.date_groups = [
    { id: "baseline", name: "Baseline" },
    { id: "flood-map", name: "Published flood map" },
    { id: "river-rise", name: "River rise", tag: "Illustration, not validated" }
  ];
}

// The same three dates without any of the new fields.
function withThreeDatesPlain(results) {
  results.scenario.dates.push({ id: "f10", label: "What-if: the 10-year flood", state: "S1" });
  results.scenario.dates.push({ id: "f100", label: "What-if: the 100-year flood", state: "S6" });
}

// ---------------------------------------------------------------------------
// 1. The dates in groups
// ---------------------------------------------------------------------------

test("dates without group fields: the screen object of the dates has no groups and no chosen label", () => {
  const dates = screenWith(withThreeDatesPlain).dates;
  assert.equal(Object.prototype.hasOwnProperty.call(dates, "groups"), false);
  assert.equal(Object.prototype.hasOwnProperty.call(dates, "chosen_label"), false);
  assert.equal(dates.items[1].main, "What-if: the 10-year flood");
});

test("dates with group fields: groups in the order of date_groups, short names on the buttons, the chosen label once", () => {
  const dates = screenWith(withThreeDates, [{ type: "choose_date", id: "f100" }]).dates;
  assert.deepEqual(dates.groups.map((group) => group.id), ["baseline", "flood-map"]);
  assert.equal(dates.groups[1].name, "Published flood map");
  assert.deepEqual(dates.groups[1].items.map((item) => item.main), ["10-year", "100-year"]);
  assert.equal(dates.groups[1].items[1].chosen, true);
  assert.equal(dates.chosen_label, "What-if: the 100-year flood");
  // The flat list stays, in the file's order, for the player and its slider.
  assert.deepEqual(dates.items.map((item) => item.main), ["All open", "10-year", "100-year"]);
  assert.equal(dates.items[1].group_start, true);
  assert.equal(dates.items[2].group_start, false);
});

test("a group with a tag is an illustration; its buttons lose the What-if sub-mark", () => {
  const dates = screenWith((results) => {
    withThreeDates(results);
    results.scenario.dates.push({ id: "r2", label: "What-if: river 2 m", short: "+2 m", group: "river-rise", state: "S2",
      what_if: { kind: "river-rise", river_rise_m: 2, label: "Assumed", source: "premise" } });
  }).dates;
  const rise = dates.groups[2];
  assert.equal(rise.tag, "Illustration, not validated");
  assert.equal(rise.illustration, true);
  assert.equal(dates.groups[0].illustration, false);
  assert.equal(rise.items[0].mark, undefined);
});

// ---------------------------------------------------------------------------
// 2. The what-if stamp
// ---------------------------------------------------------------------------

function withFloodMapWhatIf(results) {
  results.scenario.dates[0].what = "The long text of the date.";
  results.scenario.dates[0].what_if = {
    kind: "flood-map", return_period_years: 100, label: "Modelled", source: "JRC map",
    premise: "Not a forecast and not a flood that happened: the 100-year flood of the published map."
  };
}

test("a flood-map what-if gives the stamp, its premise as written and the long text in a fold", () => {
  const lead = screenWith(withFloodMapWhatIf).lead;
  assert.equal(lead.what_if.stamp, "What-if");
  assert.equal(lead.what_if.tag, null);
  assert.equal(lead.what_if.premise, "Not a forecast and not a flood that happened: the 100-year flood of the published map.");
  assert.equal(lead.what_if.more_heading, "About this what-if");
  assert.equal(lead.what_if.more_text, "The long text of the date.");
  // The grey line of the date no longer repeats it, and the premise note leaves "rests on".
  assert.equal(lead.sentence, "");
});

test("a river-rise what-if without a premise keeps today's sentence as its premise and carries the Illustration tag", () => {
  const screen = screenWith((results) => {
    results.scenario.dates[0].what_if = { kind: "river-rise", river_rise_m: 2, label: "Assumed", source: "premise" };
  });
  assert.equal(screen.lead.what_if.premise, "What-if: the river stands 2 m above its usual level. Not a forecast, and not a flood that happened.");
  assert.equal(screen.lead.what_if.tag, "Illustration, not validated");
  assert.equal(screen.rests_on.notes.some((note) => note.indexOf("not observed") !== -1), false);
});

test("a date without a what-if block keeps its lead sentence and gains no what_if", () => {
  const lead = screenWith(null).lead;
  assert.equal(lead.what_if, undefined);
  assert.notEqual(lead.sentence, "");
});

// ---------------------------------------------------------------------------
// 3. The people in doubt
// ---------------------------------------------------------------------------

function withInDoubt(results) {
  stateOf(results, "S0").totals.lead_in_doubt = {
    people_in_doubt: 500, people_firm: 200, places: [{ name: "Town", people: 500 }],
    kind: "unchecked-bridges", sections: ["X1"], reason: "Town · cut off only while 1 bridge stays unchecked"
  };
}

test("a state with lead_in_doubt gives the bar's two numbers, the engine's reason and the way to Check first", () => {
  const screen = screenWith(withInDoubt);
  const doubt = screen.lead.in_doubt;
  assert.equal(doubt.doubt.full, "500 people");
  assert.equal(doubt.firm.full, "200 people");
  // The numbers that size the two parts of the bar (display work).
  assert.equal(doubt.grow_doubt, 500);
  assert.equal(doubt.grow_firm, 200);
  assert.equal(doubt.reason, "Town · cut off only while 1 bridge stays unchecked");
  assert.equal(doubt.rest_text, "200 people elsewhere");
  assert.deepEqual(doubt.action, { type: "choose_panel", id: "check" });
});

test("a state without lead_in_doubt gains no in_doubt and keeps every note of rests on", () => {
  // The kept example now holds the block in S0's totals; remove it to get a state without one.
  const plain = screenWith((results) => { delete stateOf(results, "S0").totals.lead_in_doubt; });
  assert.equal(plain.lead.in_doubt, undefined);
  const doubted = screenWith(withInDoubt);
  // The unclear-sections note moves out of "rests on" only when the bar stands.
  assert.equal(doubted.rests_on.notes.length, plain.rests_on.notes.length - (plain.rests_on.notes.some((n) => /unclear/.test(n)) ? 1 : 0));
});

// ---------------------------------------------------------------------------
// 6. The field report: on another date, its heading, its sky
// ---------------------------------------------------------------------------

// The worked example's report holds on its first date only; a second date follows.
function withReportOnFirstDate(results) {
  results.field_reports[0].id = "r1";
  results.scenario.dates[0].records_that_hold = ["r1"];
  results.scenario.dates.push({ id: "d2", label: "The second day", state: "S1", records_that_hold: [] });
}

test("on a date where the report does not hold, one line names the date it holds on and a button chooses it", () => {
  const reports = screenWith(withReportOnFirstDate, [{ type: "choose_date", id: "d2" }]).reports;
  assert.equal(reports.cards.length, 0);
  assert.match(reports.elsewhere.text, /^1 field report .*holds on The day after the flood$/);
  assert.deepEqual(reports.elsewhere.action, { type: "choose_date", id: "day-0" });
  assert.equal(reports.elsewhere.button, "Show it");
  assert.equal(reports.other_dates_text, "");
});

test("on the date where the report holds there is no pointer to another date", () => {
  const reports = screenWith(withReportOnFirstDate).reports;
  assert.equal(reports.cards.length, 1);
  assert.equal(reports.elsewhere, undefined);
});

test("a report with a place is headed by the place, in Latin letters beside the original", () => {
  const card = screenWith((results) => {
    results.field_reports[0].section = "footbridge-nowhere";
    results.field_reports[0].place = "Къдравият мост";
  }).reports.cards[0];
  assert.equal(card.section_name, "Къдравият мост (Kadraviyat most)");
});

function withSky(results) {
  results.field_reports[0].sky = {
    time: "10:00", complete: true, receiver_hdop: 0.7, hdop_without_galileo: 0.8,
    counts: { total: 3, galileo: 1, used: 2, galileo_used: 1 },
    satellites: [
      { system: "Galileo", id: 4, used: true, elevation_deg: 90, azimuth_deg: 0, frequency: "E1" },
      { system: "GPS", id: 12, used: true, elevation_deg: 0, azimuth_deg: 90, frequency: "L1" },
      { system: "GPS", id: 13, used: false, elevation_deg: 0, azimuth_deg: 180, frequency: "L1" },
      { system: "GPS", id: 14, used: true, elevation_deg: "high", azimuth_deg: 180, frequency: "L1" }
    ],
    label: "Observed", source: "Screenshots"
  };
}

test("a report with a sky gives one point per satellite, placed by azimuth and elevation, and two HDOP bars", () => {
  const sky = screenWith(withSky).reports.cards[0].sky;
  // A satellite without a numeric elevation is not placed.
  assert.equal(sky.points.length, 3);
  assert.deepEqual(sky.points[0], { x: 50, y: 50, galileo: true, used: true, name: "Galileo 4" });
  assert.deepEqual(sky.points[1], { x: 95, y: 50, galileo: false, used: true, name: "GPS 12" });
  assert.deepEqual(sky.points[2], { x: 50, y: 95, galileo: false, used: false, name: "GPS 13" });
  assert.equal(sky.hdop.with.full, "0.7");
  assert.equal(sky.hdop.without.full, "0.8");
  assert.equal(sky.hdop.with_width, "87.5%");
  assert.equal(sky.hdop.without_width, "100%");
});

test("a report without a sky has no sky field", () => {
  assert.equal(screenWith(null).reports.cards[0].sky, undefined);
});

// ---------------------------------------------------------------------------
// 8. Check first
// ---------------------------------------------------------------------------

test("no name of a row of check first holds a raw id, and a locator tells unnamed rows apart", () => {
  const screen = screenWith((results) => {
    stateOf(results, "S0").sections.forEach((section) => { section.name = null; });
    stateOf(results, "S0").sections.forEach((section) => { section.locator = "near " + section.id; });
  });
  const rows = screen.check_first.items.concat(screen.check_first.more);
  assert.ok(rows.length > 0);
  rows.forEach((row) => {
    assert.equal(/road section/.test(row.name), false, row.name);
    assert.match(row.title, /^Unnamed road near /);
  });
});

test("the two wrong-status sides read as plain if-then rows; the plan names move into the details", () => {
  const loss = screenWith(null).check_first.items[0].loss;
  assert.equal(loss.sides[0].if_text, "If we treat it as closed and it is open:");
  assert.equal(loss.sides[1].if_text, "If we treat it as open and it is closed:");
  assert.equal(loss.sides[0].name, undefined);
  assert.match(loss.sides[0].plan_text, /^Plan followed/);
  assert.equal(loss.not_costed, false);
});

// Fix pass of 29 Nov: the tag "not costed on this date" became one muted line.
test("a loss whose two sides are both empty says the cost of a wrong guess is not worked out", () => {
  const loss = screenWith((results) => {
    results.check_first.forEach((entry) => {
      entry.loss_if_wrong = { planned_for_closed_found_open: null, planned_for_open_found_closed: null };
    });
  }).check_first.items[0].loss;
  assert.equal(loss.not_costed, true);
  assert.equal(loss.not_costed_text, "Cost of a wrong guess: not worked out for this date.");
});

// Many sections, none of which changes a number: one summary row and a fold.
function withManySameChecks(results) {
  const state = stateOf(results, "S0");
  const entry = results.check_first[0];
  entry.if_open = JSON.parse(JSON.stringify(entry.if_closed));
  for (let at = 1; at <= 6; at += 1) {
    const more = JSON.parse(JSON.stringify(entry));
    more.section = "Z" + at;
    results.check_first.push(more);
    state.sections.push({ id: "Z" + at, name: null, status: "unclear", evidence: "observed",
      depth_class: null, flooded_m: 30, bridge: false, importance: null, label: "Assumed", source: "a test" });
  }
}

test("when no answer changes a number, check first gives one summary row with the count of its list", () => {
  const view = screenWith(withManySameChecks).check_first;
  const rows = view.items.concat(view.more);
  assert.ok(rows.every((row) => row.same_result));
  assert.equal(view.summary.text, rows.length + " sections to check. On this date none of them changes the numbers on its own.");
  assert.equal(view.summary.fold, "Show them");
  assert.equal(view.summary.open, false);
});

test("a list where an answer changes a number has no summary", () => {
  assert.equal(screenWith(null).check_first.summary, undefined);
});

// ---------------------------------------------------------------------------
// 7. Options that change nothing
// ---------------------------------------------------------------------------

test("options whose same_as names another option on the list are gathered in one fold; the chosen one keeps its row", () => {
  const screen = screenWith((results) => {
    const list = results.options.filter((option) => option.date === results.scenario.dates[0].id);
    const best = list.find((option) => option.rank === 1);
    const others = list.filter((option) => option !== best);
    others[0].same_as = best.id;
    others[1].same_as = best.id;
  });
  const options = screen.options;
  const same = options.rows.filter((row) => row.same_as);
  assert.equal(same.length, 2);
  assert.equal(options.same.text, "2 options change nothing on this date");
  assert.deepEqual(options.same.ids, same.map((row) => row.id));
  assert.equal(options.same.ids.indexOf(options.chosen), -1);
});

test("without same_as there is no fold of options", () => {
  assert.equal(screenWith(null).options.same, undefined);
});

// ---------------------------------------------------------------------------
// 9. The numbers table: plain row names
// ---------------------------------------------------------------------------

test("the numbers table names its rows in plain words", () => {
  const rows = screenWith(null).table.rows;
  const noRoute = rows.find((row) => row.id === "no_route");
  const exposed = rows.find((row) => row.id === "exposed");
  assert.equal(noRoute.name, "Vehicles with no route");
  assert.equal(noRoute.unit_text, "a day now · in total for an option");
  assert.equal(exposed.name, "Output at risk, at most");
  assert.equal(exposed.unit_text, "EUR; a ceiling, never added to the detour cost");
});

// ---------------------------------------------------------------------------
// 4. and 5. The map: the river in its channel, a bridge over it, evidence
// ---------------------------------------------------------------------------

const RING = [[25.0, 42.0], [25.01, 42.0], [25.01, 42.01], [25.0, 42.0]];

test("map water with a channel ring list gains a third class, drawn as river; without it, two classes as before", () => {
  const plain = screenWith(null).map.water;
  assert.deepEqual(plain.classes.map((cls) => cls.id), ["deep", "shallow"]);
  assert.equal(plain.channel, undefined);
  const water = screenWith((results, data) => { data.maps[WORKED].water["day-0"].channel = [RING]; }).map.water;
  assert.deepEqual(water.classes.map((cls) => cls.id), ["deep", "shallow", "channel"]);
  assert.deepEqual(water.channel, [RING]);
  const channel = water.classes[2];
  assert.equal(channel.css_class, "water water-channel");
  assert.equal(channel.key_class, "key-water-channel");
  assert.equal(channel.text, "River in its channel (published map)");
});

test("a section over the channel: its hover starts with the river under the bridge, then the engine's note; an arch at its middle", () => {
  const screen = screenWith((results) => {
    const entry = stateOf(results, "S0").sections.find((one) => one.id === "X2");
    entry.over_channel = true;
    entry.evidence_note = "Seen dry by the second product.";
  });
  const section = screen.map.sections.find((one) => one.id === "X2");
  assert.ok(section.hover.startsWith("River under the bridge, not on the deck (published map). Unclear until someone looks.\n"), section.hover);
  assert.ok(section.hover.endsWith("Seen dry by the second product."));
  assert.equal(section.over_channel, true);
  assert.ok(Array.isArray(section.arch_at));
  const other = screen.map.sections.find((one) => one.id !== "X2");
  assert.equal(other.over_channel, undefined);
});

test("evidence with road kilometres becomes a coverage bar under the map, and its sentences leave rests on", () => {
  const screen = screenWith((results) => {
    results.scenario.dates[0].water_evidence = {
      sentences: ["The second product saw water on 3 km of road it did not judge."],
      road_km: { total: 412, seen_dry: 380, seen_wet: 12, not_judged: 20 },
      label: "Observed", source: "GFM"
    };
  });
  const coverage = screen.map.coverage;
  assert.equal(coverage.show, true);
  assert.deepEqual(coverage.parts.map((part) => [part.id, part.grow]), [["dry", 380], ["wet", 12], ["unjudged", 20]]);
  assert.equal(coverage.text, "380 km dry · 12 km wet · 20 km not judged");
  assert.deepEqual(coverage.sentences, ["The second product saw water on 3 km of road it did not judge."]);
  assert.equal(screen.rests_on.notes.some((note) => note.startsWith("The second product")), false);
});

test("evidence without road kilometres keeps its sentences in rests on and gives no coverage bar", () => {
  const screen = screenWith((results) => {
    results.scenario.dates[0].water_evidence = { sentences: ["A sentence."], label: "Observed", source: "GFM" };
  });
  assert.equal(screen.map.coverage.show, false);
  assert.ok(screen.rests_on.notes.includes("A sentence."));
});

// ---------------------------------------------------------------------------
// 11. Credits: a source's own short credit stands for it
// ---------------------------------------------------------------------------

test("a source row with a credit text is named by it in the credits line; one without keeps its provider", () => {
  const plain = screenWith(null).credits.lines.map((line) => line.text).join(" | ");
  const screen = screenWith((results) => { results.sources[results.sources.length - 1].credit = "Water: a short credit"; });
  const text = screen.credits.lines.map((line) => line.text).join(" | ");
  assert.ok(text.includes("Water: a short credit"), text);
  assert.notEqual(text, plain);
});
