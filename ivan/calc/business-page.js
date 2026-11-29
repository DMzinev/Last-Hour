/*
 * The business page: it reads the fields, calls the calculator and writes the table of actions.
 *
 * Purpose:  the glue between business.html and business.js.
 * Data in:  the results files of the map page (window.NEXT_HOUR_DATA, set by dimitar/web/data/data.js when that
 *           file is there), or a results file chosen by the person (agreement B); either may hold shared lists,
 *           which calculator.expandShared puts back before anything reads the file. The fields of the form; and
 *           optionally a document file whose checksum shows that the gross profit is documented (requirement B5).
 *           The part of the address after "#" may name the flood and the day to open with
 *           ("#scenario=<id>&date=<id>", as the map page writes its own address).
 * Data out: text on the page: one table row per action of the chosen day, each with a button that opens the
 *           lines of how its figures are made.
 *
 * It decides nothing of its own: which dates, actions and roads are offered, every sum and every word of the
 * table come from NextHourBusiness (business.js), which is tested (ivan/tests/business.test.js). This file only
 * moves values between the form and those functions, and builds the table's elements.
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
  // The actions whose lines are open, by id. Several may be open at once (to compare two side by side, and so
  // that a printout shows every row the person opened); kept while the figures change, so typing never folds them.
  const open = new Set();
  // The flood of the map page now on show ('' for a file from the disk), to put the list back after a bad one.
  let shownFlood = '';

  function fill(select, rows) {
    select.replaceChildren(...rows.map(([value, text]) => new Option(text, value)));
    select.disabled = rows.length === 0;
  }

  /** The list of days: the loose entries, then one optgroup per group, as calculator.dayList gives them. */
  function fillDays(select, days) {
    const groups = days.groups.map((group) => {
      const optgroup = document.createElement('optgroup');
      optgroup.label = group.label;
      optgroup.append(...group.entries.map((entry) => new Option(entry.label, entry.id)));
      return optgroup;
    });
    select.replaceChildren(...days.loose.map((entry) => new Option(entry.label, entry.id)), ...groups);
  }

  function element(tag, className, text) {
    const made = document.createElement(tag);
    if (className) {
      made.className = className;
    }
    if (text !== undefined) {
      made.textContent = text;
    }
    return made;
  }

  /** The date chosen, or null when the file names no dates (then every action is shown). */
  function chosenDate() {
    return calculator.datesOf(results).length === 0 ? null : byId('date').value;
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
   * Selects the road that opens chosen on the day chosen. The choice is calculator.startingRoad's (tested
   * there); this only sets the list. A starting point: the person changes it freely, and no figure is computed.
   */
  function chooseMainRoad() {
    const road = calculator.startingRoad(results, chosenDate());
    if (road !== null) {
      byId('corridor').value = road;
    }
  }

  /**
   * Shows a results file. Its shared lists are expanded and the lists are built from local values first, and
   * "results" is set only when all of them could be built: a file that is not a results file then leaves the
   * page as it was (review of 29 Nov 2026: such a file used to leave the old result on screen, frozen).
   */
  function load(raw, wantedDate) {
    const file = calculator.expandShared(raw);
    if (!file || !file.scenario || !Array.isArray(file.states) || !Array.isArray(file.options)
        || !Array.isArray(file.places)) {
      throw new Error('it has no flood, roads or actions in it');
    }
    const dates = calculator.datesOf(file);
    const places = file.places.map((place) => [place.id, place.name]);
    const roads = calculator.countedCorridors(file).map((corridor) => [corridor.id, corridor.name]);
    results = file;
    open.clear();
    fill(byId('place'), places);
    fill(byId('corridor'), roads);
    fillDays(byId('date'), calculator.dayList(file));
    // The day the address names, else the calculator's starting day (a what-if, not Gabrovo's all-open baseline).
    const firstDate = dates.some((date) => date.id === wantedDate) ? wantedDate : calculator.startingDate(file);
    if (firstDate !== null) {
      byId('date').value = firstDate;
    }
    // One date: shown so that the person knows which day the actions start from, but there is nothing to choose.
    byId('date').disabled = dates.length < 2;
    byId('date-field').hidden = dates.length === 0;
    chooseMainRoad();
    byId('scenario').hidden = false;
    byId('file-problem').textContent = '';
    show();
  }

  /** Loads a file and, when it cannot be read, says so under the inputs; the table keeps the flood shown before. */
  function tryLoad(raw, wantedDate) {
    try {
      load(raw, wantedDate);
      return true;
    } catch (error) {
      byId('file-problem').textContent = `This calculation could not be read (${error.message}). `
        + 'The table still shows the flood chosen before.';
      return false;
    }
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

  /** One figure cell: the value, and the reason under it when the calculation cannot give the figure. */
  function figureCell(figure, className, extra) {
    const td = element('td');
    const missing = ['not entered', 'not computed', 'not used'].includes(figure.value);
    td.append(element('span', `value ${className}${missing ? ' value--missing' : ''}`, figure.value));
    for (const text of [figure.reason, extra]) {
      if (text) {
        td.append(element('span', 'sub', text));
      }
    }
    return td;
  }

  /** The chevron of a row's button: drawn, so that it turns with the row and follows the text colour. */
  function chevron() {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 22 22');
    svg.setAttribute('aria-hidden', 'true');
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', 'M8 5l6 6-6 6');
    path.setAttribute('fill', 'none');
    path.setAttribute('stroke', 'currentColor');
    path.setAttribute('stroke-width', '2');
    path.setAttribute('stroke-linecap', 'round');
    path.setAttribute('stroke-linejoin', 'round');
    svg.append(path);
    return svg;
  }

  /** The two table rows of one action: its figures, and the lines of how they are made (open or folded). */
  function actionRow(row, index) {
    const isOpen = open.has(row.id);
    const howId = `how-${index}`;
    const tr = element('tr', `row${isOpen ? ' is-open' : ''}`);
    const th = element('th');
    th.scope = 'row';
    const button = element('button', 'toggle');
    button.type = 'button';
    button.dataset.action = row.id;
    button.setAttribute('aria-expanded', String(isOpen));
    button.setAttribute('aria-controls', howId);
    const words = element('span');
    words.append(element('span', 'toggle__name', row.name), element('span', 'toggle__span', row.span));
    button.append(chevron(), words);
    th.append(button);
    tr.append(
      th,
      figureCell(row.noRoad, 'value--days', row.noRoad.stock),
      figureCell(row.detour, ''),
      figureCell(row.atRisk, ''),
    );

    const how = element('tr', 'how-row');
    how.id = howId;
    how.hidden = !isOpen;
    const td = element('td');
    td.colSpan = 4;
    const box = element('div', 'how');
    box.append(element('p', 'how__title', 'How these figures are made, step by step'));
    for (const parts of row.how.lines) {
      const line = element('p', 'line');
      for (const part of parts) {
        line.append(element('span', '', part));
      }
      box.append(line);
    }
    box.append(element('p', 'how__risk', `Gross profit at risk: ${row.how.atRiskHow}`));
    box.append(element('p', 'how__note', row.how.roadNote));
    td.append(box);
    how.append(td);
    return [tr, how];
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
    byId('what-if').textContent = calculator.whatIfNote(results, chosenDate());
    const table = calculator.actionRows(results, chosenDate(), form);
    const any = table.rows.length > 0;
    byId('result').hidden = !any;
    byId('start').hidden = any;
    if (!any) {
      byId('start').textContent = `No actions are compared ${chosenDate() === null ? 'for this flood yet' : 'for this day'}, `
        + 'so there is nothing to cost.';
      return;
    }
    byId('hour-hint').textContent = table.hourHint;
    byId('km-hint').textContent = table.kmHint;
    byId('rows').replaceChildren(...table.rows.flatMap(actionRow));
  }

  // A row's button opens or folds its lines in place, so that the focus stays on the button it was on.
  byId('rows').addEventListener('click', (event) => {
    const button = event.target.closest('button.toggle');
    if (!button) {
      return;
    }
    const isOpen = button.getAttribute('aria-expanded') !== 'true';
    if (isOpen) {
      open.add(button.dataset.action);
    } else {
      open.delete(button.dataset.action);
    }
    button.setAttribute('aria-expanded', String(isOpen));
    button.closest('tr').classList.toggle('is-open', isOpen);
    byId(button.getAttribute('aria-controls')).hidden = !isOpen;
  });

  byId('results-file').addEventListener('change', (event) => {
    const chosen = event.target.files[0];
    if (!chosen) {
      return;
    }
    chosen.text().then((text) => {
      let raw;
      try {
        raw = JSON.parse(text);
      } catch (error) {
        raw = null;
      }
      if (tryLoad(raw)) {
        // The list of floods no longer says what is on show.
        byId('flood').selectedIndex = -1;
        shownFlood = '';
      }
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
      // A flood that cannot be read leaves the list on the flood still shown, so that the list never lies.
      if (tryLoad(packed[event.target.value])) {
        shownFlood = event.target.value;
      } else {
        event.target.value = shownFlood;
      }
      return;
    }
    // The file choosers have their own "change" listeners.
    if (event.target.type === 'file') {
      return;
    }
    // A new date changes which actions exist and which road is longest, so the road is chosen again.
    if (event.target.id === 'date') {
      open.clear();
      chooseMainRoad();
    }
    show();
  });
  byId('business').addEventListener('submit', (event) => event.preventDefault());

  // The floods of the map page, when its data file was found; otherwise the page asks for a file.
  if (packedOrder.length > 0) {
    fill(byId('flood'), packedOrder.map((id) => [id, (packed[id].scenario && packed[id].scenario.name) || id]));
    const named = fromAddress();
    if (packed[named.scenario]) {
      byId('flood').value = named.scenario;
    }
    if (tryLoad(packed[byId('flood').value], named.date)) {
      shownFlood = byId('flood').value;
    }
  } else {
    byId('flood-field').hidden = true;
    byId('other-file').open = true;
    byId('other-file').querySelector('summary').textContent = 'Choose a file of the calculation from your disk';
    byId('start').textContent = 'Choose a file of the calculation below the inputs to begin.';
  }
})();
