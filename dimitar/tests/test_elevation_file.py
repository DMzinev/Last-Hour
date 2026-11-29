"""Tests of dimitar/data/elevation_file.py: the elevation.json of a scenario folder (requirement P4).

Hand-made grids of a few cells where the answer is known by hand; no tile and no scenario folder is needed.
They are unittest.TestCase classes so that they run on a machine without pytest:

    python3 -I -m unittest dimitar/tests/test_elevation_file.py

What they prove:
- the georeferencing is read from the file's own tags, and a PixelIsPoint tie point shifts the cells by half;
- two tiles one above the other join into one grid over the window, each value in its place;
- a river cell's level is the lowest elevation of its 3 x 3 cells;
- the height above the river uses the level of the NEAREST river cell;
- a low cell behind a ridge is reached only at the ridge's height;
- the reached-at rise is never below the cell's own height above the river;
- a cell that nothing reaches up to the maximum rise has no reached-at value (infinity, not a number);
- a road piece is walked in 5 m steps, the last shorter; a remainder that rounds to 0 joins the step before;
- a piece half below the rise lists exactly the steps of the reached half; a piece nothing reaches is left out;
- the wet cells of one row merge into rectangles, deep and shallow apart; equal rectangles of rows one
  under the other merge into one;
- a file made by the tool passes the engine's own check (ivan/engine/elevation.py, file_problems).
"""

import math
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))
sys.path.insert(0, str(ROOT))

import elevation_file as ef  # noqa: E402  (the path is set just above)
from ivan.engine import elevation as engine_elevation  # noqa: E402

# A grid at the equator with cells of 0.001 degrees: one cell is 111.32 m wide and high (method: 111,320 m
# per degree, times cos(0) = 1 for longitude), so lengths can be worked out by hand.
CELL = 0.001
EQUATOR = {"west": 0.0, "north": 0.003, "dlon": CELL, "dlat": CELL}


class Georeferencing(unittest.TestCase):
    def test_pixel_is_point_moves_the_corner_by_half_a_cell(self):
        # The Copernicus DEM tiles: scale 1/3600 degree, tie point (0, 0) -> (25.0, 43.0), GeoKey 1025 = 2.
        step = 1 / 3600
        tags = {33550: (step, step, 0.0), 33922: (0.0, 0.0, 0.0, 25.0, 43.0, 0.0),
                34735: (1, 1, 0, 2, 1024, 0, 1, 2, 1025, 0, 1, 2)}
        geo = ef.read_georeferencing(tags)
        self.assertAlmostEqual(geo["west"], 25.0 - step / 2)
        self.assertAlmostEqual(geo["north"], 43.0 + step / 2)
        self.assertEqual((geo["dlon"], geo["dlat"]), (step, step))

    def test_pixel_is_area_keeps_the_tie_point_as_the_corner(self):
        tags = {33550: (0.5, 0.5, 0.0), 33922: (0.0, 0.0, 0.0, 10.0, 20.0, 0.0),
                34735: (1, 1, 0, 1, 1025, 0, 1, 1)}
        geo = ef.read_georeferencing(tags)
        self.assertEqual((geo["west"], geo["north"]), (10.0, 20.0))

    def test_cell_of_and_centre_agree(self):
        row, col = ef.cell_of(EQUATOR, 0.0015, 0.0025)
        self.assertEqual((row, col), (0, 1))
        lon, lat = ef.cell_centre(EQUATOR, 2, 0)
        self.assertAlmostEqual(lon, 0.0005)
        self.assertAlmostEqual(lat, 0.0005)


class JoinTiles(unittest.TestCase):
    def test_two_tiles_one_above_the_other_join_in_place(self):
        upper = (np.array([[1, 2], [3, 4]], dtype=np.float32), {"west": 0.0, "north": 4.0, "dlon": 1.0, "dlat": 1.0})
        lower = (np.array([[5, 6], [7, 8]], dtype=np.float32), {"west": 0.0, "north": 2.0, "dlon": 1.0, "dlat": 1.0})
        # The window holds the lower row of the upper tile and the upper row of the lower tile, right column.
        dem, geo = ef.join_tiles([lower, upper], west=1.2, south=1.5, east=1.8, north=2.9)
        self.assertEqual(dem.tolist(), [[4.0], [6.0]])
        self.assertEqual((geo["west"], geo["north"]), (1.0, 3.0))

    def test_a_cell_no_tile_holds_stays_unknown(self):
        only = (np.array([[1.0]], dtype=np.float32), {"west": 0.0, "north": 1.0, "dlon": 1.0, "dlat": 1.0})
        dem, _ = ef.join_tiles([only], west=0.5, south=-0.5, east=0.5, north=0.5)
        self.assertEqual(dem[0, 0], 1.0)
        self.assertTrue(math.isnan(dem[1, 0]))


class RiverCells(unittest.TestCase):
    def test_a_river_line_marks_every_cell_it_crosses(self):
        line = [[0.0002, 0.0025], [0.0028, 0.0025]]   # across row 0, from col 0 to col 2
        cells = ef.river_cells(EQUATOR, (3, 3), [line])
        self.assertEqual(cells, [(0, 0), (0, 1), (0, 2)])

    def test_a_river_cells_level_is_the_lowest_of_its_3_by_3(self):
        dem = np.array([[9, 9, 9, 9],
                        [9, 5, 9, 9],
                        [9, 9, 7, 9],
                        [2, 9, 9, 9]], dtype=np.float32)
        # (1, 1) sees the 5 of itself; (2, 1) sees the 2 in the corner; (0, 3) at the edge sees only 9s.
        self.assertEqual(ef.river_levels(dem, [(1, 1), (2, 1), (0, 3)]), [5.0, 2.0, 9.0])

    def test_height_uses_the_level_of_the_nearest_river_cell(self):
        dem = np.array([[10, 12, 14, 16, 18]], dtype=np.float32)
        geo = {"west": 0.0, "north": 0.0005, "dlon": CELL, "dlat": CELL}
        cells = [(0, 0), (0, 4)]
        levels = [10.0, 18.0]
        height = ef.height_above_river(dem, geo, cells, levels)
        # cols 1 is nearer to col 0 (level 10); col 3 nearer to col 4 (level 18): 16 - 18 = -2, below the river.
        self.assertEqual(height.tolist(), [[0.0, 2.0, 4.0, -2.0, 0.0]])


class ReachedAt(unittest.TestCase):
    def test_a_low_cell_behind_a_ridge_is_reached_only_at_the_ridge(self):
        height = np.array([[0.0, 3.0, 0.5]])
        reached = ef.reached_at(height, [(0, 0)], max_rise=5.0)
        self.assertEqual(reached.tolist(), [[0.0, 3.0, 3.0]])

    def test_reached_at_is_never_below_the_cells_own_height(self):
        height = np.array([[0.0, 1.0, 2.5],
                           [0.0, 0.2, 4.0]])
        reached = ef.reached_at(height, [(0, 0), (1, 0)], max_rise=5.0)
        self.assertTrue(np.all(reached >= height))
        self.assertEqual(reached.tolist(), [[0.0, 1.0, 2.5], [0.0, 0.2, 4.0]])

    def test_eight_neighbours_join_across_a_corner(self):
        height = np.array([[0.0, 9.0], [9.0, 0.4]])
        reached = ef.reached_at(height, [(0, 0)], max_rise=5.0)
        self.assertEqual(reached[1, 1], 0.4)

    def test_nothing_above_the_maximum_and_no_unknown_cell_is_reached(self):
        height = np.array([[0.0, 6.0, 0.1, math.nan, 0.1]])
        reached = ef.reached_at(height, [(0, 0)], max_rise=5.0)
        self.assertEqual(reached[0, 0], 0.0)
        self.assertTrue(all(math.isinf(value) for value in reached[0, 1:]))


class RoadSteps(unittest.TestCase):
    def test_steps_of_5_m_and_a_shorter_last(self):
        line = [[0.0, 0.0], [12.0 / 111320, 0.0]]          # 12 m along the equator
        steps = ef.road_steps(line, 5.0)
        self.assertEqual([round(length, 6) for length, _, _ in steps], [5.0, 5.0, 2.0])
        self.assertAlmostEqual(steps[0][1] * 111320, 2.5)  # the middle of the first step
        self.assertAlmostEqual(steps[2][1] * 111320, 11.0)

    def test_steps_run_on_across_a_bend(self):
        line = [[0.0, 0.0], [3.0 / 111320, 0.0], [3.0 / 111320, 4.0 / 111320]]   # 3 m east, then 4 m north
        steps = ef.road_steps(line, 5.0)
        self.assertEqual([round(length, 6) for length, _, _ in steps], [5.0, 2.0])
        # The middle of the first step is 2.5 m in, on the first leg; of the second 6 m in, 3 m up the second leg.
        self.assertAlmostEqual(steps[0][1] * 111320, 2.5)
        self.assertAlmostEqual(steps[0][2] * 111320, 0.0)
        self.assertAlmostEqual(steps[1][1] * 111320, 3.0)
        self.assertAlmostEqual(steps[1][2] * 111320, 3.0)

    def test_a_remainder_that_rounds_to_0_joins_the_step_before(self):
        line = [[0.0, 0.0], [10.003 / 111320, 0.0]]
        steps = ef.road_steps(line, 5.0)
        self.assertEqual([round(length, 3) for length, _, _ in steps], [5.0, 5.003])


class PieceSteps(unittest.TestCase):
    def setUp(self):
        # One row of four cells: the two western cells are reached at 1 m, the two eastern ones not at all.
        self.geo = {"west": 0.0, "north": CELL, "dlon": CELL, "dlat": CELL}
        self.height = np.array([[0.4, 0.6, 0.2, 0.2]])
        self.reached = np.array([[0.4, 1.0, math.inf, math.inf]])

    def test_a_piece_half_below_the_rise_lists_the_steps_of_the_reached_half(self):
        line = [[0.0005, 0.0005], [0.0035, 0.0005]]        # centre of col 0 to centre of col 3: 333.96 m
        steps = ef.piece_steps(line, self.geo, self.height, self.reached, max_rise=5.0)
        # The edge between cols 1 and 2 lies 166.98 m in; the steps whose middle lies before it are
        # 0..32 (the middle of step 32 is at 162.5 m, of step 33 at 167.5 m): 33 steps of 5 m.
        self.assertEqual(len(steps), 33)
        self.assertEqual(sum(step[0] for step in steps), 165.0)
        # Col 0 holds the middles up to 55.66 m in (steps 0..10), col 1 the rest.
        self.assertEqual(steps[10], [5.0, 0.4, 0.4])
        self.assertEqual(steps[11], [5.0, 0.6, 1.0])

    def test_a_piece_nothing_reaches_up_to_the_maximum_is_left_out(self):
        lines = {"east": [[0.0025, 0.0005], [0.0035, 0.0005]], "west": [[0.0002, 0.0005], [0.0004, 0.0005]]}
        pieces = ef.elevation_pieces(lines, self.geo, self.height, self.reached, max_rise=5.0)
        self.assertEqual(list(pieces), ["west"])

    def test_a_step_reached_above_the_maximum_is_not_listed(self):
        reached = np.array([[0.4, 5.01, math.inf, math.inf]])
        line = [[0.0005, 0.0005], [0.0015, 0.0005]]
        steps = ef.piece_steps(line, self.geo, self.height, reached, max_rise=5.0)
        self.assertTrue(steps)
        self.assertTrue(all(step[2] == 0.4 for step in steps))


class WaterRings(unittest.TestCase):
    def test_wet_cells_of_a_row_merge_into_rectangles_deep_and_shallow_apart(self):
        height = np.array([[0.0, 0.1, 0.8, 0.0]])
        reached = np.array([[0.0, 0.1, 0.8, math.inf]])
        geo = {"west": 0.0, "north": 1.0, "dlon": 1.0, "dlat": 1.0}
        water = ef.water_rings(height, reached, geo, rise=1.0, deep_from=0.3, decimals=5)
        # Depths 1.0 and 0.9 are deep (one rectangle of two cells), 0.2 is shallow, the last cell is dry.
        self.assertEqual(water["deep"], [[[0.0, 1.0], [2.0, 1.0], [2.0, 0.0], [0.0, 0.0], [0.0, 1.0]]])
        self.assertEqual(water["shallow"], [[[2.0, 1.0], [3.0, 1.0], [3.0, 0.0], [2.0, 0.0], [2.0, 1.0]]])

    def test_equal_runs_of_rows_one_under_the_other_merge(self):
        height = np.zeros((3, 2))
        reached = np.zeros((3, 2))
        geo = {"west": 0.0, "north": 3.0, "dlon": 1.0, "dlat": 1.0}
        water = ef.water_rings(height, reached, geo, rise=1.0, deep_from=0.3, decimals=5)
        self.assertEqual(water["deep"], [[[0.0, 3.0], [2.0, 3.0], [2.0, 0.0], [0.0, 0.0], [0.0, 3.0]]])
        self.assertEqual(water["shallow"], [])

    def test_a_step_reached_at_exactly_the_rise_is_dry(self):
        height = np.array([[0.5]])
        reached = np.array([[1.0]])
        geo = {"west": 0.0, "north": 1.0, "dlon": 1.0, "dlat": 1.0}
        water = ef.water_rings(height, reached, geo, rise=1.0, deep_from=0.3, decimals=5)
        self.assertEqual(water, {"deep": [], "shallow": []})


class EngineAcceptsTheFile(unittest.TestCase):
    def test_a_file_made_by_the_tool_passes_file_problems(self):
        geo = {"west": 0.0, "north": CELL, "dlon": CELL, "dlat": CELL}
        height = np.array([[0.4, 0.6, 0.2, 0.2]])
        reached = np.array([[0.4, 1.0, math.inf, math.inf]])
        lines = {"a": [[0.0005, 0.0005], [0.0035, 0.0005]]}
        pieces = ef.elevation_pieces(lines, geo, height, reached, max_rise=5.0)
        document = ef.elevation_document(pieces, source="test tiles", what="test heights", max_rise=5.0)
        self.assertEqual(engine_elevation.file_problems(document, {"a"}), [])
        self.assertEqual(document["label"], "Modelled")
        self.assertEqual((document["step_m"], document["max_rise_m"]), (5, 5))


if __name__ == "__main__":
    unittest.main()
