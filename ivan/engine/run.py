"""One run of the engine: a scenario folder goes in, a results file comes out.

Purpose:  the one command of requirement V4. It reads a scenario folder, decides the status of each section
          (rule P1), costs every state that a date, an option step or a "check first" answer needs, repeats
          the arithmetic 1,000 times for the ranges (C5), and sums the options over their days.
Data in:  a scenario folder in the form of agreement A (our requirements, section 4.3), with an optional
          repairs.json for the best order of repairs (requirement O2), an optional elevation.json for the dates that
          state a what-if river rise (requirement P4, ivan/engine/elevation.py), and a settings file with every
          unit value, its range, label and source. A date may instead name its Copernicus water products
          ("water" in scenario.json, requirement P5): the engine then reads them itself from the data folder
          (ivan/engine/products.py, ivan/sources/); only that path needs the readers' libraries.
Data out: a results file in the form of agreement B (our requirements, section 4.4). The example of the form is
          contracts/worked-example.results.json.
Run:      python3 -m ivan.engine.run <scenario folder> --settings <settings file> [--data <data folder>]
          [--out <results file>] (from the repository root; the default output is ivan/results/<scenario id>.json;
          --data is needed only when a date names water products)

"Most likely" in every range is the figure computed from the most likely inputs, so that a person can recompute
it by hand (C10); p10, p50 and p90 come from the 1,000 repeats (Ivan, in chat on 28 Nov 2026). Options are
ranked by it.

What an option avoids per day (O6) is measured against "no action": the roads as they are on the option's date,
or under the "check first" answer that its options start from. Written as "not computed" (null): the depth
class of a section. The repair cost of flooded roads (C13) is a ceiling from ivan/engine/repair.py, shown apart.
"""
import argparse
import itertools
import json
import math
import random
import statistics
from pathlib import Path
from typing import Any

from ivan.engine.cost import corridor_euros, state_cost
from ivan.engine.elevation import file_problems, flood_rows, is_number
from ivan.engine.field_report import galileo_fields, report_fields
from ivan.engine.gravity import gravity_corridors
from ivan.engine import in_doubt
from ivan.engine import products
from ivan.engine.page_fields import (FLOOD_MAP, RIVER_RISE, WHAT_IF_KINDS, mark_same_as, over_channel,
                                     what_if_kind)
from ivan.engine.repair import road_repair
from ivan.engine.status import section_status

CONTRACT_VERSION = 6  # 2: the gravity estimate (`gravity`, `modelled` lines; requirement C4)
                      # 3: the main corridor of a state, what a check-first answer changes (decision 031)
                      # 4: what an option avoids per day (O6), what returns when a section alone is reopened and
                      #    its importance (decision 034)
                      # 5: the best order of repairs from an optional repairs.json (requirement O2)
                      # 6: a ceiling for the repair cost of flooded roads (requirement C13, decision 036)

# From the strongest to the weakest way of knowing a number (our requirements, section 2).
LABELS = ["Observed", "Derived", "Modelled", "Declared", "Assumed"]

# Scenario folders whose numbers are toy values on purpose, so that the arithmetic can be checked by hand.
TEST_FIXTURES = {"worked-example"}

# The files of agreement A that the engine reads. map.json is for the page only.
FILES = ("scenario", "network", "places", "flood", "options", "records", "traffic")

# The unit values that the repeats vary. Requirement C5: only inputs whose range has a source; the traffic of
# each corridor is the third one. The slow speed is not varied, because it would change the routes.
VARIED = ("value_of_time_eur_per_person_hour", "cost_per_km_eur_per_car")

# The page (dimitar/web/js/viewstate.js) leaves out a longer state name, so a longer listing of sections is
# replaced by a count.
STATE_NAME_LONGEST = 120

# The order in which a count name lists the statuses: from the worst for traffic to the best.
NAME_ORDER = ("closed", "confirmed_closed", "slow", "unclear", "confirmed_open")

GRAVITY_ROW_SOURCE = "Engine: gravity estimate, see the block gravity"

# The figures that return when one section alone is reopened, in the order that ranks them (decision 034): the
# order of O1, vehicles with no route before euros, then the people cut off.
RETURN_FIGURES = ("vehicles_per_day_with_no_route", "detour_cost_eur_per_day", "people_cut_off")

# The statuses of a section that reopening can change; "open" and "confirmed_open" have nothing to return.
REOPENABLE = ("closed", "confirmed_closed", "slow", "unclear")

REPAIR_ORDER_SOURCE = ("Engine: every order of the repairs of repairs.json, costed as an option; one crew, at most "
                       "one temporary action")

RETURNS_SOURCE = "Engine: the state of the date minus the same state with this section alone open; most likely values"

AGAINST = "against leaving the roads as they are on this date"

EXPOSED_NOTE = (
    "An upper bound: what a day of full standstill would be worth. Not a loss, and never added to the detour cost."
)


def weakest(labels):
    """The label of a number computed from several inputs: that of its weakest input (requirement H1)."""
    for label in labels:
        if label not in LABELS:
            raise ValueError(f"An input has the label {label!r}; every input needs one of {LABELS}.")
    return max(labels, key=LABELS.index)


def _holds_on(record, date):
    """A record without holds_on holds on every date (agreement A); one with it, only on the dates it lists."""
    return "holds_on" not in record or date in record["holds_on"]


def _read_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def read_folder(folder, data_folder=None):
    """Read the files of a scenario folder and check that they name each other's ids correctly.

    In:  folder  the scenario folder; data_folder  the folder that holds the water products that dates name
         ("water", requirement P5), or None when no date names any
    Out: {"scenario": ..., "network": ..., ..., "sources": ...}, each as it stands in its file, plus "products":
         {date id: {"labels", "water"}} for the dates whose rows the engine read from products.
    A missing sources.json gives None: the origin of the raw files is a goal for the proof of concept, not a
    gate (our requirements, section 3.8, V1). A missing repairs.json gives None too (requirement O2). Every other file
    must be there.
    """
    folder = Path(folder)
    data = {name: _read_json(folder / f"{name}.json") for name in FILES}
    sources = folder / "sources.json"
    data["sources"] = _read_json(sources) if sources.exists() else None
    # No folder of today holds repair times for more than one site, and decision 024 forbids inventing them:
    # without repairs.json there is no best order of repairs (requirement O2), and nothing else changes.
    repairs = folder / "repairs.json"
    data["repairs"] = _read_json(repairs) if repairs.exists() else None
    # Records that hold on only some dates stand beside records.json, in scenario.json (dimitar/data/check_folder.py):
    # from here on they are records like the others, each with its holds_on.
    data["records"] = data["records"] + data["scenario"].get("records_on_some_dates", [])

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
            # Which of two reports decides needs the date each belongs to; records.json has no date id yet
            # (Dimitar's task T2b). Until then a second record for a section is refused, not guessed between.
            problems.append(f"records.json has two records for section {record['section']!r}")
        reported.add(record["section"])
        # A date the scenario does not have would make the record hold on no date at all, silently.
        for date in record.get("holds_on", []):
            must_be_known("date", date, dates, f"the record of section {record['section']!r}, holds_on,")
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
    if data["repairs"] is not None:
        problems += _repair_problems(data["repairs"], sections)
    elevation_file = folder / "elevation.json"
    data["elevation"] = _read_json(elevation_file) if elevation_file.exists() else None
    problems += _what_if_problems(data)
    problems += products.problems(folder, data, data_folder)

    # Decision 024: a number about the world labelled Assumed is made up, and is refused. Rough but real data
    # passes; a value nobody knows is null. Only the worked example, a test fixture of toy values, is exempt.
    if data["scenario"]["id"] not in TEST_FIXTURES:
        made_up = [f"people of {place['name']}" for place in data["places"]
                   if place["people"] is not None and place["label"] == "Assumed"]
        made_up += [f"traffic of corridor {row['id']}" for row in data["traffic"]
                    if row["vehicles_per_day"]["value"] is not None and row["label"] == "Assumed"]
        if made_up:
            problems.append("these numbers are made up (label Assumed; give a source or write null): "
                            + ", ".join(made_up))
    if problems:
        raise ValueError("The scenario folder does not fit together: " + "; ".join(problems))
    # Requirement P4: the water of a what-if date is computed from elevation.json and the date's river rise, and
    # joins flood.json's rows, so that rule P1, the costs, the options and the repair block treat it like any water.
    # A what-if of kind "flood-map" has its rows in flood.json already.
    for date in data["scenario"]["dates"]:
        if "what_if" in date and what_if_kind(date["what_if"]) == RIVER_RISE:
            data["flood"]["rows"] = data["flood"]["rows"] + flood_rows(
                data["elevation"], date["id"], date["what_if"]["river_rise_m"], data["flood"]["depth_limit_m"],
                data["network"])
    # Requirement P5: the water of a date that names its products is read by the engine itself, and its rows join
    # flood.json's in the same way.
    rows, data["products"] = products.date_rows(folder, data, data_folder)
    data["flood"]["rows"] = data["flood"]["rows"] + rows
    # Owner's decision 1 of 29 Nov 2026: a product used as evidence is measured per section and never becomes a
    # row, so it changes no status and no figure; the engine only writes sentences about it.
    data["evidence"] = products.date_evidence(folder, data, data_folder)
    return data


def _what_if_problems(data):
    """What does not fit in the what-if dates of scenario.json and in elevation.json (requirement P4); an empty
    list if it fits. The rise must be one that the file can answer: above 0 and at most its max_rise_m."""
    elevation = data["elevation"]
    problems = []
    if elevation is not None:
        problems += file_problems(elevation, {piece["id"] for piece in data["network"]["pieces"]})
        if elevation.get("label") not in LABELS:
            problems.append(f"elevation.json has the label {elevation.get('label')!r}; it must be one of {LABELS}")
    dated = {row["date"] for row in data["flood"]["rows"]}
    for date in data["scenario"]["dates"]:
        if "what_if" not in date:
            continue
        where = f"scenario.json, date {date['id']!r}, what_if,"
        what_if = date["what_if"]
        if not isinstance(what_if, dict):
            problems.append(f"{where} is {what_if!r}; it must be an object with river_rise_m, label and source")
            continue
        rise = what_if.get("river_rise_m")
        kind = what_if_kind(what_if)
        if kind not in WHAT_IF_KINDS:
            problems.append(f"{where} has kind {kind!r}; it must be one of {list(WHAT_IF_KINDS)}")
            continue
        if what_if.get("label") not in LABELS:
            problems.append(f"{where} has the label {what_if.get('label')!r}; it must be one of {LABELS}")
        if not isinstance(what_if.get("source"), str) or not what_if["source"].strip():
            problems.append(f"{where} has no source: the premise of the what-if must be stated")
        if kind == FLOOD_MAP:
            # A published flood map: its water is flood.json's rows for the date; a rise would be a second water.
            if "river_rise_m" in what_if:
                problems.append(f"{where} is of kind 'flood-map' and has river_rise_m {rise!r}: its water is the "
                                "rows of flood.json, so it states no river rise")
            continue
        if elevation is None:
            problems.append(f"{where} states a river rise and the folder has no elevation.json")
        elif not is_number(rise) or rise <= 0:
            problems.append(f"{where} has river_rise_m {rise!r}; it must be a number above 0")
        elif is_number(elevation.get("max_rise_m")) and rise > elevation["max_rise_m"]:
            problems.append(f"{where} has river_rise_m {rise!r}, above the max_rise_m {elevation['max_rise_m']!r} "
                            "of elevation.json: the file lists no step for that rise")
        if date["id"] in dated:
            problems.append(f"{where} states a river rise and flood.json has rows for the date too; a date has "
                            "one or the other, not both")
    return problems


def _repair_problems(repairs, sections):
    """What does not fit in repairs.json (requirement O2), each naming its action; an empty list if it fits.

    The limit of 6 permanent actions is that of O2: 720 orders, each costed as an option.
    """
    # An empty list would give one order of no steps, which has no days to cost.
    problems = [] if repairs else ["repairs.json holds no action"]
    seen = set()
    for action in repairs:
        where = f"repairs.json, action {action['id']!r}"
        if action["id"] in seen:
            problems.append(f"{where} is there twice")
        seen.add(action["id"])
        if action["section"] not in sections:
            problems.append(f"{where} names the unknown section {action['section']!r}")
        if action["status_after"] not in ("open", "slow"):
            problems.append(f"{where} has status_after {action['status_after']!r}; it must be 'open' or 'slow'")
        days = action["days"]
        # bool is an int in Python: true would pass as 1 day.
        if isinstance(days, bool) or not isinstance(days, (int, float)) or not math.isfinite(days) or days <= 0:
            problems.append(f"{where} has days {days!r}; it must be a number above 0")
        if action["label"] not in LABELS:
            problems.append(f"{where} has the label {action['label']!r}; it must be one of {LABELS}")
        if not isinstance(action["temporary"], bool):
            problems.append(f"{where} has temporary {action['temporary']!r}; it must be true or false")
    permanent = [action for action in repairs if action["temporary"] is False]
    if len(permanent) > 6:
        problems.append("repairs.json has more than 6 actions that are not temporary: "
                        + ", ".join(action["id"] for action in permanent))
    repaired = {action["section"] for action in permanent}
    for action in repairs:
        if action["temporary"] is True and action["section"] not in repaired:
            problems.append(f"repairs.json, action {action['id']!r} is temporary, and its section "
                            f"{action['section']!r} has no action that is not temporary")
    return problems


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
    """The range of one money figure.

    In:  values[0] computed from the most likely inputs; values[1:] the repeats.
    Out: "likely" is values[0]; 1 repeat in 10 falls below p10, 1 in 10 exceeds p90. With real ranges p50 is
         not "likely": the median of a sum is not the sum of the most likely inputs.
    """
    tenths = statistics.quantiles(values[1:], n=10)
    return {"likely": values[0], "p10": tenths[0], "p50": tenths[4], "p90": tenths[8]}


def _distance_m(lat_a, lon_a, lat_b, lon_b):
    """Distance on the ground between two points. Flat-earth approximation: under 0.1 % off over the few
    kilometres between two crossings; revisit if candidates lie hundreds of km apart."""
    mean_lat = math.radians((lat_a + lat_b) / 2)
    dx = math.radians(lon_b - lon_a) * math.cos(mean_lat)
    dy = math.radians(lat_b - lat_a)
    return 6_371_000 * math.hypot(dx, dy)


def _weighted(runs, days):
    """Per repeat: the sum over the steps of (the value of the step's state x the days of the step).
    None if a step's value or its number of days is unknown."""
    if any(part is None for part in runs) or None in days:
        return None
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
             "vehicles_per_day": row["vehicles_per_day"]["value"], "modelled": row.get("kind") == "gravity"}
            for row in data["traffic"]
        ]
        self.traffic_rows = {row["id"]: row for row in data["traffic"]}
        self.counted_traffic = [row for row in self.traffic if not row["modelled"]]
        self.has_gravity = len(self.counted_traffic) < len(self.traffic)
        # Convention, not a requirement (decision 031): the candidates for "the main corridor" of requirement C6
        # are the counted corridors that share the most vehicles a day. Which one it is depends on the state
        # (main_corridor): on Evros a count and an upper limit share the top figure, and only one of them carries the detour.
        # A gravity corridor is never a candidate.
        counted = [row for row in self.traffic if row["vehicles_per_day"] is not None and not row["modelled"]]
        most = max((row["vehicles_per_day"] for row in counted), default=None)
        self.main_candidates = [row["corridor"] for row in counted if row["vehicles_per_day"] == most]

        unit_values = VARIED + ("people_per_car", "slow_speed_kmh")
        self.unit_label = weakest([self.network["label"]] + [settings[name]["label"] for name in unit_values])

        # The same draws serve every state and every option, so two options are always compared in the same
        # repeat (requirement C5). The fixed starting number makes two runs give the same file.
        # draws[0] holds the most likely values, so every list of results starts with the most likely figure
        # (see _range); draws[1:] are the repeats.
        generator = random.Random(settings["seed"])
        self.draws = [(dict(self.likely), {row["id"]: row["vehicles_per_day"]["value"] for row in data["traffic"]})]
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
        # Requirement P4: the water of a what-if date rests on its premise (the rise) and on elevation.json. Both
        # labels join the label of every figure of the date (H1), and the source says what the water is.
        # A what-if of kind "flood-map" rests on its premise (a published map of a flood with a return period) and
        # on flood.json, whose rows are its water: both labels join in the same way.
        self.what_if = {}
        for date in self.scenario["dates"]:
            if "what_if" in date and what_if_kind(date["what_if"]) == FLOOD_MAP:
                premise, flood = date["what_if"], data["flood"]
                # Both are sentences in the folders of today; their own full stop is dropped before the "; ".
                stated = "; ".join(text.strip().rstrip(".") for text in (premise.get("premise"), premise["source"])
                                   if text)
                water = (f"the water of this date is that of flood.json ({flood['label']}); the flood is a premise "
                         f"({premise['label']}): {stated}")
                self.what_if[date["id"]] = {"label": weakest([premise["label"], flood["label"]]),
                                            "water": water, "rows_source": f"flood.json: {flood['source']}"}
            elif "what_if" in date:
                premise, elevation = date["what_if"], data["elevation"]
                water = (f"the water of this date is a river rise of {premise['river_rise_m']} m computed from "
                         f"elevation.json ({elevation['label']}); the rise is a premise ({premise['label']}): "
                         f"{premise['source']}")
                self.what_if[date["id"]] = {"label": weakest([premise["label"], elevation["label"]]),
                                            "water": water, "rows_source": f"elevation.json: {elevation['source']}"}
        # Requirement P5: the water of a date read from its products carries, where flood.json's label is used (the
        # sections of the date, the repair block), the weakest of the products' labels and flood.json's own: the rows
        # still use its depth_limit_m, so a date read from products is never labelled stronger than flood.json.
        # Its source text names the products.
        self.products = {
            date: {"label": weakest(about["labels"] + [data["flood"]["label"]]), "water": about["water"]}
            for date, about in (data.get("products") or {}).items()
        }
        # What the date's sentences say about the products (our requirements 4.4, "water_evidence"): the measures of
        # the evidence passes, and for a date read from products the road that none of them could judge.
        self.product_about = data.get("products") or {}
        self.evidence = data.get("evidence") or {}
        # A section an evidence pass saw water on is listed on its date (open, with its note) so that the page can
        # show where; listing it changes no status: a section without a row is open by rule P1.
        self.evidence_seen = {date: products.seen_sections(evidence) for date, evidence in self.evidence.items()}
        self.records ={record["section"]: record for record in data["records"]}
        self.section_names = {}
        # The length of a section: rule P1 needs it to tell a bridge the water covers from one it only touches.
        self.section_lengths = {}
        self.bridges = set()
        for piece in self.network["pieces"]:
            self.section_names.setdefault(piece["section"], piece["name"])
            self.section_lengths[piece["section"]] = self.section_lengths.get(piece["section"], 0) + piece["length_m"]
            if piece["bridge"]:
                self.bridges.add(piece["section"])
        self.set_by_an_option = {
            section for option in data["options"] for step in option["steps"] for section in step["set"]
        }
        # The Galileo sentences and the card's figures describe the fix and change no verdict
        # (ivan/engine/field_report.py).
        self.field_reports = [{**record, **self.verdict(record), **galileo_fields(record),
                               **report_fields(record, self.section_names.get(record["section"]))}
                              for record in data["records"]]
        # Rule P1, step 1: only an accepted report decides the status of its section.
        self.deciding = {
            report["section"]: report for report in self.field_reports if report["verdict"] == "accepted"
        }

        self.modelled_runs = {}  # state id -> (lost time, extra km, no route) per repeat of the gravity line
        self.states = {}      # state id -> the state as it is written to the file
        self.state_ids = {}   # (date, statuses that are not "open") -> state id
        self.runs = {}        # state id -> per repeat: lost time, extra km, vehicles with no route

    def verdict(self, record):
        """Requirement O5: may this report decide its section?

        A replayed closure record names its section in its source, so no position fix is involved: accepted.
        A field report needs a known position error below half the distance to the nearest other candidate
        crossing (any other section that the flood map, a report or an option names), and no interference.
        A section's position is the middle of its nearest road piece. Interference that was not reported (None)
        does not change the verdict, but the reason says so: unknown is not "none".
        Out: {"verdict": "accepted" | "second report needed", "verdict_reason": str}
        """
        if record["kind"] == "replay_of_record":
            return {"verdict": "accepted", "verdict_reason": "A closure record; it names its section"}
        if record["interference"]:
            return {"verdict": "second report needed", "verdict_reason": "The phone reported signal interference"}
        not_reported = "; interference not reported" if record["interference"] is None else ""
        if record["position_error_m"] is None:
            return {"verdict": "second report needed",
                    "verdict_reason": "The position error is unknown" + not_reported}
        candidates = {section for _, section in self.flood_rows} | set(self.records) | self.set_by_an_option
        candidates.discard(record["section"])
        junctions = {junction["id"]: junction for junction in self.network["junctions"]}
        nearest = None
        for piece in self.network["pieces"]:
            if piece["section"] not in candidates:
                continue
            start, end = junctions[piece["from"]], junctions[piece["to"]]
            distance = _distance_m(record["lat"], record["lon"],
                                   (start["lat"] + end["lat"]) / 2, (start["lon"] + end["lon"]) / 2)
            nearest = distance if nearest is None else min(nearest, distance)
        if nearest is not None and record["position_error_m"] >= nearest / 2:
            return {"verdict": "second report needed",
                    "verdict_reason": f"Position error {record['position_error_m']} m is not below half the "
                                      f"{round(nearest)} m to the nearest other candidate crossing{not_reported}"}
        return {"verdict": "accepted",
                "verdict_reason": ("No other candidate crossing" if nearest is None else
                                   f"Position error {record['position_error_m']} m is below half the "
                                   f"{round(nearest)} m to the nearest other candidate crossing") + not_reported}

    def main_corridor(self, corridors):
        """The main corridor of one state (requirement C6, decision 031), or None if the run has no counted one.

        In:  corridors  the corridor rows of the state, in the order of traffic.json
        Rule: of the candidates, one with no route, if any, because being cut is worse than any delay; else the
        one with the most extra minutes. Of equal ones the first in traffic.json (max keeps the first).
        """
        rows = [row for row in corridors if row["corridor"] in self.main_candidates]
        if not rows:
            return None
        # Rounded as in the file (_tidy), so that float noise does not decide between two equal detours.
        return max(rows, key=lambda row: (not row["route"], round(row["extra_minutes"] or 0, 6)))

    def add_modelled(self, row, sums, changed):
        """Add one gravity corridor of a state to the modelled sums, per repeat, if its route changes.

        A corridor whose route does not change costs nothing and is left out. `changed` gets one short row
        per corridor that does change, with the factors of its most likely euros (requirement C10).
        """
        if row["route"] and not row["extra_minutes"] and not row["extra_km"]:
            return
        lost_time, extra_km, no_route = sums
        corridor = row["corridor"]
        line = {"corridor": corridor, "vehicles_per_day": row["vehicles_per_day"], "route": row["route"],
                "extra_minutes": row["extra_minutes"], "extra_km": row["extra_km"], "detour_cost_eur": None}
        changed.append(line)
        if not row["route"]:
            for repeat, (_, vehicles) in enumerate(self.draws):
                no_route[repeat] += vehicles[corridor]
            return
        for repeat, (values, vehicles) in enumerate(self.draws):
            time, km = corridor_euros(vehicles[corridor], row["extra_minutes"], row["extra_km"], values)
            lost_time[repeat] += time
            extra_km[repeat] += km
            if repeat == 0:
                line["detour_cost_eur"] = time + km

    def modelled_totals(self, state_id, sums, cost_totals, changed):
        """The gravity line of a state (requirement C4): its own detour cost and vehicles with no route, and
        the corridors that cost most. None when the run has no gravity corridors. Never added to the counted
        totals."""
        if not self.has_gravity:
            return self.no_modelled_line(state_id)
        lost_time, extra_km, no_route = sums
        self.modelled_runs[state_id] = (lost_time, extra_km, no_route)
        return {
            "lost_time_eur": _range(lost_time),
            "extra_km_eur": _range(extra_km),
            "detour_cost_eur_per_day": _range([a + b for a, b in zip(lost_time, extra_km)]),
            "vehicles_per_day_with_no_route": cost_totals["vehicles_per_day_with_no_route"],
            "corridors_changed": len(changed),
            # Ten corridors, by the ranking of O1: those with no route first, then the largest most likely
            # detour cost. The vehicles of every pair are in the block `traffic`.
            "top_corridors": sorted(changed, key=lambda line: (line["route"], -(line["detour_cost_eur"] or 0)))[:10],
            # The weakest label of its inputs, as everywhere; traffic_label says where the traffic comes from.
            "label": weakest(["Modelled", self.unit_label]),
            "traffic_label": "Modelled",
            "source": "Engine: the sum of the gravity corridors of this state (block `gravity`); an estimate, "
                      "never added to the counted figures and not used for the ranking",
        }

    def no_modelled_line(self, state_id):
        self.modelled_runs[state_id] = None
        return None

    def names_for_a_reader(self, sections):
        """Section id -> the words a reader can place: the network's name; else the "what" of the section's record
        (Tsarevo's Veleka bridge has no name in OpenStreetMap, but its closure record says where it is); else
        the id, the only name left."""
        return {section: self.section_names.get(section) or (self.records.get(section) or {}).get("what") or section
                for section in sections}

    def deciding_on(self, date, section):
        """The accepted report that decides a section on a date, or None."""
        record = self.deciding.get(section)
        return record if record and _holds_on(record, date) else None

    def touched(self, date):
        """The sections that the file lists for a date, in the order of network.json: those with water on that
        date, with a report or a record, or named by an option. Every other section is open."""
        return [
            section for section in self.section_names
            if (date, section) in self.flood_rows
            or (section in self.records and _holds_on(self.records[section], date))
            or section in self.set_by_an_option
            or section in self.evidence_seen.get(date, ())
        ]

    def statuses_of(self, date):
        """The status of every touched section on a date, by rule P1."""
        statuses = {}
        for section in self.touched(date):
            record = self.deciding_on(date, section)
            statuses[section] = section_status(
                self.flood_rows.get((date, section)), self.scenario["kind"], record["status"] if record else None,
                length_m=self.section_lengths.get(section)
            )
        return statuses

    def state(self, date, statuses, planned=(), name=None, modelled=True, name_if_long=None):
        """Return the id of the state with these statuses on this date. A new state is costed once.

        In:
          statuses  {section: status}
          planned   the sections whose status is a plan or a "what if", not something seen: set by an option
                    step, or the answer tried for "check first". They get no evidence.
          name      a name for the state; without one it is named by its statuses (_state_name)
          name_if_long  the name to use instead of a count when the listing of statuses is too long
          modelled  False for the states of "check first": they get no gravity line (null), because routing
                    every place for each of Evros's ~1,300 such states takes hours, and the line is never
                    used for the ranking or for "check first" (requirement C4)
        The routes are searched once, with the most likely values. The repeats only redo the arithmetic
        (our requirements, section 4.4).
        """
        not_open = tuple(sorted((section, status) for section, status in statuses.items() if status != "open"))
        key = (date, not_open)
        if key in self.state_ids:
            return self.state_ids[key]
        state_id = f"S{len(self.states)}"
        self.state_ids[key] = state_id

        traffic = self.traffic if modelled else self.counted_traffic
        cost = state_cost(self.network, statuses, traffic, self.places, self.scenario["main_town"], self.likely)
        draws = len(self.draws)  # the most likely values, then the repeats
        # One set of sums per repeat for the counted corridors, one for the gravity corridors (requirement C4).
        lost_time, extra_km, no_route = [0.0] * draws, [0.0] * draws, [0.0] * draws
        modelled_sums = ([0.0] * draws, [0.0] * draws, [0.0] * draws)
        corridors = []
        # The gravity corridors whose route changes in this state. They are summed in the modelled line and
        # not written in `corridors`: with them the Evros file was 32 MB (requirement X6: under 20 MB).
        changed = []
        for row in cost["corridors"]:
            corridor = row["corridor"]
            traffic_row = self.traffic_rows[corridor]
            if traffic_row.get("kind") == "gravity":
                self.add_modelled(row, modelled_sums, changed)
                continue
            out = dict(row)
            out["label"] = weakest([traffic_row["label"], traffic_row.get("ends_label", traffic_row["label"]),
                                    self.unit_label])
            # Requirement C4: a count on a neighbouring section of the same road is only an upper limit.
            out["at_most"] = traffic_row.get("kind") == "upper_limit"
            out["source"] = (
                f"Engine: the vehicles ({traffic_row['source']}) x the extra time and distance on the network "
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
        # No corridor could be priced and some traffic is unknown: the state has no money figure. A cut corridor
        # with unknown traffic makes the vehicles with no route unknown. Unknown parts are None, never zeros.
        priced = cost["totals"]["detour_cost_eur"] is not None
        no_route_known = cost["totals"]["vehicles_per_day_with_no_route"] is not None
        self.runs[state_id] = (lost_time if priced else None, extra_km if priced else None,
                               no_route if no_route_known else None)
        main = self.main_corridor(cost["corridors"])
        labels = [row["label"] for row in corridors] + [place["label"] for place in self.places]
        if self.region["label"] is not None:
            labels.append(self.region["label"])
        source = ("Engine: the sum of the counted corridors of this state; the people of places.json; "
                  "the output per person of the region")
        if date in self.what_if:
            labels.append(self.what_if[date]["label"])
            source += "; " + self.what_if[date]["water"]
        if date in self.products:
            source += "; " + self.products[date]["water"]
        totals = {
            "lost_time_eur": _range(lost_time) if priced else None,
            "extra_km_eur": _range(extra_km) if priced else None,
            "detour_cost_eur_per_day": _range([a + b for a, b in zip(lost_time, extra_km)]) if priced else None,
            "vehicles_per_day_with_no_route": cost["totals"]["vehicles_per_day_with_no_route"],
            "people_cut_off": cost["totals"]["people_cut_off"],
            "output_exposed_eur_per_day": cost["totals"]["output_exposed_eur_per_day"],
            "output_per_person_per_day_eur": self.region["output_per_person_per_day_eur"],
            "output_exposed_note": EXPOSED_NOTE,
            # Every figure that uses the traffic of an upper-limit corridor is itself only an upper limit.
            "at_most": any(row["at_most"] and row["vehicles_per_day"] is not None for row in corridors),
            "main_corridor": main["corridor"] if main else None,
            "extra_minutes_main_corridor": main["extra_minutes"] if main else None,
            "label": weakest(labels),
            "source": source,
            "modelled": self.modelled_totals(state_id, modelled_sums, cost["totals"]["modelled"], changed)
            if modelled else self.no_modelled_line(state_id),
        }

        sections = []
        for section in self.touched(date):
            flood_row = self.flood_rows.get((date, section))
            record = self.deciding_on(date, section)
            if section in planned:
                evidence = None
            elif record:
                evidence = "record" if record["kind"] == "replay_of_record" else "field"
            else:
                evidence = flood_row["evidence"] if flood_row else None
            # What a section is (name, water, bridge) is written once per date, in the block `sections`.
            sections.append({"id": section, "status": statuses.get(section, "open"), "evidence": evidence})
        # What a place is (name, people) is written once, in the block `places`.
        places = [
            {"id": row["id"], "route": row["route"],
             "extra_minutes_to_main_town": row["extra_minutes_to_main_town"]}
            for row in cost["places"]
        ]

        self.states[state_id] = {
            "id": state_id,
            "name": name or _state_name(not_open, name_if_long),
            "date": date,
            "corridors": corridors,
            "totals": totals,
            "sections": sections,
            "places": places,
        }
        return state_id

    def counted_figures(self, statuses):
        """The figures of RETURN_FIGURES for these statuses, most likely values, counted corridors only.

        A direct call of state_cost, as for the states of "check first" (no gravity line), and nothing is
        registered: one such call per section and date would add hundreds of states to the Evros file (X6).
        """
        totals = state_cost(self.network, statuses, self.counted_traffic, self.places, self.scenario["main_town"],
                            self.likely)["totals"]
        return {"vehicles_per_day_with_no_route": totals["vehicles_per_day_with_no_route"],
                "detour_cost_eur_per_day": totals["detour_cost_eur"],
                "people_cut_off": totals["people_cut_off"]}

    def returns_if_reopened(self, date, statuses, state_id):
        """What returns when each section of a date alone is reopened (our requirements, section 4.4; requirement S3).

        In:  statuses  the statuses of the date; state_id  the state of the date, whose label the figures take
        Out: {section: {figure: the date's figure minus the same figure with only this section set to "open",
              None where either side is None; "label"; "source"}, or None for a section that is open}
        Both sides come from counted_figures, so that they are made the same way. A section in a row of several
        closed pieces returns nothing alone: the others still cut the road. That is what "this section alone"
        means, and such a section is "low".
        """
        own = self.counted_figures(statuses)
        label = self.states[state_id]["totals"]["label"]
        returns = {}
        for section in self.touched(date):
            if statuses.get(section, "open") not in REOPENABLE:
                returns[section] = None
                continue
            reopened = self.counted_figures({**statuses, section: "open"})
            returns[section] = {
                field: None if own[field] is None or reopened[field] is None else own[field] - reopened[field]
                for field in RETURN_FIGURES
            }
            returns[section].update(label=label, source=RETURNS_SOURCE)
        return returns

    def date_sections(self, date, statuses, state_id):
        """What each section listed on a date is: one row per section, for the block `sections` (agreement B).
        Its importance is _importance's, from returns_if_reopened."""
        returns = self.returns_if_reopened(date, statuses, state_id)
        importance = _importance(returns)
        label, source = self.data["flood"]["label"], self.data["flood"]["source"]
        if date in self.what_if:
            label = self.what_if[date]["label"]
            source = f"Engine: {self.what_if[date]['water']}. {self.what_if[date]['rows_source']}"
        if date in self.products:
            label, source = self.products[date]["label"], f"Engine: {self.products[date]['water']}"
        # Only a date with an evidence pass has the field, so that every other results file stays as it was.
        notes = products.evidence_notes(self.evidence[date], self.touched(date)) if date in self.evidence else None
        # A bridge whose only water is the river channel (page_fields.over_channel); None keeps the field absent.
        channel = over_channel({section: row for (day, section), row in self.flood_rows.items() if day == date},
                               self.touched(date))
        # Where to find a section with no name, so that rows headed "Unnamed road" can be told apart (in_doubt.py).
        locators = in_doubt.locators(self.network, self.places, self.touched(date))
        rows = []
        for section in self.touched(date):
            flood_row = self.flood_rows.get((date, section))
            rows.append({
                "date": date,
                "id": section,
                "name": self.section_names[section],
                "locator": locators[section],
                "depth_class": None,
                "flooded_m": flood_row["under_water_m"] if flood_row else None,
                "bridge": section in self.bridges,
                "importance": importance[section],
                "returns_if_reopened": returns[section],
                "label": label,
                "source": source,
            })
            if notes is not None:
                rows[-1]["evidence_note"] = notes[section]
            if channel is not None:
                rows[-1]["over_channel"] = channel[section]
        return rows

    def check_first(self, date, statuses):
        """Each unclear section of a date, computed both ways (requirements P2 and O4).

        Until a report arrives the date itself shows the "closed" result. The two states here are what the
        page switches between when a person presses "confirmed closed" or "confirmed open" (requirement S5).

        The loss if wrong is a decision tree with no probability (decision 023): the best plan under one
        answer, costed under the other answer, minus the best plan under that other answer (the regret).
        It is given both ways, in vehicle-days with no route and in detour euros (most likely figures).
        The entries are sorted by _sort_check_first: the first is "check first".
        Each entry also says what the answer changes in the day's figures ("if closed" minus "if open").
        """
        entries = []
        for section, status in statuses.items():
            if status != "unclear":
                continue
            name = self.section_names[section] or f"the unnamed section {section}"
            # The sentence is read on the page next to the section's own row (with "Show on the map"), so an
            # unnamed section is not named there by its database id. `name`, which names the states, keeps it.
            sentence_name = self.section_names[section] or "this unnamed road section"
            entry = {"date": date, "section": section}
            sides = (("if_closed", "confirmed_closed"), ("if_open", "confirmed_open"))
            # Both answer states first, then the options: the states that the options' steps add (decision 033)
            # come after them, so the two answers keep consecutive ids, which the page's tests read.
            for side, answer in sides:
                state_id = self.state(date, {**statuses, section: answer}, planned={section}, modelled=False,
                                      name_if_long=f"{name}: {answer.replace('_', ' ')}")
                entry[side] = {"state": state_id, "totals": self.states[state_id]["totals"]}
            for side, answer in sides:
                entry[side]["options"] = self.options(date, {**statuses, section: answer}, self.data["options"],
                                                      checked=section)
            entry["loss_if_wrong"] = {
                "planned_for_closed_found_open": _regret(entry["if_closed"]["options"], entry["if_open"]["options"]),
                "planned_for_open_found_closed": _regret(entry["if_open"]["options"], entry["if_closed"]["options"]),
            }
            entry.update(_answer_changes(entry["if_closed"]["totals"], entry["if_open"]["totals"]))
            entry["sentence"] = _check_first_sentence(sentence_name, entry)
            entry["label"] = weakest([entry["if_closed"]["totals"]["label"], entry["if_open"]["totals"]["label"]])
            entry["source"] = ("Engine: the same state and options costed twice, with this section closed and "
                               "with it open")
            entries.append(entry)
        _sort_check_first(entries)
        return entries

    def options(self, date, statuses, listed, checked=None, shares=True):
        """The options of `listed` as sequences of steps on one date, ranked (requirements O1 and O3).

        `listed` is the list of options to cost: those of options.json, or the orders of repairs.json
        (_order_option), which are costed and ranked by this same code (requirement O2). `shares` is passed to
        _rank. A step sets the status of the sections it names; a status that a step has set stays until a later
        step sets it again. A `checked` section answered "confirmed_open" stays open: no step closes a road
        that was found passable. One answered "confirmed_closed" stays closed during the option's first step,
        whatever that step sets, also for an option that starts from all_open: a road found closed cannot be
        opened, or made slow, before any time has passed. From the second step on a step may set it, because
        the days of the earlier steps are the time for the work. This mirrors the rule for "confirmed_open" and
        is decision 033. A step of unknown length, or a state with an unknown part, makes the option's sum of
        that part unknown. The ranking is _rank's. What an option avoids per day (O6) is _avoided's, against the
        state of `statuses` itself, and its sentence is _pays_for_itself_sentence's.
        """
        rows = []
        runs = {}
        # "No action" for O6: the roads as these statuses leave them. That state exists already: the state of the
        # date, or the answer state of "check first", made before its options.
        baseline = self.state(date, statuses)
        base_lost, base_km, _ = self.runs[baseline]
        base_totals = self.states[baseline]["totals"]
        for option in listed:
            # "all_open" (dimitar/data/build_scenario.py): a section that no step sets is open, not as on the date.
            start = {} if option.get("steps_start_from") == "all_open" else statuses
            current, steps, labels = dict(start), [], []
            planned = {checked} if checked is not None else set()
            answer = statuses[checked] if checked is not None else None
            for index, step in enumerate(option["steps"]):
                current.update(step["set"])
                planned.update(step["set"])
                if answer == "confirmed_open" or (answer == "confirmed_closed" and index == 0):
                    current[checked] = answer
                state_id = self.state(date, current, planned, modelled=checked is None)
                steps.append({"name": step["name"], "state": state_id, "days": step["days"]})
                # A step's label is that of its days; a step of unknown length has no number to label.
                labels += [step["label"]] if step["days"] is not None else []
                labels.append(self.states[state_id]["totals"]["label"])
            days = [step["days"] for step in steps]
            lost_time, extra_km, no_route = (
                _weighted([self.runs[step["state"]][part] for step in steps], days) for part in range(3)
            )
            # Lost time and extra km are unknown together (_Run.state: both None when nothing is priced).
            detour = (None if lost_time is None or extra_km is None
                      else [time + km for time, km in zip(lost_time, extra_km)])
            runs[option["id"]] = None if no_route is None or detour is None else list(zip(no_route, detour))
            modelled = _modelled_option(self, steps, days)

            def over_the_days(field):
                values = [self.states[step["state"]]["totals"][field] for step in steps]
                if any(value is None for value in values + days):
                    return None
                return sum(value * step_days for value, step_days in zip(values, days))

            total_days = None if None in days else sum(days)
            vehicle_days = over_the_days("vehicles_per_day_with_no_route")
            avoided, vehicles_differ_by = _avoided(base_lost, base_km, base_totals["vehicles_per_day_with_no_route"],
                                                   detour, total_days, vehicle_days)
            avoided = _range_or_none(avoided)
            # Requirement C3 measures the cost on the fastest route; the sentence says so where the option's route
            # loses no more time than leaving the roads as they are, but costs more in kilometres.
            # A known `avoided` implies known lost time, km and days (_avoided); they are named so it reads so.
            faster_but_longer = (
                avoided is not None and lost_time is not None and extra_km is not None and total_days is not None
            ) and (
                round(lost_time[0] / total_days, 6) <= round(base_lost[0], 6)
                and round(extra_km[0] / total_days, 6) > round(base_km[0], 6)
            )
            at_most = any(self.states[step["state"]]["totals"]["at_most"] for step in steps)
            # Does the option change the roads at all? And where it does: is any counted corridor off its usual
            # route in the baseline or in a step? Where the roads change and every counted corridor keeps its
            # usual route throughout, the 0 euros are "not measured", not "no cost": no counted road runs there.
            def on_usual_routes(state_id):
                return all(row["route"] and not row["extra_minutes"] and not row["extra_km"]
                           for row in self.states[state_id]["corridors"])
            roads_unchanged = all(step["state"] == baseline for step in steps)
            not_measured = not roads_unchanged and all(
                on_usual_routes(state_id) for state_id in [baseline] + [step["state"] for step in steps])

            rows.append({
                "id": option["id"],
                "name": option["name"],
                "date": date,
                "steps": steps,
                "days": total_days,
                "lost_time_eur": _range_or_none(lost_time),
                "extra_km_eur": _range_or_none(extra_km),
                "detour_cost_eur": _range_or_none(detour),
                "vehicle_days_with_no_route": vehicle_days,
                "person_days_cut_off": over_the_days("people_cut_off"),
                "output_exposed_eur": over_the_days("output_exposed_eur_per_day"),
                "avoided_eur_per_day": avoided,
                # A shortcut: "at most" is inherited from at_most. A difference of two upper limits is itself an
                # upper limit only while every priced corridor on both sides is an upper-limit corridor or does
                # not move; that holds in the three scenarios of today (Evros: one upper-limit corridor carries
                # all the euros). Revisit when a scenario mixes a counted and an upper-limit corridor that move
                # in opposite directions.
                "pays_for_itself_sentence": _pays_for_itself_sentence(
                    avoided, total_days, at_most or base_totals["at_most"], vehicles_differ_by, faster_but_longer,
                    roads_unchanged, not_measured),
                "at_most": at_most,
                "label": weakest(labels),
                "source": "Engine: the totals of the states of its steps x the days of each step",
                "modelled": modelled,
                "starts_from_note": _starts_from_note(option, statuses, checked, self.names_for_a_reader(statuses)),
            })

        _rank(rows, runs, shares)
        # After the ranking, so that "the first of its kind" is the first in the order the file writes.
        mark_same_as(rows)
        return rows

    def repair_order(self, date, statuses, listed_rows):
        """The entry of the block repair_order for one date (requirement O2).

        In:  statuses     the statuses of the date, from which every order starts
             listed_rows  the ranked options of options.json on this date
        Every order of _repair_orders is costed and ranked as an option. The best is rank 1; of equal ones the
        first tried, because _rank keeps the order of `listed` among equal ranks. No "ranks ahead in N %" for
        the orders: pairwise over up to thousands of orders x 1,000 repeats is too slow, and it would fill the
        file (X6).
        """
        repairs = self.data["repairs"]
        orders = [_order_option(order) for order in _repair_orders(repairs)]
        rows = self.options(date, statuses, orders, shares=False)
        best = rows[0] if rows and rows[0]["rank"] is not None else None
        ahead = [] if best is None else [row for row in listed_rows if _strictly_ahead(row, best)]
        labels = [action["label"] for action in repairs] + ([best["label"]] if best else [])
        return {
            "date": date,
            "repairs": repairs,
            "orders_tried": len(orders),
            "best": best,
            "listed_options_ahead": [row["id"] for row in ahead],
            "sentence": _repair_order_sentence(len(orders), len(repairs), best, [row["name"] for row in ahead]),
            "label": weakest(labels),
            "source": REPAIR_ORDER_SOURCE,
        }


def _starts_from_note(option, statuses, checked, section_names):
    """The sentence that says what an option from every road open leaves out (review of 29 Nov 2026, grade A).

    In:  option         an entry of options.json (or an order of repairs.json)
         statuses       the statuses of the date (or of an answer of "check first") the option is costed on
         checked        the section being checked in "check first", or None; it is in the figures (decision 033)
         section_names  section id -> the words for a reader, for every section of `statuses` (names_for_a_reader)
    Out: the sentence when the option starts from all_open and sections of the date that are not open are set by
         none of its steps; None otherwise. The figures are not changed: this only discloses (the lead's choice).
    """
    if option.get("steps_start_from") != "all_open":
        return None
    named = {section for step in option["steps"] for section in step["set"]}
    left_out = [section_names[section] for section, status in statuses.items()
                if status not in ("open", "confirmed_open") and section not in named and section != checked]
    if not left_out:
        return None
    return ("This option starts from every road open: the closures of this date that none of its steps names "
            f"({', '.join(left_out)}) are not in its figures.")


def _modelled_option(engine, steps, days):
    """The gravity line of an option over its steps (requirement C4); not used for the ranking."""
    if any(engine.modelled_runs[step["state"]] is None for step in steps):
        return None  # no gravity in this run, or a state of "check first"
    lost_time, extra_km, no_route = (
        _weighted([engine.modelled_runs[step["state"]][part] for step in steps], days) for part in range(3)
    )
    if lost_time is None or extra_km is None or no_route is None:
        return None  # a step of unknown length
    return {
        "detour_cost_eur": _range([time + km for time, km in zip(lost_time, extra_km)]),
        "vehicle_days_with_no_route": no_route[0],  # the most likely figure, as in the states
        "label": weakest(["Modelled", engine.unit_label]),
        "traffic_label": "Modelled",
        "source": "Engine: the gravity line of the states of its steps x the days of each step",
    }


def _range_or_none(values):
    return None if values is None else _range(values)


def _avoided(base_lost, base_km, base_vehicles, detour, days, vehicle_days):
    """What an option avoids per day against "no action" (requirement O6), per repeat.

    In:  base_lost, base_km  the lost time and extra km of the baseline state per repeat, or None
         base_vehicles       the baseline's vehicles a day with no route (most likely), or None
         detour              the option's detour cost over all its days per repeat, or None
         days                the sum of the days of its steps, or None
         vehicle_days        the option's vehicle-days with no route (most likely), or None
    Out: (avoided per repeat, None) when the euros are comparable: baseline lost time + extra km - detour / days;
         (None, the option's vehicles a day with no route minus the baseline's) when those differ, because
         vehicles with no route are counted, not priced, so the euros of the two sides cover different trips;
         (None, None) when a part is unknown or days is 0.
    """
    if days is None or days <= 0 or vehicle_days is None or base_vehicles is None:
        return None, None
    if detour is None or base_lost is None or base_km is None:
        return None, None
    # Rounded as in the file (_tidy), so that float noise in a mean does not count as a difference.
    difference = vehicle_days / days - base_vehicles
    if round(difference, 6) != 0:
        return None, difference
    return [lost + km - cost / days for lost, km, cost in zip(base_lost, base_km, detour)], None


def _pays_for_itself_sentence(avoided, days, at_most, vehicles_differ_by=None, faster_but_longer=False,
                              roads_unchanged=False, not_measured=False):
    """The sentence of requirement O6, from the range of what an option avoids per day, in plain words.

    In:  avoided             {"likely", "p10", "p50", "p90"} from _avoided, or None
         days                the days of the option's steps together
         at_most             True when the option's or the baseline's figures use an upper limit
         vehicles_differ_by  the difference per day when the vehicles with no route differ (avoided is None)
         faster_but_longer   the option's route loses no more time but costs more in kilometres (requirement C3)
         roads_unchanged     every step of the option is the baseline state itself ("wait")
         not_measured        the option changes roads, but no counted corridor's route moves: its detour cost is
                             unknown, not zero (review of 29 Nov 2026: Gabrovo's bridges off the counted road)
    Out: the sentence, or None when a part is unknown. Euros as whole numbers. A pay-back figure is given only
         when the euros are avoided in nine repeats of ten (p10 of at least 1 euro) AND the saving is not an upper
         limit: a cost "below an upper limit of the saving" is not known to pay for itself (review of 29 Nov
         2026; the cautious reading of O6, taken by the assistant and waiting for Ivan's read).
    """
    if avoided is None:
        if vehicles_differ_by is None:
            return None
        fewer_or_more = "fewer" if vehicles_differ_by < 0 else "more"
        return (f"No saving in euros is given: this action also changes how many vehicles have no route at all "
                f"({abs(vehicles_differ_by):,.0f} {fewer_or_more} a day on average {AGAINST}), and those are "
                "counted, not priced.")
    up_to = "at most " if at_most else ""
    likely, p10, p90 = avoided["likely"], avoided["p10"], avoided["p90"]
    # A range with no width at the precision shown (whole euros) is one figure: "1,323 to 1,323" reads as a slip.
    one_figure = f"{p10:,.0f}" == f"{p90:,.0f}" == f"{likely:,.0f}"
    if likely >= 1 and p10 >= 1:
        if one_figure:
            saves = f"Saves {up_to}{likely:,.0f} euros a day {AGAINST}."
        else:
            saves = f"Saves {up_to}{p10:,.0f} to {p90:,.0f} euros a day (most likely {likely:,.0f}) {AGAINST}."
        if at_most:
            return f"{saves} The saving is an upper limit, so no pay-back figure is given."
        if days == 1:
            return (f"{saves} A measure that costs less than {p10:,.0f} euros for each day the roads stay like "
                    "this pays for itself.")
        # The product of the figures as the sentence writes them, so that a reader's own product agrees.
        return (f"{saves} Over the {days:g} days of this option, a measure that costs less than "
                f"{days:g} x {p10:,.0f} = {days * round(p10):,.0f} euros pays for itself.")
    if likely >= 1:
        return (f"Saves about {up_to}{likely:,.0f} euros a day in the most likely case {AGAINST}, but not in every "
                f"run of the calculation ({p10:,.0f} to {p90:,.0f}), so no pay-back figure is given.")
    if likely > -1:
        if roads_unchanged:
            return "This leaves the roads as they are on this date, so the detour cost stays the same."
        if not_measured:
            return ("Not measured here: no road with a traffic count runs over what this action changes, so its "
                    "detour cost is unknown, not zero.")
        return f"Changes no detour cost {AGAINST}."
    if one_figure:
        sentence = f"Saves nothing: {AGAINST} it adds {up_to}{-likely:,.0f} euros a day."
    else:
        sentence = (f"Saves nothing: {AGAINST} it adds {up_to}{-p90:,.0f} to {-p10:,.0f} euros a day "
                    f"(most likely {-likely:,.0f}).")
    if faster_but_longer:
        sentence += " The cost follows the fastest route; here that route saves time but is longer in kilometres."
    return sentence


def _importance(returns):
    """The importance of each section of one date (our requirements, section 4.4; requirement S3).

    In:  returns  {section: the figures of RETURN_FIGURES that return when it alone is reopened, or None}
    Out: {section: "high" | "medium" | "low" | None}
    The classes are by rank and hold no threshold (decision 034, which replaces "the class limits are a
    setting"; no source gives such limits):
      - "high": the section or sections with the largest return of those that return something, ordered by
        RETURN_FIGURES in turn (an unknown figure counts as 0 for the ordering only);
      - "medium": every other section that returns something: at least one figure above 0;
      - "low": a section whose reopening alone returns nothing, with all three figures known (a detour cost
        that rises returns nothing). A section in a row of several closed pieces is one: the others still cut
        the road;
      - None: an open section (returns None), or one that returns nothing in the figures that are known while
        another figure is unknown: "low" would claim what the file cannot know (review of 29 Nov 2026).
    Figures are compared rounded to six places, as in the file (_tidy).
    """
    def order(figures):
        return tuple(round(figures[field] or 0, 6) for field in RETURN_FIGURES)

    def returns_something(figures):
        return any(figures[field] is not None and round(figures[field], 6) > 0 for field in RETURN_FIGURES)

    known = {section: figures for section, figures in returns.items() if figures is not None}
    largest = max((order(figures) for figures in known.values() if returns_something(figures)), default=None)
    classes = {}
    for section, figures in returns.items():
        if section not in known:
            classes[section] = None
        elif not returns_something(figures):
            all_known = all(figures[field] is not None for field in RETURN_FIGURES)
            classes[section] = "low" if all_known else None
        else:
            classes[section] = "high" if order(figures) == largest else "medium"
    return classes


def _rank(rows, runs, shares=True):
    """Rank the options of one date in place, and sort them by rank (requirements O1 and O3).

    In:  rows    options with "vehicle_days_with_no_route" (or None) and "detour_cost_eur" ({"likely"} or None)
         runs    option id -> per repeat (vehicles with no route, detour), the first being the most likely
                 values; None where a part is unknown
         shares  False: "ranks_ahead_of_share_pct" is None for every row (the orders of requirement O2)
    Rule: fewer vehicle-days with no route first, then the lower most likely detour cost (decision 019, point
    5). The detour is used only if every ranked option has one, otherwise the ranking stops at the vehicle-days
    and says so in "ranked_by". An option with unknown vehicle-days gets no rank. Equal options share a rank.
    "Ranks ahead in N %" counts the repeats in which that order holds; it needs both parts of both options.
    """
    ranked = [row for row in rows if row["vehicle_days_with_no_route"] is not None]
    by_detour = all(row["detour_cost_eur"] is not None for row in ranked)
    ranked_by = ["vehicle-days with no route"] + (["detour cost"] if by_detour else [])

    def key(row):
        if by_detour:
            return row["vehicle_days_with_no_route"], row["detour_cost_eur"]["likely"]
        return (row["vehicle_days_with_no_route"],)

    for row in rows:
        if row in ranked:
            row.update(rank=1 + sum(key(other) < key(row) for other in ranked), ranked_by=ranked_by)
        else:
            row.update(rank=None, ranked_by=[], ranks_ahead_of_share_pct=None)
    # Ranked options first, by rank; equal ranks and unranked options keep the order of options.json.
    rows.sort(key=lambda row: (row["rank"] is None, row["rank"] or 0))
    ranked.sort(key=lambda row: row["rank"])
    for row in ranked:
        mine = runs[row["id"]]
        if not shares or not by_detour or mine is None or any(runs[other["id"]] is None for other in ranked):
            row["ranks_ahead_of_share_pct"] = None
            continue
        repeats = len(mine) - 1
        row["ranks_ahead_of_share_pct"] = {
            other["id"]: round(100 * sum(a < b for a, b in zip(mine[1:], runs[other["id"]][1:])) / repeats, 1)
            for other in ranked if other is not row
        }


def _regret(planned_rows, true_rows):
    """What acting on the wrong answer loses (decision 023).

    In:  planned_rows  the ranked options under the answer that was assumed
         true_rows     the ranked options under the answer that turned out true
    Out: the best plan of planned_rows, costed under the true answer, minus the best plan of true_rows; None
         if either answer leaves no ranked option, or if the chosen or the best plan has unknown vehicle-days
         with no route under the true answer (a difference with an unknown side is unknown). Of several equal
         best plans, the first in options.json is taken (a convention).
    """
    # No option listed: there is no plan to be wrong about (outside review of 29 Nov 2026: was an IndexError).
    if not planned_rows or not true_rows or planned_rows[0]["rank"] is None or true_rows[0]["rank"] is None:
        return None
    plan = planned_rows[0]["id"]
    chosen = next(row for row in true_rows if row["id"] == plan)
    best = true_rows[0]
    if chosen["vehicle_days_with_no_route"] is None or best["vehicle_days_with_no_route"] is None:
        return None
    detour = None
    if chosen["detour_cost_eur"] is not None and best["detour_cost_eur"] is not None:
        detour = chosen["detour_cost_eur"]["likely"] - best["detour_cost_eur"]["likely"]
    return {
        "plan": plan,
        "best_plan": best["id"],
        "vehicle_days_with_no_route": chosen["vehicle_days_with_no_route"] - best["vehicle_days_with_no_route"],
        "detour_cost_eur": detour,
    }


def _euros(value):
    return "not computed" if value is None else f"{value:,.0f} euros"


def _likely(money):
    return None if money is None else money["likely"]


def _loss_order(entry):
    """Sort key of a "check first" entry: its larger regret; an entry with no regret goes last."""
    losses = [loss for loss in entry["loss_if_wrong"].values() if loss is not None]
    if not losses:
        return (False, 0, 0)
    worst = max(losses, key=lambda loss: (loss["vehicle_days_with_no_route"], loss["detour_cost_eur"] or 0))
    return (True, worst["vehicle_days_with_no_route"], worst["detour_cost_eur"] or 0)


# The totals that an answer can change, and how each is read from a state's totals.
ANSWER_FIGURES = {
    "vehicles_per_day_with_no_route": lambda totals: totals["vehicles_per_day_with_no_route"],
    "people_cut_off": lambda totals: totals["people_cut_off"],
    "detour_cost_eur_per_day": lambda totals: _likely(totals["detour_cost_eur_per_day"]),
}


def _answer_changes(closed, opened):
    """What the answer for one unclear section changes in the day's figures (decision 031).

    In:  closed, opened  the totals of the "if closed" and the "if open" answer states
    Out: {"if_closed_minus_if_open": {figure: closed minus open, None where either side is None},
          "answer_changes_the_result": True if at least one figure differs; None on both sides is equal,
          None on one side only is a difference}
    """
    differences = {}
    changes = False
    for field, figure in ANSWER_FIGURES.items():
        a, b = figure(closed), figure(opened)
        if a is None or b is None:
            differences[field] = None
            changes = changes or (a is None) != (b is None)
            continue
        differences[field] = a - b
        # Rounded as in the file (_tidy), so that float noise in two equal sums does not count as a change.
        changes = changes or round(a - b, 6) != 0
    return {"if_closed_minus_if_open": differences, "answer_changes_the_result": changes}


def _check_order(entry):
    """Sort key of a "check first" entry, see _sort_check_first. An unknown difference counts as 0 here only."""
    moved = entry["if_closed_minus_if_open"]
    return _loss_order(entry) + tuple(
        abs(moved[field] or 0)
        for field in ("vehicles_per_day_with_no_route", "detour_cost_eur_per_day", "people_cut_off")
    )


def _sort_check_first(entries):
    """Sort the "check first" entries of one date in place (requirement O4).

    First by the larger regret, with the ranking of O1 (_loss_order); an entry with no regret goes after those
    with one. Among equal regrets (a regret is 0 wherever the best plan is the same under both answers): the
    larger change the answer makes to the vehicles a day with no route, then to the most likely detour cost per
    day, then to the people cut off. The tie-break is decision 031 and is not a regret: it orders the checks by
    how much the answer moves the day's figures when it does not move the choice. Entries still equal keep the
    order of network.json (the sort is stable, also in reverse).
    """
    entries.sort(key=_check_order, reverse=True)


def _state_name(not_open, name_if_long=None):
    """The name of a state that has no given name.

    In:  not_open      ((section, status), ...) of the sections that are not open, sorted
         name_if_long  the name to use when the listing is too long (an answer state of "check first")
    Out: the listing "X1 closed, X2 confirmed open" if it has at most STATE_NAME_LONGEST characters; else
         name_if_long, or a count: "104 sections affected: 71 closed, 3 slow, 30 unclear". "Affected", not
         "not open": a section confirmed open by a report is listed too, and it is open.
    """
    listing = ", ".join(f"{section} {status.replace('_', ' ')}" for section, status in not_open)
    if not listing:
        return "Every road open"
    if len(listing) <= STATE_NAME_LONGEST:
        return listing
    if name_if_long:
        return name_if_long
    statuses = [status for _, status in not_open]
    counts = ", ".join(f"{statuses.count(status)} {status.replace('_', ' ')}"
                       for status in NAME_ORDER if status in statuses)
    noun = "section" if len(statuses) == 1 else "sections"
    return f"{len(statuses)} {noun} affected: {counts}"


def _euros_of(option):
    """The most likely detour cost of an option as the sentence writes it: "at most" for an upper limit."""
    euros = _euros(_likely(option["detour_cost_eur"]))
    return f"at most {euros}" if option["at_most"] and option["detour_cost_eur"] is not None else euros


def _whole(value):
    """A figure at the precision of the sentence (whole units); None stays None."""
    return None if value is None else round(value)


def _check_first_sentence(name, entry):
    """One sentence for the "check first" block (requirement O4), from the most likely figures.

    Plans are named by their names, in double quotes. A plan whose figures use an upper limit says "at most".
    With the same best plan either way, the sentence says whether its cost or its vehicle-days with no route
    change, compared at the precision of the sentence: whole euros and whole vehicle-days.
    """
    closed_rows, open_rows = entry["if_closed"]["options"], entry["if_open"]["options"]
    if not closed_rows or not open_rows:
        return f"Checking {name}: not computed; this scenario lists no option to compare."
    best_closed, best_open = closed_rows[0], open_rows[0]
    if best_closed["rank"] is None or best_open["rank"] is None:
        return f"Checking {name}: not computed; the options cannot be ranked with the data of this scenario."
    if best_closed["id"] == best_open["id"]:
        option = f'"{best_closed["name"]}"'
        same_cost = _whole(_likely(best_closed["detour_cost_eur"])) == _whole(_likely(best_open["detour_cost_eur"]))
        vehicle_days = (best_closed["vehicle_days_with_no_route"], best_open["vehicle_days_with_no_route"])
        same_days = _whole(vehicle_days[0]) == _whole(vehicle_days[1])
        days = f"({vehicle_days[0]:,.0f} if closed, {vehicle_days[1]:,.0f} if open)"
        cost = f"({_euros_of(best_closed)} if closed, {_euros_of(best_open)} if open)"
        # With the same cost either way, "at most" if either side is an upper limit.
        either = best_closed if best_closed["at_most"] else best_open
        if same_cost and same_days:
            return (f"Checking {name} changes neither the choice nor its cost: {option} is best either way "
                    f"({_euros_of(either)}).")
        if same_cost:
            return (f"Checking {name} changes the vehicle-days with no route of the best plan {days} but not "
                    f"the choice or its cost: {option} is best either way ({_euros_of(either)}).")
        also = "" if same_days else f" and its vehicle-days with no route {days}"
        return (f"Checking {name} changes the cost of the best plan {cost}{also} but not the choice: "
                f"{option} is best either way.")
    names = {row["id"]: f'"{row["name"]}"' for row in closed_rows}
    first = (f"Check {name} first: if it is closed the best plan is {names[best_closed['id']]}, if it is open "
             f"{names[best_open['id']]}.")
    # Each regret with the options of the answer that turned out true, under which its two plans were costed.
    losses = [(loss, rows) for loss, rows in ((entry["loss_if_wrong"]["planned_for_closed_found_open"], open_rows),
                                              (entry["loss_if_wrong"]["planned_for_open_found_closed"], closed_rows))
              if loss is not None]
    if not losses:
        return (f"{first} What acting on the wrong answer adds is not computed: each plan's vehicle-days with no "
                "route are unknown under the other answer.")
    worst, true_rows = max(losses, key=lambda pair: (pair[0]["vehicle_days_with_no_route"],
                                                     pair[0]["detour_cost_eur"] or 0))
    upper_limit = any(row["at_most"] for row in true_rows if row["id"] in (worst["plan"], worst["best_plan"]))
    if worst["detour_cost_eur"] is None:
        change = "an unknown change of the detour cost"
    else:
        change = f"a change of the detour cost by {worst['detour_cost_eur']:+,.0f} euros"
        # A difference of two upper limits is not itself an upper limit, so it cannot be written "at most".
        change += ", from figures that are only upper limits" if upper_limit else ""
    other = "; acting on the other wrong answer is not computed" if len(losses) == 1 else ""
    return (f"{first} Acting on the wrong answer ({names[worst['plan']]} instead of {names[worst['best_plan']]}) "
            f"adds {worst['vehicle_days_with_no_route']:,.0f} vehicle-days with no route and {change}{other}.")


def _repair_orders(repairs):
    """The orders of the actions of repairs.json that are tried (requirement O2), each a list of actions.

    In:  repairs  the actions as read (read_folder has checked them)
    Out: every order of the actions that are not temporary, in the order of itertools.permutations; then, for
         each temporary action, at each position from the first on, every one of those orders in which the
         position comes before the first permanent repair of its section. One crew, so an order is a sequence;
         at most one temporary action per order. At most 6 permanent actions: 720 orders, and 720 more at most
         per position of each temporary action.
    """
    permanent = [action for action in repairs if not action["temporary"]]
    orders = [list(order) for order in itertools.permutations(permanent)]
    for temporary in (action for action in repairs if action["temporary"]):
        for position in range(len(permanent)):
            for order in itertools.permutations(permanent):
                repaired_at = next(index for index, action in enumerate(order)
                                   if action["section"] == temporary["section"])
                if position <= repaired_at:
                    orders.append(list(order[:position]) + [temporary] + list(order[position:]))
    return orders


def _order_option(order):
    """One order of repairs as an option of options.json, so that it is costed and ranked as one (requirement O2).

    Step i lasts the days of action i, under the statuses that the actions finished before it have set: while
    an action runs, its section stays as it was. Nothing is costed after the last action, as in options.json.
    """
    finished, steps = {}, []
    for action in order:
        steps.append({"name": action["name"], "set": dict(finished), "days": action["days"],
                      "label": action["label"], "source": action["source"]})
        finished[action["section"]] = action["status_after"]
    return {"id": "order:" + ">".join(action["id"] for action in order),
            "name": ", then ".join(action["name"] for action in order),
            "steps": steps}


def _strictly_ahead(listed, best):
    """Whether a listed option ranks ahead of the best order by the ranking of O1 (_rank), and is strictly better.

    The detour decides only if both have one, as _rank uses it only if every ranked option has one. Figures are
    compared rounded as in the file (_tidy): float noise in two equal sums must not put a hand-written order ahead.
    """
    if listed["vehicle_days_with_no_route"] is None:
        return False  # no rank

    def key(row):
        if listed["detour_cost_eur"] is None or best["detour_cost_eur"] is None:
            return (round(row["vehicle_days_with_no_route"], 6),)
        return round(row["vehicle_days_with_no_route"], 6), round(row["detour_cost_eur"]["likely"], 6)
    return key(listed) < key(best)


def _repair_order_sentence(orders_tried, repairs, best, ahead_names):
    """The sentence of the block repair_order (requirement O2).

    In:  orders_tried  the number of orders; repairs  the number of actions of repairs.json
         best          the option row of the best order, or None if no order can be ranked
         ahead_names   the names of the listed options that rank ahead of it
    Figures as whole numbers; an upper limit is written "at most" (requirement C4).
    """
    tried = f"Of {orders_tried} orders of the {repairs} repairs"
    if best is None:
        return f"{tried}, none can be ranked: their vehicle-days with no route are not computed."
    vehicle_days = best["vehicle_days_with_no_route"]
    days = "not computed" if vehicle_days is None else f"{vehicle_days:,.0f}"
    euros = _likely(best["detour_cost_eur"])
    euros = "not computed" if euros is None else f"{'at most ' if best['at_most'] else ''}{euros:,.0f}"
    sentence = (f"{tried}, the best is: {best['name']} ({days} vehicle-days with no route, {euros} euros of detour "
                "cost).")
    if not ahead_names:
        return sentence + " No listed option ranks ahead of it."
    names = ", ".join(f'"{name}"' for name in ahead_names)
    return sentence + f" Listed ahead of it: {names}; they use a step that is not among the repairs."


def run(folder, settings, data_folder=None):
    """Compute the results of one scenario.

    In:   folder    the path of a scenario folder (agreement A)
          settings  the content of a settings file: one entry per unit value with low, likely, high, label
                    and source, plus "repeats" and "seed"
          data_folder  the folder that holds the water products the dates name (requirement P5), or None
    Out:  the results file as a dict (agreement B). The same inputs give the same dict.
    """
    data = read_folder(folder, data_folder)
    # The gravity estimate runs only when the settings name its two published values (requirement C4); the
    # worked example's settings do not, so its results stay those of requirement C7.
    gravity = None
    if "car_trips_per_resident_per_day" in settings and "mean_trip_km" in settings:
        touched = {row["section"] for row in data["flood"]["rows"]} | {row["section"] for row in data["records"]}
        touched |= {section for option in data["options"] for step in option["steps"] for section in step["set"]}
        rows, gravity = gravity_corridors(data["network"], data["places"], settings, touched, data["traffic"])
        data["traffic"] = data["traffic"] + rows
    engine = _Run(data, settings)
    scenario = data["scenario"]

    # Each date's options start from that date's state and are ranked among themselves; every row names its date.
    dates, check_first, options, sections = [], [], [], []
    # Without repairs.json the block is None. Its orders come last in each date, so that without the file every
    # state keeps its id.
    repair_order = None if data["repairs"] is None else []
    for date in scenario["dates"]:
        statuses = engine.statuses_of(date["id"])
        dates.append({**date, "state": engine.state(date["id"], statuses, name=date["label"])})
        # Who is cut off only while unclear sections count as closed: on the date's own state alone (in_doubt.py).
        in_doubt.attach(engine, date["id"], statuses, engine.states[dates[-1]["state"]]["totals"])
        # Decisions 1 and 3 of 29 Nov 2026: what a product showed without being used as water, and the road no
        # product could judge, in plain words where the date's figures are read. Absent when there is none.
        block = products.evidence_block(engine.evidence.get(date["id"]), engine.product_about.get(date["id"]),
                                        statuses, engine.section_names)
        if block:
            dates[-1]["water_evidence"] = {"sentences": block["sentences"], "label": weakest(block["labels"]),
                                           "source": block["source"],
                                           **products.evidence_figures(engine.evidence.get(date["id"]))}
        listed = engine.options(date["id"], statuses, data["options"])
        options += listed
        check_first += engine.check_first(date["id"], statuses)
        sections += engine.date_sections(date["id"], statuses, dates[-1]["state"])
        if repair_order is not None:
            repair_order.append(engine.repair_order(date["id"], statuses, listed))

    # The other end of every date's figures: the same date with every unclear section found open (the date itself
    # counts them as closed). Made after everything else, so that no other state changes its id; it is not drawn,
    # so it keeps its totals and corridors only. A date with no unclear section has no such state: its own figure
    # is already that end. First written by gpenchev on the branch finish-plan (code audit of 29 Nov 2026).
    for date in dates:
        statuses = engine.statuses_of(date["id"])
        unclear = {section for section, status in statuses.items() if status == "unclear"}
        if unclear:
            date["state_all_unclear_open"] = engine.state(
                date["id"], {**statuses, **{section: "confirmed_open" for section in unclear}}, planned=unclear,
                name=f"{date['label']}, every unclear section open", modelled=False)

    # The map draws the states of the dates, of the options and of the two "check first" answers. The states
    # that only cost an option under a "check first" answer keep their corridors and totals (requirement C10)
    # but not their sections and places: with them the Evros file was 150 MB (requirement X6: under 20 MB).
    drawn = {date["state"] for date in dates}
    drawn |= {step["state"] for option in options for step in option["steps"]}
    drawn |= {entry[side]["state"] for entry in check_first for side in ("if_closed", "if_open")}
    # Of the orders of repairs.json only the best is drawn, like a listed option.
    drawn |= {step["state"] for entry in repair_order or [] if entry["best"] for step in entry["best"]["steps"]}
    # The state of a date writes its sections and places in full (the page draws from it); every other state
    # writes only what changes: status and evidence, route and extra minutes.
    place_rows = [
        {"id": place["id"], "name": place["name"], "people": place["people"],
         "label": weakest([place["label"], engine.network["label"]]), "source": place["source"]}
        for place in data["places"] if place["id"] != scenario["main_town"]
    ]
    in_full = {date["state"]: date["id"] for date in dates}
    places_about = {row["id"]: row for row in place_rows}
    states = []
    for state in engine.states.values():
        if state["id"] in in_full:
            about = {row["id"]: row for row in sections if row["date"] == in_full[state["id"]]}
            state = {**state,
                     "sections": [{**about[row["id"]], **row} for row in state["sections"]],
                     "places": [{**places_about[row["id"]], **row} for row in state["places"]]}
        elif state["id"] not in drawn:
            state = {**state, "sections": None, "places": None}
        states.append(state)

    repair = road_repair(data["network"], data["flood"], [date["id"] for date in scenario["dates"]],
                         weakest([data["flood"]["label"], "Modelled"]))
    for entry in repair or []:
        # A what-if date's flooded metres are those of its river rise (requirement P4), not of flood.json's map.
        if entry["date"] in engine.what_if:
            what_if = engine.what_if[entry["date"]]
            entry["label"] = weakest([entry["label"], what_if["label"]])
            entry["source"] = f"{entry['source']}. On this date {what_if['water']}"
        # A date read from its products: its flooded metres are the products', not flood.json's map (P5).
        if entry["date"] in engine.products:
            about = engine.products[entry["date"]]
            entry["label"] = weakest([entry["label"], about["label"]])
            entry["source"] = f"{entry['source']}. On this date {about['water']}"

    return _tidy({
        "contract_version": CONTRACT_VERSION,
        "scenario": {
            "id": scenario["id"],
            "name": scenario["name"],
            "kind": scenario["kind"],
            "banner": scenario["banner"],
            "dates": dates,
            # How the page groups the dates, copied as the folder gives it; absent without, so other files stay.
            **({"date_groups": scenario["date_groups"]} if "date_groups" in scenario else {}),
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
                # The names of the two ends and the road's number, where the folder gives them: the ends of a
                # counted road are junctions, and a reader cannot tell a junction by its id.
                **{key: row[key] for key in ("from_name", "to_name", "road") if row.get(key)},
                # What the folder says about this count, e.g. why it gives no euros (Tsarevo); null without one.
                "range_note": row.get("range_note"),
                "label": row["label"],
                "source": row["source"],
            }
            for row in data["traffic"] if row.get("kind") != "gravity"
        ] + [
            # A gravity row carries only what differs per pair, and one short source that points to the block
            # `gravity`. With every field the Evros file passed 20 MB (requirement X6).
            {key: row[key] for key in ("from", "to", "vehicles_per_day", "kind", "label")}
            | {"corridor": row["id"], "source": GRAVITY_ROW_SOURCE}
            for row in data["traffic"] if row.get("kind") == "gravity"
        ],
        "gravity": gravity,
        "sections": sections,
        "places": place_rows,
        "states": states,
        "options": options,
        "check_first": check_first,
        "field_reports": engine.field_reports,
        "repair_order": repair_order,
        # Direct damage, a ceiling: its own block, never added to the detour cost (requirement C13).
        "road_repair": repair,
    })


def main(arguments=None):
    """The one command: read a scenario folder and a settings file, write the results file."""
    parser = argparse.ArgumentParser(description="Compute the results file of one scenario folder.")
    parser.add_argument("folder", type=Path, help="a scenario folder (our requirements, section 4.3)")
    parser.add_argument("--settings", type=Path, required=True, help="the settings file with the unit values")
    parser.add_argument("--data", type=Path, help="the folder that holds the Copernicus products that dates name "
                                                  "in scenario.json ('water'); needed only then")
    parser.add_argument("--out", type=Path, help="default: ivan/results/<scenario id>.json")
    chosen = parser.parse_args(arguments)

    results = run(chosen.folder, _read_json(chosen.settings), chosen.data)
    out = chosen.out or Path(__file__).resolve().parents[1] / "results" / f"{results['scenario']['id']}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=1, ensure_ascii=False)
        file.write("\n")
    print(f"{out}: {len(results['states'])} states, {len(results['options'])} options")


if __name__ == "__main__":
    main()
