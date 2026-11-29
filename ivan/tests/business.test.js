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
  });
  assert.equal(r.lines[0].road, false);
  assert.equal(r.lines[0].costEur, null);
});

test('a step of unknown length is not priced and not counted as 0 days (audit finding 6)', () => {
  const unknown = { id: 'U', name: 'Unknown', steps: [{ name: 'Step', state: 'S4', days: null }] };
  const r = businessCost(business(), unknown, results.states, defaults);
  assert.equal(r.detourCostEur, null);
  assert.equal(r.daysWithNoRoad, null);
  assert.equal(r.daysAtRisk, null);
  assert.equal(r.amountAtRiskEur, null);
  assert.equal(r.lines[0].days, null);
  assert.equal(r.lines[0].costEur, null);
  assert.match(r.problems.join(' '), /not known/);
});

test('the real Evros file: one action on two dates gives two different business figures (audit finding 1)', () => {
  const evros = JSON.parse(
    fs.readFileSync(path.join(__dirname, '..', 'results', 'evros-2026.json'), 'utf8')
  );
  const first = evros.options.find((o) => o.id === 'wait' && o.date === '2026-02-19');
  const second = evros.options.find((o) => o.id === 'wait' && o.date === '2026-02-24');
  assert.ok(first && second && first !== second);
  const corridor = 'road-51-soufli-didymoteicho';
  const place = evros.states[0].places[0].id;
  const cost = (o) =>
    businessCost({ place, corridor, tripsPerDay: 20, dailyFigureEur: null, stockDays: 0 }, o, evros.states, defaultsFromResults(evros));
  // The audit's figures: 10.76 EUR on 19 Feb, 188.27 EUR on 24 Feb, for 20 trips a day.
  assert.equal(cost(first).detourCostEur, 10.76);
  assert.equal(cost(second).detourCostEur, 188.27);
});

test('the page picks the action by the position of its row, not by its id, and shows the date', () => {
  const page = fs.readFileSync(path.join(__dirname, '..', 'calc', 'business-page.js'), 'utf8');
  assert.doesNotMatch(page, /candidate\.id === byId\('option'\)/);
  assert.match(page, /\(\$\{option\.date\}\)/);
});
