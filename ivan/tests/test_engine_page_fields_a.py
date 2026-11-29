"""Tests of the fields the page needs for the dates and the water (lane "engine-dates-and-water", 29 Nov 2026).

Data in:  contracts/worked-example/ (toy values, Assumed), copied and changed in a temporary folder; hand-written
          evidence passes (made up for these tests, so that each kilometre can be checked by hand).
Data out: none (assertions only).
Run:      python3 -m unittest ivan/tests/test_engine_page_fields_a.py     (from the repository root)

What is checked (our requirements sections 4.3 and 4.4): a what-if date of kind "flood-map" takes its water from
flood.json and its premise into the label; scenario.date_groups is copied from the folder; a section row says
"over_channel" where the only water of a bridge is the river in its channel; water_evidence gives its figures as
numbers; an option that costs exactly what an earlier one costs names it in "same_as"; "check first" with no
option or with unknown traffic says "not computed" instead of stopping.
"""
import tempfile
import unittest
from pathlib import Path

from ivan.engine import products
from ivan.engine.run import read_folder, run
from ivan.tests import test_engine_evidence as evidence_tests
from ivan.tests.test_engine_run import CONTRACTS, folder_in_todays_form, read, write

SETTINGS = read(CONTRACTS / "worked-example.settings.json")
PREMISE = "Made up for this test: the 100-year flood of a published map"


def flood_map_block(**more):
    return {"kind": "flood-map", "return_period_years": 100, "premise": PREMISE, "label": "Assumed",
            "source": "Made up for this test", **more}


def with_flood_map_date(target, block=None, rows=True):
    """The worked example with a second date 'map-100' whose what_if is `block`; with `rows`, flood.json's rows of
    day-0 are repeated for it."""
    folder = folder_in_todays_form(target)
    scenario = read(folder / "scenario.json")
    scenario["dates"].append({"id": "map-100", "label": "What-if: the 100-year flood",
                              "what_if": flood_map_block() if block is None else block})
    write(folder / "scenario.json", scenario)
    if rows:
        flood = read(folder / "flood.json")
        flood["rows"] += [{**row, "date": "map-100"} for row in flood["rows"]]
        write(folder / "flood.json", flood)
    return folder


def date_of(result, date_id):
    return next(date for date in result["scenario"]["dates"] if date["id"] == date_id)


def state_of(result, date_id):
    return next(state for state in result["states"] if state["id"] == date_of(result, date_id)["state"])


class Temporary(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.tmp = Path(temporary.name)


class FloodMapWhatIf(Temporary):
    def test_a_flood_map_date_takes_its_water_from_flood_json(self):
        """Change that fails it: read_folder asking a flood-map date for a river rise or an elevation.json."""
        result = run(with_flood_map_date(self.tmp / "a"), SETTINGS)
        by_map, by_day = state_of(result, "map-100"), state_of(result, "day-0")
        self.assertEqual([(s["id"], s["status"]) for s in by_map["sections"]],
                         [(s["id"], s["status"]) for s in by_day["sections"]])
        drop = ("label", "source")
        self.assertEqual({k: v for k, v in by_map["totals"].items() if k not in drop},
                         {k: v for k, v in by_day["totals"].items() if k not in drop})

    def test_the_block_with_its_kind_and_premise_is_copied_to_the_results(self):
        result = run(with_flood_map_date(self.tmp / "a"), SETTINGS)
        self.assertEqual(date_of(result, "map-100")["what_if"], flood_map_block())

    def test_the_premise_takes_part_in_the_weakest_label(self):
        """Requirement H1: with every other input Observed, the flood-map date is Assumed through its premise."""
        folder = with_flood_map_date(self.tmp / "labels")
        for name in ("places", "traffic"):
            rows = read(folder / f"{name}.json")
            for row in rows:
                row["label"] = "Observed"
            write(folder / f"{name}.json", rows)
        for name in ("network", "flood"):
            content = read(folder / f"{name}.json")
            content["label"] = "Observed"
            write(folder / f"{name}.json", content)
        settings = {name: ({**entry, "label": "Observed"} if isinstance(entry, dict) else entry)
                    for name, entry in SETTINGS.items()}
        result = run(folder, settings)
        self.assertEqual(state_of(result, "day-0")["totals"]["label"], "Observed")
        self.assertEqual(state_of(result, "map-100")["totals"]["label"], "Assumed")
        self.assertIn(PREMISE, state_of(result, "map-100")["totals"]["source"])
        rows = [row for row in result["sections"] if row["date"] == "map-100"]
        self.assertTrue(rows)
        for row in rows:
            self.assertEqual(row["label"], "Assumed")
            self.assertIn(PREMISE, row["source"])
        repair = {entry["date"]: entry for entry in result["road_repair"]}
        self.assertEqual(repair["map-100"]["label"], "Assumed")
        self.assertEqual(repair["day-0"]["label"], "Modelled")  # road_repair is a model of its own (C13)

    def test_refused_a_flood_map_block_with_a_river_rise(self):
        folder = with_flood_map_date(self.tmp / "both", flood_map_block(river_rise_m=2.0))
        with self.assertRaisesRegex(ValueError, "does not fit together.*'map-100'.*river_rise_m"):
            read_folder(folder)

    def test_refused_a_kind_that_is_neither(self):
        folder = with_flood_map_date(self.tmp / "kind", flood_map_block(kind="forecast"))
        with self.assertRaisesRegex(ValueError, "does not fit together.*'map-100'.*kind 'forecast'"):
            read_folder(folder)

    def test_refused_a_river_rise_block_without_a_rise(self):
        block = {"kind": "river-rise", "label": "Assumed", "source": "Made up for this test"}
        folder = with_flood_map_date(self.tmp / "no-rise", block, rows=False)
        write(folder / "elevation.json", {"label": "Modelled", "source": "Made up", "what": "Made up", "step_m": 5,
                                          "max_rise_m": 5, "pieces": {"X1-road": [[100, 0.5, 0.5]]}})
        with self.assertRaisesRegex(ValueError, "does not fit together.*'map-100'.*river_rise_m None"):
            read_folder(folder)


class DateGroups(Temporary):
    def test_the_date_groups_of_the_folder_are_copied(self):
        folder = folder_in_todays_form(self.tmp / "g")
        scenario = read(folder / "scenario.json")
        groups = [{"id": "event", "name": "The day after the flood"}, {"id": "what-if", "name": "What-ifs",
                                                                       "tag": "not a day that happened"}]
        scenario["date_groups"] = groups
        scenario["dates"][0].update(short="Day 0", group="event")
        write(folder / "scenario.json", scenario)
        result = run(folder, SETTINGS)
        self.assertEqual(result["scenario"]["date_groups"], groups)
        self.assertEqual((result["scenario"]["dates"][0]["short"], result["scenario"]["dates"][0]["group"]),
                         ("Day 0", "event"))

    def test_absent_without_date_groups(self):
        self.assertNotIn("date_groups", run(folder_in_todays_form(self.tmp / "n"), SETTINGS)["scenario"])


class OverChannel(Temporary):
    def channel_folder(self, x2_under_water_m):
        """X2 a bridge whose map water is river channel only (or not, with water outside the channel)."""
        folder = folder_in_todays_form(self.tmp / f"c{x2_under_water_m}")
        flood = read(folder / "flood.json")
        for row in flood["rows"]:
            row["river_cell_m"] = 40.0 if row["section"] == "X2" else 0.0
            if row["section"] == "X2":
                row["under_water_m"] = row["deep_m"] = x2_under_water_m
        write(folder / "flood.json", flood)
        return folder

    def test_a_bridge_whose_only_water_is_the_channel_is_over_channel(self):
        rows = {row["id"]: row for row in run(self.channel_folder(0.0), SETTINGS)["sections"]}
        self.assertIs(rows["X2"]["over_channel"], True)
        self.assertIs(rows["X1"]["over_channel"], False)

    def test_a_bridge_with_water_outside_the_channel_is_not(self):
        rows = {row["id"]: row for row in run(self.channel_folder(30.0), SETTINGS)["sections"]}
        self.assertIs(rows["X2"]["over_channel"], False)

    def test_absent_on_a_date_whose_rows_have_no_river_cell_m(self):
        for row in run(folder_in_todays_form(self.tmp / "plain"), SETTINGS)["sections"]:
            self.assertNotIn("over_channel", row)


def one_pass(when, dry, wet, cannot, nothing):
    return {"entry": {"source": "fake_evidence", "use": "evidence", "pass": when}, "reader": evidence_tests.EVIDENCE,
            "sections": {}, "totals": {"water": wet, "dry": dry, "cannot": cannot, "nothing": nothing}}


class WaterEvidenceFigures(unittest.TestCase):
    def test_one_pass_gives_its_road_km_with_one_decimal(self):
        evidence = {"passes": [one_pass("1 Jan", 1240.0, 160.0, 300.0, 51.0)], "lined_m": 1751.0}
        self.assertEqual(products.evidence_figures(evidence),
                         {"road_km": {"total": 1.8, "seen_dry": 1.2, "seen_wet": 0.2, "not_judged": 0.4}})

    def test_several_passes_are_listed_and_road_km_is_the_first(self):
        evidence = {"passes": [one_pass("1 Jan", 1000.0, 0.0, 751.0, 0.0), one_pass(None, 0.0, 0.0, 0.0, 1751.0)],
                    "lined_m": 1751.0}
        first = {"total": 1.8, "seen_dry": 1.0, "seen_wet": 0.0, "not_judged": 0.8}
        self.assertEqual(products.evidence_figures(evidence), {
            "road_km": first,
            "passes": [{"name": "The fake satellite pass of 1 Jan", "road_km": first},
                       {"name": "The fake satellite pass of this date",
                        "road_km": {"total": 1.8, "seen_dry": 0.0, "seen_wet": 0.0, "not_judged": 1.8}}]})

    def test_nothing_where_no_pass_was_read(self):
        self.assertEqual(products.evidence_figures(None), {})
        self.assertEqual(products.evidence_figures({"passes": [], "lined_m": 0.0, "not_read": 1}), {})


class WaterEvidenceInTheResults(unittest.TestCase):
    """The figures reach the date's water_evidence beside its sentences (the fixture of test_engine_evidence)."""
    setUp = evidence_tests.Evidence.setUp
    folder = evidence_tests.Evidence.folder
    pass_entry = evidence_tests.Evidence.pass_entry

    def test_the_date_carries_the_figures_of_its_pass(self):
        result = run(self.folder("with", water=[self.pass_entry()]), SETTINGS, data_folder=self.data)
        block = result["scenario"]["dates"][0]["water_evidence"]
        self.assertTrue(block["sentences"])
        figures = block["road_km"]
        self.assertEqual(figures["seen_wet"], 0.1)  # 100 m of BC-road, the fake pass of test_engine_evidence
        self.assertAlmostEqual(figures["seen_dry"] + figures["seen_wet"] + figures["not_judged"], figures["total"],
                               delta=0.15)
        self.assertNotIn("passes", block)

    def test_absent_without_a_pass(self):
        result = run(self.folder("without"), SETTINGS)
        self.assertNotIn("water_evidence", result["scenario"]["dates"][0])


def money(likely, p10=None, p90=None):
    return {"likely": likely, "p10": likely if p10 is None else p10, "p50": likely,
            "p90": likely if p90 is None else p90}


def option(option_id, detour=100.0, vehicle_days=0.0, days=3, **more):
    row = {"id": option_id, "date": "d", "days": days, "detour_cost_eur": money(detour),
           "lost_time_eur": money(detour * 0.75), "extra_km_eur": money(detour * 0.25),
           "vehicle_days_with_no_route": vehicle_days, "person_days_cut_off": 0.0, "output_exposed_eur": 0.0}
    row.update(more)
    return row


def mark_same_as(rows):
    from ivan.engine.page_fields import mark_same_as as mark  # imported here so that the other tests run alone
    mark(rows)


class SameAs(Temporary):
    def test_an_option_that_equals_an_earlier_one_names_the_first(self):
        rows = [option("wait"), option("a", detour=50.0), option("b"), option("c"), option("d", detour=50.0)]
        mark_same_as(rows)
        self.assertEqual({row["id"]: row["same_as"] for row in rows},
                         {"wait": None, "a": None, "b": "wait", "c": "wait", "d": "a"})

    def test_any_figure_that_differs_keeps_them_apart(self):
        changes = {"days": 4, "vehicle_days_with_no_route": 1.0, "person_days_cut_off": 2.0,
                   "output_exposed_eur": 3.0, "detour_cost_eur": money(100.0, p10=90.0),
                   "lost_time_eur": money(70.0), "extra_km_eur": money(30.0, p90=31.0)}
        for field, value in changes.items():
            rows = [option("wait"), option("x", **{field: value})]
            mark_same_as(rows)
            self.assertIsNone(rows[1]["same_as"], field)

    def test_float_noise_below_the_precision_of_the_file_is_equal(self):
        rows = [option("wait", detour=0.1 + 0.2), option("x", detour=0.3)]
        mark_same_as(rows)
        self.assertEqual(rows[1]["same_as"], "wait")

    def test_a_figure_unknown_on_both_sides_is_written_the_same(self):
        """Gabrovo's flood dates: the vehicle-days with no route are unknown (null) for every option, and the page
        shows the same "not computed" for each; the file writes the same row, so it folds."""
        rows = [option("wait", vehicle_days_with_no_route=None), option("x", vehicle_days_with_no_route=None)]
        mark_same_as(rows)
        self.assertEqual(rows[1]["same_as"], "wait")

    def test_a_figure_unknown_on_one_side_only_differs(self):
        for field in ("vehicle_days_with_no_route", "detour_cost_eur"):
            rows = [option("wait"), option("x", **{field: None})]
            mark_same_as(rows)
            self.assertIsNone(rows[1]["same_as"], field)

    def test_the_results_name_the_first_equal_option_of_each_list(self):
        folder = folder_in_todays_form(self.tmp / "same")
        listed = read(folder / "options.json")
        write(folder / "options.json", listed + [{**listed[0], "id": "O4", "name": "X2 first, again"}])
        result = run(folder, SETTINGS)
        same = {row["id"]: row["same_as"] for row in result["options"]}
        self.assertEqual(same, {"O1": None, "O2": None, "O3": None, "O4": "O1"})
        entry = result["check_first"][0]
        for side in ("if_closed", "if_open"):
            self.assertEqual({row["id"]: row["same_as"] for row in entry[side]["options"]}["O4"], "O1")


class CheckFirstCrashPaths(Temporary):
    def test_no_option_and_one_unclear_section_is_not_computed(self):
        """Was an IndexError in _regret (outside review of 29 Nov 2026, morning)."""
        folder = folder_in_todays_form(self.tmp / "empty")
        write(folder / "options.json", [])
        result = run(folder, SETTINGS)
        entry = result["check_first"][0]
        self.assertEqual(entry["section"], "X2")
        self.assertEqual(entry["loss_if_wrong"], {"planned_for_closed_found_open": None,
                                                  "planned_for_open_found_closed": None})
        self.assertIn("not computed", entry["sentence"])

    def test_one_corridor_of_unknown_traffic_and_two_options_is_not_computed(self):
        """The outside review's second path (a TypeError). Not reproduced on today's code with any of the three
        corridors unknown (see the lane report); kept as the guard. With A - C unknown the vehicle-days that
        rank the options are unknown, so check first says "not computed" and no regret is guessed."""
        folder = folder_in_todays_form(self.tmp / "unknown")
        traffic = read(folder / "traffic.json")
        traffic[1]["vehicles_per_day"] = {"value": None, "low": None, "high": None}  # the corridor A - C
        write(folder / "traffic.json", traffic)
        write(folder / "options.json", read(folder / "options.json")[:2])
        entry = run(folder, SETTINGS)["check_first"][0]
        self.assertEqual(entry["loss_if_wrong"], {"planned_for_closed_found_open": None,
                                                  "planned_for_open_found_closed": None})
        self.assertIn("not computed", entry["sentence"])


if __name__ == "__main__":
    unittest.main()
