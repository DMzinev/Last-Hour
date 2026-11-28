"""Tests of the whole run: a scenario folder goes in, a results file comes out.

Data in:  contracts/worked-example/ (agreement A, written by Dimitar), contracts/worked-example.settings.json
          (the toy values) and contracts/worked-example.results.json (agreement B, worked out by hand).
          All numbers are illustrative and Assumed.
Run:      python3 -m unittest ivan/tests/test_engine_run.py     (from the repository root)

The example folder was written before agreement A gained traffic.json and sources.json (docs/SPEC.md,
version 5). Until its owner updates it, `folder_in_todays_form` copies it and adds the two files from its
trips.json. Nothing else is changed, so the engine still reads the owner's own network, flood, options,
places and records.
"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from ivan.engine.run import main, run

CONTRACTS = Path(__file__).resolve().parents[2] / "contracts"
EXAMPLE_SOURCE = "docs/spec/2026-11-28-technical-proposal-refined.md, section 6"

# How a status counts on the road: the example file names only these three.
ON_THE_ROAD = {
    "open": "open", "confirmed_open": "open", "slow": "slow",
    "closed": "closed", "unclear": "closed", "confirmed_closed": "closed",
}


def read(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def write(path, content):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(content, file)


def folder_in_todays_form(target):
    """Copy the example folder to `target` and add traffic.json and sources.json. Out: the new folder."""
    folder = Path(shutil.copytree(CONTRACTS / "worked-example", Path(target) / "worked-example"))
    traffic = []
    for trip in read(folder / "trips.json"):
        vehicles = trip["trips_per_day"]
        traffic.append({
            "id": trip["from"] + trip["to"], "from": trip["from"], "to": trip["to"],
            "vehicles_per_day": {"value": vehicles, "low": vehicles, "high": vehicles},
            "year": None, "month": None, "kind": "given", "provider": "The team's worked example",
            "label": trip["label"], "source": trip["source"],
        })
    write(folder / "traffic.json", traffic)
    write(folder / "sources.json", [{
        "provider": "The team", "address": EXAMPLE_SOURCE, "licence": "MIT (this repository)",
        "downloaded": None, "checksum": None,
    }])
    return folder


def on_the_road(state):
    """(X1, X2) of a state as open / slow / closed, to find the same state in the example file."""
    status = {section["id"]: ON_THE_ROAD[section["status"]] for section in state["sections"]}
    return status["X1"], status["X2"]


def missing_keys(example, ours, where="results"):
    """The keys the example has and ours lacks, as paths. Lists are compared by their first entry."""
    if isinstance(example, dict) and isinstance(ours, dict):
        missing = [f"{where}.{key}" for key in example if key not in ours]
        for key in example:
            if key in ours:
                missing += missing_keys(example[key], ours[key], f"{where}.{key}")
        return missing
    if isinstance(example, list) and isinstance(ours, list) and example and ours:
        return missing_keys(example[0], ours[0], where + "[0]")
    return []


class WorkedExampleRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.target = Path(temporary.name)
        cls.folder = folder_in_todays_form(cls.target)
        cls.settings = read(CONTRACTS / "worked-example.settings.json")
        cls.example = read(CONTRACTS / "worked-example.results.json")
        cls.result = run(cls.folder, cls.settings)

    def assert_same_number(self, ours, expected, where):
        """Equal numbers; a range is compared at p10, p50 and p90; "not computed" must stay so."""
        if isinstance(expected, dict):
            self.assertIsInstance(ours, dict, where)
            for point in ("p10", "p50", "p90"):
                self.assertAlmostEqual(ours[point], expected[point], places=6, msg=f"{where} {point}")
        elif expected is None or isinstance(expected, bool):
            self.assertIs(ours, expected, where)
        else:
            self.assertAlmostEqual(ours, expected, places=6, msg=where)

    def option(self, option_id):
        return next(option for option in self.result["options"] if option["id"] == option_id)

    def state(self, state_id):
        return next(state for state in self.result["states"] if state["id"] == state_id)

    def test_c7_the_three_options_of_the_worked_example(self):
        """Requirement C7: detour cost, trip-days with no route, person-days cut off, output exposed."""
        expected = {
            "O3": (12360, 500, 700, 21000),
            "O1": (14220, 1500, 2100, 63000),
            "O2": (2460, 3000, 4200, 126000),
        }
        for option_id, (cost, vehicle_days, person_days, exposed) in expected.items():
            option = self.option(option_id)
            self.assertAlmostEqual(option["detour_cost_eur"]["p50"], cost, places=6)
            self.assertEqual(option["vehicle_days_with_no_route"], vehicle_days)
            self.assertEqual(option["person_days_cut_off"], person_days)
            self.assertEqual(option["output_exposed_eur"], exposed)
        self.assertEqual([option["id"] for option in self.result["options"]], ["O3", "O1", "O2"])
        self.assertEqual([option["rank"] for option in self.result["options"]], [1, 2, 3])

    def test_every_option_number_is_the_one_of_the_example_file(self):
        fields = ("days", "lost_time_eur", "extra_km_eur", "detour_cost_eur", "vehicle_days_with_no_route",
                  "person_days_cut_off", "output_exposed_eur", "rank")
        for expected in self.example["options"]:
            option = self.option(expected["id"])
            for field in fields:
                self.assert_same_number(option[field], expected[field], f"{expected['id']} {field}")
            self.assertEqual([step["days"] for step in option["steps"]],
                             [step["days"] for step in expected["steps"]])
            for other, share in expected["ranks_ahead_of_share_pct"].items():
                self.assertAlmostEqual(option["ranks_ahead_of_share_pct"][other], share)

    def test_every_state_number_is_the_one_of_the_example_file(self):
        expected_states = {on_the_road(state): state for state in self.example["states"]}
        seen = set()
        total_fields = ("lost_time_eur", "extra_km_eur", "detour_cost_eur_per_day",
                        "vehicles_per_day_with_no_route", "people_cut_off", "output_exposed_eur_per_day",
                        "output_per_person_per_day_eur", "extra_minutes_main_corridor")
        row_fields = ("vehicles_per_day", "route", "extra_minutes", "extra_km", "lost_time_eur", "extra_km_eur")
        for state in self.result["states"]:
            expected = expected_states[on_the_road(state)]
            seen.add(expected["id"])
            where = f"{state['id']} (example {expected['id']})"
            for field in total_fields:
                self.assert_same_number(state["totals"][field], expected["totals"][field], f"{where} {field}")
            rows = {row["corridor"]: row for row in state["corridors"]}
            for expected_row in expected["corridors"]:
                for field in row_fields:
                    self.assert_same_number(rows[expected_row["corridor"]][field], expected_row[field],
                                            f"{where} {expected_row['corridor']} {field}")
            places = {place["id"]: place for place in state["places"]}
            for expected_place in expected["places"]:
                for field in ("route", "extra_minutes_to_main_town", "people"):
                    self.assert_same_number(places[expected_place["id"]][field], expected_place[field],
                                            f"{where} {expected_place['id']} {field}")
        self.assertEqual(seen, {"S0", "S1", "S2", "S3", "S4"})

    def test_the_file_has_every_field_of_the_example_file(self):
        """Agreement B: fields are only added. Every key of the example must be in the engine's file."""
        self.assertEqual(missing_keys(self.example, self.result), [])

    def test_the_day_after_the_flood_follows_rule_p1(self):
        """A record decides X1; the bridge of X2 lies over the water, so X2 is unclear."""
        date = self.result["scenario"]["dates"][0]
        self.assertEqual(date["id"], "day-0")
        state = self.state(date["state"])
        status = {section["id"]: section["status"] for section in state["sections"]}
        self.assertEqual(status, {"X1": "confirmed_closed", "X2": "unclear"})
        self.assertEqual(state["totals"]["vehicles_per_day_with_no_route"], 500)

    def test_p2_an_unclear_section_is_computed_both_ways(self):
        self.assertEqual([entry["section"] for entry in self.result["check_first"]], ["X2"])
        entry = self.result["check_first"][0]
        closed, opened = self.state(entry["if_closed"]["state"]), self.state(entry["if_open"]["state"])
        self.assertIn({"id": "X2", "status": "confirmed_closed"},
                      [{"id": s["id"], "status": s["status"]} for s in closed["sections"]])
        self.assertIn({"id": "X2", "status": "confirmed_open"},
                      [{"id": s["id"], "status": s["status"]} for s in opened["sections"]])
        self.assertEqual(entry["if_closed"]["totals"]["vehicles_per_day_with_no_route"], 500)
        self.assertEqual(entry["if_open"]["totals"]["vehicles_per_day_with_no_route"], 0)
        self.assertAlmostEqual(entry["if_open"]["totals"]["detour_cost_eur_per_day"]["p50"], 2370, places=6)

    def test_c1_the_two_parts_add_up_in_every_state_and_option(self):
        for state in self.result["states"]:
            totals = state["totals"]
            self.assertAlmostEqual(totals["lost_time_eur"]["p50"] + totals["extra_km_eur"]["p50"],
                                   totals["detour_cost_eur_per_day"]["p50"], places=6)
        for option in self.result["options"]:
            self.assertAlmostEqual(option["lost_time_eur"]["p50"] + option["extra_km_eur"]["p50"],
                                   option["detour_cost_eur"]["p50"], places=6)

    def test_h1_every_object_with_a_number_has_a_label(self):
        for state in self.result["states"]:
            for row in state["corridors"] + state["places"] + state["sections"] + [state["totals"]]:
                self.assertEqual(row["label"], "Assumed")
        for row in self.result["options"] + self.result["traffic"] + self.result["check_first"]:
            self.assertEqual(row["label"], "Assumed")

    def test_c5_two_runs_give_the_same_file(self):
        again = run(self.folder, self.settings)
        self.assertEqual(json.dumps(again), json.dumps(self.result))

    def test_the_one_command_writes_the_same_file(self):
        out = self.target / "results.json"
        main([str(self.folder), "--settings", str(CONTRACTS / "worked-example.settings.json"),
              "--out", str(out)])
        self.assertEqual(read(out), self.result)

    def test_c5_only_an_input_with_a_range_moves_the_result(self):
        """The value of time gets a range; the cost per km keeps one value."""
        settings = json.loads(json.dumps(self.settings))
        settings["value_of_time_eur_per_person_hour"].update(low=6, high=18)
        result = run(self.folder, settings)
        option = next(option for option in result["options"] if option["id"] == "O1")
        self.assertLess(option["lost_time_eur"]["p10"], option["lost_time_eur"]["p50"])
        self.assertLess(option["lost_time_eur"]["p50"], option["lost_time_eur"]["p90"])
        self.assertAlmostEqual(option["extra_km_eur"]["p10"], option["extra_km_eur"]["p90"], places=6)
        # O3 leaves fewer vehicle-days with no route in every repeat, whatever an hour is worth.
        best = next(option for option in result["options"] if option["id"] == "O3")
        self.assertEqual(best["ranks_ahead_of_share_pct"], {"O1": 100, "O2": 100})

    def test_a_scenario_with_two_dates_gets_no_options_yet(self):
        """Options per date are task T4. Until then they are "not computed", not computed wrongly."""
        folder = folder_in_todays_form(self.target / "two-dates")
        scenario = read(folder / "scenario.json")
        scenario["dates"].append({"id": "day-5", "label": "Five days later"})
        write(folder / "scenario.json", scenario)
        result = run(folder, self.settings)
        self.assertIsNone(result["options"])
        self.assertEqual(len(result["scenario"]["dates"]), 2)

    def test_a_folder_that_names_an_unknown_section_is_refused(self):
        folder = folder_in_todays_form(self.target / "unknown-section")
        flood = read(folder / "flood.json")
        flood["rows"][0]["section"] = "X9"
        write(folder / "flood.json", flood)
        with self.assertRaisesRegex(ValueError, "X9"):
            run(folder, self.settings)


if __name__ == "__main__":
    unittest.main()
