// What it does: tests what the view state prepares from the evidence fields
//   that the engine writes from 29 Nov 2026 on: "water_evidence" of a date
//   (sentences about what a product showed without being used as water, and
//   about road that no product could judge) and "evidence_note" of a section
//   row. The page writes none of these sentences and changes no word of them:
//   the date's sentences become notes of "What this number rests on", with the
//   block's label and source as their hover text; a row's note becomes the
//   last sentence of that section's hover text on the map.
// What it reads: contracts/worked-example.results.json and its map (copies,
//   changed inside each test); dimitar/web/js/model.js and
//   dimitar/web/js/viewstate.js. The contract file holds none of the new
//   fields, so the expected screens without them are typed here as the page
//   prepared them BEFORE this change (taken on 29 Nov 2026 from the
//   unchanged contract file).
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
  // These tests are about water evidence and pin the screen from before the bar of the people in doubt: without the block, the unclear note stays in rests_on.
  data.results[WORKED].states.forEach((state) => { if (state.totals) { delete state.totals.lead_in_doubt; } });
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

function hoverOf(screen, id) {
  return screen.map.sections.find((section) => section.id === id).hover;
}

// Every row of the section in the file: results.sections and the rows of every state.
function withNote(id, note) {
  return (results) => {
    list(results.sections).forEach((row) => { if (row.id === id) { row.evidence_note = note; } });
    results.states.forEach((state) => {
      list(state.sections).forEach((row) => { if (row.id === id) { row.evidence_note = note; } });
    });
  };
}

function list(value) {
  return Array.isArray(value) ? value : [];
}

function withEvidence(block) {
  return (results) => { results.scenario.dates[0].water_evidence = block; };
}

const ANSWER_X2_OPEN = { type: "answer_check_first", section: "X2", answer: "open" };
const ANSWER_X2_CLOSED = { type: "answer_check_first", section: "X2", answer: "closed" };

// Sentences of the kind the engine writes; the page must show them as written.
const SEEN = "The Global Flood Monitoring pass of 24 Feb 2026, 04:22 UTC, saw water on 3 road sections that the calculation counts as open (Dadia - Lykofos, 2 sections; 1 unnamed road section). They are not in the figures: this pass is shown as evidence only.";
const UNJUDGED = "It could not judge 1,435 km of the 2,245 km of road with a line on the map.";
const SAME_IMAGE = "This pass is the same Sentinel-1 image that the Copernicus rapid-mapping product of this date was made from: a second reading of one image, not a second observation.";
const SOURCE = "Copernicus Global Flood Monitoring (GFM), Sentinel-1 pass of 24 Feb 2026, 04:22 UTC";
const BLOCK = { sentences: [SEEN, UNJUDGED, SAME_IMAGE], label: "Observed", source: SOURCE };
const NOTE = "The Global Flood Monitoring pass of 24 Feb saw water on 55 m of this road section; it is shown as evidence and does not change the status.";

// The page BEFORE this change, from the unchanged contract file.
const UNCLEAR_NOTE = "1 road section is unclear and is counted as closed until a report arrives. An answer changes the numbers shown for this date: see \"Check first\".";
const BEFORE = {
  plain: {
    actions: [],
    rests_on: { show: true, heading: "What this number rests on", notes: [UNCLEAR_NOTE] },
    hovers: {
      X1: "Road A - B (crossing X1). Confirmed closed. A field report. Depth class: not computed. Importance: high.",
      X2: "Road A - C (crossing X2). Unclear, shown as closed. Water the satellite saw. Depth class: not computed. Has a bridge. Importance: medium.",
      BC: ""
    }
  },
  "X2:open": {
    actions: [ANSWER_X2_OPEN],
    rests_on: { show: false, heading: "What this number rests on", notes: [] },
    hovers: {
      X1: "Road A - B (crossing X1). Confirmed closed. A field report. Depth class: not computed. Importance: high.",
      X2: "Road A - C (crossing X2). Confirmed open (your answer on this page, not a field report). Depth class: not computed. Has a bridge. Importance: medium.",
      BC: ""
    }
  },
  "X2:closed": {
    actions: [ANSWER_X2_CLOSED],
    rests_on: { show: false, heading: "What this number rests on", notes: [] },
    hovers: {
      X1: "Road A - B (crossing X1). Confirmed closed. A field report. Depth class: not computed. Importance: high.",
      X2: "Road A - C (crossing X2). Confirmed closed (your answer on this page, not a field report). Depth class: not computed. Has a bridge. Importance: medium.",
      BC: ""
    }
  }
};

function hoversOf(screen) {
  const out = {};
  screen.map.sections.forEach((section) => { out[section.id] = section.hover; });
  return out;
}

// ---------------------------------------------------------------------------
// 1. "water_evidence" of a date: notes of "What this number rests on"
// ---------------------------------------------------------------------------

test("a date without the new fields looks exactly as before the change (rests_on and map hovers)", () => {
  Object.keys(BEFORE).forEach((view) => {
    const screen = screenWith(null, BEFORE[view].actions);
    assert.deepEqual(screen.rests_on, BEFORE[view].rests_on, view);
    assert.deepEqual(hoversOf(screen), BEFORE[view].hovers, view);
  });
});

test("each sentence of the date's evidence is a note, after today's notes, as written", () => {
  const rests = screenWith(withEvidence(BLOCK)).rests_on;
  assert.equal(rests.show, true);
  assert.deepEqual(rests.notes, [UNCLEAR_NOTE, SEEN, UNJUDGED, SAME_IMAGE]);
});

test("the hover text of an evidence note is the block's label and source; today's notes have none", () => {
  const rests = screenWith(withEvidence(BLOCK)).rests_on;
  assert.deepEqual(rests.hints, ["", "Observed: " + SOURCE + ".", "Observed: " + SOURCE + ".", "Observed: " + SOURCE + "."]);
  assert.equal(rests.hints.length, rests.notes.length, "one hover text per note");
});

test("a block without a label or source names the gap in the hover, never a default label", () => {
  const rests = screenWith(withEvidence({ sentences: [UNJUDGED] })).rests_on;
  assert.deepEqual(rests.notes, [UNCLEAR_NOTE, UNJUDGED]);
  assert.deepEqual(rests.hints, ["", "Label not given: source not given."]);
});

test("the evidence of the date is shown also under an answer, where no other note stands", () => {
  const rests = screenWith(withEvidence(BLOCK), [ANSWER_X2_OPEN]).rests_on;
  assert.equal(rests.show, true);
  assert.deepEqual(rests.notes, [SEEN, UNJUDGED, SAME_IMAGE]);
  assert.equal(rests.hints.length, 3);
});

test("malformed evidence shows nothing, and nothing stands in for it", () => {
  const bad = [null, "water seen", 3, [], {}, { sentences: [] }, { sentences: "water seen" },
    { sentences: [1, null, "", {}, ["x"]], label: "Observed", source: SOURCE }];
  bad.forEach((block) => {
    Object.keys(BEFORE).forEach((view) => {
      const screen = screenWith(withEvidence(block), BEFORE[view].actions);
      assert.deepEqual(screen.rests_on, BEFORE[view].rests_on, view + " " + JSON.stringify(block));
    });
  });
});

test("a sentence that is not text is left out; the text sentences of the same block stay", () => {
  const rests = screenWith(withEvidence({ sentences: [7, SEEN, "", null, UNJUDGED], label: "Observed", source: SOURCE })).rests_on;
  assert.deepEqual(rests.notes, [UNCLEAR_NOTE, SEEN, UNJUDGED]);
  assert.equal(rests.hints.length, 3);
});

// ---------------------------------------------------------------------------
// 2. "evidence_note" of a section row: the last sentence of its map hover
// ---------------------------------------------------------------------------

test("a row's evidence note is the last sentence of its hover text on the map, as written", () => {
  const screen = screenWith(withNote("X1", NOTE));
  assert.equal(hoverOf(screen, "X1"), BEFORE.plain.hovers.X1 + " " + NOTE);
  assert.equal(hoverOf(screen, "X2"), BEFORE.plain.hovers.X2, "a row without the note is unchanged");
});

test("the note of the date's own row stays under an answer", () => {
  const screen = screenWith(withNote("X2", NOTE), [ANSWER_X2_OPEN]);
  assert.equal(hoverOf(screen, "X2"), BEFORE["X2:open"].hovers.X2 + " " + NOTE);
});

test("a note that is not text adds nothing to the hover", () => {
  [null, 55, "", {}, ["a note"], true].forEach((note) => {
    const screen = screenWith(withNote("X1", note));
    assert.deepEqual(hoversOf(screen), BEFORE.plain.hovers, JSON.stringify(note));
  });
});
