// Tests of the business calculator (docs/SPEC.md, requirement B2; decision 021).
//
// Data in:  contracts/worked-example.results.json, the example of the results file. Its numbers are the
//           team's worked example: illustrative, all Assumed.
// Run:      node --test ivan/tests/
//
// The expected figures were worked out by hand from the example:
//   a business in Village C, 20 trips a day to Town A (corridor AC), 1,000 euros a day, 2 days of stock.
//   O3: 1 day with no road, then 3 days at +25 min and +7 km, then 6 days with no detour.
//       3 x 20 x (25/60 x 12 + 7 x 0.30) = 426 euros; 1 day with no road, covered by the stock.
//   O1: 3 days with no road, then 6 days with no detour on AC. 0 euros; 3 - 2 = 1 day at risk.
//   O2: 6 days with no road, then 3 days at +10 min and +7 km.
//       3 x 20 x (10/60 x 12 + 7 x 0.30) = 246 euros; 6 - 2 = 4 days at risk.

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const { businessCost, defaultsFromResults } = require('../calc/business.js');

const results = JSON.parse(
  fs.readFileSync(path.join(__dirname, '..', '..', 'contracts', 'worked-example.results.json'), 'utf8')
);
const defaults = defaultsFromResults(results);
const option = (id) => results.options.find((o) => o.id === id);
const business = (changes) =>
  Object.assign(
    { place: 'C', corridor: 'AC', tripsPerDay: 20, dailyFigureEur: 1000, stockDays: 2 },
    changes
  );
const run = (id, changes) => businessCost(business(changes), option(id), results.states, defaults);

test('the defaults come from the results file: 12 euros per vehicle-hour, 0.30 per km', () => {
  assert.deepEqual(defaults, { costPerVehicleHourEur: 12, costPerKmEur: 0.3 });
});

test('O3: 426 euros of detour cost, one day with no road, covered by two days of stock', () => {
  const r = run('O3');
  assert.equal(r.detourCostEur, 426);
  assert.equal(r.daysWithNoRoad, 1);
  assert.equal(r.daysAtRisk, 0);
  assert.equal(r.amountAtRiskEur, 0);
});

test('O1: no detour cost, three days with no road, one day at risk', () => {
  const r = run('O1');
  assert.equal(r.detourCostEur, 0);
  assert.equal(r.daysWithNoRoad, 3);
  assert.equal(r.daysAtRisk, 1);
  assert.equal(r.amountAtRiskEur, 1000);
});

test('O2: 246 euros of detour cost, six days with no road, four days at risk', () => {
  const r = run('O2');
  assert.equal(r.detourCostEur, 246);
  assert.equal(r.daysWithNoRoad, 6);
  assert.equal(r.daysAtRisk, 4);
  assert.equal(r.amountAtRiskEur, 4000);
});

test('without stock every day with no road is a day at risk', () => {
  const r = run('O3', { stockDays: null });
  assert.equal(r.daysAtRisk, 1);
  assert.equal(r.amountAtRiskEur, 1000);
});

test('a figure that was not entered gives null, never zero', () => {
  assert.equal(run('O2', { dailyFigureEur: null }).amountAtRiskEur, null);
  assert.equal(run('O2', { dailyFigureEur: null }).detourCostEur, 246);
  assert.equal(run('O2', { tripsPerDay: null }).detourCostEur, null);
  assert.equal(run('O2', { tripsPerDay: null }).amountAtRiskEur, 4000);
});

test("the business's own cost per vehicle-hour replaces ours", () => {
  // 3 x 20 x (25/60 x 24 + 7 x 0.30) = 726
  assert.equal(run('O3', { costPerVehicleHourEur: 24 }).detourCostEur, 726);
});

test('a corridor that the results file does not hold gives null and says why', () => {
  const r = run('O3', { corridor: 'ZZ' });
  assert.equal(r.detourCostEur, null);
  assert.match(r.problems.join(' '), /ZZ/);
});

test('every line carries the factors behind its euros (requirement B3)', () => {
  const r = run('O3');
  assert.equal(r.lines.length, 3);
  assert.deepEqual(r.lines[1], {
    state: 'S4',
    days: 3,
    road: true,
    route: true,
    tripsPerDay: 20,
    extraMinutes: 25,
    extraKm: 7,
    costPerVehicleHourEur: 12,
    costPerKmEur: 0.3,
    costEur: 426,
    why: null,
  });
  assert.equal(r.lines[0].road, false);
  assert.equal(r.lines[0].costEur, null);
});

// ---- The page's choices, figures and verification levels (review of 28 Nov 2026: C1-C4; requirement B5) ----

const {
  readFigure, levelOf, sha256Prefix, datesOf, optionsOn, findOption, countedCorridors, describe, NO_DAYS,
} = require('../calc/business.js');

// A file with two dates and the same option ids on each, as Evros and Tsarevo have. The numbers are made up
// for the test only and never shown.
const twoDates = {
  scenario: { main_town: 'T', dates: [{ id: 'd1', label: 'Day one', state: 'S0' }, { id: 'd2', label: 'Day two', state: 'S9' }] },
  places: [{ id: 'P', name: 'Place P' }, { id: 'Q', name: 'Place Q' }],
  traffic: [
    { corridor: 'g1', from: 'P', to: 'Q', kind: 'gravity' },
    { corridor: 'TP', from: 'T', to: 'P', kind: 'count' },
    { corridor: 'PQ', from: 'P', to: 'Q', kind: 'count' },
    { corridor: 'XY', from: 'node-1', to: 'Q', kind: 'count' },
  ],
  states: [
    { id: 'S1', corridors: [{ corridor: 'PQ' }], places: [] },
    { id: 'S2', corridors: [{ corridor: 'TP' }, { corridor: 'XY' }], places: null },
  ],
  options: [
    { id: 'a', name: 'Act', date: 'd1', steps: [] },
    { id: 'b', name: 'Wait', date: 'd1', steps: [] },
    { id: 'a', name: 'Act', date: 'd2', steps: [] },
  ],
};

test('C1: the dates come from scenario.dates with their labels', () => {
  assert.deepEqual(datesOf(twoDates), [{ id: 'd1', label: 'Day one' }, { id: 'd2', label: 'Day two' }]);
  assert.deepEqual(datesOf({ scenario: {} }), []);
});

test('C1: the option list holds only the options of the chosen date', () => {
  assert.deepEqual(optionsOn(twoDates, 'd2').map((o) => o.id), ['a']);
  assert.deepEqual(optionsOn(twoDates, 'd1').map((o) => o.id), ['a', 'b']);
  assert.equal(optionsOn(twoDates, null).length, 3);
});

test('C1: an option is found by its id and its date, not by the first row with that id', () => {
  assert.equal(findOption(twoDates, 'a', 'd2'), twoDates.options[2]);
  assert.equal(findOption(twoDates, 'b', 'd2'), undefined);
});

test('C2: the road list holds the counted corridors of the states only, by place names, in traffic order', () => {
  assert.deepEqual(countedCorridors(twoDates), [
    { id: 'TP', name: 'the main town to Place P' },
    { id: 'PQ', name: 'Place P to Place Q' },
    { id: 'XY', name: 'an unnamed road section' },
  ]);
  assert.deepEqual(countedCorridors(results).map((c) => c.name),
    ['the main town to Village B', 'the main town to Village C', 'Village B to Village C']);
});

test('C2: a road missing from a state is "not computed", an empty trips field is "not entered"', () => {
  assert.match(run('O3', { corridor: 'ZZ' }).detourWhy, /^not computed: /);
  assert.equal(run('O3', { tripsPerDay: null }).detourWhy, 'not entered');
  assert.equal(run('O3').detourWhy, null);
  assert.equal(run('O3', { dailyFigureEur: null }).atRiskWhy, 'not entered');
});

test('C3: a field counts only if it holds a finite number of at least 0', () => {
  assert.deepEqual(readFigure('12.5'), { value: 12.5, status: 'entered' });
  assert.deepEqual(readFigure(' 0 '), { value: 0, status: 'entered' });
  assert.deepEqual(readFigure(''), { value: null, status: 'empty' });
  for (const text of ['-3', 'abc', 'Infinity', 'NaN']) {
    assert.deepEqual(readFigure(text), { value: null, status: 'invalid' }, text);
  }
  // A number field that holds letters reports an empty value and badInput.
  assert.deepEqual(readFigure('', true), { value: null, status: 'invalid' });
});

test('C3: an invalid figure is left out, said beside the field, and never called "your figure"', () => {
  const form = pageForm('O3', { profit: '-3' });
  const text = describe(results, option('O3'), form);
  assert.equal(text.notes.profit, 'not a valid figure (left out)');
  // Typed, but not valid: "not used", never "not entered" (review of 29 Nov 2026).
  assert.equal(text.atRisk, 'not used: the gross profit a day you typed is not a valid figure');
  assert.doesNotMatch(JSON.stringify(text), /-3/);
  assert.doesNotMatch(text.atRiskHow, /your figure, (Declared|Documented|Confirmed)\)\.$/);
  // Days of stock that are not a valid figure are said to be left out, not "none entered".
  const stock = describe(results, option('O3'), pageForm('O3', { stock: '-1' }));
  assert.match(stock.atRiskHow, /days of stock not a valid figure \(left out, so none counted\)/);
  assert.doesNotMatch(stock.atRiskHow, /none entered/);
});

test('C4: a step with no number of days is "not computed", never priced as zero', () => {
  const unknown = { steps: [{ name: 'Wait', state: 'S4', days: null }] };
  const r = businessCost(business(), unknown, results.states, defaults);
  assert.equal(r.detourCostEur, null);
  assert.equal(r.detourWhy, NO_DAYS);
  assert.equal(r.lines[0].why, NO_DAYS);
  const noRoad = { steps: [{ name: 'Wait', state: 'S1', days: null }] };
  const s = businessCost(business(), noRoad, results.states, defaults);
  assert.equal(s.daysWithNoRoad, null);
  assert.equal(s.amountAtRiskEur, null);
  assert.equal(s.atRiskWhy, NO_DAYS);
  const shown = JSON.stringify(describe(results, unknown, pageForm()));
  assert.doesNotMatch(shown, /null|undefined|NaN/);
  assert.match(shown, /this action has no number of days in the calculation/);
});

const evidence = (changes) => Object.assign({ document: '', page: '', checksum: '', confirmedBy: '' }, changes);
const filled = { document: 'Income statement 2025', page: '3', checksum: '0123456789abcdef' };

test('B5: one figure at each level', () => {
  assert.equal(levelOf(evidence()), 'Declared');
  assert.equal(levelOf(evidence(filled)), 'Documented');
  assert.equal(levelOf(evidence(Object.assign({ confirmedBy: 'A. Auditor, Audit Ltd' }, filled))), 'Confirmed');
  assert.equal(levelOf(undefined), 'Declared');
});

test('B5: a level is never raised above what the fields reach', () => {
  assert.equal(levelOf(evidence({ confirmedBy: 'A. Auditor' })), 'Declared');
  assert.equal(levelOf(evidence({ document: 'x', page: '3', confirmedBy: 'A. Auditor' })), 'Declared');
  assert.equal(levelOf(evidence(Object.assign({}, filled, { page: '   ' }))), 'Declared');
  assert.equal(levelOf(evidence(Object.assign({ confirmedBy: ' \t' }, filled))), 'Documented');
});

test('B5: the checksum is the first 16 hex characters of SHA-256, or null with no crypto.subtle', async () => {
  const bytes = new TextEncoder().encode('abc');
  assert.equal(await sha256Prefix(bytes, globalThis.crypto.subtle), 'ba7816bf8f01cfea');
  assert.equal(await sha256Prefix(bytes, undefined), null);
});

test('B3 and B5: the result names both factors and the level reached for the gross profit', () => {
  const text = describe(results, option('O1'), pageForm('O1', {}, filled));
  assert.equal(text.detour, '0 EUR');
  assert.equal(text.atRisk, '1,000 EUR');
  assert.equal(text.levels.profit, 'Documented');
  assert.equal(text.levels.trips, 'Declared');
  assert.match(text.atRiskHow, /1,000 EUR a day \(your figure, Documented\)/);
  const o3 = describe(results, option('O3'), pageForm());
  assert.equal(o3.detour, '426 EUR');
  assert.match(o3.lines[1].join(' '), /20 trips a day \(your figure, Declared\).*= 426 EUR/);
  assert.match(o3.lines[1].join(' '), /How we know the detour: Assumed\./);
});

test('B3: the lines speak to a shop owner, with every number and label kept (review of 29 Nov 2026)', () => {
  const o3 = describe(results, option('O3'), pageForm());
  assert.deepEqual(o3.lines[1].slice(1), [
    '20 trips a day (your figure, Declared) x (25 extra minutes / 60 x 12 EUR per vehicle-hour (our estimate) '
      + '+ 7 extra km x 0.3 EUR per km (our estimate)) x 3 days = 426 EUR',
    'How we know the detour: Assumed.',
  ]);
  // A step on the roads of a date says which date: that state's name is the date's label. The engine names the
  // other states by their section ids, which a reader cannot place, and the step's own name heads the line.
  const dated = JSON.parse(JSON.stringify(results));
  dated.scenario.dates[0].state = 'S4';
  const name = dated.states.find((s) => s.id === 'S4').name;
  assert.equal(describe(dated, option('O3'), pageForm()).lines[1][2],
    `How we know the detour: Assumed. Roads as on: ${name}.`);
  assert.equal(o3.hourHint, 'Left empty: 12 EUR, our estimate.');
  assert.equal(o3.kmHint, 'Left empty: 0.3 EUR, our estimate.');
  // No state id, no "results file", no "the file", no field name, on any line a reader sees.
  const unknownRoad = describe(results, option('O3'), Object.assign(pageForm(), { corridor: 'ZZ' }));
  const noDays = describe(results, { steps: [{ name: 'Wait', state: 'S4', days: null }] }, pageForm());
  for (const text of [o3, unknownRoad, noDays]) {
    const shown = [text.detour, text.atRisk, text.atRiskHow, text.problems, text.hourHint, text.kmHint]
      .concat(...text.lines).join(' ');
    assert.doesNotMatch(shown, /\bS\d+\b|results file|the file|state S|extra_minutes|main_corridor/);
  }
});

test('the note the calculation carries on the chosen road is shown, and nothing when it has none', () => {
  // Tsarevo (review of 29 Nov 2026): the only road gives 0 EUR, and the reason is in its traffic row.
  const noted = JSON.parse(JSON.stringify(results));
  noted.traffic.find((row) => row.corridor === 'AC').range_note = 'Made up for this test: why this road gives no euros';
  assert.equal(describe(noted, option('O3'), pageForm()).roadNote,
    'What the calculation notes about this road: Made up for this test: why this road gives no euros.');
  assert.equal(describe(results, option('O3'), pageForm()).roadNote, '');
});

test('the road that opens chosen is the counted road with the most extra minutes on the chosen day', () => {
  // Made up for the test only: day d1 is state S1, day d2 is state S2.
  const file = {
    scenario: { dates: [{ id: 'd1', state: 'S1' }, { id: 'd2', state: 'S2' }, { id: 'd3', state: 'S3' }] },
    traffic: [{ corridor: 'TP' }, { corridor: 'PQ' }, { corridor: 'XY' }],
    states: [
      { id: 'S1', totals: { main_corridor: 'TP' }, corridors: [
        { corridor: 'TP', route: true, extra_minutes: 0 },
        { corridor: 'PQ', route: true, extra_minutes: 12.5 },
        { corridor: 'XY', route: false, extra_minutes: null },
      ] },
      { id: 'S2', totals: { main_corridor: 'PQ' }, corridors: [
        { corridor: 'TP', route: true, extra_minutes: 0 },
        { corridor: 'PQ', route: true, extra_minutes: 0 },
      ] },
      { id: 'S3', totals: { main_corridor: null }, corridors: [{ corridor: 'XY', route: false, extra_minutes: null }] },
    ],
  };
  const { startingRoad } = require('../calc/business.js');
  assert.equal(startingRoad(file, 'd1'), 'PQ');
  // No road is longer that day: the main corridor of the calculation, then the first road.
  assert.equal(startingRoad(file, 'd2'), 'PQ');
  assert.equal(startingRoad(file, 'd3'), 'TP');
  assert.equal(startingRoad(file, 'no-such-day'), 'TP');
  assert.equal(startingRoad(file, null), 'TP');
  assert.equal(startingRoad({ scenario: {}, traffic: [], states: [] }, null), null);
});

// The form as the page reads it: the B2 business, typed as text.
function pageForm(_id, typed, proof) {
  const fields = Object.assign({ trips: '20', profit: '1000', stock: '2', hour: '', km: '' }, typed);
  const figures = {};
  for (const [name, value] of Object.entries(fields)) {
    figures[name] = readFigure(value);
  }
  return { place: 'C', corridor: 'AC', figures, evidence: evidence(proof) };
}

// ---- Shared lists (the form fixed for the writer and the readers, 29 Nov 2026) ----

const { expandShared } = require('../calc/business.js');

test('a results file without "shared" comes back as it is', () => {
  assert.equal(expandShared(results), results);
});

test('every reference in a state is replaced by the very same shared value, and "shared" is dropped', () => {
  // Made up for the test only.
  const places = [{ id: 'P', route: true }];
  const modelled = { likely: 1 };
  const file = {
    scenario: { id: 'x' },
    shared: { b1: places, b2: modelled, b3: [] },
    states: [
      { id: 'S1', places: { $shared: 'b1' }, corridors: { $shared: 'b3' }, sections: [{ id: 'X' }],
        totals: { modelled: { $shared: 'b2' }, main_corridor: 'TP' } },
      { id: 'S2', places: { $shared: 'b1' }, corridors: { $shared: 'b3' }, sections: [{ id: 'X' }],
        totals: { modelled: { $shared: 'b2' }, main_corridor: 'TP' } },
    ],
    options: [{ id: 'a', steps: [] }],
  };
  const out = expandShared(file);
  assert.equal('shared' in out, false);
  assert.equal(out.states[0].places, places);
  assert.equal(out.states[1].places, places);
  assert.equal(out.states[0].totals.modelled, modelled);
  assert.equal(out.options, file.options);
  assert.deepEqual(out.states[0], {
    id: 'S1', places, corridors: [], sections: [{ id: 'X' }], totals: { modelled, main_corridor: 'TP' },
  });
});

test('a reference to an id that "shared" does not hold is an error that names the id', () => {
  const file = { shared: { b1: [] }, states: [{ id: 'S1', sections: { $shared: 'b9' } }] };
  assert.throws(() => expandShared(file), /b9/);
});

// ---- One row per action of the chosen day (direction C, 29 Nov 2026) ----

const { actionRows, whatIfNote } = require('../calc/business.js');

test('B2: one row per action in the order of the calculation, with the hand-worked figures', () => {
  const { rows } = actionRows(results, 'day-0', pageForm());
  assert.deepEqual(rows.map((row) => row.id), ['O3', 'O1', 'O2']);
  assert.deepEqual(rows.map((row) => [row.detour.value, row.atRisk.value]),
    [['426 EUR', '0 EUR'], ['0 EUR', '1,000 EUR'], ['246 EUR', '4,000 EUR']]);
  assert.deepEqual(rows.map((row) => [row.span, row.noRoad.value, row.noRoad.stock]), [
    ['over 10 days', '1 day', 'covered by your stock'],
    ['over 9 days', '3 days', '1 day at risk after your 2 days of stock'],
    ['over 9 days', '6 days', '4 days at risk after your 2 days of stock'],
  ]);
  // The lines that say how a figure is made are those of describe, unchanged (B3).
  assert.deepEqual(rows[0].how.lines, describe(results, option('O3'), pageForm()).lines);
  assert.equal(rows[0].name, 'Temporary X1, then X2, then repair X1');
});

test('a figure not entered reads "not entered" and one the calculation cannot give reads "not computed", never 0', () => {
  const { rows } = actionRows(results, 'day-0', pageForm('', { profit: '', trips: '', stock: '' }));
  assert.deepEqual(rows.map((row) => row.atRisk.value), ['not entered', 'not entered', 'not entered']);
  assert.deepEqual(rows.map((row) => row.detour.value), ['not entered', 'not entered', 'not entered']);
  assert.equal(rows[0].noRoad.stock, '1 day at risk (no stock entered, so none counted)');
  const noDays = JSON.parse(JSON.stringify(results));
  noDays.options[0].days = null;
  noDays.options[0].steps[1].days = null;
  const row = actionRows(noDays, 'day-0', pageForm()).rows[0];
  assert.equal(row.span, 'days not in the calculation');
  assert.deepEqual(row.detour, { value: 'not computed', reason: 'this action has no number of days in the calculation' });
  assert.doesNotMatch(JSON.stringify(row), /null|undefined|NaN/);
});

test('a what-if day is said to be one, in the list of days and in one sentence', () => {
  const file = {
    scenario: { dates: [
      { id: 'd1', label: 'Day one' },
      { id: 'w', label: 'Bridges at risk', what_if: { river_rise_m: 2, label: 'Assumed', source: 'Made up for the test' } },
    ] },
  };
  assert.deepEqual(datesOf(file).map((date) => date.label), ['Day one', 'Bridges at risk (What-if)']);
  assert.equal(whatIfNote(file, 'd1'), '');
  assert.equal(whatIfNote(file, 'w'), 'The roads of this day are a what-if, not a flood that happened: '
    + 'the river is taken to rise 2 m (Assumed; Made up for the test).');
});

// ---- Which day: dates in groups (Gabrovo's seven dates, 29 Nov 2026) ----

const { dayList } = require('../calc/business.js');

// A copy of the worked example with the new date fields set. The dates, groups, labels and premises are made
// up for the test only and never shown; every date points at a state of the example.
function grouped() {
  const file = JSON.parse(JSON.stringify(results));
  file.scenario.dates = [
    { id: 'base', label: 'Baseline: every road open', state: 'S0' },
    { id: 'map-10', label: 'What-if: the 10-year flood of a published map', short: '10-year flood', group: 'map',
      state: 'S1', what_if: { kind: 'flood-map', return_period_years: 10, premise: 'Made up for this test: the premise of the 10-year flood.', label: 'Modelled', source: 'Made up for this test' } },
    { id: 'map-100', label: 'What-if: the 100-year flood of a published map', short: '100-year flood', group: 'map',
      state: 'S2', what_if: { kind: 'flood-map', return_period_years: 100, label: 'Modelled', source: 'Made up for this test' } },
    { id: 'rise-1', label: 'What-if: the river 1 m above its usual level', short: '1 m higher', group: 'rise',
      state: 'S3', what_if: { kind: 'river-rise', river_rise_m: 1, premise: 'Made up for this test: the premise of a 1 m rise.', label: 'Assumed', source: 'Made up for this test' } },
    { id: 'rise-2', label: 'What-if: the river 2 m above its usual level', group: 'rise', state: 'S4',
      what_if: { kind: 'river-rise', river_rise_m: 2, label: 'Assumed', source: 'Made up for this test' } },
    { id: 'lost', label: 'A date of a group the scenario does not list', short: 'Lost', group: 'nowhere', state: 'S5' },
  ];
  file.scenario.date_groups = [
    { id: 'rise', name: 'The river higher' },
    { id: 'map', name: 'Floods of a published map', tag: 'Made-up tag' },
    { id: 'empty', name: 'A group with no date' },
  ];
  return file;
}

test('Which day: grouped dates under the groups\' names, in the order of date_groups, each by its short label', () => {
  assert.deepEqual(dayList(grouped()), {
    loose: [
      { id: 'base', label: 'Baseline: every road open' },
      { id: 'lost', label: 'A date of a group the scenario does not list' },
    ],
    groups: [
      { label: 'The river higher', entries: [
        { id: 'rise-1', label: '1 m higher' },
        // No short label: the full label, as today; it already says "What-if", so it is not said twice.
        { id: 'rise-2', label: 'What-if: the river 2 m above its usual level' },
      ] },
      { label: 'Floods of a published map, Made-up tag', entries: [
        { id: 'map-10', label: '10-year flood' },
        { id: 'map-100', label: '100-year flood' },
      ] },
    ],
  });
});

test('Which day: without date_groups every date is listed as today, with its full label', () => {
  assert.deepEqual(dayList(results), { loose: datesOf(results), groups: [] });
  const noGroups = grouped();
  delete noGroups.scenario.date_groups;
  assert.deepEqual(dayList(noGroups), { loose: datesOf(noGroups), groups: [] });
  assert.equal(dayList(noGroups).loose[1].label, 'What-if: the 10-year flood of a published map');
  // A what-if whose label does not say so gets "(What-if)" after it, so that it never reads as a flood that happened.
  noGroups.scenario.dates[1].label = 'The 10-year flood of a published map';
  assert.equal(dayList(noGroups).loose[1].label, 'The 10-year flood of a published map (What-if)');
});

test('the what-if sentence is the premise as written when the date has one, and today\'s sentence otherwise', () => {
  const file = grouped();
  assert.equal(whatIfNote(file, 'map-10'), 'Made up for this test: the premise of the 10-year flood.');
  assert.equal(whatIfNote(file, 'rise-1'), 'Made up for this test: the premise of a 1 m rise.');
  assert.equal(whatIfNote(file, 'rise-2'), 'The roads of this day are a what-if, not a flood that happened: '
    + 'the river is taken to rise 2 m (Assumed; Made up for this test).');
  // A flood map with no premise names no river rise it does not have.
  assert.equal(whatIfNote(file, 'map-100'),
    'The roads of this day are a what-if, not a flood that happened (Modelled; Made up for this test).');
  assert.equal(whatIfNote(file, 'base'), '');
});

// ---- Three findings of the outside review of 29 Nov 2026, checked on the page as rebuilt ----

test('review a: unknown days make every figure of that action "not computed", even where the place keeps its road', () => {
  // Tsarevo's "temporary metal bridge that was announced": one step, no days, and the place keeps a road (S4).
  const unknown = { id: 'm', name: 'Wait for a bridge', days: null, steps: [{ name: 'Wait', state: 'S4', days: null }] };
  const r = businessCost(business(), unknown, results.states, defaults);
  assert.equal(r.daysWithNoRoad, null);
  assert.equal(r.daysAtRisk, null);
  assert.equal(r.amountAtRiskEur, null);
  assert.equal(r.atRiskWhy, NO_DAYS);
  assert.equal(r.detourWhy, NO_DAYS);
  // One known step does not make an action of unknown length known.
  const mixed = { steps: [{ name: 'Repair X2', state: 'S4', days: 3 }, { name: 'Wait', state: 'S5', days: null }] };
  assert.equal(businessCost(business(), mixed, results.states, defaults).amountAtRiskEur, null);
  // The reason comes before "not entered": typing a figure would not help.
  assert.equal(businessCost(business({ tripsPerDay: null }), unknown, results.states, defaults).detourWhy, NO_DAYS);
  const file = JSON.parse(JSON.stringify(results));
  file.options = [Object.assign({ date: 'day-0' }, unknown)];
  const row = actionRows(file, 'day-0', pageForm()).rows[0];
  for (const figure of [row.noRoad, row.detour, row.atRisk]) {
    assert.equal(figure.value, 'not computed');
    assert.equal(figure.reason, 'this action has no number of days in the calculation');
  }
  assert.doesNotMatch(JSON.stringify(row), /\b0 (EUR|days)\b|no day at risk|null|undefined|NaN/);
});

test('review b: a figure that is not used is never called entered or "your figure"; the row says it is not valid', () => {
  const { rows } = actionRows(results, 'day-0', pageForm('', { profit: '-3', trips: '-1' }));
  assert.deepEqual(rows[0].atRisk, { value: 'not used', reason: 'the gross profit a day you typed is not a valid figure' });
  assert.deepEqual(rows[0].detour, { value: 'not used', reason: 'the trips a day you typed are not a valid figure' });
  const shown = JSON.stringify(rows);
  assert.doesNotMatch(shown, /not entered|-3|-1\b|your figure, (Declared|Documented|Confirmed)\) x/);
  assert.match(rows[0].how.atRiskHow, /your gross profit a day: not a valid figure \(left out\)/);
  const marks = describe(results, option('O3'), pageForm('', { profit: '-3' }));
  assert.equal(marks.levels.profit, '');
  assert.equal(marks.notes.profit, 'not a valid figure (left out)');
});

test('review c: a road is named by its places, the main town as "the main town", and never by an id', () => {
  // The results file lists the places of a state without the main town and names it by an id only
  // (Tsarevo: "node-273488674"), so the road reads "the main town to ...". An end with no name at all makes
  // the road "an unnamed road section", never its id.
  const names = countedCorridors(twoDates).map((road) => road.name);
  assert.deepEqual(names, ['the main town to Place P', 'Place P to Place Q', 'an unnamed road section']);
  assert.doesNotMatch(names.join(' '), /node-|\bXY\b|\bTP\b/);
});

test('every word the table shows for a day reads for a shop owner: no id, "option", "corridor", "state" or "results file"', () => {
  const file = grouped();
  file.options = results.options.map((one) => Object.assign({}, one, { date: 'rise-1' }));
  const forms = [pageForm(), pageForm('', { profit: '', trips: 'x', stock: '-1', hour: '-2' })];
  const shown = [];
  for (const form of forms) {
    const table = actionRows(file, 'rise-1', form);
    shown.push(table.hourHint, table.kmHint, JSON.stringify(table.rows.map((row) => [row.name, row.span, row.noRoad,
      row.detour, row.atRisk, row.how])));
  }
  const days = dayList(file);
  shown.push(...days.loose.map((d) => d.label), ...days.groups.flatMap((g) => [g.label, ...g.entries.map((e) => e.label)]));
  shown.push(whatIfNote(file, 'rise-1'), whatIfNote(file, 'rise-2'), whatIfNote(file, 'map-100'));
  shown.push(...countedCorridors(file).map((road) => road.name));
  assert.doesNotMatch(shown.join(' '), /node-|\bS\d+\b|\boption|corridor|\bstate\b|results file|undefined|null|NaN/i);
});

// ---- The walk through the page by eye, 29 Nov 2026 (Gabrovo, 100-year flood) ----

test('a detour line shows the minutes and km as a reader reads them, not to six decimals', () => {
  // Gabrovo gave "1.490004 extra minutes" and "1.1317 extra km". The sum is still the calculation's, unrounded.
  const file = JSON.parse(JSON.stringify(results));
  const row = file.states.find((s) => s.id === 'S4').corridors.find((c) => c.corridor === 'AC');
  row.extra_minutes = 1.490004;
  row.extra_km = 1.1317;
  const line = describe(file, option('O3'), pageForm()).lines[1][1];
  assert.match(line, /x \(1\.5 extra minutes \/ 60 x .* \+ 1\.1 extra km x /);
  assert.doesNotMatch(line, /1\.49|1\.13/);
  assert.equal(line.split(' = ')[1], businessCost(business(), option('O3'), file.states, defaults).lines[1].costEur
    .toLocaleString('en-GB') + ' EUR');
  // A small detour never reads "0 extra minutes" beside a cost.
  row.extra_minutes = 0.04;
  assert.match(describe(file, option('O3'), pageForm()).lines[1][1], /x \(0\.04 extra minutes/);
});

test('a unit value the business left out is "our estimate" when Assumed, and keeps any other label', () => {
  const file = JSON.parse(JSON.stringify(results));
  file.inputs.cost_per_km_eur_per_car.label = 'Documented';
  const text = describe(file, option('O3'), pageForm());
  assert.match(text.lines[1][1], /per vehicle-hour \(our estimate\) \+ .* per km \(our value, Documented\)\)/);
  assert.equal(text.kmHint, 'Left empty: 0.3 EUR, our value, Documented.');
  assert.doesNotMatch(JSON.stringify(text), /the calculation's value/);
});

test('the day that opens chosen: a hypothetical flood opens on its first what-if day, not the all-open baseline', () => {
  const { startingDate } = require('../calc/business.js');
  const hypothetical = {
    scenario: { kind: 'hypothetical', dates: [
      { id: 'base', label: 'Baseline: every bridge open' },
      { id: 'map-10', label: 'What-if: the 10-year flood of the map' },
      { id: 'rise-1', label: 'The river 1 m up', what_if: { river_rise_m: 1 } },
    ] },
  };
  assert.equal(startingDate(hypothetical), 'map-10');
  // A what-if block counts as well as a label that says so.
  hypothetical.scenario.dates.splice(1, 1);
  assert.equal(startingDate(hypothetical), 'rise-1');
  // No what-if day (the worked example), or a real flood: the first date, as the list shows it.
  assert.equal(startingDate({ scenario: { kind: 'hypothetical', dates: [{ id: 'day-0', label: 'The day after' }] } }), 'day-0');
  assert.equal(startingDate({ scenario: { kind: 'real', dates: [{ id: 'a', label: 'What-if: x' }, { id: 'b' }] } }), 'a');
  assert.equal(startingDate({ scenario: { kind: 'hypothetical' } }), null);
});

test('a road whose ends the file names is listed by those names and its number, not as "the main town"', () => {
  const named = JSON.parse(JSON.stringify(results));
  const row = named.traffic.find((entry) => countedCorridors(named).some((road) => road.id === entry.corridor));
  Object.assign(row, { from_name: 'Gabrovo', to_name: 'Shipka', road: 'I-5' });
  const road = countedCorridors(named).find((entry) => entry.id === row.corridor);
  assert.equal(road.name, 'Gabrovo to Shipka (road I-5)');
  delete row.road;
  assert.equal(countedCorridors(named).find((entry) => entry.id === row.corridor).name, 'Gabrovo to Shipka');
});
