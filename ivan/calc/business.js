/*
 * The business calculator (docs/SPEC.md, section 3.9; decision 021).
 *
 * Purpose:  a business types in its own figures and sees what an option costs that business:
 *           the detour cost of its own trips, and the days and the amount at risk while its place has no road.
 * Data in:  what the business typed (label: Declared), one option and the states of a results file
 *           (agreement B, docs/SPEC.md section 4.4).
 * Data out: the two amounts, the day counts, and one line per step of the option with the factors behind it,
 *           so that a person can recompute every line with a calculator (requirement B3).
 *
 * This is the one place where the page does arithmetic. It is a plain script on purpose: the page must open
 * from disk, and a browser does not load scripts that import each other from disk. The page reads it through
 * the global `NextHourBusiness`; the tests read it through `require`.
 *
 * Nothing here sends or stores anything (requirement B4).
 */
(function (root) {
  'use strict';

  /** A figure counts as entered only if it is a finite number that is not negative. */
  function isAmount(value) {
    return typeof value === 'number' && Number.isFinite(value) && value >= 0;
  }

  function roundToCents(value) {
    return Math.round(value * 100) / 100;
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
   *                    days on which the place has a road. null if the trips were not entered or the corridor
   *                    is not in the results file.
   *   daysWithNoRoad   days on which the place of the business has no route
   *   daysAtRisk       those days minus the days of stock, never below zero
   *   amountAtRiskEur  days at risk x the business's own figure per day. null if that figure was not entered.
   *   lines            one per step, with every factor
   *   problems         what could not be computed, in words
   *
   * Rules (decision 021):
   *   - On a day with no road the trips are not priced: they do not run, so pricing them would count the
   *     same day twice.
   *   - A figure that was not entered gives null, never zero.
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
    let detourKnown = tripsEntered;
    let daysWithNoRoad = 0;
    let roadKnown = true;

    if (!tripsEntered) {
      problems.push('The trips per day were not entered.');
    }

    for (const step of option.steps) {
      if (!isAmount(step.days)) {
        // A step of unknown length cannot be priced: say so, never count it as 0 days.
        lines.push({
          state: step.state,
          days: null,
          road: null,
          route: null,
          tripsPerDay: tripsEntered ? business.tripsPerDay : null,
          extraMinutes: null,
          extraKm: null,
          costPerVehicleHourEur,
          costPerKmEur,
          costEur: null,
        });
        detourKnown = false;
        roadKnown = false;
        problems.push(`The length of the step in state ${step.state} is not known, so it is not priced.`);
        continue;
      }
      const state = stateById.get(step.state);
      const place = state ? state.places.find((p) => p.id === business.place) : undefined;
      const corridor = state ? state.corridors.find((c) => c.corridor === business.corridor) : undefined;
      const line = {
        state: step.state,
        days: step.days,
        road: place ? place.route : null,
        route: corridor ? corridor.route : null,
        tripsPerDay: tripsEntered ? business.tripsPerDay : null,
        extraMinutes: corridor ? corridor.extra_minutes : null,
        extraKm: corridor ? corridor.extra_km : null,
        costPerVehicleHourEur,
        costPerKmEur,
        costEur: null,
      };
      lines.push(line);

      if (!place) {
        roadKnown = false;
        problems.push(`The place ${business.place} is not in state ${step.state}.`);
      } else if (!place.route) {
        daysWithNoRoad += step.days;
        continue;
      }

      if (!corridor) {
        detourKnown = false;
        problems.push(`The corridor ${business.corridor} is not in state ${step.state}.`);
      } else if (corridor.route && tripsEntered) {
        const perDay =
          business.tripsPerDay *
          ((corridor.extra_minutes / 60) * costPerVehicleHourEur + corridor.extra_km * costPerKmEur);
        line.costEur = roundToCents(step.days * perDay);
        detourSum += step.days * perDay;
      }
    }

    const stockDays = isAmount(business.stockDays) ? business.stockDays : 0;
    const daysAtRisk = roadKnown ? Math.max(0, daysWithNoRoad - stockDays) : null;
    const figureEntered = isAmount(business.dailyFigureEur);
    if (!figureEntered) {
      problems.push('The figure per day was not entered.');
    }

    return {
      detourCostEur: detourKnown ? roundToCents(detourSum) : null,
      daysWithNoRoad: roadKnown ? daysWithNoRoad : null,
      daysAtRisk,
      amountAtRiskEur: figureEntered && daysAtRisk !== null ? roundToCents(daysAtRisk * business.dailyFigureEur) : null,
      lines,
      problems,
    };
  }

  const api = { businessCost, defaultsFromResults };
  root.NextHourBusiness = api;
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
