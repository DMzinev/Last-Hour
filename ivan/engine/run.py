"""One run of the engine: a scenario folder goes in, a results file comes out.

Purpose:  the one command of requirement V4. It reads a scenario folder, decides the status of each section
          (rule P1), costs every state that a date, an option step or a "check first" answer needs, repeats
          the arithmetic 1,000 times for the ranges (C5), and sums the options over their days.
Data in:  a scenario folder in the form of agreement A (docs/SPEC.md, section 4.3) and a settings file with
          every unit value, its range, label and source.
Data out: a results file in the form of agreement B (docs/SPEC.md, section 4.4). The example of the form is
          contracts/worked-example.results.json.
Run:      python3 -m ivan.engine.run <scenario folder> --settings <settings file> [--out <results file>]
          (from the repository root; the default output is ivan/results/<scenario id>.json)

Written as "not computed" (null) until task T4: options of a scenario with several dates, the loss of a wrong
"check first" answer and its sentence (O4), the "pays for itself" sentence (O6), the verdict on field reports
(O5), the importance and the depth class of a section, the repair cost of roads (C13).
"""
import argparse
import json
import random
import statistics
from pathlib import Path
from typing import Any

from ivan.engine.cost import corridor_euros, state_cost
from ivan.engine.status import section_status

CONTRACT_VERSION = 1

# From the strongest to the weakest way of knowing a number (docs/SPEC.md, section 2).
LABELS = ["Observed", "Derived", "Modelled", "Declared", "Assumed"]

# The files of agreement A that the engine reads. map.json is for the page only.
FILES = ("scenario", "network", "places", "flood", "options", "records", "traffic")

# The unit values that the repeats vary. Requirement C5: only inputs whose range has a source; the traffic of
# each corridor is the third one. The slow speed is not varied, because it would change the routes.
VARIED = ("value_of_time_eur_per_person_hour", "cost_per_km_eur_per_car")

EXPOSED_NOTE = (
    "An upper bound: what a day of full standstill would be worth. Not a loss, and never added to the detour cost."
)


def weakest(labels):
    """The label of a number computed from several inputs: that of its weakest input (requirement H1)."""
    for label in labels:
        if label not in LABELS:
            raise ValueError(f"An input has the label {label!r}; every input needs one of {LABELS}.")
    return max(labels, key=LABELS.index)


def _read_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def read_folder(folder):
    """Read the files of a scenario folder and check that they name each other's ids correctly.

    Out: {"scenario": ..., "network": ..., ..., "sources": ...}, each as it stands in its file.
    A missing sources.json gives None: the origin of the raw files is a goal for the proof of concept, not a
    gate (docs/SPEC.md, section 3.8, V1). Every other file must be there.
    """
    folder = Path(folder)
    data = {name: _read_json(folder / f"{name}.json") for name in FILES}
    sources = folder / "sources.json"
    data["sources"] = _read_json(sources) if sources.exists() else None

    sections = {piece["section"] for piece in data["network"]["pieces"]}
    junctions = {junction["id"] for junction in data["network"]["junctions"]}
    places = {place["id"] for place in data["places"]}
    dates = {date["id"] for date in data["scenario"]["dates"]}
    problems = []

    def must_be_known(what, value, known, where):
        if value not in known:
            problems.append(f"{where} names the unknown {what} {value!r}")

    for row in data["flood"]["rows"]:
        must_be_known("section", row["section"], sections, "flood.json")
        must_be_known("date", row["date"], dates, "flood.json")
    reported = set()
    for record in data["records"]:
        must_be_known("section", record["section"], sections, "records.json")
        if record["section"] in reported:
            # Which of two reports decides needs their time and the acceptance rule of requirement O5: task T4.
            problems.append(f"records.json has two records for section {record['section']!r}")
        reported.add(record["section"])
    for option in data["options"]:
        for step in option["steps"]:
            for section in step["set"]:
                must_be_known("section", section, sections, f"options.json, option {option['id']}")
    for place in data["places"]:
        must_be_known("junction", place["junction"], junctions, "places.json")
    for row in data["traffic"]:
        must_be_known("place", row["from"], places, "traffic.json")
        must_be_known("place", row["to"], places, "traffic.json")
    must_be_known("place", data["scenario"]["main_town"], places, "scenario.json")
    if problems:
        raise ValueError("The scenario folder does not fit together: " + "; ".join(problems))
    return data


def _draw(generator, low, likely, high):
    """One value of an uncertain input for one repeat.

    The shape is a triangle over low / most likely / high: the convention of the approved plan
    (docs/plan/2026-11-27-approved-plan.md, "Uncertainty") and of docs/spec/2026-11-28-model-input-sources.md.
    An input with no range keeps its one value.
    """
    if low is None or high is None:
        return likely
    return generator.triangular(low, high, likely)


def _range(values):
    """Low / most likely / high of the repeats: 1 in 10 falls below p10, 1 in 10 exceeds p90."""
    tenths = statistics.quantiles(values, n=10)
    return {"p10": tenths[0], "p50": tenths[4], "p90": tenths[8]}


def _weighted(runs, days):
    """Per repeat: the sum over the steps of (the value of the step's state x the days of the step)."""
    return [sum(value * step_days for value, step_days in zip(repeat, days)) for repeat in zip(*runs)]


def _tidy(value: Any) -> Any:
    """Round every decimal number to six places, so that float noise (10.000000000000004 minutes) does not
    reach the file. Six places change no euro, minute or metre that a person would recompute."""
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, dict):
        return {key: _tidy(inner) for key, inner in value.items()}
    if isinstance(value, list):
        return [_tidy(inner) for inner in value]
    return value


class _Run:
    """The shared context of one run: the folder, the settings, the draws, and the states costed so far."""

    def __init__(self, data, settings):
        self.data = data
        self.scenario = data["scenario"]
        self.network = data["network"]
        self.places = data["places"]
        self.likely = {name: entry["likely"] for name, entry in settings.items() if isinstance(entry, dict)}

        # The data work measured "deep" metres with its own depth limit. If the settings name another limit,
        # the file would state a limit that was not the one used.
        if data["flood"]["depth_limit_m"] != self.likely["depth_limit_m"]:
            raise ValueError(
                f"flood.json was prepared with a depth limit of {data['flood']['depth_limit_m']} m, "
                f"the settings say {self.likely['depth_limit_m']} m."
            )

        # The output per person per day comes with the scenario (requirement D10). The worked example has no
        # region, so its toy value comes from its settings file.
        toy = settings.get("output_per_person_per_day_eur", {})
        self.region = self.scenario.get("region") or {
            "code": None,
            "output_per_person_per_day_eur": toy.get("likely"),
            "year": None,
            "label": toy.get("label"),
            "source": toy.get("source"),
        }
        self.likely["output_per_person_per_day_eur"] = self.region["output_per_person_per_day_eur"]

        self.traffic = [
            {"corridor": row["id"], "from": row["from"], "to": row["to"],
             "vehicles_per_day": row["vehicles_per_day"]["value"]}
            for row in data["traffic"]
        ]
        self.traffic_rows = {row["id"]: row for row in data["traffic"]}
        # Convention, not a requirement: "the main corridor" of requirement C6 is the one with the most
        # traffic; of two equal ones, the first in traffic.json.
        counted = [row for row in self.traffic if row["vehicles_per_day"] is not None]
        self.main_corridor = max(counted, key=lambda row: row["vehicles_per_day"])["corridor"] if counted else None

        unit_values = VARIED + ("people_per_car", "slow_speed_kmh")
        self.unit_label = weakest([self.network["label"]] + [settings[name]["label"] for name in unit_values])

        # The same draws serve every state and every option, so two options are always compared in the same
        # repeat (requirement C5). The fixed starting number makes two runs give the same file.
        generator = random.Random(settings["seed"])
        self.draws = []
        for _ in range(settings["repeats"]):
            values = dict(self.likely)
            for name in VARIED:
                values[name] = _draw(generator, settings[name]["low"], settings[name]["likely"], settings[name]["high"])
            vehicles = {
                row["id"]: _draw(generator, row["vehicles_per_day"]["low"], row["vehicles_per_day"]["value"],
                                 row["vehicles_per_day"]["high"])
                for row in data["traffic"]
            }
            self.draws.append((values, vehicles))

        self.flood_rows = {(row["date"], row["section"]): row for row in data["flood"]["rows"]}
        self.records = {record["section"]: record for record in data["records"]}
        self.section_names = {}
        self.bridges = set()
        for piece in self.network["pieces"]:
            self.section_names.setdefault(piece["section"], piece["name"])
            if piece["bridge"]:
                self.bridges.add(piece["section"])
        self.set_by_an_option = {
            section for option in data["options"] for step in option["steps"] for section in step["set"]
        }

        self.states = {}      # state id -> the state as it is written to the file
        self.state_ids = {}   # (date, statuses that are not "open") -> state id
        self.runs = {}        # state id -> per repeat: lost time, extra km, vehicles with no route

    def touched(self, date):
        """The sections that the file lists for a date, in the order of network.json: those with water on that
        date, with a report or a record, or named by an option. Every other section is open."""
        return [
            section for section in self.section_names
            if (date, section) in self.flood_rows or section in self.records or section in self.set_by_an_option
        ]

    def statuses_of(self, date):
        """The status of every touched section on a date, by rule P1."""
        statuses = {}
        for section in self.touched(date):
            record = self.records.get(section)
            statuses[section] = section_status(
                self.flood_rows.get((date, section)), self.scenario["kind"], record["status"] if record else None
            )
        return statuses

    def state(self, date, statuses, planned=(), name=None):
        """Return the id of the state with these statuses on this date. A new state is costed once.

        In:
          statuses  {section: status}
          planned   the sections whose status is a plan or a "what if", not something seen: set by an option
                    step, or the answer tried for "check first". They get no evidence.
          name      a name for the state; without one it is named by its statuses
        The routes are searched once, with the most likely values. The repeats only redo the arithmetic
        (docs/SPEC.md, section 4.4).
        """
        not_open = tuple(sorted((section, status) for section, status in statuses.items() if status != "open"))
        key = (date, not_open)
        if key in self.state_ids:
            return self.state_ids[key]
        state_id = f"S{len(self.states)}"
        self.state_ids[key] = state_id

        cost = state_cost(self.network, statuses, self.traffic, self.places, self.scenario["main_town"], self.likely)
        repeats = len(self.draws)
        lost_time, extra_km, no_route = [0.0] * repeats, [0.0] * repeats, [0.0] * repeats
        corridors = []
        for row in cost["corridors"]:
            corridor = row["corridor"]
            source = self.traffic_rows[corridor]["source"]
            out = dict(row)
            out["label"] = weakest([self.traffic_rows[corridor]["label"], self.unit_label])
            out["source"] = (
                f"Engine: the vehicles ({source}) x the extra time and distance on the network "
                "x the unit values in `inputs`"
            )
            corridors.append(out)
            if row["vehicles_per_day"] is None:
                continue
            if not row["route"]:
                for repeat, (_, vehicles) in enumerate(self.draws):
                    no_route[repeat] += vehicles[corridor]
                continue
            euros = [
                corridor_euros(vehicles[corridor], row["extra_minutes"], row["extra_km"], values)
                for values, vehicles in self.draws
            ]
            out["lost_time_eur"] = _range([time for time, _ in euros])
            out["extra_km_eur"] = _range([km for _, km in euros])
            for repeat, (time, km) in enumerate(euros):
                lost_time[repeat] += time
                extra_km[repeat] += km
        self.runs[state_id] = (lost_time, extra_km, no_route)

        # No corridor could be priced and some traffic is unknown: the state has no money figure.
        priced = cost["totals"]["detour_cost_eur"] is not None
        main = next((row for row in cost["corridors"] if row["corridor"] == self.main_corridor), None)
        labels = [row["label"] for row in corridors] + [place["label"] for place in self.places]
        if self.region["label"] is not None:
            labels.append(self.region["label"])
        totals = {
            "lost_time_eur": _range(lost_time) if priced else None,
            "extra_km_eur": _range(extra_km) if priced else None,
            "detour_cost_eur_per_day": _range([a + b for a, b in zip(lost_time, extra_km)]) if priced else None,
            "vehicles_per_day_with_no_route": cost["totals"]["vehicles_per_day_with_no_route"],
            "people_cut_off": cost["totals"]["people_cut_off"],
            "output_exposed_eur_per_day": cost["totals"]["output_exposed_eur_per_day"],
            "output_per_person_per_day_eur": self.region["output_per_person_per_day_eur"],
            "output_exposed_note": EXPOSED_NOTE,
            "extra_minutes_main_corridor": main["extra_minutes"] if main else None,
            "label": weakest(labels),
            "source": "Engine: the sum of the corridors of this state; the people of places.json; "
                      "the output per person of the region",
        }

        sections = []
        for section in self.touched(date):
            flood_row = self.flood_rows.get((date, section))
            record = self.records.get(section)
            if section in planned:
                evidence = None
            elif record:
                evidence = "record" if record["kind"] == "replay_of_record" else "field"
            else:
                evidence = flood_row["evidence"] if flood_row else None
            sections.append({
                "id": section,
                "name": self.section_names[section],
                "status": statuses.get(section, "open"),
                "evidence": evidence,
                "depth_class": None,
                "flooded_m": flood_row["under_water_m"] if flood_row else None,
                "bridge": section in self.bridges,
                "importance": None,
                "label": self.data["flood"]["label"],
                "source": self.data["flood"]["source"],
            })

        details = {place["id"]: place for place in self.places}
        places = [
            {
                "id": row["id"],
                "name": details[row["id"]]["name"],
                "route": row["route"],
                "extra_minutes_to_main_town": row["extra_minutes_to_main_town"],
                "people": details[row["id"]]["people"],
                "label": weakest([details[row["id"]]["label"], self.network["label"]]),
                "source": details[row["id"]]["source"],
            }
            for row in cost["places"]
        ]

        by_statuses = ", ".join(f"{section} {status.replace('_', ' ')}" for section, status in not_open)
        self.states[state_id] = {
            "id": state_id,
            "name": name or by_statuses or "Every road open",
            "date": date,
            "corridors": corridors,
            "totals": totals,
            "sections": sections,
            "places": places,
        }
        return state_id

    def check_first(self, date, statuses):
        """Each unclear section of a date, computed both ways (requirement P2).

        Until a report arrives the date itself shows the "closed" result. The two states here are what the
        page switches between when a person presses "confirmed closed" or "confirmed open" (requirement S5).
        """
        entries = []
        for section, status in statuses.items():
            if status != "unclear":
                continue
            entry = {"date": date, "section": section, "sentence": None, "loss_if_wrong": None}
            for side, answer in (("if_closed", "confirmed_closed"), ("if_open", "confirmed_open")):
                state_id = self.state(date, {**statuses, section: answer}, planned={section})
                entry[side] = {"state": state_id, "totals": self.states[state_id]["totals"], "options": None}
            entry["label"] = weakest([entry["if_closed"]["totals"]["label"], entry["if_open"]["totals"]["label"]])
            entry["source"] = "Engine: the same state costed twice, with this section closed and with it open"
            entries.append(entry)
        return entries

    def options(self, date, statuses):
        """The options as sequences of steps on one date, ranked (requirements O1 and O3).

        A step sets the status of the sections it names; a status that a step has set stays until a later
        step sets it again. Ranking: fewer vehicle-days with no route first, then lower detour cost
        (decision 019, point 5). "Ranks ahead in N %" counts the repeats in which that order holds.
        """
        rows = []
        runs = {}
        for option in self.data["options"]:
            current, planned, steps, labels = dict(statuses), set(), [], []
            for step in option["steps"]:
                current.update(step["set"])
                planned.update(step["set"])
                state_id = self.state(date, current, planned)
                if self.states[state_id]["totals"]["detour_cost_eur_per_day"] is None:
                    raise ValueError(
                        f"Option {option['id']}: state {state_id} has no priced corridor. Ranking such an "
                        "option is task T4."
                    )
                steps.append({"name": step["name"], "state": state_id, "days": step["days"]})
                labels += [step["label"], self.states[state_id]["totals"]["label"]]
            days = [step["days"] for step in steps]
            lost_time, extra_km, no_route = (
                _weighted([self.runs[step["state"]][part] for step in steps], days) for part in range(3)
            )
            detour = [time + km for time, km in zip(lost_time, extra_km)]
            runs[option["id"]] = list(zip(no_route, detour))

            def over_the_days(field):
                values = [self.states[step["state"]]["totals"][field] for step in steps]
                if any(value is None for value in values):
                    return None
                return sum(value * step_days for value, step_days in zip(values, days))

            rows.append({
                "id": option["id"],
                "name": option["name"],
                "steps": steps,
                "days": sum(days),
                "lost_time_eur": _range(lost_time),
                "extra_km_eur": _range(extra_km),
                "detour_cost_eur": _range(detour),
                "vehicle_days_with_no_route": over_the_days("vehicles_per_day_with_no_route"),
                "person_days_cut_off": over_the_days("people_cut_off"),
                "output_exposed_eur": over_the_days("output_exposed_eur_per_day"),
                "avoided_eur_per_day": None,
                "pays_for_itself_sentence": None,
                "label": weakest(labels),
                "source": "Engine: the totals of the states of its steps x the days of each step",
            })

        rows.sort(key=lambda row: (row["vehicle_days_with_no_route"], row["detour_cost_eur"]["p50"]))
        for rank, row in enumerate(rows, start=1):
            row["rank"] = rank
            row["ranks_ahead_of_share_pct"] = {
                other["id"]: round(
                    100 * sum(mine < theirs for mine, theirs in zip(runs[row["id"]], runs[other["id"]]))
                    / len(self.draws),
                    1,
                )
                for other in rows if other is not row
            }
        return rows


def run(folder, settings):
    """Compute the results of one scenario.

    In:   folder    the path of a scenario folder (agreement A)
          settings  the content of a settings file: one entry per unit value with low, likely, high, label
                    and source, plus "repeats" and "seed"
    Out:  the results file as a dict (agreement B). The same inputs give the same dict.
    """
    data = read_folder(folder)
    engine = _Run(data, settings)
    scenario = data["scenario"]

    dates, check_first = [], []
    for date in scenario["dates"]:
        statuses = engine.statuses_of(date["id"])
        dates.append({**date, "state": engine.state(date["id"], statuses, name=date["label"])})
        check_first += engine.check_first(date["id"], statuses)
    # A sequence of repairs starts from the one state after the flood. With several dates the options are
    # compared per date; that form is task T4, so until then they are "not computed".
    options = None
    if len(dates) == 1:
        only_date = dates[0]["id"]
        options = engine.options(only_date, engine.statuses_of(only_date))

    return _tidy({
        "contract_version": CONTRACT_VERSION,
        "scenario": {
            "id": scenario["id"],
            "name": scenario["name"],
            "kind": scenario["kind"],
            "banner": scenario["banner"],
            "dates": dates,
            "main_town": scenario["main_town"],
            "region": engine.region,
        },
        "inputs": {name: entry for name, entry in settings.items() if isinstance(entry, dict)},
        "sources": data["sources"],
        "traffic": [
            {
                "corridor": row["id"],
                "from": row["from"],
                "to": row["to"],
                "vehicles_per_day": row["vehicles_per_day"],
                "vehicle_classes": row.get("vehicle_classes"),
                "year": row.get("year"),
                "month": row.get("month"),
                "kind": row.get("kind"),
                "provider": row.get("provider"),
                "background_model": None,
                "label": row["label"],
                "source": row["source"],
            }
            for row in data["traffic"]
        ],
        "states": list(engine.states.values()),
        "options": options,
        "check_first": check_first,
        "field_reports": None,
        "road_repair": None,
    })


def main(arguments=None):
    """The one command: read a scenario folder and a settings file, write the results file."""
    parser = argparse.ArgumentParser(description="Compute the results file of one scenario folder.")
    parser.add_argument("folder", type=Path, help="a scenario folder (docs/SPEC.md, section 4.3)")
    parser.add_argument("--settings", type=Path, required=True, help="the settings file with the unit values")
    parser.add_argument("--out", type=Path, help="default: ivan/results/<scenario id>.json")
    chosen = parser.parse_args(arguments)

    results = run(chosen.folder, _read_json(chosen.settings))
    out = chosen.out or Path(__file__).resolve().parents[1] / "results" / f"{results['scenario']['id']}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=1, ensure_ascii=False)
        file.write("\n")
    print(f"{out}: {len(results['states'])} states, {len(results['options'] or [])} options")


if __name__ == "__main__":
    main()
