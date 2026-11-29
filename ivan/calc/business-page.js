/*
 * The form of the business section: it reads the fields, calls the calculator and writes the result.
 *
 * Purpose:  the glue between business.html and business.js.
 * Data in:  the results files of the map page (window.NEXT_HOUR_DATA, set by dimitar/web/data/data.js when that
 *           file is there), or a results file chosen by the person (agreement B); the fields of the form; and
 *           optionally a document file whose checksum shows that the gross profit is documented (requirement B5).
 *           The part of the address after "#" may name the flood and the day to open with
 *           ("#scenario=<id>&date=<id>", as the map page writes its own address).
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

  /** The floods of the map page, by id: empty when data.js was not found next to the map page. */
  const packed = (window.NEXT_HOUR_DATA && window.NEXT_HOUR_DATA.results) || {};
  const packedOrder = ((window.NEXT_HOUR_DATA && window.NEXT_HOUR_DATA.order) || []).filter((id) => packed[id]);

  /** What the address names after "#": {scenario, date}, each possibly undefined. */
  function fromAddress() {
    const named = {};
    for (const piece of window.location.hash.replace(/^#/, '').split('&')) {
      const [key, value] = piece.split('=');
      if (key && value) {
        named[key] = decodeURIComponent(value);
      }
    }
    return named;
  }

  /**
   * The road that opens chosen: the one the calculation calls the main corridor on the chosen day, when it is
   * among the counted roads. Without this the first road of the file opens, and on Evros that is a road no
   * closure touches, so every action read 0 euros (review of 29 Nov 2026). It chooses a starting point only:
   * the person changes it freely, and no figure is computed here.
   */
  function chooseMainRoad() {
    const date = calculator.datesOf(results).find((one) => one.id === chosenDate());
    const state = date && results.states.find((one) => one.id === date.state);
    const main = state && state.totals && state.totals.main_corridor;
    const select = byId('corridor');
    if (main && Array.from(select.options).some((one) => one.value === main)) {
      select.value = main;
    }
  }

  /**
   * Shows a results file. The lists are built from local values first, and "results" is set only when all of
   * them could be built: a file that is not a results file then leaves the page as it was (review of 29 Nov
   * 2026: such a file used to leave the old result on screen, frozen).
   */
  function load(file, wantedDate) {
    const dates = calculator.datesOf(file);
    const places = file.places.map((place) => [place.id, place.name]);
    const roads = calculator.countedCorridors(file).map((corridor) => [corridor.id, corridor.name]);
    if (!file.scenario || !Array.isArray(file.states) || !Array.isArray(file.options)) {
      throw new Error('it has no scenario, states or options');
    }
    results = file;
    fill(byId('place'), places);
    fill(byId('corridor'), roads);
    fill(byId('date'), dates.map((date) => [date.id, date.label]));
    if (dates.some((date) => date.id === wantedDate)) {
      byId('date').value = wantedDate;
    }
    // One date: shown so that the person knows which day the actions start from, but there is nothing to choose.
    byId('date').disabled = dates.length < 2;
    byId('date-field').hidden = dates.length === 0;
    fillOptions();
    chooseMainRoad();
    byId('scenario').hidden = false;
    byId('start').hidden = true;
    byId('file-problem').textContent = '';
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
    byId('start').hidden = Boolean(option);
    if (!option) {
      byId('start').textContent = `No actions are compared ${chosenDate() === null ? 'for this flood yet' : 'for this day'}, `
        + 'so there is nothing to cost.';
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
      + 'checksum are named. Confirmed: also signed off by a named third party. The word after "Our detour" '
      + 'says how we know the extra minutes and kilometres. A figure you did not enter reads "not entered", and '
      + 'one the calculation cannot give reads "not computed". Neither is ever shown as zero.';
  }

  byId('results-file').addEventListener('change', (event) => {
    const chosen = event.target.files[0];
    if (!chosen) {
      return;
    }
    chosen.text().then((text) => {
      load(JSON.parse(text));
      // The list of floods no longer says what is on show.
      byId('flood').selectedIndex = -1;
    }).catch((error) => {
      byId('file-problem').textContent = `This file could not be read as a results file (${error.message}). `
        + 'The result on the right is still that of the flood chosen before.';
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
    if (event.target.id === 'flood') {
      load(packed[event.target.value]);
      return;
    }
    // The file chooser has its own "change" listener.
    if (event.target.id === 'results-file') {
      return;
    }
    // A new date changes which actions exist, so the list is refilled before the result is shown.
    if (event.target.id === 'date') {
      fillOptions();
      chooseMainRoad();
    }
    show();
  });
  byId('business').addEventListener('submit', (event) => event.preventDefault());

  // The floods of the map page, when its data file was found; otherwise the page asks for a results file.
  if (packedOrder.length > 0) {
    fill(byId('flood'), packedOrder.map((id) => [id, (packed[id].scenario && packed[id].scenario.name) || id]));
    const named = fromAddress();
    if (packed[named.scenario]) {
      byId('flood').value = named.scenario;
    }
    load(packed[byId('flood').value], named.date);
  } else {
    byId('flood-field').hidden = true;
    byId('other-file').open = true;
    byId('other-file').querySelector('summary').textContent = 'Choose a results file from your disk';
    byId('start').textContent = 'Choose a results file in step 1 to begin.';
  }
})();
