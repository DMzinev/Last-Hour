"""Tests of the core of ivan/sources/: cutting road pieces into steps, and turning layers into flood rows.

Data in:  hand-made lines and layers (made up for these tests, so that each figure can be checked by hand);
          one test reads dimitar/scenarios/evros-2026/ (map.json, network.json) and skips itself when the
          folder is absent.
Run:      python3 -m unittest ivan/tests/test_sources_core.py     (from the repository root)

A layer is {piece id: [one reading per step]}; a reading is
{"water": True | False | None, "seen": bool, "depth_m": number | None, "cannot_judge": bool}
(see ivan/sources/__init__.py). Only the standard library is needed.
"""
import json
import math
import unittest
from pathlib import Path

from ivan.sources.combine import flood_rows
from ivan.sources.steps import piece_facts, piece_lines, piece_steps

ROOT = Path(__file__).resolve().parents[2]
EVROS = ROOT / "dimitar" / "scenarios" / "evros-2026"
LIMIT = 0.3
DEG_M = 6371008.8 * math.pi / 180  # metres per degree of latitude on the mean Earth sphere


def r(water, seen=False, depth=None, cannot_judge=False, **extra):
    """One reading, written short."""
    return dict({"water": water, "seen": seen, "depth_m": depth, "cannot_judge": cannot_judge}, **extra)


def even_steps(n, length=5.0):
    """n steps of the same length, at made-up positions (combine.py does not read the positions)."""
    return [(length, 0.0, 0.0)] * n


def one_row(steps, layers, bridges=(), **kw):
    rows, judged = flood_rows("d1", steps, layers, LIMIT, set(bridges), **kw)
    return rows, judged


class PieceSteps(unittest.TestCase):
    def test_a_piece_of_12_m_gives_three_equal_steps(self):
        # water.py, line 292-293: steps = max(1, ceil(length / 5)), each of length / steps; not 5, 5 and 2.
        line = [[0.0, 0.0], [0.0, 12.0 / DEG_M]]
        steps = piece_steps({"p": line})["p"]
        self.assertEqual(len(steps), 3)
        for length, _, _ in steps:
            self.assertAlmostEqual(length, 4.0, places=3)

    def test_the_middle_of_each_step_is_its_sample_point(self):
        line = [[0.0, 0.0], [0.0, 12.0 / DEG_M]]
        steps = piece_steps({"p": line})["p"]
        self.assertAlmostEqual(steps[0][2] * DEG_M, 2.0, places=3)
        self.assertAlmostEqual(steps[2][2] * DEG_M, 10.0, places=3)
        self.assertEqual(steps[1][1], 0.0)

    def test_a_very_short_piece_has_one_step(self):
        steps = piece_steps({"p": [[0.0, 0.0], [0.0, 1.0 / DEG_M]]})["p"]
        self.assertEqual(len(steps), 1)
        self.assertAlmostEqual(steps[0][0], 1.0, places=3)

    def test_the_steps_are_scaled_to_the_pieces_stated_length(self):
        # water.py, line 277: each length is scaled so that the whole line equals the piece's length_m.
        line = [[0.0, 0.0], [0.0, 12.0 / DEG_M]]
        steps = piece_steps({"p": line}, lengths_m={"p": 15.0})["p"]
        self.assertEqual(len(steps), 3)
        self.assertAlmostEqual(sum(s[0] for s in steps), 15.0, places=9)

    def test_a_bend_is_followed(self):
        # 10 m north, then 10 m east: 4 steps of 5 m; the third middle lies 2.5 m east of the corner.
        top = 10.0 / DEG_M
        line = [[0.0, 0.0], [0.0, top], [10.0 / DEG_M, top]]
        steps = piece_steps({"p": line})["p"]
        self.assertEqual(len(steps), 4)
        self.assertAlmostEqual(steps[2][1] * DEG_M, 2.5, places=3)
        self.assertAlmostEqual(steps[2][2], top, places=9)

    def test_a_line_of_two_equal_points_has_no_step(self):
        # map.json keeps a very short piece as two equal points: its length is unknown, so it gets no step.
        self.assertEqual(piece_steps({"p": [[1.0, 1.0], [1.0, 1.0]]}), {"p": []})


class FloodRows(unittest.TestCase):
    def test_half_the_steps_wet_gives_half_the_metres(self):
        rows, _ = one_row({"p": even_steps(4)},
                          {"a": {"p": [r(True), r(True), r(False), r(False)]}})
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["under_water_m"], 10.0)
        self.assertEqual(rows[0]["date"], "d1")
        self.assertEqual(rows[0]["section"], "p")

    def test_a_dry_piece_has_no_row(self):
        rows, _ = one_row({"p": even_steps(2)}, {"a": {"p": [r(False), r(False)]}})
        self.assertEqual(rows, [])

    def test_a_depth_exactly_at_the_limit_is_deep(self):
        rows, _ = one_row({"p": even_steps(2)},
                          {"a": {"p": [r(True, depth=0.3), r(True, depth=0.29)]}})
        self.assertEqual(rows[0]["deep_m"], 5.0)
        self.assertEqual(rows[0]["depth_known_m"], 10.0)

    def test_water_without_a_depth_is_under_water_and_not_depth_known(self):
        rows, _ = one_row({"p": even_steps(3)},
                          {"a": {"p": [r(True, depth=0.5), r(True), r(True)]}})
        self.assertEqual(rows[0]["under_water_m"], 15.0)
        self.assertEqual(rows[0]["depth_known_m"], 5.0)
        self.assertEqual(rows[0]["deep_m"], 5.0)

    def test_no_depth_at_any_wet_step_leaves_deep_unknown(self):
        rows, _ = one_row({"p": even_steps(2)}, {"a": {"p": [r(True), r(True)]}})
        self.assertIsNone(rows[0]["deep_m"])
        self.assertEqual(rows[0]["depth_known_m"], 0.0)

    def test_a_depth_on_a_dry_step_is_not_counted(self):
        # water.py, line 299: only samples inside the water count (the depth picture spills over the edge).
        rows, _ = one_row({"p": even_steps(2)}, {"a": {"p": [r(True), r(False, depth=1.0)]}})
        self.assertIsNone(rows[0]["deep_m"])

    def test_a_step_seen_by_one_layer_and_modelled_by_another_is_seen(self):
        steps = {"p": even_steps(4)}
        layers = {"model": {"p": [r(True, looked=True)] * 4},
                  "satellite": {"p": [r(True, seen=True), r(True, seen=True), r(True, seen=True),
                                      r(True, seen=True)]}}
        rows, _ = one_row(steps, layers)
        self.assertEqual(rows[0]["observed_water_m"], 20.0)
        self.assertEqual(rows[0]["evidence"], "observed")

    def test_a_step_no_layer_covers_is_unknown(self):
        rows, _ = one_row({"p": even_steps(3)},
                          {"a": {"p": [r(True, seen=True), r(None), r(None)]}})
        self.assertEqual(rows[0]["under_water_m"], 5.0)
        self.assertEqual(rows[0]["water_unknown_m"], 10.0)
        # The satellite did not look at the two unknown steps: the seen metres are unknown, not 0 and not 5.
        self.assertIsNone(rows[0]["observed_water_m"])

    def test_a_piece_wholly_unknown_has_no_row(self):
        rows, _ = one_row({"p": even_steps(2)}, {"a": {"p": [r(None), r(None)]}, "b": {}})
        self.assertEqual(rows, [])

    def test_a_layer_that_cannot_judge_is_counted_apart_and_removes_no_water(self):
        steps = {"p": even_steps(3)}
        layers = {"gfm": {"p": [r(None, cannot_judge=True), r(None, cannot_judge=True), r(False, seen=True)]},
                  "cems": {"p": [r(True, seen=True), r(False, seen=True), r(False, seen=True)]}}
        rows, judged = one_row(steps, layers)
        self.assertEqual(rows[0]["under_water_m"], 5.0)
        self.assertEqual(judged, {"p": {"gfm": 10.0}})
        self.assertEqual(rows[0]["cannot_judge_m"], {"gfm": 10.0})
        self.assertEqual(rows[0]["water_unknown_m"], 0.0)

    def test_cannot_judge_alone_leaves_the_step_unknown(self):
        rows, judged = one_row({"p": even_steps(2)},
                               {"gfm": {"p": [r(True, cannot_judge=True), r(True, seen=True)]}})
        self.assertEqual(rows[0]["under_water_m"], 5.0)
        self.assertEqual(rows[0]["water_unknown_m"], 5.0)
        self.assertEqual(judged, {"p": {"gfm": 5.0}})

    def test_a_wet_step_any_layer_shows_is_wet(self):
        rows, _ = one_row({"p": even_steps(2)},
                          {"a": {"p": [r(False), r(False)]}, "b": {"p": [r(True), r(False)]}})
        self.assertEqual(rows[0]["under_water_m"], 5.0)

    def test_disagreeing_depths_count_deep_when_either_says_so(self):
        # water.py, lines 303-316: deep when the picture or a class says at least the limit.
        steps = {"p": even_steps(2)}
        layers = {"picture": {"p": [r(True, depth=0.1), r(True, depth=0.1)]},
                  "classes": {"p": [r(None, depth=0.5, depth_at_least=True), r(None)]}}
        rows, _ = one_row(steps, layers)
        self.assertEqual(rows[0]["deep_m"], 5.0)
        self.assertEqual(rows[0]["depth_known_m"], 10.0)

    def test_a_lower_bound_below_the_limit_says_nothing(self):
        # water.py, line 201: a class that starts below the limit says nothing sure about the limit.
        rows, _ = one_row({"p": even_steps(1)},
                          {"a": {"p": [r(True, depth=0.0, depth_at_least=True)]}})
        self.assertIsNone(rows[0]["deep_m"])
        self.assertEqual(rows[0]["depth_known_m"], 0.0)

    def test_observed_is_none_when_any_step_was_not_looked_at(self):
        # water.py, line 284: not wholly inside the image outline -> unknown, even where the step is dry.
        steps = {"p": even_steps(2)}
        layers = {"cems": {"p": [r(True, seen=True), r(False, looked=False)]}}
        rows, _ = one_row(steps, layers)
        self.assertIsNone(rows[0]["observed_water_m"])
        self.assertEqual(rows[0]["evidence"], "modelled")

    def test_modelled_water_inside_the_image_counts_zero_seen_metres(self):
        steps = {"p": even_steps(2)}
        layers = {"cems": {"p": [r(True, looked=True), r(False, looked=True)]}}
        rows, _ = one_row(steps, layers)
        self.assertEqual(rows[0]["observed_water_m"], 0.0)
        self.assertEqual(rows[0]["evidence"], "modelled")

    def test_evidence_is_observed_from_20_seen_metres(self):
        seen4 = [r(True, seen=True)] * 4
        rows, _ = one_row({"p": even_steps(4), "q": even_steps(4, 4.9)}, {"a": {"p": seen4, "q": seen4}})
        self.assertEqual([x["evidence"] for x in rows], ["observed", "modelled"])

    def test_metres_are_rounded_to_a_tenth_and_capped(self):
        rows, _ = one_row({"p": [(3.33333, 0, 0)] * 3}, {"a": {"p": [r(True, depth=1.0)] * 3}})
        self.assertEqual(rows[0]["under_water_m"], 10.0)
        self.assertEqual(rows[0]["deep_m"], 10.0)

    def test_less_than_a_tenth_of_a_metre_gives_no_row(self):
        rows, _ = one_row({"p": [(0.04, 0, 0)]}, {"a": {"p": [r(True)]}})
        self.assertEqual(rows, [])

    def test_a_bridge_in_water_is_marked(self):
        rows, _ = one_row({"p": even_steps(1), "q": even_steps(1)},
                          {"a": {"p": [r(True)], "q": [r(True)]}}, bridges={"q"})
        self.assertEqual([x["bridge_over_water"] for x in rows], [False, True])

    def test_a_layer_with_the_wrong_number_of_readings_is_refused(self):
        with self.assertRaises(ValueError):
            one_row({"p": even_steps(3)}, {"a": {"p": [r(True)]}})


@unittest.skipUnless((EVROS / "map.json").exists() and (EVROS / "network.json").exists(),
                     "dimitar/scenarios/evros-2026 is not in this checkout")
class EvrosLines(unittest.TestCase):
    def test_every_piece_with_a_flood_row_has_a_line(self):
        lines = piece_lines(EVROS)
        flood = json.loads((EVROS / "flood.json").read_text(encoding="utf-8"))
        missing = {row["section"] for row in flood["rows"]} - set(lines)
        self.assertEqual(missing, set())

    def test_the_facts_give_lengths_and_bridges(self):
        lengths, bridges = piece_facts(EVROS)
        network = json.loads((EVROS / "network.json").read_text(encoding="utf-8"))
        self.assertEqual(len(lengths), len(network["pieces"]))
        self.assertEqual(bridges, {p["id"] for p in network["pieces"] if p["bridge"]})


if __name__ == "__main__":
    unittest.main()
