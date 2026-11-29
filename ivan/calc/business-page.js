/*
 * The form of the business section: it reads the fields, calls the calculator and writes the result.
 *
 * Purpose:  the glue between business.html and business.js.
 * Data in:  a results file chosen by the person (agreement B) and the fields of the form.
 * Data out: text on the page.
 *
 * It does no arithmetic of its own: every sum comes from NextHourBusiness.businessCost, the one function that
 * is tested (ivan/tests/business.test.js). This file only formats numbers and names the factors.
 * Text from the results file is written with textContent, never as HTML: the file comes from a disk.
 * Nothing is sent, and nothing is stored: no storage, no cookies, no network (requirement B4).
 */
(function () {
  'use strict';

  const byId = (id) => document.getElementById(id);
  const calculator = window.NextHourBusiness;
  let results = null;

  /** `18,000 EUR`; a figure that could not be computed is said in words, never shown as zero. */
  function euros(value) {
    return value === null ? 'not entered' : `${value.toLocaleString('en-GB')} EUR`;
  }

  function days(count) {
    if (count === null) {
      return 'an unknown number of days';
    }
    return `${count} ${count === 1 ? 'day' : 'days'}`;
  }

  /** The number in a field, or null when the field is empty: an empty field is "not entered", not zero. */
  function entered(id) {
    const text = byId(id).value.trim();
    return text === '' ? null : Number(text);
  }

  function fill(select, rows) {
    select.replaceChildren(...rows.map(([value, text]) => new Option(text, value)));
    select.disabled = false;
  }

  function paragraph(parent, className, parts) {
    const element = document.createElement('p');
    element.className = className;
    for (const part of parts) {
      const span = document.createElement('span');
      span.textContent = part;
      element.append(span);
    }
    parent.append(element);
  }

  function load(file) {
    results = file;
    const places = results.places;
    const nameOf = (id) => (places.find((place) => place.id === id) || { name: id }).name;
    const defaults = calculator.defaultsFromResults(results);
    fill(byId('place'), places.map((place) => [place.id, place.name]));
    fill(byId('corridor'), results.traffic.map((row) => [row.corridor, `${nameOf(row.from)} to ${nameOf(row.to)}`]));
    // The value is the row's position: the same action has one row for each date, so the id is not enough.
    fill(byId('option'), (results.options || []).map((option, index) => [
      String(index),
      option.date ? `${option.name} (${option.date})` : option.name,
    ]));
    byId('hour-hint').textContent = `Left empty: ${euros(defaults.costPerVehicleHourEur)}, the value of the results file.`;
    byId('km-hint').textContent = `Left empty: ${euros(defaults.costPerKmEur)}, the value of the results file.`;
    byId('scenario').textContent = results.scenario.banner;
    byId('scenario').hidden = false;
    show();
  }

  function show() {
    if (!results) {
      return;
    }
    const option = (results.options || [])[Number(byId('option').value)];
    byId('result').hidden = !option;
    if (!option) {
      byId('scenario').textContent = `${results.scenario.banner}. This results file compares no actions yet.`;
      return;
    }
    const business = {
      place: byId('place').value,
      corridor: byId('corridor').value,
      tripsPerDay: entered('trips'),
      dailyFigureEur: entered('profit'),
      stockDays: entered('stock'),
      costPerVehicleHourEur: entered('hour'),
      costPerKmEur: entered('km'),
    };
    const result = calculator.businessCost(business, option, results.states, calculator.defaultsFromResults(results));
    // A unit value the business left empty comes from the results file and keeps the label it has there.
    const fromFile = (input) => `results file, ${results.inputs[input].label}`;
    const hourOrigin = business.costPerVehicleHourEur === null
      ? fromFile('value_of_time_eur_per_person_hour') : 'your figure, Declared';
    const kmOrigin = business.costPerKmEur === null ? fromFile('cost_per_km_eur_per_car') : 'your figure, Declared';

    byId('detour').textContent = euros(result.detourCostEur);
    byId('at-risk').textContent = euros(result.amountAtRiskEur);
    byId('at-risk-how').textContent = result.daysAtRisk === null
      ? 'The days with no road could not be read from the results file.'
      : `${days(result.daysWithNoRoad)} with no road, less ${days(business.stockDays || 0)} of stock: `
        + `${days(result.daysAtRisk)} at risk x ${euros(business.dailyFigureEur)} a day (your figure, Declared).`;

    const lines = byId('lines');
    lines.replaceChildren();
    result.lines.forEach((line, index) => {
      const step = option.steps[index];
      const state = results.states.find((candidate) => candidate.id === line.state);
      const title = `${step.name || state.name}, ${days(line.days)}`;
      if (line.road === false) {
        paragraph(lines, 'calc__line', [title, 'Your place has no road to the main town. Your trips do not run and are not priced; these days count as days with no road.']);
      } else if (line.costEur === null) {
        paragraph(lines, 'calc__line', [title, 'Extra cost: not entered.']);
      } else {
        paragraph(lines, 'calc__line', [
          title,
          `${line.tripsPerDay} trips a day (your figure, Declared) x (${line.extraMinutes} extra minutes / 60 x `
            + `${euros(line.costPerVehicleHourEur)} per vehicle-hour (${hourOrigin}) + ${line.extraKm} extra km x `
            + `${euros(line.costPerKmEur)} per km (${kmOrigin})) x ${days(line.days)} = ${euros(line.costEur)}`,
          `Our detour: ${state.corridors.find((row) => row.corridor === business.corridor).label}. `
            + `State ${state.id}: ${state.name}.`,
        ]);
      }
    });
    byId('problems').textContent = result.problems.join(' ');
    byId('labels').textContent = 'Declared: typed in by you from your own records. The label after "Our detour" '
      + 'says how we know the extra minutes and kilometres. A figure you did not enter is shown as "not entered", never as zero.';
  }

  byId('results-file').addEventListener('change', (event) => {
    const chosen = event.target.files[0];
    if (!chosen) {
      return;
    }
    chosen.text().then((text) => load(JSON.parse(text))).catch((error) => {
      byId('scenario').textContent = `This file could not be read as a results file: ${error.message}`;
      byId('scenario').hidden = false;
    });
  });
  byId('business').addEventListener('input', show);
  byId('business').addEventListener('submit', (event) => event.preventDefault());
})();
