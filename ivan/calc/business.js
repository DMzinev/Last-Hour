/*
 * The business calculator (our requirements, section 3.9; decisions 021 and 027).
 *
 * Purpose:  a business types in its own figures and sees what each action of a day costs that business:
 *           the detour cost of its own trips, and the days and the amount at risk while its place has no road.
 *           The flood, the cut roads, the detours and the days come from the project's results file; the
 *           business's own figures are private and stay in the page (that is why this is not done in the engine).
 * Data in:  what the business typed (label: Declared, or the level its evidence reaches), and a results file
 *           (agreement B, our requirements section 4.4), whose shared lists expandShared puts back first.
 * Data out: per action, the two amounts, the day counts, and one line per step with the factors behind it,
 *           so that a person can recompute every line with a calculator (requirement B3); and the text the page
 *           shows for them (actionRows: one table row per action).
 *
 * This is the one place where the page does arithmetic, and it also holds every choice the page makes about
 * what to show (which options, which roads, which words), so that the tests can check them without a browser.
 * business-page.js only reads fields and writes text. It is a plain script on purpose: the page must open
 * from disk, and a browser does not load scripts that import each other from disk. The page reads it through
 * the global `NextHourBusiness`; the tests read it through `require`.
 *
 * Nothing here sends or stores anything (requirement B4, decision 027).
 */
(function (root) {
  'use strict';

  /** Said for every figure that needs the days of a step the results file gives no days for (review C4). */
  const NO_DAYS = 'not computed: this action has no number of days in the calculation';

  /** A figure counts as entered only if it is a finite number that is not negative. */
  function isAmount(value) {
    return typeof value === 'number' && Number.isFinite(value) && value >= 0;
  }

  function roundToCents(value) {
    return Math.round(value * 100) / 100;
  }

  /**
   * The text of one field, as the calculation may use it.
   *
   * In:  the field's text, and whether the browser flagged it as bad input (a number field holding letters
   *      reports an empty value, so the empty text alone cannot tell "left empty" from "typed nonsense").
   * Out: { value, status }: 'entered' with the number; 'empty' or 'invalid' with null.
   * Why: min="0" on a number field does not stop "-3" from being typed and read (review C3). A figure that is
   *      not a finite number of at least 0 is left out, never replaced by another value.
   */
  function readFigure(text, badInput) {
    const trimmed = String(text === undefined || text === null ? '' : text).trim();
    if (trimmed === '') {
      return { value: null, status: badInput ? 'invalid' : 'empty' };
    }
    const value = Number(trimmed);
    return isAmount(value) ? { value, status: 'entered' } : { value: null, status: 'invalid' };
  }

  function filled(text) {
    return typeof text === 'string' && text.trim() !== '';
  }

  /**
   * How far one figure is verified (requirement B5).
   *
   * In:  { document, page, checksum, confirmedBy }, texts; any may be empty or missing.
   * Out: 'Confirmed' (documented and signed off by a named third party), 'Documented' (document, page and the
   *      file's checksum all recorded), otherwise 'Declared'.
   * Rule: never a higher level than the fields reach. A sign-off without the document behind it is not
   *      "Confirmed": nobody could check what was signed.
   */
  function levelOf(evidence) {
    const e = evidence || {};
    const documented = filled(e.document) && filled(e.page) && filled(e.checksum);
    if (!documented) {
      return 'Declared';
    }
    return filled(e.confirmedBy) ? 'Confirmed' : 'Documented';
  }

  /**
   * The first 16 hex characters of the SHA-256 of a file's bytes.
   *
   * In:  the bytes (ArrayBuffer or typed array) and crypto.subtle, passed in so that a browser without it
   *      (crypto.subtle exists only in secure contexts) gives null instead of an error.
   * Out: a promise of the 16 characters, or of null. 16 characters are enough to tell two documents apart on
   *      screen; the full digest would not fit beside a field.
   */
  function sha256Prefix(bytes, subtle) {
    if (!subtle || typeof subtle.digest !== 'function') {
      return Promise.resolve(null);
    }
    return subtle.digest('SHA-256', bytes).then((digest) =>
      Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, '0')).join('').slice(0, 16)
    );
  }

  /** The keys of a state that may hold a reference to a shared list, and the one inside its totals. */
  const SHAREABLE = ['sections', 'places', 'corridors'];

  /**
   * A results file with its shared lists put back in place (the form fixed on 29 Nov 2026 for files with many
   * dates, which repeat the same lists in thousands of states: Gabrovo's was 43.8 MB against a limit of 20 MB).
   *
   * In:  a results file, as written by the engine or with a top-level "shared" { id: value } and, inside
   *      `states` only, {"$shared": id} in place of a state's sections, places or corridors, or of its
   *      totals.modelled.
   * Out: the file without "shared", each reference replaced by the very value under its id (the same object,
   *      not a copy: a list shared by 3,000 states is held once in memory). A file without "shared" is returned
   *      as it is. Nothing of the input is changed.
   * Throws: an Error naming the id, for a reference that "shared" does not hold. An empty list in its place
   *      would read as "no closed road", a claim the calculation never made.
   */
  function expandShared(results) {
    if (!results || !Object.prototype.hasOwnProperty.call(results, 'shared')) {
      return results;
    }
    const shared = results.shared;
    if (!shared || typeof shared !== 'object' || Array.isArray(shared)) {
      throw new Error('its "shared" part is not a list of named values');
    }
    const resolve = (value) => {
      const isReference = value && typeof value === 'object' && !Array.isArray(value)
        && Object.keys(value).length === 1 && typeof value.$shared === 'string';
      if (!isReference) {
        return value;
      }
      if (!Object.prototype.hasOwnProperty.call(shared, value.$shared)) {
        throw new Error(`it refers to a shared list "${value.$shared}" that it does not hold`);
      }
      return shared[value.$shared];
    };
    const out = Object.assign({}, results);
    delete out.shared;
    if (Array.isArray(results.states)) {
      out.states = results.states.map((state) => {
        const copy = Object.assign({}, state);
        for (const key of SHAREABLE) {
          if (key in copy) {
            copy[key] = resolve(copy[key]);
          }
        }
        if (copy.totals && typeof copy.totals === 'object' && 'modelled' in copy.totals) {
          copy.totals = Object.assign({}, copy.totals, { modelled: resolve(copy.totals.modelled) });
        }
        return copy;
      });
    }
    return out;
  }

  /**
   * The dates of the file, { id, label }, in the file's order. Empty when the file names none.
   * A date with a `what_if` block (a stated river rise or a flood of a published map, requirement P4) has
   * "(What-if)" after its label, so that the list of days never shows a what-if as a flood that happened.
   */
  function datesOf(results) {
    const dates = (results.scenario && results.scenario.dates) || [];
    // A label that already opens with "What-if" (Gabrovo's) is not told so twice.
    return dates.map((date) => {
      const label = date.label || date.id;
      const said = /^what-if\b/i.test(label);
      return { id: date.id, label: `${label}${date.what_if && !said ? ' (What-if)' : ''}` };
    });
  }

  /**
   * The list of days as the "Which day" field shows it: loose entries first, then one group per date group.
   *
   * In:  a results file. A date may carry "short" (a short label) and "group" (an id); the scenario may carry
   *      "date_groups": [{ id, name, tag? }] (Gabrovo: a baseline, three floods of a published map, three river
   *      rises).
   * Out: { loose: [{ id, label }], groups: [{ label, entries: [{ id, label }] }] }. A date whose group is one of
   *      date_groups is an entry of that group, by its short label (its full label when it has none); a group's
   *      label is its name, with its tag after a comma. Groups come in the order of date_groups, entries in the
   *      file's order; a group with no date is left out. Every other date is loose, with its full label (datesOf).
   * Why: seven full labels in one list are too long to tell apart; under a group's name the short label is enough.
   */
  function dayList(results) {
    const dates = (results.scenario && results.scenario.dates) || [];
    const full = datesOf(results);
    const groups = ((results.scenario && results.scenario.date_groups) || []).map((group) => ({
      id: group.id,
      label: filled(group.tag) ? `${group.name}, ${group.tag}` : group.name,
      entries: [],
    }));
    const loose = [];
    dates.forEach((date, index) => {
      const group = groups.find((one) => one.id === date.group);
      if (group) {
        group.entries.push({ id: date.id, label: filled(date.short) ? date.short : full[index].label });
      } else {
        loose.push(full[index]);
      }
    });
    return {
      loose,
      groups: groups.filter((group) => group.entries.length > 0)
        .map((group) => ({ label: group.label, entries: group.entries })),
    };
  }

  /**
   * The day that opens chosen: a starting point only, which the person changes freely.
   *
   * In:  a results file. Out: a date id, or null when the file names no dates.
   * A hypothetical scenario opens on its first what-if day (a what_if block, or a label that opens with
   * "What-if", as datesOf reads it); any other file, or one with no such day, on its first date.
   * Why: Gabrovo's first date is the baseline with every bridge open, so the table opened all zeros
   * (walk through the page, 29 Nov 2026).
   */
  function startingDate(results) {
    const dates = (results.scenario && results.scenario.dates) || [];
    if (dates.length === 0) {
      return null;
    }
    if (results.scenario.kind === 'hypothetical') {
      const whatIf = dates.find((date) => date.what_if || /^what-if\b/i.test(date.label || ''));
      if (whatIf) {
        return whatIf.id;
      }
    }
    return dates[0].id;
  }

  /**
   * The sentence shown under the inputs on a what-if day, or '' on a day of a real flood map.
   *
   * In:  a results file and a date id. The date's `what_if` is either { kind: "river-rise", river_rise_m, ... }
   *      or { kind: "flood-map", return_period_years, ... }, with label, source and optionally "premise".
   * Out: the premise as written, when the block has one: it is the folder's own statement of what the day is.
   *      Otherwise one sentence with the block's label and source; a river rise is named with its height, and a
   *      flood map names no rise it does not have.
   */
  function whatIfNote(results, dateId) {
    const date = ((results.scenario && results.scenario.dates) || []).find((one) => one.id === dateId);
    const whatIf = date && date.what_if;
    if (!whatIf) {
      return '';
    }
    if (filled(whatIf.premise)) {
      return whatIf.premise;
    }
    const origin = [whatIf.label, whatIf.source].filter(filled).join('; ');
    if (whatIf.kind === 'flood-map') {
      return `The roads of this day are a what-if, not a flood that happened${origin ? ` (${origin})` : ''}.`;
    }
    const rise = isAmount(whatIf.river_rise_m) ? `${whatIf.river_rise_m} m` : 'a height not in the calculation';
    return 'The roads of this day are a what-if, not a flood that happened: '
      + `the river is taken to rise ${rise}${origin ? ` (${origin})` : ''}.`;
  }

  /**
   * The options of one date. The file has one row per option per date with the same id on every date
   * (review C1), so a list of all rows would show each name once per date. With no date (dateId null), all.
   */
  function optionsOn(results, dateId) {
    const options = results.options || [];
    return dateId === null ? options : options.filter((option) => option.date === dateId);
  }

  /** The option row of that id on that date: the id alone matches one row per date. */
  function findOption(results, id, dateId) {
    return optionsOn(results, dateId).find((option) => option.id === id);
  }

  /**
   * The roads a business can choose: the corridors that appear in the "corridors" of at least one state.
   *
   * In:  a results file. Out: [{ id, name }] in the order of results.traffic.
   * Why: results.traffic also lists thousands of "gravity" corridors, an estimate with no row in any state, for
   *      which no detour can be given (review C2). A corridor is named by its two places. The main town is
   *      not in `places`, and the scenario block gives it by an id only (Tsarevo: "node-273488674"; review of
   *      29 Nov 2026), so it is named "the main town": the file holds no name for it, and none is made up. A
   *      corridor with an end that has no name is "an unnamed road section", never its id.
   */
  function countedCorridors(results) {
    const counted = new Set();
    for (const state of results.states || []) {
      for (const row of state.corridors || []) {
        counted.add(row.corridor);
      }
    }
    const names = new Map((results.places || []).map((place) => [place.id, place.name]));
    const mainTown = results.scenario && results.scenario.main_town;
    const nameOf = (id) => names.get(id) || (id === mainTown ? 'the main town' : null);
    return (results.traffic || [])
      .filter((row) => counted.has(row.corridor))
      .map((row) => {
        // The file's own names of the two ends come first: the ends of a counted road are junctions, which
        // are no places of the list, and the main town has no name in the file.
        const from = row.from_name || nameOf(row.from);
        const to = row.to_name || nameOf(row.to);
        const road = row.road ? ` (road ${row.road})` : '';
        return { id: row.corridor, name: from && to ? `${from} to ${to}${road}` : 'an unnamed road section' };
      });
  }

  /**
   * The road that opens chosen: a starting point only, which the person changes freely. It computes no figure.
   *
   * In:  a results file and the chosen date id (null when the file names no dates).
   * Out: the id of a counted road (countedCorridors), or null when there is none. In this order: the counted road
   *      with the most extra minutes in the state of that date, among those with a route (the first in traffic
   *      order of equal ones); else the date's main corridor (totals.main_corridor), when it is counted; else the
   *      first counted road.
   * Why: the main corridor is the road with the most traffic, not the most delay. On Evros, 24 Feb, it is a road
   *      no closure touches, and the page opened on 0 EUR for every action (review of 29 Nov 2026). A road with
   *      0 extra minutes is not "the most": where no road is longer, the main corridor stands.
   */
  function startingRoad(results, dateId) {
    const roads = countedCorridors(results).map((road) => road.id);
    const date = ((results.scenario && results.scenario.dates) || []).find((one) => one.id === dateId);
    const state = date && (results.states || []).find((one) => one.id === date.state);
    let longest = null;
    for (const row of (state && state.corridors) || []) {
      const longer = longest === null || row.extra_minutes > longest.extra_minutes;
      if (row.route && Number.isFinite(row.extra_minutes) && row.extra_minutes > 0 && roads.includes(row.corridor)
          && longer) {
        longest = row;
      }
    }
    if (longest) {
      return longest.corridor;
    }
    const main = state && state.totals && state.totals.main_corridor;
    if (roads.includes(main)) {
      return main;
    }
    return roads.length > 0 ? roads[0] : null;
  }

  /**
   * The unit values that are used when the business does not enter its own.
   *
   * In:  a results file. Its `inputs` hold the value of time per person-hour, the people per car and the
   *      cost per km, each with a most likely value.
   * Out: { costPerVehicleHourEur, costPerKmEur }.
   * Assumption: one vehicle-hour of the business is worth the value of time of the people in one car. A
   *      business that knows its own cost per vehicle-hour should enter it; that replaces this value.
   */
  function defaultsFromResults(results) {
    const inputs = results.inputs;
    return {
      costPerVehicleHourEur:
        inputs.value_of_time_eur_per_person_hour.likely * inputs.people_per_car.likely,
      costPerKmEur: inputs.cost_per_km_eur_per_car.likely,
    };
  }

  /**
   * What one option costs one business.
   *
   * In:
   *   business  { place, corridor, tripsPerDay, dailyFigureEur, stockDays,
   *               costPerVehicleHourEur, costPerKmEur }   the last three are optional
   *   option    one entry of `options` in the results file: { steps: [{ state, days }] }
   *   states    the `states` of the results file
   *   defaults  the result of defaultsFromResults
   * Out:
   *   detourCostEur    trips x (extra hours x cost per vehicle-hour + extra km x cost per km), summed over the
   *                    days on which the place has a road. null if it cannot be given; detourWhy says why.
   *   daysWithNoRoad   days on which the place of the business has no route (null, daysWhy says why)
   *   daysAtRisk       those days minus the days of stock, never below zero
   *   amountAtRiskEur  days at risk x the business's own figure per day (null, atRiskWhy says why)
   *   lines            one per step, with every factor; `why` says why its costEur is null
   *   problems         what could not be computed, in words
   *
   * A `why` is 'not entered' when a field of the business is empty, or 'not computed: <reason>' when the
   * results file cannot give the figure; entering a number would not help then, so that reason comes first.
   *
   * Rules (decision 021):
   *   - On a day with no road the trips are not priced: they do not run, so pricing them would count the
   *     same day twice.
   *   - A figure that was not entered gives null, never zero. A step with no days gives null, never zero.
   *   - Days of stock that were not entered count as none. Stock is optional, and leaving it out must not
   *     make the days at risk look smaller.
   */
  function businessCost(business, option, states, defaults) {
    const costPerVehicleHourEur = isAmount(business.costPerVehicleHourEur)
      ? business.costPerVehicleHourEur
      : defaults.costPerVehicleHourEur;
    const costPerKmEur = isAmount(business.costPerKmEur) ? business.costPerKmEur : defaults.costPerKmEur;
    const tripsEntered = isAmount(business.tripsPerDay);
    const stateById = new Map(states.map((state) => [state.id, state]));

    const lines = [];
    const problems = [];
    let detourSum = 0;
    let detourWhy = null;
    let daysWithNoRoad = 0;
    let daysWhy = null;
    const notComputed = (current, reason) => current || `not computed: ${reason}`;

    if (!tripsEntered) {
      problems.push('The trips per day were not entered.');
    }

    for (const step of option.steps) {
      const state = stateById.get(step.state);
      const place = state ? (state.places || []).find((p) => p.id === business.place) : undefined;
      const corridor = state ? (state.corridors || []).find((c) => c.corridor === business.corridor) : undefined;
      const daysKnown = isAmount(step.days);
      const line = {
        state: step.state,
        days: daysKnown ? step.days : null,
        road: place ? place.route : null,
        route: corridor ? corridor.route : null,
        tripsPerDay: tripsEntered ? business.tripsPerDay : null,
        extraMinutes: corridor ? corridor.extra_minutes : null,
        extraKm: corridor ? corridor.extra_km : null,
        costPerVehicleHourEur,
        costPerKmEur,
        costEur: null,
        why: null,
      };
      lines.push(line);

      if (!place) {
        daysWhy = notComputed(daysWhy, 'your place is not in every step of this action');
        problems.push(`The place ${business.place} is not in state ${step.state}.`);
      } else if (!place.route) {
        if (daysKnown) {
          daysWithNoRoad += step.days;
        } else {
          daysWhy = daysWhy || NO_DAYS;
          line.why = NO_DAYS;
        }
        continue;
      }

      if (!corridor) {
        line.why = 'not computed: the calculation has no row for your road in this step';
        problems.push(`The corridor ${business.corridor} is not in state ${step.state}.`);
      } else if (!corridor.route) {
        // The place has a road but this corridor has none: the trips cannot run, yet the place is not cut
        // off, so neither the detour nor the days with no road can price them. Shown, not counted as zero.
        line.why = 'not computed: your road has no route at all in this step, so there is no detour to price';
      } else if (!Number.isFinite(corridor.extra_minutes) || !Number.isFinite(corridor.extra_km)) {
        line.why = 'not computed: the calculation gives no extra minutes or kilometres for your road here';
      } else if (!daysKnown) {
        line.why = NO_DAYS;
      } else if (!tripsEntered) {
        line.why = 'not entered';
      } else {
        const perDay =
          business.tripsPerDay *
          ((corridor.extra_minutes / 60) * costPerVehicleHourEur + corridor.extra_km * costPerKmEur);
        line.costEur = roundToCents(step.days * perDay);
        detourSum += step.days * perDay;
      }
      if (line.why && line.why !== 'not entered') {
        detourWhy = detourWhy || line.why;
      }
    }

    // An action with a step of unknown length has unknown figures, even where the place keeps its road on that
    // step: "0 days with no road" and "0 EUR at risk" over an unknown span read as a known answer (review of
    // 29 Nov 2026, Tsarevo's announced metal bridge). The reason comes before "not entered".
    if (option.steps.some((step) => !isAmount(step.days))) {
      daysWhy = daysWhy || NO_DAYS;
      detourWhy = detourWhy || NO_DAYS;
    }
    if (!detourWhy && !tripsEntered) {
      detourWhy = 'not entered';
    }
    const stockDays = isAmount(business.stockDays) ? business.stockDays : 0;
    const daysAtRisk = daysWhy ? null : Math.max(0, daysWithNoRoad - stockDays);
    const figureEntered = isAmount(business.dailyFigureEur);
    if (!figureEntered) {
      problems.push('The figure per day was not entered.');
    }
    const atRiskWhy = daysWhy || (figureEntered ? null : 'not entered');

    return {
      detourCostEur: detourWhy ? null : roundToCents(detourSum),
      detourWhy,
      daysWithNoRoad: daysWhy ? null : daysWithNoRoad,
      daysWhy,
      daysAtRisk,
      amountAtRiskEur: atRiskWhy ? null : roundToCents(daysAtRisk * business.dailyFigureEur),
      atRiskWhy,
      lines,
      problems,
    };
  }

  // ---- The words the page shows. No arithmetic below: every number comes from businessCost. ----

  /** `18,000 EUR`. Only called with a number: a missing figure is said by its `why`, never shown as zero. */
  function euros(value) {
    return `${value.toLocaleString('en-GB')} EUR`;
  }

  function dayCount(count) {
    return count === null ? 'days not in the calculation' : `${count} ${count === 1 ? 'day' : 'days'}`;
  }

  /**
   * An extra time or distance as a reader reads it: one decimal ("1.5", "25"), and a small one by its first
   * figure ("0.04"), so that a detour with a cost never reads as 0. Display only: the sum uses the exact value.
   */
  function detourFigure(value) {
    if (value > 0 && value < 0.05) {
      return value.toLocaleString('en-GB', { maximumSignificantDigits: 1 });
    }
    return value.toLocaleString('en-GB', { maximumFractionDigits: 1 });
  }

  /**
   * What stands beside each typed field: the level of an entered figure, and the warning on one left out.
   *
   * In:  figures { name: readFigure result }, and the evidence of the gross profit.
   * Out: { levels, notes }, keyed by field name; '' where nothing is shown.
   * Only one figure, the gross profit per day, carries evidence fields: docs/design/DESIGN.md section 10 says
   * "the level of verification is one choice for one figure". It is the one money figure a business brings
   * from a document (B1 names the income statement). Every other typed figure is Declared.
   */
  function fieldMarks(figures, evidence) {
    const levels = {};
    const notes = {};
    for (const [name, figure] of Object.entries(figures)) {
      levels[name] = figure.status === 'entered' ? (name === 'profit' ? levelOf(evidence) : 'Declared') : '';
      notes[name] = figure.status === 'invalid' ? 'not a valid figure (left out)' : '';
    }
    return { levels, notes };
  }

  /**
   * What the calculation notes about the chosen road, as one line, or '' when it notes nothing.
   *
   * In:  a results file and the chosen road's id. Its traffic row may carry `range_note`, the folder's own words
   *      on that road's count (our requirements, section 4.4).
   * Why: on Tsarevo the only road gives 0 EUR over a 226-day closure, and the reason (no count, and the fastest
   *      route between its ends does not cross the bridge) is only in that note (review of 29 Nov 2026). It is
   *      shown as written, never reworded into a reason of our own.
   */
  function roadNote(results, corridorId) {
    const row = (results.traffic || []).find((one) => one.corridor === corridorId);
    const note = row && typeof row.range_note === 'string' ? row.range_note.trim() : '';
    if (note === '') {
      return '';
    }
    return `What the calculation notes about this road: ${note}${note.endsWith('.') ? '' : '.'}`;
  }

  /**
   * Everything the result block shows, as text.
   *
   * In:  the results file, the chosen option, and the form as the page read it:
   *      { place, corridor, figures: { trips, profit, stock, hour, km } (each a readFigure result),
   *        evidence: { document, page, checksum, confirmedBy } }.
   * Out: { detour, atRisk, atRiskHow, lines: [[text, ...]], problems, levels, notes, roadNote, hourHint, kmHint }.
   *      `levels` and `notes` are those of fieldMarks; `roadNote` is that of roadNote.
   */
  /** The business of businessCost, from the form as the page reads it (see describe). */
  function businessOf(form) {
    const f = form.figures;
    return {
      place: form.place,
      corridor: form.corridor,
      tripsPerDay: f.trips.value,
      dailyFigureEur: f.profit.value,
      stockDays: f.stock.value,
      costPerVehicleHourEur: f.hour.value,
      costPerKmEur: f.km.value,
    };
  }

  function describe(results, option, form) {
    const f = form.figures;
    const defaults = defaultsFromResults(results);
    const result = businessCost(businessOf(form), option, results.states, defaults);

    const { levels, notes } = fieldMarks(f, form.evidence);
    const yours = (name) => `your figure, ${levels[name]}`;
    // A unit value the business left out comes from the results file and keeps the label it has there. An
    // Assumed one reads "our estimate", which says the same in plain words; any other label is named
    // (walk through the page, 29 Nov 2026: "the calculation's value, Assumed" read like a database).
    const fromFile = (input) => {
      const label = results.inputs[input].label;
      return label === 'Assumed' ? 'our estimate' : `our value, ${label}`;
    };
    const hourOrigin = f.hour.value === null ? fromFile('value_of_time_eur_per_person_hour') : yours('hour');
    const kmOrigin = f.km.value === null ? fromFile('cost_per_km_eur_per_car') : yours('km');
    // businessCost sees only "no figure"; a figure typed but left out (a negative, letters) is said to be not
    // valid, never "not entered" (review of 29 Nov 2026).
    const tripsWhy = (why) => (why === 'not entered' && f.trips.status === 'invalid'
      ? 'not used: the trips a day you typed are not a valid figure' : why);
    const profitWhy = (why) => (why === 'not entered' && f.profit.status === 'invalid'
      ? 'not used: the gross profit a day you typed is not a valid figure' : why);
    const detourWhy = tripsWhy(result.detourWhy);
    const atRiskWhy = profitWhy(result.atRiskWhy);

    let atRiskHow;
    if (result.daysWithNoRoad === null) {
      atRiskHow = `Days with no road: ${result.daysWhy}.`;
    } else {
      let stock = `${dayCount(f.stock.value)} of stock (${yours('stock')})`;
      if (f.stock.status === 'invalid') {
        stock = 'days of stock not a valid figure (left out, so none counted)';
      } else if (f.stock.value === null) {
        stock = 'no days of stock (none entered, so none counted)';
      }
      let perDay = 'your gross profit a day: not entered';
      if (f.profit.status === 'invalid') {
        perDay = 'your gross profit a day: not a valid figure (left out)';
      } else if (f.profit.value !== null) {
        perDay = `${euros(f.profit.value)} a day (${yours('profit')})`;
      }
      atRiskHow = `${dayCount(result.daysWithNoRoad)} with no road, less ${stock}: `
        + `${dayCount(result.daysAtRisk)} at risk x ${perDay}.`;
    }

    const stateById = new Map(results.states.map((state) => [state.id, state]));
    // The state of a date is named by the date's label, which a reader can place. The engine names every other
    // state by its section ids, so those lines say only how we know the detour; the step's name heads them.
    const datedState = new Set(((results.scenario && results.scenario.dates) || []).map((date) => date.state));
    const lines = result.lines.map((line, index) => {
      const step = option.steps[index];
      const state = stateById.get(line.state);
      const title = `${step.name || (state && state.name) || 'A step of this action'}, ${dayCount(line.days)}`;
      if (line.road === false) {
        const parts = [title, 'Your place has no road to the main town. Your trips do not run and are not priced; '
          + 'these days count as days with no road.'];
        if (line.why) {
          parts.push(`Days with no road: ${line.why}.`);
        }
        return parts;
      }
      if (line.costEur === null) {
        return [title, `Extra cost: ${tripsWhy(line.why).replace(/^not used: /, 'not used, ')}.`];
      }
      const corridor = state.corridors.find((row) => row.corridor === form.corridor);
      return [
        title,
        `${line.tripsPerDay} trips a day (${yours('trips')}) x (${detourFigure(line.extraMinutes)} extra minutes `
          + `/ 60 x ${euros(line.costPerVehicleHourEur)} per vehicle-hour (${hourOrigin}) + `
          + `${detourFigure(line.extraKm)} extra km x ${euros(line.costPerKmEur)} per km (${kmOrigin})) x `
          + `${dayCount(line.days)} = ${euros(line.costEur)}`,
        `How we know the detour: ${corridor.label}.${datedState.has(state.id) ? ` Roads as on: ${state.name}.` : ''}`,
      ];
    });

    const problems = [];
    if (detourWhy) {
      problems.push(`Extra cost of working: ${detourWhy}.`);
    }
    if (atRiskWhy) {
      problems.push(`Gross profit at risk: ${atRiskWhy}.`);
    }

    return {
      detour: detourWhy || euros(result.detourCostEur),
      atRisk: atRiskWhy || euros(result.amountAtRiskEur),
      atRiskHow,
      lines,
      problems: problems.join(' '),
      levels,
      notes,
      roadNote: roadNote(results, form.corridor),
      hourHint: `Left empty: ${euros(defaults.costPerVehicleHourEur)}, `
        + `${fromFile('value_of_time_eur_per_person_hour')}.`,
      kmHint: `Left empty: ${euros(defaults.costPerKmEur)}, ${fromFile('cost_per_km_eur_per_car')}.`,
    };
  }

  /**
   * A figure of describe as the two parts a table cell shows: the value, and the reason when it is not computed.
   * 'not computed: <reason>' becomes { value: 'not computed', reason }, and 'not used: <reason>' (a typed figure
   * that is not valid) { value: 'not used', reason }; anything else is the value itself.
   */
  function cell(text) {
    for (const value of ['not computed', 'not used']) {
      const prefix = `${value}: `;
      if (text.startsWith(prefix)) {
        return { value, reason: text.slice(prefix.length) };
      }
    }
    return { value: text, reason: '' };
  }

  /**
   * How the days with no road stand against the stock, in words: the second line of the days cell.
   * In: the businessCost result and the stock field as read (readFigure). Only called when the days are known.
   */
  function againstStock(cost, stock) {
    if (cost.daysWithNoRoad === 0) {
      return 'no day at risk';
    }
    if (cost.daysAtRisk === 0) {
      return 'covered by your stock';
    }
    const atRisk = `${dayCount(cost.daysAtRisk)} at risk`;
    if (stock.status === 'invalid') {
      return `${atRisk} (days of stock not a valid figure, so none counted)`;
    }
    if (stock.value === null) {
      return `${atRisk} (no stock entered, so none counted)`;
    }
    return `${atRisk} after your ${dayCount(stock.value)} of stock`;
  }

  /**
   * One row per action of the chosen day, for the table that sets every action side by side.
   *
   * In:  a results file (shared lists already expanded), the chosen date id (null when the file names no
   *      dates), and the form as the page reads it (see describe).
   * Out: { rows, hourHint, kmHint }. Each row: { id, name, span ('over 10 days'), noRoad: { value, reason,
   *      stock }, detour: { value, reason }, atRisk: { value, reason }, how: { lines, atRiskHow, roadNote } }.
   * The order is the calculation's (optionsOn), and nothing here ranks, marks or compares the rows: the map
   * ranks the actions by the cost to everyone, which is not the cost to this business. Every figure comes from
   * businessCost and describe, so the table and the lines under it can never disagree.
   */
  function actionRows(results, dateId, form) {
    const defaults = defaultsFromResults(results);
    const business = businessOf(form);
    let hints = { hourHint: '', kmHint: '' };
    const rows = optionsOn(results, dateId).map((option) => {
      const cost = businessCost(business, option, results.states, defaults);
      const text = describe(results, option, form);
      hints = { hourHint: text.hourHint, kmHint: text.kmHint };
      const noRoad = cost.daysWithNoRoad === null
        ? Object.assign(cell(cost.daysWhy), { stock: '' })
        : { value: dayCount(cost.daysWithNoRoad), reason: '', stock: againstStock(cost, form.figures.stock) };
      return {
        id: option.id,
        name: option.name,
        span: isAmount(option.days) ? `over ${dayCount(option.days)}` : dayCount(null),
        noRoad,
        detour: cell(text.detour),
        atRisk: cell(text.atRisk),
        how: { lines: text.lines, atRiskHow: text.atRiskHow, roadNote: text.roadNote },
      };
    });
    return Object.assign({ rows }, hints);
  }

  const api = {
    NO_DAYS, readFigure, levelOf, sha256Prefix, expandShared, datesOf, dayList, startingDate, whatIfNote, optionsOn,
    findOption,
    countedCorridors, startingRoad, defaultsFromResults, businessCost, fieldMarks, roadNote, describe, actionRows,
  };
  root.NextHourBusiness = api;
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
