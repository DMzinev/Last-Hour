"""Tests of the repair cost of flooded roads (requirement C13, the block road_repair of agreement B).

Data in:  small networks and flood rows typed here, the worked example (contracts/worked-example/, Assumed), and
          the tables of van Ginkel et al. (2021), doi 10.5194/nhess-21-1011-2021: Table 1 and Table 2 of the
          article, Tables S3, S11 and S13 of its supplement.
Run:      python3 -m unittest ivan/tests/test_engine_repair.py     (from the repository root)

Every figure is a ceiling per km of OpenStreetMap line, from the tabulated points alone (the data holds depth
classes, not depths): shallow metres at most the share at 50 cm, deep metres and metres of unknown depth at most
the share at 600 cm. Worked out by hand from Table S11 (maximum cost; midpoint = (min + max) / 2) and Table S13.
For a river flood the article puts the damage between its low-flow and high-flow curves (paper.txt lines 314-320),
so eur_at_most is the high-flow figure and eur_at_most_low_flow the low-flow one:
  other      max 300,000      low flow C5:  0.015 x 300,000 = 4,500   0.05 x 300,000 = 15,000
                              high flow C6: 0.12 x 300,000 = 36,000   0.35 x 300,000 = 105,000
  tertiary   max 600,000      low 9,000 and 30,000; high 72,000 and 210,000
  secondary  max 1,500,000    low 22,500 and 75,000; high 180,000 and 525,000
  primary    max 3,000,000    low 45,000 and 150,000; high 360,000 and 1,050,000
  trunk      max 3,750,000, midpoint 2,500,000: the larger of C1/C2 x max and C3/C4 x midpoint
             low shallow max(0.01 x 3.75 M, 0.002 x 2.5 M) = 37,500    deep max(0.20 x 3.75 M, 0.04 x 2.5 M) = 750,000
             high shallow max(0.02 x 3.75 M, 0.015 x 2.5 M) = 75,000   deep max(0.22 x 3.75 M, 0.35 x 2.5 M) = 875,000
"""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ivan.engine import repair
from ivan.engine.repair import road_repair
from ivan.engine.run import CONTRACT_VERSION, run
from ivan.tests import test_engine_run as engine_run

CONTRACTS = Path(__file__).resolve().parents[2] / "contracts"
DATE = "day-0"


def network(*pieces):
    """A network of the given (section, road_type, bridge) pieces; length and ends do not matter here."""
    return {"label": "Observed", "pieces": [
        {"id": f"p{n}", "from": "A", "to": "B", "length_m": 1000, "speed_kmh": 50, "section": section,
         "road_type": road_type, "bridge": bridge}
        for n, (section, road_type, bridge) in enumerate(pieces)
    ]}


def flood(*rows):
    return {"depth_limit_m": 0.3, "label": "Modelled", "source": "typed here", "rows": [
        {"date": DATE, "evidence": "observed", "bridge_over_water": False, **row} for row in rows
    ]}


def block(pieces, rows, dates=(DATE,)):
    return road_repair(network(*pieces), flood(*rows), list(dates), "Modelled")


def only_row(result):
    rows = result[0]["rows"]
    assert len(rows) == 1, rows
    return rows[0]


class OneSectionByHand(unittest.TestCase):
    """Requirement C13, check: one section of each kind recomputed by hand."""

    def assert_euros(self, row, low_flow, high_flow):
        self.assertAlmostEqual(row["eur_at_most"], high_flow, places=6)
        self.assertAlmostEqual(row["eur_at_most_low_flow"], low_flow, places=6)

    def test_an_other_road_with_shallow_and_deep_metres(self):
        """residential is "other" (Table S3). 100 m in water, depth known for all, 40 m deep: 60 shallow, 40 deep.
        low flow:  0.060 km x 4,500 + 0.040 km x 15,000 = 270 + 600 = 870
        high flow: 0.060 km x 36,000 + 0.040 km x 105,000 = 2,160 + 4,200 = 6,360"""
        row = only_row(block([("S1", "residential", False)],
                             [{"section": "S1", "under_water_m": 100, "deep_m": 40, "depth_known_m": 100}]))
        self.assertEqual(row["road_type"], "other")
        self.assertEqual(row["sections"], 1)
        self.assertEqual(row["flooded_m"], {"shallow": 60, "deep": 40, "depth_unknown": 0})
        self.assertEqual(row["construction_cost_eur_per_km"], {"low": 100_000, "high": 300_000})
        self.assertEqual(row["damage_at_most_eur_per_km"], {"low_flow": {"shallow": 4_500, "deep_or_unknown": 15_000},
                                                            "high_flow": {"shallow": 36_000,
                                                                          "deep_or_unknown": 105_000}})
        self.assertEqual(row["curves"], ["C5", "C6"])
        self.assert_euros(row, 870, 6_360)

    def test_a_secondary_road_with_metres_of_unknown_depth(self):
        """250 m in water, depth known for 150, 50 deep: 100 shallow, 50 deep, 100 of unknown depth.
        low flow:  0.100 x 22,500 + (0.050 + 0.100) x 75,000 = 2,250 + 11,250 = 13,500
        high flow: 0.100 x 180,000 + 0.150 x 525,000 = 18,000 + 78,750 = 96,750"""
        row = only_row(block([("S1", "secondary", False)],
                             [{"section": "S1", "under_water_m": 250, "deep_m": 50, "depth_known_m": 150}]))
        self.assertEqual(row["flooded_m"], {"shallow": 100, "deep": 50, "depth_unknown": 100})
        self.assert_euros(row, 13_500, 96_750)

    def test_a_trunk_road_takes_the_larger_of_the_two_designs(self):
        """300 m in water, depth known, 100 deep: 200 shallow, 100 deep. In deep water at high flow the simple
        design (C4 x midpoint, 875,000) is above the one with accessories (C2 x max, 825,000), so it sets the ceiling.
        low flow:  0.200 x 37,500 + 0.100 x 750,000 = 7,500 + 75,000 = 82,500
        high flow: 0.200 x 75,000 + 0.100 x 875,000 = 15,000 + 87,500 = 102,500"""
        row = only_row(block([("S1", "trunk", False)],
                             [{"section": "S1", "under_water_m": 300, "deep_m": 100, "depth_known_m": 300}]))
        self.assertEqual(row["road_type"], "trunk")
        self.assertEqual(row["construction_cost_eur_per_km"], {"low": 1_250_000, "high": 3_750_000})
        self.assertEqual(row["damage_at_most_eur_per_km"],
                         {"low_flow": {"shallow": 37_500, "deep_or_unknown": 750_000},
                          "high_flow": {"shallow": 75_000, "deep_or_unknown": 875_000}})
        self.assertEqual(row["curves"], ["C1", "C2", "C3", "C4"])
        self.assert_euros(row, 82_500, 102_500)

    def test_a_link_road_counts_as_its_class(self):
        """trunk_link is trunk (Table S3): 1,000 m of unknown depth x 750,000 and 875,000 per km."""
        row = only_row(block([("S1", "trunk_link", False)], [{"section": "S1", "under_water_m": 1000, "deep_m": None}]))
        self.assertEqual(row["road_type"], "trunk")
        self.assert_euros(row, 750_000, 875_000)

    def test_no_depth_and_no_depth_known_field_is_all_unknown(self):
        """tertiary, 500 m in water, deep_m None, no depth_known_m: all 500 m of unknown depth.
        low flow: 0.500 x 30,000 = 15,000; high flow: 0.500 x 210,000 = 105,000"""
        row = only_row(block([("S1", "tertiary", False)], [{"section": "S1", "under_water_m": 500, "deep_m": None}]))
        self.assertEqual(row["flooded_m"], {"shallow": 0, "deep": 0, "depth_unknown": 500})
        self.assert_euros(row, 15_000, 105_000)

    def test_a_depth_without_the_depth_known_field_leaves_nothing_unknown(self):
        """primary, 400 m in water, 100 deep, no depth_known_m (the worked example's form): 300 shallow, 100 deep.
        low flow:  0.300 x 45,000 + 0.100 x 150,000 = 13,500 + 15,000 = 28,500
        high flow: 0.300 x 360,000 + 0.100 x 1,050,000 = 108,000 + 105,000 = 213,000"""
        row = only_row(block([("S1", "primary", False)], [{"section": "S1", "under_water_m": 400, "deep_m": 100}]))
        self.assertEqual(row["flooded_m"], {"shallow": 300, "deep": 100, "depth_unknown": 0})
        self.assert_euros(row, 28_500, 213_000)

    def test_rows_are_summed_per_road_type_in_the_order_of_the_paper(self):
        """Two other roads (6,360 + 105,000 x 0.1 = 16,860 at high flow; 870 + 1,500 = 2,370 at low flow) and one
        secondary (96,750 and 13,500); the totals add the types."""
        result = block([("S1", "residential", False), ("S2", "unclassified", False), ("S3", "secondary", False)],
                       [{"section": "S3", "under_water_m": 250, "deep_m": 50, "depth_known_m": 150},
                        {"section": "S1", "under_water_m": 100, "deep_m": 40, "depth_known_m": 100},
                        {"section": "S2", "under_water_m": 100, "deep_m": 100, "depth_known_m": 100}])
        assert result is not None, "a folder with flood rows must give a block"
        rows = result[0]["rows"]
        self.assertEqual([row["road_type"] for row in rows], ["secondary", "other"])
        self.assertEqual(rows[1]["sections"], 2)
        self.assertEqual(rows[1]["flooded_m"], {"shallow": 60, "deep": 140, "depth_unknown": 0})
        self.assertAlmostEqual(rows[1]["eur_at_most"], 6_360 + 10_500, places=6)
        self.assertAlmostEqual(rows[1]["eur_at_most_low_flow"], 870 + 1_500, places=6)
        self.assertAlmostEqual(result[0]["total_eur_at_most"], 96_750 + 6_360 + 10_500, places=6)
        self.assertAlmostEqual(result[0]["total_eur_at_most_low_flow"], 13_500 + 2_370, places=6)


class LeftOut(unittest.TestCase):
    """Rows the paper does not price, or whose metres cannot be told apart, are left out and counted."""

    def test_a_bridge_a_mixed_section_a_track_and_an_unknown_type_are_left_out_and_counted(self):
        result = block([("B", "secondary", True), ("M", "secondary", False), ("M", "secondary", True),
                        ("T", "track", False), ("U", "no_such_value", False), ("K", "secondary", False),
                        ("K", "tertiary", False), ("R", "residential", False)],
                       [{"section": "B", "under_water_m": 30, "deep_m": 30, "bridge_over_water": True},
                        {"section": "M", "under_water_m": 120, "deep_m": 120, "bridge_over_water": True},
                        {"section": "T", "under_water_m": 50, "deep_m": 0},
                        {"section": "U", "under_water_m": 25, "deep_m": None},
                        {"section": "K", "under_water_m": 10, "deep_m": 10},
                        {"section": "R", "under_water_m": 100, "deep_m": 40, "depth_known_m": 100}])
        assert result is not None, "a folder with flood rows must give a block"
        entry = result[0]
        self.assertEqual(entry["left_out"], {"bridge_sections": 2, "bridge_m": 150, "no_damage_type_sections": 2,
                                             "no_damage_type_m": 75, "mixed_type_sections": 1})
        self.assertEqual([row["road_type"] for row in entry["rows"]], ["other"])
        self.assertAlmostEqual(entry["total_eur_at_most"], 6_360, places=6)

    def test_a_negative_depth_class_stops_the_run(self):
        """deep_m above under_water_m, and depth_known_m above under_water_m, are data errors."""
        for row in ({"section": "S1", "under_water_m": 10, "deep_m": 20},
                    {"section": "S1", "under_water_m": 10, "deep_m": 0, "depth_known_m": 12},
                    {"section": "S1", "under_water_m": 10, "deep_m": 8, "depth_known_m": 5}):
            with self.subTest(row=row):
                with self.assertRaisesRegex(ValueError, "S1.*day-0|day-0.*S1"):
                    block([("S1", "residential", False)], [row])

    def test_a_folder_without_flood_rows_gives_none(self):
        self.assertIsNone(block([("S1", "residential", False)], []))

    def test_a_date_without_rows_has_an_empty_entry(self):
        result = block([("S1", "residential", False)],
                       [{"section": "S1", "under_water_m": 100, "deep_m": 40, "depth_known_m": 100}],
                       dates=("day-0", "day-1"))
        assert result is not None, "a folder with flood rows must give a block"
        self.assertEqual([entry["date"] for entry in result], ["day-0", "day-1"])
        self.assertEqual(result[1]["rows"], [])
        self.assertEqual(result[1]["total_eur_at_most"], 0)
        self.assertEqual(result[1]["total_eur_at_most_low_flow"], 0)


class AgainstTheArticle(unittest.TestCase):
    """The constants must give Table 1 of the article (millions of euros per km; a 2x2 road is two OSM lines)."""

    # Table 1, p. 1016: (type, OSM lines, construction cost range, then per design the max damage ranges as printed:
    # low flow, high flow). Accessories ("ac") use 50 %-100 % of the range, simple roads ("si") 0 %-50 % (note c).
    TABLE_1 = [
        ("motorway", 2, ("3.5", "35"), {"ac": (("3.9", "7.0"), ("4.2", "7.7")),
                                        "si": (("0.1", "0.8"), ("1.2", "6.7"))}),
        ("trunk", 2, ("2.5", "7.5"), {"ac": (("1.0", "1.5"), ("1.1", "1.7")),
                                      "si": (("0.10", "0.20"), ("0.88", "1.75"))}),
        ("primary", 1, ("1.0", "3.0"), {"all": (("0.050", "0.150"), ("0.350", "1.050"))}),
        ("secondary", 1, ("0.50", "1.5"), {"all": (("0.025", "0.075"), ("0.175", "0.525"))}),
        ("tertiary", 1, ("0.20", "0.60"), {"all": (("0.010", "0.030"), ("0.070", "0.210"))}),
        ("other", 1, ("0.10", "0.30"), {"all": (("0.005", "0.015"), ("0.035", "0.105"))}),
    ]

    def assert_as_printed(self, value_eur, printed):
        """value_eur rounds to the printed millions: within half a unit of the last printed digit."""
        decimals = len(printed.split(".")[1]) if "." in printed else 0
        self.assertLessEqual(abs(value_eur / 1e6 - float(printed)), 0.5 * 10 ** -decimals + 1e-9,
                             f"{value_eur / 1e6} against {printed}")

    def test_table_1_of_the_article(self):
        for road_type, lines, cost_range, designs in self.TABLE_1:
            low, high = repair.CONSTRUCTION_COST_EUR_PER_KM[road_type]
            self.assert_as_printed(lines * low, cost_range[0])
            self.assert_as_printed(lines * high, cost_range[1])
            middle = (low + high) / 2
            self.assertEqual(len(repair.ROAD_DESIGNS[road_type]), len(designs))
            for (slow, fast, cost_from, cost_to), key in zip(repair.ROAD_DESIGNS[road_type], designs):
                with self.subTest(road_type=road_type, design=key):
                    # The range of the design: from cost_from to cost_to of the way from the minimum to the maximum.
                    bottom, top = low + cost_from * (high - low), low + cost_to * (high - low)
                    if key == "ac":
                        self.assertEqual((bottom, top), (middle, high))
                    if key == "si":
                        self.assertEqual((bottom, top), (low, middle))
                    for curve, printed in ((slow, designs[key][0]), (fast, designs[key][1])):
                        last_share = repair.CURVES[curve][-1][1]
                        self.assert_as_printed(lines * last_share * bottom, printed[0])
                        self.assert_as_printed(lines * last_share * top, printed[1])

    def test_the_brief_s_trunk_figure(self):
        """Trunk, fast water, without accessories: 0.35 x 2.5 to 5.0 million = 0.875 to 1.75 million per km, 2x2."""
        low, high = repair.CONSTRUCTION_COST_EUR_PER_KM["trunk"]
        share = repair.CURVES["C4"][-1][1]
        self.assertAlmostEqual(2 * share * low, 875_000, places=6)
        self.assertAlmostEqual(2 * share * (low + high) / 2, 1_750_000, places=6)

    def test_the_headline_is_not_below_the_article_s_own_river_flood_figures(self):
        """For river floods the article spans its low-flow and high-flow curves (paper.txt lines 314-320) and its
        deterministic figure is their average (line 393) at the 75th percentile of the cost range for roads with
        accessories, the 25th for simple ones (lines 377-381) and 50 % for the others (line 383). eur_at_most per km
        must not fall below that figure, nor below the high-flow curve at the top of any design's range, at any
        tabulated depth: shallow metres (below 0.3 m) against depths up to 50 cm, the others against all depths.
        The verifier's case: other, 100 cm, (0.025 + 0.20) / 2 x 200,000 = 22,500 <= 105,000 per km."""
        deterministic_position = {(0.5, 1.0): 0.75, (0.0, 0.5): 0.25, (0.0, 1.0): 0.5}
        for road_type in repair.PRICED:
            low, high = repair.CONSTRUCTION_COST_EUR_PER_KM[road_type]
            osm_value = "residential" if road_type == "other" else road_type   # "other" is no OSM value (Table S3)
            headline = only_row(block([("S1", osm_value, False)],
                                      [{"section": "S1", "under_water_m": 2000, "deep_m": 1000,
                                        "depth_known_m": 1000}]))["damage_at_most_eur_per_km"]["high_flow"]
            for low_curve, high_curve, cost_from, cost_to in repair.ROAD_DESIGNS[road_type]:
                middle = low + deterministic_position[(cost_from, cost_to)] * (high - low)
                top = low + cost_to * (high - low)
                for (depth, low_share), (_, high_share) in zip(repair.CURVES[low_curve], repair.CURVES[high_curve]):
                    with self.subTest(road_type=road_type, curves=(low_curve, high_curve), depth_cm=depth):
                        figures = ((low_share + high_share) / 2 * middle, high_share * top)
                        self.assertLessEqual(max(figures), headline["deep_or_unknown"] + 1e-6)
                        if depth <= 50:
                            self.assertLessEqual(max(figures), headline["shallow"] + 1e-6)

    def test_no_curve_falls_with_depth(self):
        """The ceilings rely on it: a share at a tabulated depth bounds every shallower depth."""
        for name, points in repair.CURVES.items():
            with self.subTest(curve=name):
                self.assertEqual(points[0], (0, 0))
                self.assertEqual(list(points), sorted(points))
                self.assertEqual([share for _, share in points], sorted(share for _, share in points))


class WorkedExample(unittest.TestCase):
    """The block on the worked example: X1 (secondary, 200 m in water, 150 deep, no depth_known_m) is costed;
    X2 holds a bridge, so its 120 m are left out whole.
    X1: 50 shallow, 150 deep. high flow: 0.050 x 180,000 + 0.150 x 525,000 = 9,000 + 78,750 = 87,750
                              low flow:  0.050 x 22,500 + 0.150 x 75,000 = 1,125 + 11,250 = 12,375"""

    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.folder = engine_run.folder_in_todays_form(Path(temporary.name))
        cls.settings = engine_run.read(CONTRACTS / "worked-example.settings.json")
        cls.result = run(cls.folder, cls.settings)

    def test_the_block_has_the_one_date_and_the_road_that_is_not_a_bridge(self):
        entries = self.result["road_repair"]
        self.assertEqual([entry["date"] for entry in entries], ["day-0"])
        entry = entries[0]
        self.assertEqual(len(entry["rows"]), 1)
        row = entry["rows"][0]
        self.assertEqual((row["road_type"], row["sections"]), ("secondary", 1))
        self.assertEqual(row["flooded_m"], {"shallow": 50, "deep": 150, "depth_unknown": 0})
        self.assertEqual(row["eur_at_most"], 87_750)
        self.assertEqual(row["eur_at_most_low_flow"], 12_375)
        self.assertEqual(entry["total_eur_at_most"], 87_750)
        self.assertEqual(entry["total_eur_at_most_low_flow"], 12_375)
        self.assertEqual(entry["left_out"], {"bridge_sections": 1, "bridge_m": 120, "no_damage_type_sections": 0,
                                             "no_damage_type_m": 0, "mixed_type_sections": 0})
        self.assertIs(entry["at_most"], True)
        self.assertEqual(entry["label"], "Assumed")   # flood.json of the example is Assumed, weaker than Modelled
        self.assertIn("10.5194/nhess-21-1011-2021", entry["source"])
        self.assertTrue(entry["notes"])

    def test_the_version_and_the_place_of_the_key(self):
        self.assertEqual(self.result["contract_version"], 6)
        self.assertEqual(CONTRACT_VERSION, 6)
        self.assertEqual(list(self.result)[-1], "road_repair")

    def test_the_kept_example_changes_only_by_this_block_and_the_version(self):
        """Without the block the run gives the kept example in every other key: nothing else depends on it."""
        kept = engine_run.read(CONTRACTS / "worked-example.results.json")
        with mock.patch("ivan.engine.run.road_repair", return_value=None):
            without = run(self.folder, self.settings)
        self.assertEqual(list(without), list(kept))
        for key in kept:
            if key not in ("road_repair", "contract_version"):
                self.assertEqual(without[key], kept[key], key)
        self.assertEqual(kept["road_repair"], self.result["road_repair"])
        self.assertEqual(kept["contract_version"], 6)


if __name__ == "__main__":
    unittest.main()
