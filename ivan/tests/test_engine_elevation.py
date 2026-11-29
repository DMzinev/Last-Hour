"""Tests of the what-if river rise: water computed from elevation.json (requirement P4 of docs/SPEC.md).

Data in:  hand-written step lists (made up for these tests, so that each figure can be checked by hand) and a
          copy of the worked example (contracts/worked-example/, all numbers illustrative and Assumed) with an
          elevation.json and a what-if date added.
Run:      python3 -m unittest ivan/tests/test_engine_elevation.py     (from the repository root)

A step is [length_m, height_above_river_m, reached_at_rise_m]. For a rise R it is under water when
reached_at_rise_m < R, and its depth is then R - height_above_river_m.
"""
import tempfile
import unittest
from pathlib import Path

from ivan.engine.elevation import piece_figures
from ivan.engine.run import read_folder, run
from ivan.tests.test_engine_run import CONTRACTS, folder_in_todays_form, read, write

LIMIT = 0.3  # the depth limit of the worked example's flood.json


class PieceFigures(unittest.TestCase):
    def test_a_step_reached_at_exactly_the_rise_is_dry(self):
        figures = piece_figures({"p": [[10, 0.5, 2.0], [5, 0.5, 1.0]]}, 2.0, LIMIT)
        self.assertEqual(figures["p"]["under_water_m"], 5)

    def test_a_depth_of_exactly_the_limit_is_deep(self):
        # 2.3 - 2.0 is 0.2999999999999998 in floating point: still exactly the limit.
        figures = piece_figures({"p": [[10, 2.0, 2.0], [5, 2.1, 2.1]]}, 2.3, LIMIT)
        self.assertEqual(figures["p"], {"under_water_m": 15, "deep_m": 10, "depth_known_m": 15})

    def test_a_step_below_the_river_not_yet_reached_is_dry(self):
        figures = piece_figures({"p": [[10, -1.0, 3.0]], "q": [[4, 0.0, 0.0]]}, 2.0, LIMIT)
        self.assertNotIn("p", figures)
        self.assertEqual(figures["q"]["under_water_m"], 4)

    def test_a_piece_that_nothing_reaches_has_no_row(self):
        self.assertEqual(piece_figures({"p": [[10, 1.0, 1.5], [10, 1.2, 1.5]]}, 1.0, LIMIT), {})

    def test_a_negative_height_gives_a_depth_above_the_rise(self):
        # Depth 1.2 - (-0.5) = 1.7: deep even under a limit of 1.5, which is above the rise itself.
        figures = piece_figures({"p": [[8, -0.5, 1.0]]}, 1.2, 1.5)
        self.assertEqual(figures["p"]["deep_m"], 8)

    def test_figures_are_rounded_as_the_flood_files_round(self):
        figures = piece_figures({"p": [[5.04, 0.0, 0.0], [5.03, 1.0, 1.0]]}, 1.1, LIMIT)
        self.assertEqual(figures["p"], {"under_water_m": 10.1, "deep_m": 5.0, "depth_known_m": 10.1})

    def test_unknown_or_malformed_entries_are_refused_never_read_as_zero(self):
        bad = {
            "a null length": [[None, 0.0, 0.0]],
            "a null height": [[5, None, 0.0]],
            "a null reach": [[5, 0.0, None]],
            "a text": [[5, "0.1", 0.2]],
            "a true": [[5, True, 1.0]],
            "two numbers": [[5, 0.0]],
            "not a list": [{"length_m": 5}],
            "no number": [[5, float("nan"), 1.0]],
            "a zero length": [[0, 0.0, 0.0]],
            "reached below its height": [[5, 1.0, 0.5]],
            "no step": [],
            "not a list of steps": None,
        }
        for what, steps in bad.items():
            with self.subTest(what), self.assertRaisesRegex(ValueError, "elevation.json, piece 'p'"):
                piece_figures({"p": steps}, 2.0, LIMIT)


# Made up for these tests. X1-road: at a rise of 2.0 m, 200 m under water of which 150 m deep (the worked example's
# row of X1); X2-bridge: 120 m reached from any rise (the example's bridge over the water).
STEPS = {
    "X1-road": [[100, 0.5, 0.5], [50, 1.8, 1.8], [50, -0.2, 1.0]],
    "X2-bridge": [[120, 0.0, 0.0]],
}
PREMISE = "Made up for this test: the river rises 2 m"


def elevation(steps=STEPS, max_rise=5):
    return {"label": "Modelled", "source": "Made up for this test", "what": "Made up for this test",
            "step_m": 5, "max_rise_m": max_rise, "pieces": steps}


def what_if_folder(target, rise: object = 2.0, steps=STEPS, keep_flood=False, with_elevation=True):
    """The worked example with its record of X1 removed and a second date whose water is a river rise.

    `rise` is any JSON value, not only a number: the refusal tests write wrong ones on purpose."""
    folder = folder_in_todays_form(target)
    write(folder / "records.json", [])
    scenario = read(folder / "scenario.json")
    scenario["dates"].append({"id": "rise", "label": "What-if: the river rises",
                              "what_if": {"river_rise_m": rise, "label": "Assumed", "source": PREMISE}})
    write(folder / "scenario.json", scenario)
    if with_elevation:
        write(folder / "elevation.json", elevation(steps))
    if keep_flood:
        flood = read(folder / "flood.json")
        flood["rows"].append({**flood["rows"][0], "date": "rise"})
        write(folder / "flood.json", flood)
    return folder


def date_state(result, date_id):
    date = next(date for date in result["scenario"]["dates"] if date["id"] == date_id)
    return next(state for state in result["states"] if state["id"] == date["state"])


class WhatIfRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.target = Path(temporary.name)
        cls.settings = read(CONTRACTS / "worked-example.settings.json")
        cls.result = run(what_if_folder(cls.target / "rise-2"), cls.settings)

    def test_a_rise_that_closes_x1_gives_the_state_of_a_flood_row_that_closes_x1(self):
        """Day 0 has flood.json's rows (X1 closed, X2 a bridge over the water); the date "rise" has a rise whose
        water covers the same metres. The statuses and every figure of the two states are the same."""
        by_row, by_rise = date_state(self.result, "day-0"), date_state(self.result, "rise")
        statuses = {section["id"]: section["status"] for section in by_rise["sections"]}
        self.assertEqual(statuses, {"X1": "closed", "X2": "unclear"})
        self.assertEqual(statuses, {section["id"]: section["status"] for section in by_row["sections"]})
        drop = ("label", "source")
        self.assertEqual({key: value for key, value in by_rise["totals"].items() if key not in drop},
                         {key: value for key, value in by_row["totals"].items() if key not in drop})
        self.assertEqual(by_rise["corridors"], by_row["corridors"])
        self.assertEqual({section["id"]: section["evidence"] for section in by_rise["sections"]},
                         {"X1": "modelled", "X2": "modelled"})

    def test_a_higher_rise_never_opens_what_a_lower_rise_closed(self):
        worse = {"open": 0, "slow": 1, "closed": 2}
        seen = []
        for rise in (0.5, 0.7, 1.0, 2.0, 5.0):
            result = run(what_if_folder(self.target / f"rise-{rise}", rise=rise), self.settings)
            statuses = {section["id"]: section["status"] for section in date_state(result, "rise")["sections"]}
            seen.append(statuses["X1"])
            self.assertEqual(statuses["X2"], "unclear", rise)
        self.assertEqual(seen, ["open", "slow", "closed", "closed", "closed"])
        self.assertEqual(seen, sorted(seen, key=worse.__getitem__))

    def test_the_results_show_the_premise(self):
        date = next(date for date in self.result["scenario"]["dates"] if date["id"] == "rise")
        self.assertEqual(date["what_if"], {"river_rise_m": 2.0, "label": "Assumed", "source": PREMISE})
        totals = date_state(self.result, "rise")["totals"]
        self.assertIn("a river rise of 2.0 m computed from elevation.json", totals["source"])
        self.assertIn(PREMISE, totals["source"])
        rows = [row for row in self.result["sections"] if row["date"] == "rise"]
        self.assertTrue(rows)
        for row in rows:
            self.assertEqual(row["label"], "Assumed")
            self.assertIn("a river rise of 2.0 m computed from elevation.json", row["source"])
        self.assertEqual({row["id"]: row["flooded_m"] for row in rows}, {"X1": 200, "X2": 120})

    def test_the_totals_of_a_what_if_date_take_the_label_of_the_premise(self):
        """Requirement H1: the weakest input decides. With every other input Observed, the date with flood rows is
        Observed and the date of the rise is Assumed, through its premise."""
        folder = what_if_folder(self.target / "labels")
        for name in ("places", "traffic"):
            rows = read(folder / f"{name}.json")
            for row in rows:
                row["label"] = "Observed"
            write(folder / f"{name}.json", rows)
        network = read(folder / "network.json")
        network["label"] = "Observed"
        write(folder / "network.json", network)
        settings = {name: ({**entry, "label": "Observed"} if isinstance(entry, dict) else entry)
                    for name, entry in self.settings.items()}
        result = run(folder, settings)
        self.assertEqual(date_state(result, "day-0")["totals"]["label"], "Observed")
        self.assertEqual(date_state(result, "rise")["totals"]["label"], "Assumed")
        repair = {entry["date"]: entry for entry in result["road_repair"]}
        self.assertEqual(repair["rise"]["label"], "Assumed")
        self.assertIn("a river rise of 2.0 m", repair["rise"]["source"])

    def test_refused_a_rise_without_elevation_json(self):
        folder = what_if_folder(self.target / "no-file", with_elevation=False)
        with self.assertRaisesRegex(ValueError, "does not fit together.*'rise'.*no elevation.json"):
            read_folder(folder)

    def test_refused_a_rise_the_file_cannot_answer(self):
        for rise in (5.5, 0, -1, None, "2", True):
            folder = what_if_folder(self.target / f"bad-rise-{rise}", rise=rise)
            with self.subTest(rise), self.assertRaisesRegex(ValueError, "does not fit together.*'rise'.*river_rise_m"):
                read_folder(folder)

    def test_refused_a_date_with_flood_rows_and_a_rise(self):
        folder = what_if_folder(self.target / "both", keep_flood=True)
        with self.assertRaisesRegex(ValueError, "does not fit together.*'rise'.*both"):
            read_folder(folder)

    def test_refused_an_elevation_file_that_names_an_unknown_piece(self):
        folder = what_if_folder(self.target / "unknown-piece", steps={**STEPS, "X9-road": [[5, 0.0, 0.0]]})
        with self.assertRaisesRegex(ValueError, "does not fit together.*X9-road"):
            read_folder(folder)

    def test_refused_a_malformed_step(self):
        folder = what_if_folder(self.target / "malformed", steps={"X1-road": [[5, None, 0.0]]})
        with self.assertRaisesRegex(ValueError, "does not fit together.*elevation.json, piece 'X1-road'"):
            read_folder(folder)


if __name__ == "__main__":
    unittest.main()
