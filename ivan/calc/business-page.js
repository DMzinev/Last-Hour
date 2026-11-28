/*
 * The form of the business section: it reads the fields, calls the calculator and writes the result.
 *
 * Purpose:  the glue between business.html and business.js.
 * Data in:  a results file chosen by the person (agreement B), the fields of the form, and optionally a document
 *           file whose checksum shows that the gross profit is documented (requirement B5).
 * Data out: text on the page.
 *
 * It decides nothing of its own: which dates, options and roads are offered, every sum and every word of the
 * result come from NextHourBusiness (business.js), which is tested (ivan/tests/business.test.js). This file
 * only moves values between the form and those functions.
 * Text from the results file is written with textContent, never as HTML: the file comes from a disk.
 * Nothing is sent, and nothing is stored: no storage, no cookies, no network (requirement B4, decision 027).
 * The evidence document is read in memory for its checksum only; the file itself is kept nowhere.
 */
(function () {
  'use strict';

  const byId = (id) => document.getElementById(id);
  const calculator = window.NextHourBusiness;
  const FIGURES = ['trips', 'profit', 'stock', 'hour', 'km'];
  let results = null;
  let checksum = '';
  // Each chosen evidence file gets a number, so that a slow digest of an earlier file cannot overwrite a later one.
  let checksumRun = 0;

  function fill(select, rows) {
    select.replaceChildren(...rows.map(([value, text]) => new Option(text, value)));
    select.disabled = rows.length === 0;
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

  /** The date chosen, or null when the file names no dates (then every option is shown). */
  function chosenDate() {
    return calculator.datesOf(results).length === 0 ? null : byId('date').value;
  }

  /** The options of the chosen date; the action looked at before stays chosen if that date has it too. */
  function fillOptions() {
    const before = byId('option').value;
    const options = calculator.optionsOn(results, chosenDate());
    fill(byId('option'), options.map((option) => [option.id, option.name]));
    if (options.some((option) => option.id === before)) {
      byId('option').value = before;
    }
  }

  function load(file) {
    results = file;
    const dates = calculator.datesOf(results);
    fill(byId('place'), results.places.map((place) => [place.id, place.name]));
    fill(byId('corridor'), calculator.countedCorridors(results).map((corridor) => [corridor.id, corridor.name]));
    fill(byId('date'), dates.map((date) => [date.id, date.label]));
    // One date: shown so that the person knows which day the actions start from, but there is nothing to choose.
    byId('date').disabled = dates.length < 2;
    byId('date-field').hidden = dates.length === 0;
    fillOptions();
    byId('scenario').hidden = false;
    show();
  }

  function readForm() {
    const figures = {};
    for (const id of FIGURES) {
      const input = byId(id);
      figures[id] = calculator.readFigure(input.value, input.validity.badInput);
    }
    return {
      place: byId('place').value,
      corridor: byId('corridor').value,
      figures,
      evidence: {
        document: byId('evidence-document').value,
        page: byId('evidence-page').value,
        checksum,
        confirmedBy: byId('evidence-confirmed').value,
      },
    };
  }

  function show() {
    const form = readForm();
    const marks = calculator.fieldMarks(form.figures, form.evidence);
    for (const id of FIGURES) {
      byId(`${id}-level`).textContent = marks.levels[id];
      byId(`${id}-note`).textContent = marks.notes[id];
    }
    if (!results) {
      return;
    }
    byId('scenario').textContent = results.scenario.banner;
    const option = calculator.findOption(results, byId('option').value, chosenDate());
    byId('result').hidden = !option;
    if (!option) {
      byId('scenario').textContent = `${results.scenario.banner}. This results file compares no actions `
        + `${chosenDate() === null ? 'yet' : 'for this date'}.`;
      return;
    }
    const text = calculator.describe(results, option, form);
    byId('hour-hint').textContent = text.hourHint;
    byId('km-hint').textContent = text.kmHint;
    byId('detour').textContent = text.detour;
    byId('at-risk').textContent = text.atRisk;
    byId('at-risk-how').textContent = text.atRiskHow;
    const lines = byId('lines');
    lines.replaceChildren();
    for (const parts of text.lines) {
      paragraph(lines, 'calc__line', parts);
    }
    byId('problems').textContent = text.problems;
    byId('labels').textContent = 'Declared: typed in by you. Documented: the document, its page and its '
      + 'checksum are named. Confirmed: also signed off by a named third party. The label after "Our detour" '
      + 'says how we know the extra minutes and kilometres. A figure you did not enter is shown as "not entered", '
      + 'one the results file cannot give as "not computed", never as zero.';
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

  byId('evidence-file').addEventListener('change', (event) => {
    const chosen = event.target.files[0];
    const run = ++checksumRun;
    const note = byId('evidence-checksum');
    checksum = '';
    show();
    if (!chosen) {
      note.textContent = 'No file chosen. The file is read on this computer only.';
      return;
    }
    note.textContent = `Reading ${chosen.name}...`;
    const subtle = window.crypto && window.crypto.subtle;
    chosen.arrayBuffer()
      .then((bytes) => calculator.sha256Prefix(bytes, subtle))
      .then((hex) => {
        if (run !== checksumRun) {
          return;
        }
        if (hex === null) {
          note.textContent = `${chosen.name}: checksum not available in this browser.`;
        } else {
          checksum = hex;
          note.textContent = `${chosen.name}: checksum ${hex} (the first 16 hex characters of its SHA-256).`;
        }
        show();
      })
      .catch((error) => {
        if (run === checksumRun) {
          note.textContent = `${chosen.name} could not be read: ${error.message}`;
        }
      });
  });

  byId('business').addEventListener('input', (event) => {
    // A new date changes which actions exist, so the list is refilled before the result is shown.
    if (event.target.id === 'date') {
      fillOptions();
    }
    show();
  });
  byId('business').addEventListener('submit', (event) => event.preventDefault());
})();
