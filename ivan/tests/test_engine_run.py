"""Tests of the whole run: a scenario folder goes in, a results file comes out.

Data in:  contracts/worked-example/ (agreement A, written by Dimitar), contracts/worked-example.settings.json
          (the toy values) and contracts/worked-example.results.json (agreement B: the engine's own output
          for this folder, kept so that a change in the form or in a number is noticed).
          All numbers are illustrative and Assumed. The figures worked out by hand are typed into
          test_c7_... below and into test_engine_core.py, so they do not depend on the kept file.
Run:      python3 -m unittest ivan/tests/test_engine_run.py     (from the repository root)

The example folder was written before agreement A gained traffic.json and sources.json (our requirements,
version 5). Until its owner updates it, `folder_in_todays_form` copies it and adds the two files from its
trips.json. Nothing else is changed, so the engine still reads the owner's own network, flood, options,
places and records.
"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ivan.engine.run import (_Run, _avoided, _check_first_sentence, _importance, _order_option,
                             _pays_for_itself_sentence, _rank, _regret, _repair_order_sentence, _repair_orders,
                             _sort_check_first, main, read_folder, run)

CONTRACTS = Path(__file__).resolve().parents[2] / "contracts"
EXAMPLE_SOURCE = "docs/spec/2026-11-28-technical-proposal-refined.md, section 6"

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
            self.assertAlmostEqual(option["detour_cost_eur"]["likely"], cost, places=6)
            self.assertEqual(option["vehicle_days_with_no_route"], vehicle_days)
            self.assertEqual(option["person_days_cut_off"], person_days)
            self.assertEqual(option["output_exposed_eur"], exposed)
        self.assertEqual([option["id"] for option in self.result["options"]], ["O3", "O1", "O2"])
        self.assertEqual([option["rank"] for option in self.result["options"]], [1, 2, 3])

    def test_the_file_is_the_example_of_agreement_b(self):
        """The page is built against contracts/worked-example.results.json. If this fails because the form
        or a number was changed on purpose, write the example again with the one command and say so to the
        owner of the page."""
        self.assertEqual(self.result, self.example)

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
            self.assertAlmostEqual(totals["lost_time_eur"]["likely"] + totals["extra_km_eur"]["likely"],
                                   totals["detour_cost_eur_per_day"]["likely"], places=6)
        for option in self.result["options"]:
            self.assertAlmostEqual(option["lost_time_eur"]["likely"] + option["extra_km_eur"]["likely"],
                                   option["detour_cost_eur"]["likely"], places=6)

    def test_h1_every_object_with_a_number_has_a_label(self):
        for state in self.result["states"]:
            for row in state["corridors"] + [state["totals"]]:
                self.assertEqual(row["label"], "Assumed")
        for row in self.result["sections"] + self.result["places"]:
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

    def test_c10_likely_is_the_figure_of_the_most_likely_inputs_not_the_median(self):
        """With a skewed range the median of the repeats moves; the most likely figure does not."""
        settings = json.loads(json.dumps(self.settings))
        settings["value_of_time_eur_per_person_hour"].update(low=11, high=40)
        option = next(option for option in run(self.folder, settings)["options"] if option["id"] == "O3")
        self.assertAlmostEqual(option["detour_cost_eur"]["likely"], 12360, places=6)
        self.assertGreater(option["detour_cost_eur"]["p50"], 12360)

    def run_with_gravity(self, name):
        """Toy values for the tests only: Town A gets 1,000 people in a copy of the folder, so that its pairs
        drive over X1 and X2, and the settings name the two gravity values."""
        folder = folder_in_todays_form(self.target / name)
        places = read(folder / "places.json")
        places[0]["people"] = 1000
        write(folder / "places.json", places)
        settings = json.loads(json.dumps(self.settings))
        settings["car_trips_per_resident_per_day"] = {"low": 0.2, "likely": 0.25, "high": 0.3,
                                                      "label": "Assumed", "source": "test"}
        settings["mean_trip_km"] = {"low": 11.5, "likely": 12, "high": 12.5, "label": "Assumed", "source": "test"}
        return run(folder, settings)

    def test_c4_the_gravity_line_stands_apart_and_moves_no_counted_figure(self):
        """Task T12: with the two gravity settings the file holds a Modelled line beside the counted one.
        B - C drives over its own section BC, which nothing touches, so it is not written."""
        result = self.run_with_gravity("gravity")
        self.assertEqual(result["gravity"]["places_left_out"], [])
        self.assertEqual([row["corridor"] for row in result["traffic"] if row["kind"] == "gravity"],
                         ["gravity-A-B", "gravity-A-C"])
        # The counted figures and the ranking are those of the example (requirement C7).
        for with_gravity, without in zip(result["options"], self.result["options"]):
            self.assertEqual(with_gravity["detour_cost_eur"], without["detour_cost_eur"])
            self.assertEqual(with_gravity["vehicle_days_with_no_route"], without["vehicle_days_with_no_route"])
            self.assertEqual(with_gravity["rank"], without["rank"])
            self.assertEqual(with_gravity["modelled"]["traffic_label"], "Modelled")
        states = {state["id"]: state["totals"] for state in result["states"]}
        shown = {date["state"] for date in result["scenario"]["dates"]}
        shown |= {step["state"] for option in result["options"] for step in option["steps"]}
        self.assertTrue(all(states[state]["modelled"]["traffic_label"] == "Modelled" for state in shown))
        self.assertTrue(any(states[state]["modelled"]["detour_cost_eur_per_day"]["likely"] > 0 for state in shown))
        # The gravity corridors are not in a state's `corridors` (counted only); its line lists the costliest.
        self.assertFalse(any(row["corridor"].startswith("gravity") for state in result["states"]
                             for row in state["corridors"]))
        tops = [states[state]["modelled"]["top_corridors"] for state in shown]
        self.assertTrue(any(tops))
        for line in (line for top in tops for line in top):
            self.assertEqual(sorted(line), ["corridor", "detour_cost_eur", "extra_km", "extra_minutes", "route",
                                            "vehicles_per_day"])
        # The states of "check first" get no gravity line: it is never used there (requirement C4).
        answers = {entry[side]["state"] for entry in result["check_first"] for side in ("if_closed", "if_open")}
        self.assertTrue(answers - shown)
        self.assertTrue(all(states[state]["modelled"] is None for state in answers - shown))
        # The check against the counted corridors: one entry per corridor with a figure.
        self.assertEqual([check["corridor"] for check in result["gravity"]["checks"]], ["AB", "AC", "BC"])

    def test_c4_every_gravity_row_of_traffic_names_its_source(self):
        """Every number has a source (section 4.4): the page lists a gravity row without one as "not given"."""
        rows = [row for row in self.run_with_gravity("gravity-source")["traffic"] if row["kind"] == "gravity"]
        self.assertTrue(rows)
        self.assertEqual({row["source"] for row in rows}, {"Engine: gravity estimate, see the block gravity"})

    def test_o1_each_date_gets_its_own_ranked_options(self):
        folder = folder_in_todays_form(self.target / "two-dates")
        scenario = read(folder / "scenario.json")
        scenario["dates"].append({"id": "day-5", "label": "Five days later"})
        write(folder / "scenario.json", scenario)
        result = run(folder, self.settings)
        for date in ("day-0", "day-5"):
            rows = [option for option in result["options"] if option["date"] == date]
            self.assertEqual([(row["id"], row["rank"]) for row in rows], [("O3", 1), ("O1", 2), ("O2", 3)])
        # On day 5 there is no water: X2 is open and only the record keeps X1 closed.
        day5 = next(option for option in result["options"] if option["date"] == "day-5" and option["id"] == "O3")
        self.assertEqual(day5["vehicle_days_with_no_route"], 500)

    def test_o4_check_first_is_a_decision_tree_with_no_probability(self):
        """Worked by hand (ivan/TASKS.md): if X2 is open, O3 costs 10,470 euros and is still the best, so the
        check changes the cost and not the choice."""
        entry = self.result["check_first"][0]
        self.assertEqual(entry["if_closed"]["options"][0]["id"], "O3")
        self.assertEqual(entry["if_open"]["options"][0]["id"], "O3")
        self.assertAlmostEqual(entry["if_closed"]["options"][0]["detour_cost_eur"]["likely"], 12360, places=6)
        self.assertAlmostEqual(entry["if_open"]["options"][0]["detour_cost_eur"]["likely"], 10470, places=6)
        self.assertEqual(entry["if_open"]["options"][0]["vehicle_days_with_no_route"], 0)
        for loss in entry["loss_if_wrong"].values():
            self.assertEqual((loss["plan"], loss["vehicle_days_with_no_route"], loss["detour_cost_eur"]),
                             ("O3", 0, 0))
        # The best plan is named by its name, and its vehicle-days with no route differ too (500 and 0).
        self.assertEqual(entry["sentence"],
                         "Checking Road A - C (crossing X2) changes the cost of the best plan (12,360 euros if "
                         "closed, 10,470 euros if open) and its vehicle-days with no route (500 if closed, 0 if "
                         "open) but not the choice: \"Temporary X1, then X2, then repair X1\" is best either way.")

    def test_o4_a_section_with_no_name_is_not_named_by_its_id(self):
        """Review of 29 Nov 2026: "Checking the unnamed section 1306748047-1306748830-0 ..." showed a reader a
        database id. The page's row already shows which section it is, so the sentence says "this unnamed road
        section". A copy of the example whose pieces of X2 have no name."""
        folder = folder_in_todays_form(self.target / "unnamed-x2")
        network = read(folder / "network.json")
        for piece in network["pieces"]:
            if piece["section"] == "X2":
                piece["name"] = None
        write(folder / "network.json", network)
        entry = run(folder, self.settings)["check_first"][0]
        self.assertEqual(entry["section"], "X2")
        self.assertTrue(entry["sentence"].startswith("Checking this unnamed road section changes the cost of the "
                                                     "best plan"), entry["sentence"])

    def test_o4_the_options_under_both_answers_keep_their_figures(self):
        """Decision 033 changes no figure of the example: its steps that open or slow X2 are not first steps.
        Detour cost, vehicle-days with no route, person-days cut off, output exposed, as before the decision."""
        entry = self.result["check_first"][0]
        expected = {
            "if_closed": {"O3": (12360, 500, 700, 21000), "O1": (14220, 1500, 2100, 63000),
                          "O2": (2460, 3000, 4200, 126000)},
            "if_open": {"O3": (10470, 0, 0, 0), "O2": (14220, 0, 0, 0), "O1": (21330, 0, 0, 0)},
        }
        for side, figures in expected.items():
            self.assertEqual([option["id"] for option in entry[side]["options"]], list(figures))
            for option in entry[side]["options"]:
                cost, vehicle_days, person_days, exposed = figures[option["id"]]
                self.assertAlmostEqual(option["detour_cost_eur"]["likely"], cost, places=6)
                self.assertEqual((option["vehicle_days_with_no_route"], option["person_days_cut_off"],
                                  option["output_exposed_eur"]), (vehicle_days, person_days, exposed))

    def test_o4_a_crossing_found_closed_stays_closed_in_the_first_step(self):
        """Decision 033: a road found closed cannot be opened before any time has passed. A copy with two
        one-step options of 1 day that open X2 "if it is found passable": O4 from the date's state, O5 from
        every road open. Worked by hand from the example's states:
          if closed, O4: X1 confirmed closed, X2 confirmed closed, the answer state: 500 vehicles with no route,
                         700 people cut off, 21,000 euros exposed, 0 euros of detour
          if closed, O5: X2 confirmed closed only: A - C via B, 820 euros, nobody cut off
          if open,   O4: X1 confirmed closed, X2 confirmed open, the answer state: 2,370 euros, nobody cut off
          if open,   O5: X2 confirmed open only: 0 euros"""
        folder = folder_in_todays_form(self.target / "reopen-x2")
        options = read(folder / "options.json")
        step = {"name": "Reopen X2", "set": {"X2": "open"}, "days": 1, "label": "Assumed",
                "source": "Made up for this test: one step that opens the crossing being checked"}
        options.append({"id": "O4", "name": "Reopen X2 if it is found passable", "steps": [step]})
        options.append({"id": "O5", "name": "Reopen X2 if it is found passable, every other road open",
                        "steps_start_from": "all_open", "steps": [step]})
        write(folder / "options.json", options)
        result = run(folder, self.settings)
        entry = result["check_first"][0]
        names = {state["id"]: state["name"] for state in result["states"]}

        def figures(side, option_id):
            option = next(option for option in entry[side]["options"] if option["id"] == option_id)
            self.assertEqual(len(option["steps"]), 1)
            return (names[option["steps"][0]["state"]], option["vehicle_days_with_no_route"],
                    option["person_days_cut_off"], option["output_exposed_eur"],
                    round(option["detour_cost_eur"]["likely"], 6))

        closed, opened = names[entry["if_closed"]["state"]], names[entry["if_open"]["state"]]
        self.assertEqual(closed, "X1 confirmed closed, X2 confirmed closed")
        self.assertEqual(opened, "X1 confirmed closed, X2 confirmed open")
        self.assertEqual(figures("if_closed", "O4"), (closed, 500, 700, 21000, 0))
        self.assertEqual(figures("if_closed", "O5"), ("X2 confirmed closed", 0, 0, 0, 820))
        self.assertEqual(figures("if_open", "O4"), (opened, 0, 0, 0, 2370))
        self.assertEqual(figures("if_open", "O5"), ("X2 confirmed open", 0, 0, 0, 0))

    # The names and the main-corridor minutes of the example's states before decision 031 (read from
    # contracts/worked-example.results.json at contract version 2); neither may change on the example.
    # Decision 033 adds S8, the first step of every option under "if closed": X2 stays confirmed closed there.
    # The two answer states keep S6 and S7 (the page reads them by id); the states of the options follow.
    EXAMPLE_STATES = {
        "S0": ("The day after the flood", None), "S1": ("X1 closed, X2 closed", None),
        "S2": ("X1 closed", 20.0), "S3": ("X2 closed", 0.0), "S4": ("X1 slow, X2 closed", 15.0),
        "S5": ("X1 slow", 15.0), "S6": ("X1 confirmed closed, X2 confirmed closed", None),
        "S7": ("X1 confirmed closed, X2 confirmed open", 20.0),
        "S8": ("X1 closed, X2 confirmed closed", None), "S9": ("X1 closed, X2 confirmed open", 20.0),
        "S10": ("X2 confirmed open", 0.0), "S11": ("X1 slow, X2 confirmed open", 15.0),
    }

    def test_c6_the_main_corridor_of_the_example_is_ab_in_every_state(self):
        """AB carries the most vehicles (300), so it is the main corridor of every state, with today's minutes."""
        self.assertEqual(
            {state["id"]: (state["totals"]["main_corridor"], state["totals"]["extra_minutes_main_corridor"])
             for state in self.result["states"]},
            {state_id: ("AB", minutes) for state_id, (_, minutes) in self.EXAMPLE_STATES.items()},
        )

    def test_c6_of_equal_corridors_the_cut_or_slowest_is_the_main_one(self):
        """Decision 031: with AC as busy as AB (300 a day each), the main corridor of a state is the one that is
        cut, else the one with the most extra minutes, else the first in traffic.json."""
        folder = folder_in_todays_form(self.target / "equal-corridors")
        traffic = read(folder / "traffic.json")
        traffic[1]["vehicles_per_day"] = {"value": 300, "low": 300, "high": 300}   # corridor AC
        write(folder / "traffic.json", traffic)
        result = run(folder, self.settings)
        main = {state["name"]: (state["totals"]["main_corridor"], state["totals"]["extra_minutes_main_corridor"])
                for state in result["states"]}
        self.assertEqual(main["X2 closed"], ("AC", 10.0))
        self.assertEqual(main["X1 closed"], ("AB", 20.0))
        # The date's own state: both crossings shut, AB and AC have no route; AB is the first of the two.
        self.assertEqual(main["The day after the flood"], ("AB", None))

    def test_o4_both_answer_states_come_before_the_states_of_the_options(self):
        """Both answer states are made before either side's options are costed, so they keep consecutive ids
        (S6 "if closed", S7 "if open") whatever new states the options' steps add. The page's tests read S7."""
        entry = self.result["check_first"][0]
        self.assertEqual((entry["if_closed"]["state"], entry["if_open"]["state"]), ("S6", "S7"))

    def test_o4_an_entry_says_what_the_answer_changes(self):
        """The two answer states of X2 in contracts/worked-example.results.json: "if closed" (S6) has 500
        vehicles a day with no route, 700 people cut off and 0 euros of detour; "if open" (S7) has 0, 0 and
        2,370 euros. The differences are closed minus open."""
        entry = self.result["check_first"][0]
        self.assertEqual(entry["if_closed_minus_if_open"], {
            "vehicles_per_day_with_no_route": 500, "people_cut_off": 700, "detour_cost_eur_per_day": -2370.0,
        })
        self.assertTrue(entry["answer_changes_the_result"])

    def test_o6_every_option_of_the_day_changes_the_vehicles_with_no_route(self):
        """The state of the day (S0 in contracts/worked-example.results.json) has 500 vehicles a day with no
        route. O3 has 500 vehicle-days over its 10 days: 50 a day, 50 - 500 = -450 a day. O1: 1,500 over 9 days,
        166.67 - 500 = -333; O2: 3,000 over 9 days, 333.33 - 500 = -167. Vehicles with no route are counted, not
        priced, so no euro figure is given (case e)."""
        self.assertEqual(self.option("O3")["pays_for_itself_sentence"],
                         "No saving in euros is given: this action also changes how many vehicles have no route "
                         "at all (450 fewer a day on average against leaving the roads as they are on this date), "
                         "and those are counted, not priced.")
        for option_id, difference in (("O1", "333"), ("O2", "167")):
            self.assertIn(f"({difference} fewer a day on average", self.option(option_id)["pays_for_itself_sentence"])
        for option in self.result["options"]:
            self.assertIsNone(option["avoided_eur_per_day"])

    def test_o6_under_the_answer_open_the_baseline_is_the_answer_state(self):
        """Under "if open" the baseline is S7 (X1 confirmed closed, X2 confirmed open): 2,370 euros a day and no
        vehicle with no route, as every option there. O3: 10,470 euros over 10 days, 2,370 - 1,047 = 1,323 a day;
        O1: 21,330 over 9 days = 2,370 a day, so it changes nothing (case c). No range in the toy settings."""
        options = {option["id"]: option for option in self.result["check_first"][0]["if_open"]["options"]}
        avoided = options["O3"]["avoided_eur_per_day"]
        self.assertEqual({key: round(value, 6) for key, value in avoided.items()},
                         {"likely": 1323, "p10": 1323, "p50": 1323, "p90": 1323})
        self.assertEqual(options["O3"]["pays_for_itself_sentence"],
                         "Saves 1,323 euros a day against leaving the roads as they "
                         "are on this date. Over the 10 days of this option, a measure that costs less than "
                         "10 x 1,323 = 13,230 euros pays for itself.")
        self.assertEqual(options["O1"]["pays_for_itself_sentence"],
                         "Changes no detour cost against leaving the roads as they are on this date.")

    def test_o6_an_option_with_the_same_vehicles_with_no_route_avoids_euros(self):
        """A copy without the water on X2: X2 is open on day-0 and only the record keeps X1 closed, so the state of
        the day costs what "X1 closed" (S2 of the kept file) costs: 1,200 euros of lost time + 1,170 euros of extra
        km = 2,370 a day, with no vehicle cut. A new option O4 makes X1 slow for 2 days: "X1 slow" (S5) costs 900 +
        0 a day, also with no vehicle cut. Avoided per day: 1,200 + 1,170 - (2 x 900) / 2 = 1,470. The toy
        settings have no ranges, so p10 = p50 = p90 = 1,470."""
        folder = folder_in_todays_form(self.target / "avoided")
        flood = read(folder / "flood.json")
        flood["rows"] = [row for row in flood["rows"] if row["section"] != "X2"]
        write(folder / "flood.json", flood)
        options = read(folder / "options.json")
        options.append({"id": "O4", "name": "Make X1 passable slowly", "steps": [
            {"name": "Slow X1", "set": {"X1": "slow"}, "days": 2, "label": "Assumed", "source": "Made up for this test"}
        ]})
        write(folder / "options.json", options)
        option = next(option for option in run(folder, self.settings)["options"] if option["id"] == "O4")
        self.assertEqual(option["avoided_eur_per_day"], {"likely": 1470, "p10": 1470, "p50": 1470, "p90": 1470})
        self.assertEqual(option["pays_for_itself_sentence"],
                         "Saves 1,470 euros a day against leaving the roads as they "
                         "are on this date. Over the 2 days of this option, a measure that costs less than "
                         "2 x 1,470 = 2,940 euros pays for itself.")

    def test_s3_what_returns_when_one_section_alone_is_reopened(self):
        """Day 0: X1 confirmed closed, X2 unclear; the state of the day (S0) has 500 vehicles a day with no route,
        0 euros and 700 people cut off. Reopening X1 alone leaves X2 shut: the state "X2 closed" (S3 of the kept
        file), 0 vehicles, 820 euros, 0 people. It returns 500 vehicles, -820 euros and 700 people. Reopening X2
        alone gives "X1 closed" (S2): 0, 2,370 euros, 0; it returns 500, -2,370 and 700. Both return 500 vehicles;
        the detour cost decides: -820 is the larger return, so X1 is "high" and X2 "medium"."""
        source = "Engine: the state of the date minus the same state with this section alone open; most likely values"
        expected = {
            "X1": ({"vehicles_per_day_with_no_route": 500, "detour_cost_eur_per_day": -820, "people_cut_off": 700,
                    "label": "Assumed", "source": source}, "high"),
            "X2": ({"vehicles_per_day_with_no_route": 500, "detour_cost_eur_per_day": -2370, "people_cut_off": 700,
                    "label": "Assumed", "source": source}, "medium"),
        }
        rows = {row["id"]: row for row in self.result["sections"]}
        self.assertEqual({section: (row["returns_if_reopened"], row["importance"]) for section, row in rows.items()},
                         expected)
        # The page draws from the state of the date, which repeats each section's row.
        day = self.state(self.result["scenario"]["dates"][0]["state"])
        self.assertEqual({row["id"]: (row["returns_if_reopened"], row["importance"]) for row in day["sections"]},
                         expected)
        # No state is added for these figures.
        self.assertEqual(len(self.result["states"]), len(self.EXAMPLE_STATES))

    def test_a_short_listing_stays_the_name_of_a_state(self):
        self.assertEqual({state["id"]: state["name"] for state in self.result["states"]},
                         {state_id: name for state_id, (name, _) in self.EXAMPLE_STATES.items()})

    def test_a_long_listing_is_replaced_by_a_count(self):
        """With the limit patched to 5 characters every listing is too long: a state is named by its count of
        sections affected, and an answer state of "check first" by its section and the answer."""
        with mock.patch("ivan.engine.run.STATE_NAME_LONGEST", 5):
            result = run(self.folder, self.settings)
        self.assertEqual({state["id"]: state["name"] for state in result["states"]}, {
            "S0": "The day after the flood",
            "S1": "2 sections affected: 2 closed",
            "S2": "1 section affected: 1 closed",
            "S3": "1 section affected: 1 closed",
            "S4": "2 sections affected: 1 closed, 1 slow",
            "S5": "1 section affected: 1 slow",
            "S6": "Road A - C (crossing X2): confirmed closed",
            "S7": "Road A - C (crossing X2): confirmed open",
            "S8": "2 sections affected: 1 closed, 1 confirmed closed",
            "S9": "2 sections affected: 1 closed, 1 confirmed open",
            "S10": "1 section affected: 1 confirmed open",
            "S11": "2 sections affected: 1 slow, 1 confirmed open",
        })

    def test_o5_the_example_report_is_accepted(self):
        report = self.result["field_reports"][0]
        self.assertEqual((report["section"], report["verdict"]), ("X1", "accepted"))

    def test_o5_a_rejected_report_does_not_decide(self):
        """With interference, or a position error as large as half the way to X2, the report asks for a
        second one, and X1 falls back to the water map: closed by rule P1, step 3."""
        for change in ({"interference": True}, {"position_error_m": 5000}, {"position_error_m": None}):
            folder = folder_in_todays_form(self.target / f"report-{len(change)}-{list(change.values())[0]}")
            records = read(folder / "records.json")
            records[0].update(change)
            write(folder / "records.json", records)
            result = run(folder, self.settings)
            self.assertEqual(result["field_reports"][0]["verdict"], "second report needed")
            state = next(s for s in result["states"] if s["id"] == result["scenario"]["dates"][0]["state"])
            x1 = next(section for section in state["sections"] if section["id"] == "X1")
            self.assertEqual((x1["status"], x1["evidence"]), ("closed", "observed"))

    def test_a_record_of_some_dates_decides_only_on_its_dates(self):
        """A record in scenario.json, records_on_some_dates, holds on the dates of its holds_on and on no other
        (dimitar/data/check_folder.py). An "open" record on X1 overrides the water map (rule P1: confirmed_open) only on those dates."""
        for holds_on, expected in ((["day-0"], "confirmed_open"), ([], "closed")):
            folder = folder_in_todays_form(self.target / f"some-dates-{len(holds_on)}")
            record = {**read(folder / "records.json")[0], "status": "open", "holds_on": holds_on}
            write(folder / "records.json", [])
            scenario = read(folder / "scenario.json")
            scenario["records_on_some_dates"] = [record]
            write(folder / "scenario.json", scenario)
            result = run(folder, self.settings)
            state = next(s for s in result["states"] if s["id"] == result["scenario"]["dates"][0]["state"])
            x1 = next(section for section in state["sections"] if section["id"] == "X1")
            self.assertEqual(x1["status"], expected, f"holds_on {holds_on}")

    def test_a_record_that_holds_on_an_unknown_date_is_refused(self):
        """Backlog, 29 Nov 2026: a holds_on that names a date the scenario does not have would make the record
        hold on no date, silently. It is refused like every other id that does not fit."""
        folder = folder_in_todays_form(self.target / "unknown-holds-on")
        record = {**read(folder / "records.json")[0], "holds_on": ["day-9"]}
        write(folder / "records.json", [])
        scenario = read(folder / "scenario.json")
        scenario["records_on_some_dates"] = [record]
        write(folder / "scenario.json", scenario)
        with self.assertRaisesRegex(ValueError, "does not fit together.*unknown date 'day-9'"):
            read_folder(folder)

    def test_a_traffic_row_carries_the_range_note_of_traffic_json(self):
        """Review of 29 Nov 2026: the calculator showed 0 euros on Tsarevo with no word why, and the reason was
        only in traffic.json's range_note. The row of the results carries it; a row without one has null."""
        folder = folder_in_todays_form(self.target / "range-note")
        traffic = read(folder / "traffic.json")
        traffic[0]["range_note"] = "Made up for this test: why the range is what it is"
        write(folder / "traffic.json", traffic)
        notes = {row["corridor"]: row["range_note"] for row in run(folder, self.settings)["traffic"]}
        self.assertEqual(notes, {"AB": "Made up for this test: why the range is what it is", "AC": None, "BC": None})

    def test_an_option_from_all_open_names_the_closures_it_leaves_out(self):
        """Review of 29 Nov 2026 (grade A, disclosed, no count changed): an option that starts from every road
        open leaves out the closures of its date that none of its steps sets. Its row says which, by name; an
        option that starts from the date's state, or that leaves nothing out, has null. In "check first" the
        section being checked is in the figures (decision 033), so it is never named."""
        folder = folder_in_todays_form(self.target / "all-open-note")
        options = read(folder / "options.json")
        step = {"name": "Reopen X2", "set": {"X2": "open"}, "days": 1, "label": "Assumed",
                "source": "Made up for this test: one step that opens X2"}
        options.append({"id": "O5", "name": "Reopen X2, every other road open", "steps_start_from": "all_open",
                        "steps": [step]})
        both = {"name": "Reopen both", "set": {"X1": "open", "X2": "open"}, "days": 1, "label": "Assumed",
                "source": "Made up for this test: one step that opens X1 and X2"}
        options.append({"id": "O6", "name": "Reopen both, every other road open", "steps_start_from": "all_open",
                        "steps": [both]})
        write(folder / "options.json", options)
        result = run(folder, self.settings)
        note = ("This option starts from every road open: the closures of this date that none of its steps names "
                "(Road A - B (crossing X1)) are not in its figures.")
        notes = {option["id"]: option["starts_from_note"] for option in result["options"]}
        self.assertEqual(notes, {"O1": None, "O2": None, "O3": None, "O5": note, "O6": None})
        for side in ("if_closed", "if_open"):
            notes = {option["id"]: option["starts_from_note"] for option in result["check_first"][0][side]["options"]}
            self.assertEqual(notes, {"O1": None, "O2": None, "O3": None, "O5": note, "O6": None}, side)

    def test_c4_a_neighbouring_count_gives_figures_marked_at_most(self):
        """Requirement C4: a count on a neighbouring section of the same road is only an upper limit. Every
        figure that uses it says "at most"; the figures without it do not."""
        folder = folder_in_todays_form(self.target / "upper-limit")
        traffic = read(folder / "traffic.json")
        traffic[0]["kind"] = "upper_limit"   # corridor AB
        write(folder / "traffic.json", traffic)
        result = run(folder, self.settings)
        x1_closed = next(s for s in result["states"] if s["name"] == "X1 closed")
        self.assertTrue(next(c for c in x1_closed["corridors"] if c["corridor"] == "AB")["at_most"])
        self.assertTrue(x1_closed["totals"]["at_most"])
        self.assertTrue(all(option["at_most"] for option in result["options"]))
        self.assertFalse(any(state["totals"]["at_most"] for state in self.result["states"]))

    def test_a_made_up_number_in_a_scenario_folder_is_refused(self):
        """Decision 024: a number about the world labelled Assumed is made up. Only the worked example, a test
        fixture, may hold them. Unknown (null) is allowed."""
        folder = folder_in_todays_form(self.target / "made-up")
        scenario = read(folder / "scenario.json")
        scenario["id"] = "some-real-place"
        write(folder / "scenario.json", scenario)
        with self.assertRaisesRegex(ValueError, "made up.*Village B.*AB"):
            run(folder, self.settings)
        # Rough but real data passes: people unknown, traffic with a source of its own.
        places = read(folder / "places.json")
        traffic = read(folder / "traffic.json")
        for row in places:
            row["people"] = None
        for row in traffic:
            row["label"] = "Observed"
        write(folder / "places.json", places)
        write(folder / "traffic.json", traffic)
        result = run(folder, self.settings)
        self.assertIsNone(self.first_state_totals(result)["people_cut_off"])

    @staticmethod
    def first_state_totals(result):
        return next(s for s in result["states"] if s["id"] == result["scenario"]["dates"][0]["state"])["totals"]

    def test_a_folder_that_names_an_unknown_section_is_refused(self):
        folder = folder_in_todays_form(self.target / "unknown-section")
        flood = read(folder / "flood.json")
        flood["rows"][0]["section"] = "X9"
        write(folder / "flood.json", flood)
        with self.assertRaisesRegex(ValueError, "X9"):
            run(folder, self.settings)


def option_row(option_id, vehicle_days, detour):
    """One row of `options` with only the fields the ranking reads."""
    return {"id": option_id, "vehicle_days_with_no_route": vehicle_days,
            "detour_cost_eur": None if detour is None else {"likely": detour}}


class Ranking(unittest.TestCase):
    """Requirement O1 with unknown parts. Repeats: (vehicles with no route, detour) per repeat, the first being
    the most likely values."""

    def test_equal_options_share_a_rank(self):
        rows = [option_row("wait", 0, 0), option_row("bypass", 0, 0), option_row("reopen", 0, 0)]
        runs = {row["id"]: [(0, 0)] * 3 for row in rows}
        _rank(rows, runs)
        self.assertEqual([row["rank"] for row in rows], [1, 1, 1])
        self.assertEqual(rows[0]["ranks_ahead_of_share_pct"], {"bypass": 0, "reopen": 0})

    def test_with_an_unknown_detour_the_options_are_ranked_by_vehicle_days_alone(self):
        rows = [option_row("a", 300, None), option_row("b", 0, None), option_row("c", 0, None)]
        runs = {row["id"]: None for row in rows}
        _rank(rows, runs)
        self.assertEqual([(row["id"], row["rank"]) for row in rows], [("b", 1), ("c", 1), ("a", 3)])
        self.assertEqual(rows[0]["ranked_by"], ["vehicle-days with no route"])
        self.assertIsNone(rows[0]["ranks_ahead_of_share_pct"])

    def test_an_option_with_unknown_vehicle_days_gets_no_rank(self):
        rows = [option_row("a", None, 100), option_row("b", 0, 200)]
        runs = {"a": None, "b": [(0, 200)] * 3}
        _rank(rows, runs)
        self.assertEqual([(row["id"], row["rank"]) for row in rows], [("b", 1), ("a", None)])


def check_entry(section, regret, vehicles, euros, people):
    """One "check first" entry with only the fields its order reads. regret: (vehicle-days, euros) on both
    sides, or None for an entry whose options cannot be ranked."""
    loss = None if regret is None else {"plan": "O1", "best_plan": "O1", "vehicle_days_with_no_route": regret[0],
                                        "detour_cost_eur": regret[1]}
    return {"section": section,
            "loss_if_wrong": {"planned_for_closed_found_open": loss, "planned_for_open_found_closed": loss},
            "if_closed_minus_if_open": {"vehicles_per_day_with_no_route": vehicles, "detour_cost_eur_per_day": euros,
                                        "people_cut_off": people}}


class CheckFirstOrder(unittest.TestCase):
    """Requirement O4 and decision 031: the larger regret first; among equal regrets, the larger difference the
    answer makes to vehicles with no route, then to the detour cost, then to the people cut off."""

    def test_a_regret_comes_first_and_equal_regrets_are_ordered_by_what_the_answer_changes(self):
        entries = [
            check_entry("late", None, 1000, 1000.0, 1000),
            check_entry("people", (0, 0), 0, 0.0, -9),
            check_entry("still", (0, 0), 0, 0.0, 0),
            check_entry("real", (100, 50.0), 0, 0.0, 0),
            check_entry("euros", (0, 0), 0, -300.0, 0),
            check_entry("unknown", (0, 0), None, None, None),   # an unknown difference counts as 0 here
            check_entry("vehicles", (0, 0), -200, 10.0, 0),
        ]
        _sort_check_first(entries)
        self.assertEqual([entry["section"] for entry in entries],
                         ["real", "vehicles", "euros", "people", "still", "unknown", "late"])

    def test_a_regret_known_on_one_side_only_is_read_from_that_side(self):
        """_regret gives None for a side whose plan has unknown vehicle-days (F3); the order reads the other."""
        one_sided = check_entry("one side", (100, 50.0), 0, 0.0, 0)
        one_sided["loss_if_wrong"]["planned_for_open_found_closed"] = None
        entries = [check_entry("none", (0, 0), 0, 0.0, 0), one_sided]
        _sort_check_first(entries)
        self.assertEqual([entry["section"] for entry in entries], ["one side", "none"])


def plan(option_id, rank, vehicle_days, detour, at_most=False):
    """One ranked row of `options` with only the fields that _regret and the sentence read."""
    return {**option_row(option_id, vehicle_days, detour), "name": f"Reopen {option_id}", "rank": rank,
            "at_most": at_most}


def answered(closed_rows, open_rows):
    """A "check first" entry from the options under the two answers, with its regrets as the run makes them."""
    return {"if_closed": {"options": closed_rows}, "if_open": {"options": open_rows},
            "loss_if_wrong": {"planned_for_closed_found_open": _regret(closed_rows, open_rows),
                              "planned_for_open_found_closed": _regret(open_rows, closed_rows)}}


class CheckFirstSentence(unittest.TestCase):
    """Requirement O4: the sentence of an entry names plans by name, writes "at most" for an upper limit, and
    never raises on an unknown part (review of 28 Nov 2026)."""

    def test_the_same_cost_either_way_is_said_once(self):
        """Compared as whole euros, the precision of the sentence."""
        entry = answered([plan("A", 1, 0, 1234.4)], [plan("A", 1, 0, 1234.2)])
        self.assertEqual(_check_first_sentence("the bridge", entry),
                         'Checking the bridge changes neither the choice nor its cost: "Reopen A" is best either '
                         'way (1,234 euros).')

    def test_an_upper_limit_is_written_at_most(self):
        entry = answered([plan("A", 1, 0, 1000.0, at_most=True)], [plan("A", 1, 0, 800.0, at_most=True)])
        self.assertEqual(_check_first_sentence("the bridge", entry),
                         'Checking the bridge changes the cost of the best plan (at most 1,000 euros if closed, at '
                         'most 800 euros if open) but not the choice: "Reopen A" is best either way.')
        entry = answered([plan("A", 1, 0, 1000.0, at_most=True)], [plan("A", 1, 0, 1000.0, at_most=True)])
        self.assertTrue(_check_first_sentence("the bridge", entry).endswith("either way (at most 1,000 euros)."))

    def test_different_best_plans_are_named(self):
        """If closed, A costs 100 and B 300; if open, B costs 50 and A 200. Acting on "open" when the road is
        closed adds 300 - 100 = 200 euros, the larger of the two regrets."""
        entry = answered([plan("A", 1, 0, 100.0), plan("B", 2, 0, 300.0)],
                         [plan("B", 1, 0, 50.0), plan("A", 2, 0, 200.0)])
        self.assertEqual(_check_first_sentence("the bridge", entry),
                         'Check the bridge first: if it is closed the best plan is "Reopen A", if it is open '
                         '"Reopen B". Acting on the wrong answer ("Reopen B" instead of "Reopen A") adds 0 '
                         'vehicle-days with no route and a change of the detour cost by +200 euros.')

    def test_a_plan_with_unknown_vehicle_days_under_the_true_answer_has_no_regret(self):
        """A plan that has no rank under the other answer (its vehicle-days with no route are unknown there, as
        with unknown traffic) cannot be costed against the best plan: the regret is None, not a crash."""
        closed_rows = [plan("A", 1, 0, 100.0), plan("B", 2, 0, 300.0)]
        open_rows = [plan("B", 1, 0, 50.0), plan("A", None, None, 200.0)]
        self.assertIsNone(_regret(closed_rows, open_rows))
        regret = _regret(open_rows, closed_rows)
        assert regret is not None, "every plan has a rank under the true answer here"
        self.assertEqual(regret["detour_cost_eur"], 200.0)
        # With one regret known, the sentence reads that one.
        self.assertIn('("Reopen B" instead of "Reopen A") adds 0 vehicle-days',
                      _check_first_sentence("the bridge", answered(closed_rows, open_rows)))

    def test_with_no_regret_on_either_side_the_sentence_says_so(self):
        entry = answered([plan("A", 1, 0, 100.0), plan("B", None, None, 300.0)],
                         [plan("B", 1, 0, 50.0), plan("A", None, None, 200.0)])
        self.assertEqual(entry["loss_if_wrong"],
                         {"planned_for_closed_found_open": None, "planned_for_open_found_closed": None})
        self.assertEqual(_check_first_sentence("the bridge", entry),
                         'Check the bridge first: if it is closed the best plan is "Reopen A", if it is open '
                         '"Reopen B". What acting on the wrong answer adds is not computed: each plan\'s '
                         'vehicle-days with no route are unknown under the other answer.')

    def test_at_most_is_read_from_either_side_when_only_the_vehicle_days_change(self):
        """The same plan at the same cost, with different vehicle-days: "at most" if either side is an upper
        limit, as in the sentence where nothing changes (review of 28 Nov 2026, point T1)."""
        entry = answered([plan("A", 1, 500, 1000.0)], [plan("A", 1, 0, 1000.0, at_most=True)])
        self.assertEqual(_check_first_sentence("the bridge", entry),
                         'Checking the bridge changes the vehicle-days with no route of the best plan (500 if closed, '
                         '0 if open) but not the choice or its cost: "Reopen A" is best either way (at most 1,000 '
                         'euros).')

    def test_with_one_regret_unknown_the_sentence_says_so(self):
        """Planned for closed and found open: A has no vehicle-days under "open", so that regret is None. The
        sentence gives the known one and says that the other is not computed (point T2)."""
        closed_rows = [plan("A", 1, 0, 100.0), plan("B", 2, 0, 300.0)]
        open_rows = [plan("B", 1, 0, 50.0), plan("A", None, None, 200.0)]
        self.assertEqual(_check_first_sentence("the bridge", answered(closed_rows, open_rows)),
                         'Check the bridge first: if it is closed the best plan is "Reopen A", if it is open '
                         '"Reopen B". Acting on the wrong answer ("Reopen B" instead of "Reopen A") adds 0 '
                         'vehicle-days with no route and a change of the detour cost by +200 euros; acting on the '
                         'other wrong answer is not computed.')


def money(likely, p10, p90):
    return {"likely": likely, "p10": p10, "p50": likely, "p90": p90}


class AvoidedPerDay(unittest.TestCase):
    """Requirement O6: what an option avoids per day against leaving the roads as they are on its date. Repeats
    are lists, the first being the most likely values."""

    def test_the_baseline_minus_the_option_spread_over_its_days(self):
        """Baseline 600 + 400, 500 + 300, 700 + 500 a day; the option costs 1,000, 800, 1,200 over its 2 days.
        Avoided: 1,000 - 500, 800 - 400, 1,200 - 600. The option's 200 vehicle-days over 2 days are the baseline's
        100 a day, so the euros are comparable."""
        self.assertEqual(_avoided([600, 500, 700], [400, 300, 500], 100, [1000, 800, 1200], 2, 200),
                         ([500, 400, 600], None))

    def test_different_vehicles_with_no_route_give_their_difference_per_day(self):
        self.assertEqual(_avoided([600, 500], [400, 300], 100, [1000, 800], 2, 300), (None, 50))
        self.assertEqual(_avoided([0, 0], [0, 0], 500, [0, 0], 10, 500), (None, -450))

    def test_an_unknown_part_gives_nothing(self):
        known = dict(base_lost=[1, 1], base_km=[1, 1], base_vehicles=0, detour=[1, 1], days=1, vehicle_days=0)
        for part, value in (("days", None), ("days", 0), ("detour", None), ("base_lost", None), ("base_km", None),
                            ("base_vehicles", None), ("vehicle_days", None)):
            self.assertEqual(_avoided(**{**known, part: value}), (None, None), part)


class PaysForItselfSentence(unittest.TestCase):
    """The six forms of the sentence of requirement O6, on hand-made figures."""

    AGAINST = "against leaving the roads as they are on this date"

    def test_one_day_gives_a_cost_per_day(self):
        self.assertEqual(_pays_for_itself_sentence(money(1500, 1200.4, 1800.6), 1, False),
                         f"Saves 1,200 to 1,801 euros a day (most likely 1,500) {self.AGAINST}. A measure that "
                         "costs less than 1,200 euros for each day the roads stay like this pays for itself.")

    def test_several_days_give_the_sum_over_them(self):
        """D x p10 uses the p10 as the sentence writes it, so the sentence's own product holds: 3 x 1,200."""
        self.assertEqual(_pays_for_itself_sentence(money(1500, 1200.4, 1800.6), 3, False),
                         f"Saves 1,200 to 1,801 euros a day (most likely 1,500) {self.AGAINST}. Over the 3 days of "
                         "this option, a measure that costs less than 3 x 1,200 = 3,600 euros pays for itself.")

    def test_an_upper_limit_gives_no_pay_back(self):
        """Review of 29 Nov 2026: a cost below an upper limit of the saving is not known to pay for itself."""
        for days in (1, 3):
            self.assertEqual(_pays_for_itself_sentence(money(1500, 1200.4, 1800.6), days, True),
                             f"Saves at most 1,200 to 1,801 euros a day (most likely 1,500) {self.AGAINST}. The "
                             "saving is an upper limit, so no pay-back figure is given.")

    def test_a_low_p10_gives_no_pay_back(self):
        self.assertEqual(_pays_for_itself_sentence(money(500, -20, 900), 3, False),
                         f"Saves about 500 euros a day in the most likely case {self.AGAINST}, but not in every "
                         "run of the calculation (-20 to 900), so no pay-back figure is given.")

    def test_under_one_euro_either_way_changes_nothing(self):
        for likely in (0.999, 0, -0.999):
            self.assertEqual(_pays_for_itself_sentence(money(likely, -5, 5), 3, False),
                             f"Changes no detour cost {self.AGAINST}.")
        for likely, start in ((1, "Saves 1 euros a day"), (-1, "Saves nothing")):
            sentence = _pays_for_itself_sentence(money(likely, likely, likely), 3, False)
            assert sentence is not None, likely
            self.assertTrue(sentence.startswith(start), sentence)

    def test_a_range_with_no_width_is_written_as_one_figure(self):
        """Backlog, 29 Nov 2026: "1,323 to 1,323 euros a day (most likely 1,323)" reads as a mistake. Equal at the
        precision shown (whole euros) is one figure; a range that differs there keeps its three figures."""
        self.assertEqual(_pays_for_itself_sentence(money(1323.2, 1322.6, 1323.4), 1, False),
                         f"Saves 1,323 euros a day {self.AGAINST}. A measure that costs less than 1,323 euros for "
                         "each day the roads stay like this pays for itself.")
        self.assertEqual(_pays_for_itself_sentence(money(1323, 1323, 1323), 2, True),
                         f"Saves at most 1,323 euros a day {self.AGAINST}. The saving is an upper limit, so no "
                         "pay-back figure is given.")
        self.assertEqual(_pays_for_itself_sentence(money(-300, -300, -300), 3, False),
                         f"Saves nothing: {self.AGAINST} it adds 300 euros a day.")

    def test_zero_says_why_it_is_zero(self):
        """Review of 29 Nov 2026: "wait" changes no road; a bridge off every counted road is not measured."""
        self.assertEqual(_pays_for_itself_sentence(money(0, 0, 0), 1, False, roads_unchanged=True),
                         "This leaves the roads as they are on this date, so the detour cost stays the same.")
        self.assertEqual(_pays_for_itself_sentence(money(0, 0, 0), 1, False, not_measured=True),
                         "Not measured here: no road with a traffic count runs over what this action changes, so "
                         "its detour cost is unknown, not zero.")
        # A real saving is said as a saving whatever the flags.
        sentence = _pays_for_itself_sentence(money(50, 40, 60), 1, False, not_measured=True)
        assert sentence is not None, "a known saving has a sentence"
        self.assertTrue(sentence.startswith("Saves"), sentence)

    def test_a_cost_that_rises_is_said_as_added(self):
        added = f"Saves nothing: {self.AGAINST} it adds 250 to 400 euros a day (most likely 300)."
        self.assertEqual(_pays_for_itself_sentence(money(-300, -400, -250), 3, False), added)
        self.assertEqual(_pays_for_itself_sentence(money(-300, -400, -250), 3, False, faster_but_longer=True),
                         added + " The cost follows the fastest route; here that route saves time but is longer in "
                         "kilometres.")

    def test_different_vehicles_with_no_route_are_not_priced(self):
        self.assertEqual(_pays_for_itself_sentence(None, 10, False, vehicles_differ_by=-450.0),
                         "No saving in euros is given: this action also changes how many vehicles have no route at "
                         f"all (450 fewer a day on average {self.AGAINST}), and those are counted, not priced.")
        sentence = _pays_for_itself_sentence(None, 10, False, vehicles_differ_by=1234.4)
        assert sentence is not None, "a difference in vehicles has a sentence"
        self.assertIn("(1,234 more a day", sentence)

    def test_an_unknown_part_gives_no_sentence(self):
        self.assertIsNone(_pays_for_itself_sentence(None, None, False))


def returned(vehicles, euros, people):
    return {"vehicles_per_day_with_no_route": vehicles, "detour_cost_eur_per_day": euros, "people_cut_off": people}


class SectionImportance(unittest.TestCase):
    """Decision 034: the class of a section by the rank of what returns when it alone is reopened, no threshold."""

    def test_classes_by_rank(self):
        classes = _importance({
            "tie a": returned(500, -820.0, 700),
            "tie b": returned(500, -820.0000001, 700),   # equal to "tie a" once rounded to 6 places
            "less": returned(0, 100.0, 0),
            "rises": returned(0, -50.0, 0),               # a detour cost that rises returns nothing
            "partly known": returned(None, 0.0, None),
            "unknown": returned(None, None, None),
            "open": None,
        })
        # "partly known": 0 euros return and the two counts are unknown. "Low" would claim what the file cannot
        # know (review of 29 Nov 2026: Tsarevo's state bridge), so it has no class.
        self.assertEqual(classes, {"tie a": "high", "tie b": "high", "less": "medium", "rises": "low",
                                   "partly known": None, "unknown": None, "open": None})
        # A known return in a partly known row still counts.
        self.assertEqual(_importance({"a": returned(None, 5.0, None)}), {"a": "high"})

    def test_high_is_the_largest_of_the_sections_that_return_something(self):
        """A section that returns nothing is "low" even where its 0 euros order before a return of -5 euros: the
        largest return is looked for among the sections that return something (a reading of the brief)."""
        self.assertEqual(_importance({"nothing": returned(0, 0.0, 0), "people": returned(0, -5.0, 100)}),
                         {"nothing": "low", "people": "high"})

    def test_nothing_returned_anywhere_gives_no_high(self):
        self.assertEqual(_importance({"a": returned(0, 0.0, 0), "b": returned(0, -1.0, 0)}), {"a": "low", "b": "low"})


class TheOtherEndAndTheNamesOfARoad(unittest.TestCase):
    """Two fields the page reads as written: the state of a date with every unclear section open, and the names
    of the two ends of a counted road."""

    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.folder = folder_in_todays_form(temporary.name)
        cls.settings = read(CONTRACTS / "worked-example.settings.json")

    def test_a_date_with_an_unclear_section_names_the_state_with_all_of_them_open(self):
        """Change that fails it: leaving the state out, or making it the date's own state."""
        result = run(self.folder, self.settings)
        (date,) = result["scenario"]["dates"]
        states = {state["id"]: state for state in result["states"]}
        other_end = states[date["state_all_unclear_open"]]
        self.assertNotEqual(date["state_all_unclear_open"], date["state"])
        # X2 is the unclear bridge of the example: found open, nobody is cut off; counted closed, 700 people are.
        self.assertEqual(states[date["state"]]["totals"]["people_cut_off"], 700)
        self.assertEqual(other_end["totals"]["people_cut_off"], 0)
        # With one unclear section it is the very state "check first" prepared for "X2 found open".
        self.assertIn({"id": "X2", "status": "confirmed_open", "evidence": None}, other_end["sections"])

    def test_a_date_with_no_unclear_section_has_no_such_state(self):
        folder = Path(shutil.copytree(self.folder, Path(self.folder).parent / "all-known"))
        flood = read(folder / "flood.json")
        for row in flood["rows"]:
            row["bridge_over_water"] = False
        write(folder / "flood.json", flood)
        (date,) = run(folder, self.settings)["scenario"]["dates"]
        self.assertNotIn("state_all_unclear_open", date)

    def test_the_names_of_the_ends_of_a_counted_road_are_carried_as_the_folder_gives_them(self):
        folder = Path(shutil.copytree(self.folder, Path(self.folder).parent / "named-ends"))
        traffic = read(folder / "traffic.json")
        traffic[0].update({"from_name": "Town A", "to_name": "Village B", "road": "51"})
        write(folder / "traffic.json", traffic)
        rows = {row["corridor"]: row for row in run(folder, self.settings)["traffic"]}
        first = rows[traffic[0]["id"]]
        self.assertEqual((first["from_name"], first["to_name"], first["road"]), ("Town A", "Village B", "51"))
        # A row the folder gives no names for carries no such key: a missing name is not an empty one.
        self.assertNotIn("from_name", rows[traffic[1]["id"]])


if __name__ == "__main__":
    unittest.main()


def repair(action_id, name, section, status_after, days, temporary=False):
    return {"id": action_id, "name": name, "section": section, "status_after": status_after, "days": days,
            "temporary": temporary, "label": "Assumed", "source": EXAMPLE_SOURCE}


# The three repairs of the hand-written options O1-O3 of the worked example, as actions of repairs.json.
EXAMPLE_REPAIRS = [
    repair("T", "Build a temporary bypass at X1", "X1", "slow", 1, temporary=True),
    repair("R2", "Repair X2", "X2", "open", 3),
    repair("R1", "Repair X1", "X1", "open", 6),
]
BEST_NAME = "Build a temporary bypass at X1, then Repair X2, then Repair X1"


class RepairOrder(unittest.TestCase):
    """Requirement O2: the best order of the repairs of an optional repairs.json, on copies of the worked example."""

    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.target = Path(temporary.name)
        cls.settings = read(CONTRACTS / "worked-example.settings.json")
        cls.without = run(folder_in_todays_form(cls.target / "without"), cls.settings)
        cls.folder = cls.with_repairs("with", EXAMPLE_REPAIRS)
        cls.result = run(cls.folder, cls.settings)

    @classmethod
    def with_repairs(cls, name, repairs):
        folder = folder_in_todays_form(cls.target / name)
        write(folder / "repairs.json", repairs)
        return folder

    def test_o2_five_orders_are_tried(self):
        """Every order of the two repairs; then the bypass T at each position before the repair of X1."""
        orders = [[action["id"] for action in order] for order in _repair_orders(EXAMPLE_REPAIRS)]
        self.assertEqual(orders, [["R2", "R1"], ["R1", "R2"], ["T", "R2", "R1"], ["T", "R1", "R2"], ["R2", "T", "R1"]])
        self.assertEqual(self.result["repair_order"][0]["orders_tried"], 5)

    def test_o2_an_order_is_an_option_whose_steps_hold_what_is_finished(self):
        """While an action runs, the statuses are those before it; nothing is costed after the last one."""
        option = _order_option(EXAMPLE_REPAIRS)
        self.assertEqual((option["id"], option["name"]), ("order:T>R2>R1", BEST_NAME))
        self.assertEqual([(step["name"], step["set"], step["days"]) for step in option["steps"]], [
            ("Build a temporary bypass at X1", {}, 1),
            ("Repair X2", {"X1": "slow"}, 3),
            ("Repair X1", {"X1": "slow", "X2": "open"}, 6),
        ])
        self.assertEqual({(step["label"], step["source"]) for step in option["steps"]}, {("Assumed", EXAMPLE_SOURCE)})

    def test_o2_every_order_costs_what_its_steps_cost_by_hand(self):
        """The per-day figures of the example's states (vehicles a day with no route, detour euros a day):
        both crossings shut (the date, S0) 500 and 0; "X1 slow, X2 closed" (S4) 0 and 2,320; "X2 closed" (S3)
        0 and 820; "X1 closed" (S2) 0 and 2,370; "X1 slow" (S5) 0 and 900. X2 unclear costs as X2 closed.

        [T, X1, X2]: 1 day x (500, 0) + 6 days x (0, 2,320) + 3 days x (0, 820) = 500 vehicle-days and
        13,920 + 2,460 = 16,380 euros. The best, [T, X2, X1]: 1 x (500, 0) + 3 x (0, 2,320) + 6 x (0, 900) =
        500 vehicle-days and 6,960 + 5,400 = 12,360 euros. Both cut the same 500 vehicles for the one day of the
        bypass; [T, X1, X2] then keeps X2 shut beside the slow bypass for 6 days instead of 3, at 2,320 a day
        rather than 900, and loses by 4,020 euros.
        The others: [R2, T, R1] 3 x 500 = 1,500 vehicle-days and 1 x 2,370 + 6 x 900 = 7,770 euros; [R2, R1]
        = O1: 1,500 and 6 x 2,370 = 14,220; [R1, R2] = O2: 3,000 and 3 x 820 = 2,460."""
        engine = _Run(read_folder(self.folder), self.settings)
        orders = [_order_option(order) for order in _repair_orders(EXAMPLE_REPAIRS)]
        rows = engine.options("day-0", engine.statuses_of("day-0"), orders, shares=False)
        self.assertEqual(
            [(row["id"], row["vehicle_days_with_no_route"], round(row["detour_cost_eur"]["likely"], 6), row["rank"])
             for row in rows],
            [("order:T>R2>R1", 500, 12360, 1), ("order:T>R1>R2", 500, 16380, 2), ("order:R2>T>R1", 1500, 7770, 3),
             ("order:R2>R1", 1500, 14220, 4), ("order:R1>R2", 3000, 2460, 5)])

    def test_o2_the_best_order_is_the_hand_written_o3_and_no_listed_option_ranks_ahead(self):
        """The check of requirement O2: no hand-written order is cheaper than the best order."""
        entry = self.result["repair_order"][0]
        best = entry["best"]
        o3 = next(option for option in self.result["options"] if option["id"] == "O3")
        self.assertEqual(best["id"], "order:T>R2>R1")
        self.assertEqual(best["rank"], 1)
        self.assertEqual(best["vehicle_days_with_no_route"], o3["vehicle_days_with_no_route"])
        self.assertEqual(best["vehicle_days_with_no_route"], 500)
        self.assertAlmostEqual(best["detour_cost_eur"]["likely"], 12360, places=6)
        self.assertEqual(best["detour_cost_eur"], o3["detour_cost_eur"])
        self.assertEqual([(step["name"], step["days"]) for step in best["steps"]],
                         [(step["name"], step["days"]) for step in o3["steps"]])
        self.assertEqual(entry["listed_options_ahead"], [])
        self.assertEqual(entry["repairs"], EXAMPLE_REPAIRS)
        self.assertEqual(entry["date"], "day-0")
        self.assertEqual(entry["label"], "Assumed")
        self.assertEqual(entry["source"], "Engine: every order of the repairs of repairs.json, costed as an option; "
                                          "one crew, at most one temporary action")
        self.assertEqual(entry["sentence"],
                         f"Of 5 orders of the 3 repairs, the best is: {BEST_NAME} (500 vehicle-days with no route, "
                         "12,360 euros of detour cost). No listed option ranks ahead of it.")

    def test_o2_a_listed_option_with_a_step_that_is_not_a_repair_ranks_ahead(self):
        """Without the bypass the best order is [R2, R1] = O1 (1,500 vehicle-days); O3 uses the bypass and cuts
        only 500, so it ranks ahead. O1 itself is equal, not strictly better, so it is not listed."""
        result = run(self.with_repairs("no-bypass", EXAMPLE_REPAIRS[1:]), self.settings)
        entry = result["repair_order"][0]
        self.assertEqual(entry["best"]["id"], "order:R2>R1")
        self.assertEqual(entry["listed_options_ahead"], ["O3"])
        self.assertEqual(entry["sentence"],
                         "Of 2 orders of the 2 repairs, the best is: Repair X2, then Repair X1 (1,500 vehicle-days "
                         "with no route, 14,220 euros of detour cost). Listed ahead of it: \"Temporary X1, then X2, "
                         "then repair X1\"; they use a step that is not among the repairs.")

    def test_o2_the_states_of_the_best_order_are_drawn_and_the_others_are_not(self):
        states = {state["id"]: state for state in self.result["states"]}
        best = {step["state"] for step in self.result["repair_order"][0]["best"]["steps"]}
        self.assertTrue(all(states[state]["sections"] is not None and states[state]["places"] is not None
                            for state in best))
        others = set(states) - best - {state["id"] for state in self.without["states"]}
        self.assertTrue(others)
        self.assertTrue(all(states[state]["sections"] is None and states[state]["places"] is None
                            for state in others))
        self.assertTrue(all(states[state]["totals"] is not None and states[state]["corridors"] for state in others))

    def test_o2_without_repairs_json_the_block_is_none_and_nothing_else_changes(self):
        self.assertIsNone(self.without["repair_order"])
        keys = list(self.without)
        self.assertEqual(keys.index("repair_order"), keys.index("field_reports") + 1)
        self.assertEqual(self.without["contract_version"], 6)
        # The file only adds the states of the orders, after those of the run without it.
        for key in self.without:
            if key not in ("states", "repair_order"):
                self.assertEqual(self.result[key], self.without[key], key)
        self.assertEqual(self.result["states"][:len(self.without["states"])], self.without["states"])

    def test_o2_each_date_gets_its_entry(self):
        folder = self.with_repairs("two-dates", EXAMPLE_REPAIRS)
        scenario = read(folder / "scenario.json")
        scenario["dates"].append({"id": "day-5", "label": "Five days later"})
        write(folder / "scenario.json", scenario)
        entries = run(folder, self.settings)["repair_order"]
        self.assertEqual([entry["date"] for entry in entries], ["day-0", "day-5"])
        self.assertTrue(all(entry["orders_tried"] == 5 and entry["best"]["date"] == entry["date"]
                            for entry in entries))

    def test_o2_a_repairs_file_that_does_not_fit_is_refused(self):
        def changed(index, **change):
            repairs = json.loads(json.dumps(EXAMPLE_REPAIRS))
            repairs[index].update(change)
            return repairs

        seven = [repair(f"P{n}", f"Repair {n}", "X1", "open", 1) for n in range(7)]
        cases = {
            "unknown section": (changed(1, section="X9"), "R2.*X9"),
            "status after": (changed(1, status_after="closed"), "R2.*status_after"),
            "days 0": (changed(2, days=0), "R1.*days"),
            "days as text": (changed(2, days="6"), "R1.*days"),
            "days as true": (changed(2, days=True), "R1.*days"),
            "label": (changed(0, label="Guessed"), "T.*label"),
            "temporary not true or false": (changed(0, temporary="yes"), "T.*temporary"),
            "more than 6": (seven, "more than 6.*P0.*P6"),
            # The bypass of X1 stays, the repair of X1 is left out.
            "temporary alone": (EXAMPLE_REPAIRS[:2], "T.*X1"),
            "equal ids": (changed(2, id="R2"), "R2.*twice"),
            "no action": ([], "no action"),
        }
        for case, (repairs, pattern) in cases.items():
            with self.subTest(case):
                folder = self.with_repairs(f"refused-{case.replace(' ', '-')}", repairs)
                with self.assertRaisesRegex(ValueError, pattern):
                    run(folder, self.settings)


class RepairOrderSentence(unittest.TestCase):
    def test_unknown_euros_are_not_computed(self):
        best = {"name": "A, then B", "vehicle_days_with_no_route": 0, "detour_cost_eur": None, "at_most": False}
        self.assertEqual(_repair_order_sentence(2, 2, best, []),
                         "Of 2 orders of the 2 repairs, the best is: A, then B (0 vehicle-days with no route, "
                         "not computed euros of detour cost). No listed option ranks ahead of it.")

    def test_an_upper_limit_is_written_at_most(self):
        best = {"name": "A", "vehicle_days_with_no_route": 10, "detour_cost_eur": {"likely": 1234.4}, "at_most": True}
        self.assertEqual(_repair_order_sentence(1, 1, best, ["Wait", "Bypass"]),
                         "Of 1 orders of the 1 repairs, the best is: A (10 vehicle-days with no route, at most 1,234 "
                         "euros of detour cost). Listed ahead of it: \"Wait\", \"Bypass\"; they use a step that is "
                         "not among the repairs.")

    def test_no_order_can_be_ranked(self):
        self.assertEqual(_repair_order_sentence(2, 2, None, []),
                         "Of 2 orders of the 2 repairs, none can be ranked: their vehicle-days with no route are not "
                         "computed.")


TSAREVO = Path(__file__).resolve().parents[2] / "dimitar" / "scenarios" / "tsarevo-2023"
BULGARIA = Path(__file__).resolve().parents[1] / "settings" / "bulgaria.settings.json"


@unittest.skipUnless(TSAREVO.exists(), "the Tsarevo folder is not on this machine")
class TsarevoRun(unittest.TestCase):
    def test_on_5_sep_the_veleka_bridge_cuts_off_sinemorets_and_rezovo(self):
        """The Veleka bridge record holds on 5 Sep only (scenario.json, records_on_some_dates). With it the
        folder's own check finds Sinemorets and Rezovo without a route to Tsarevo; on 7 Sep nobody is cut off."""
        result = run(TSAREVO, read(BULGARIA))
        states = {s["id"]: s for s in result["states"]}
        cut_off = {
            date["id"]: sorted(p["name"] for p in states[date["state"]]["places"] if not p["route"])
            for date in result["scenario"]["dates"]
        }
        self.assertEqual(cut_off, {"2023-09-05": ["Rezovo", "Sinemorets"], "2023-09-07": []})

    def test_on_5_sep_the_vehicles_with_no_route_are_unknown_not_0(self):
        """480 people are cut off on 5 Sep, but no counted corridor reaches them: no count covers their trips, so
        the vehicles a day with no route are unknown. On 7 Sep nobody is cut off, and it is 0."""
        result = run(TSAREVO, read(BULGARIA))
        states = {s["id"]: s for s in result["states"]}
        totals = {date["id"]: states[date["state"]]["totals"] for date in result["scenario"]["dates"]}
        self.assertEqual(totals["2023-09-05"]["people_cut_off"], 480)
        self.assertIsNone(totals["2023-09-05"]["vehicles_per_day_with_no_route"])
        self.assertEqual(totals["2023-09-07"]["vehicles_per_day_with_no_route"], 0)

    def test_an_option_that_starts_from_all_open_leaves_out_the_closures_of_its_date(self):
        """steps_start_from "all_open" (dimitar/data/build_scenario.py): a section that no step sets is open. The
        options close only the state bridge, which cuts nobody off, so the Veleka closure of 5 Sep must not be
        held for their 226 days."""
        result = run(TSAREVO, read(BULGARIA))
        cut_off = {(o["date"], o["id"]): o["person_days_cut_off"] for o in result["options"] if o["rank"]}
        self.assertEqual(set(cut_off.values()), {0}, cut_off)

    def test_the_options_of_5_sep_say_that_the_veleka_closure_is_left_out(self):
        """The 0 above is disclosed, not changed (review of 29 Nov 2026, the lead's cautious option): on 5 Sep every
        option names the Veleka closure it leaves out; on 7 Sep there is none to leave out."""
        result = run(TSAREVO, read(BULGARIA))
        notes = {}
        for option in result["options"]:
            notes.setdefault(option["date"], set()).add(option["starts_from_note"])
        self.assertEqual(notes["2023-09-07"], {None})
        (note,) = notes["2023-09-05"]
        self.assertRegex(note, r"^This option starts from every road open: .*Veleka.* are not in its figures\.$")
