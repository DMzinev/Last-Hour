"""Tests of dimitar/data/river_rise.py: the what-if flood from a river rise.

Hand-made grids of a few cells where the answer is known by hand; no download and no scenario folder is
needed. They are unittest.TestCase classes so that they run on a machine without pytest:

    python3 -m unittest dimitar/tests/test_river_rise.py

and pytest collects them too. What they prove:
- the georeferencing is read from the file's own tags, and a PixelIsPoint tie point shifts the cells by half;
- a river cell's level is the lowest DEM value of its 3 x 3 cells;
- the height above the river uses the level of the nearest river cell;
- a cell 0.5 m above the river is 0.5 m deep at a rise of 1 m and dry at a rise of 0.4 m;
- only water joined to a wet river cell counts (8 neighbours), so a low cell behind a ridge stays dry;
- a road piece half in water gives half its metres; a depth of exactly 0.3 m counts as deep;
- the rows of a rise keep only pieces with at least 0.1 m under water.
"""

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))

import river_rise as rr  # noqa: E402

M_PER_DEG = 111320.0


def area_grid(dx_m=50.0):
    """A hand-made georeferencing near the equator: cells of about dx_m metres, the tie point at a cell corner.

    At latitude 0 one degree of longitude is 111,320 m x cos(~0), so a cell of dx_m / 111320 degrees is
    dx_m metres wide to well under a millimetre over these few cells.
    """
    d = dx_m / M_PER_DEG
    return {"lon0": 0.0, "lat0": 0.0, "dx": d, "dy": d, "pixel_is": "area"}


class GeoreferencingTest(unittest.TestCase):
    def test_reads_tie_point_scale_and_raster_type(self):
        tags = {
            33550: (1 / 3600, 1 / 3600, 0.0),
            33922: (0.0, 0.0, 0.0, 25.0, 43.0, 0.0),
            # GeoKey directory: header (1, 1, 0, 2 keys), then GTModelType = 2 and GTRasterType = 2 (PixelIsPoint)
            34735: (1, 1, 0, 2, 1024, 0, 1, 2, 1025, 0, 1, 2),
        }
        geo = rr.read_georeferencing(tags)
        self.assertEqual(geo["lon0"], 25.0)
        self.assertEqual(geo["lat0"], 43.0)
        self.assertAlmostEqual(geo["dx"], 1 / 3600)
        self.assertEqual(geo["raster_type"], 2)
        self.assertEqual(geo["pixel_is"], "point")

    def test_pixel_is_point_puts_the_tie_point_at_a_cell_centre(self):
        d = 1.0
        point = {"lon0": 0.0, "lat0": 0.0, "dx": d, "dy": d, "pixel_is": "point"}
        area = {**point, "pixel_is": "area"}
        self.assertEqual(rr.cell_of(point, 0.4, -0.4), (0, 0))
        self.assertEqual(rr.cell_of(point, 0.6, -0.6), (1, 1))
        self.assertEqual(rr.cell_of(area, 0.6, -0.6), (0, 0))
        self.assertEqual(rr.cell_centre(point, 0, 0), (0.0, 0.0))
        self.assertEqual(rr.cell_centre(area, 0, 0), (0.5, -0.5))


class MosaicTest(unittest.TestCase):
    def test_two_tiles_stack_north_over_south(self):
        d = 1.0
        north = ({"lon0": 0.0, "lat0": 2.0, "dx": d, "dy": d, "pixel_is": "point"}, np.full((2, 3), 7.0))
        south = ({"lon0": 0.0, "lat0": 0.0, "dx": d, "dy": d, "pixel_is": "point"}, np.full((2, 3), 3.0))
        geo, grid = rr.mosaic([south, north])
        self.assertEqual(geo["lat0"], 2.0)
        self.assertEqual(grid.shape, (4, 3))
        self.assertEqual(list(grid[:, 0]), [7.0, 7.0, 3.0, 3.0])

    def test_tiles_that_do_not_meet_are_refused(self):
        d = 1.0
        north = ({"lon0": 0.0, "lat0": 5.0, "dx": d, "dy": d, "pixel_is": "point"}, np.zeros((2, 3)))
        south = ({"lon0": 0.0, "lat0": 0.0, "dx": d, "dy": d, "pixel_is": "point"}, np.zeros((2, 3)))
        with self.assertRaises(ValueError):
            rr.mosaic([south, north])


class RiverLevelTest(unittest.TestCase):
    def test_level_is_lowest_of_the_3x3(self):
        dem = np.full((5, 5), 20.0)
        dem[2, 2] = 15.0      # the river cell itself (a bridge deck or a bank, say)
        dem[1, 1] = 12.0      # a lower neighbour: the river surface
        dem[0, 0] = 5.0       # outside the 3 x 3: must not count
        levels = rr.river_levels(dem, [(2, 2)])
        self.assertEqual(list(levels), [12.0])


class HeightAndDepthTest(unittest.TestCase):
    def test_half_metre_above_the_river(self):
        dem = np.array([[10.0, 10.5, 30.0]] * 3)
        geo = area_grid()
        cells = [(0, 0), (1, 0), (2, 0)]
        height = rr.height_above_river(dem, geo, cells, rr.river_levels(dem, cells))
        self.assertAlmostEqual(height[1, 1], 0.5)
        self.assertAlmostEqual(rr.depth_for_rise(height, 1.0)[1, 1], 0.5)
        self.assertEqual(rr.depth_for_rise(height, 0.4)[1, 1], 0.0)

    def test_nearest_river_cell_gives_the_level(self):
        # Two river cells with different levels; each land cell takes the level of the one nearer to it.
        dem = np.array([[5.0, 9.0, 9.0, 9.0, 9.0, 1.0]])
        geo = area_grid()
        cells = [(0, 0), (0, 5)]
        levels = np.array([5.0, 1.0])
        height = rr.height_above_river(dem, geo, cells, levels)
        self.assertAlmostEqual(height[0, 1], 4.0)   # nearer to the cell at level 5
        self.assertAlmostEqual(height[0, 4], 8.0)   # nearer to the cell at level 1


class ConnectedWaterTest(unittest.TestCase):
    def test_low_cell_behind_a_ridge_stays_dry(self):
        dem = np.array([[10.0, 10.5, 15.0, 10.2, 10.2]] * 3)
        geo = area_grid()
        cells = [(0, 0), (1, 0), (2, 0)]
        height = rr.height_above_river(dem, geo, cells, rr.river_levels(dem, cells))
        depth = rr.depth_for_rise(height, 1.0)
        self.assertGreater(depth[1, 3], 0.0)          # low enough to be wet on its own ...
        kept = rr.connected_water(depth, cells)
        self.assertTrue(kept[1, 1])
        self.assertFalse(kept[1, 3])                  # ... but behind the ridge, so it stays dry
        self.assertFalse(kept[1, 4])

    def test_diagonal_neighbours_join(self):
        depth = np.array([[1.0, 0.0], [0.0, 1.0]])
        kept = rr.connected_water(depth, [(0, 0)])
        self.assertTrue(kept[1, 1])


class RoadMetresTest(unittest.TestCase):
    def test_piece_half_in_water_gives_half_its_metres(self):
        geo = area_grid(50.0)
        depth = np.array([[0.5, 0.0]])
        lat = -geo["dy"] / 2                       # the middle of row 0
        line = [[0.0, lat], [2 * geo["dx"], lat]]   # 100 m, across both cells
        under, deep = rr.road_metres(line, depth, geo)
        self.assertAlmostEqual(under, 50.0, places=1)
        self.assertAlmostEqual(deep, 50.0, places=1)

    def test_depth_of_exactly_0_3_counts_as_deep(self):
        geo = area_grid(50.0)
        lat = -geo["dy"] / 2
        line = [[0.1 * geo["dx"], lat], [0.3 * geo["dx"], lat]]   # 10 m inside cell 0
        under, deep = rr.road_metres(line, np.array([[0.3]]), geo)
        self.assertAlmostEqual(under, 10.0, places=1)
        self.assertAlmostEqual(deep, 10.0, places=1)
        under, deep = rr.road_metres(line, np.array([[0.29]]), geo)
        self.assertAlmostEqual(deep, 0.0, places=1)

    def test_last_step_counts_with_its_own_length(self):
        geo = area_grid(50.0)
        lat = -geo["dy"] / 2
        line = [[0.0, lat], [0.25 * geo["dx"], lat]]   # 12.5 m: steps of 5, 5 and 2.5 m
        under, _ = rr.road_metres(line, np.array([[1.0]]), geo)
        self.assertAlmostEqual(under, 12.5, places=1)


class WaterOutlinesTest(unittest.TestCase):
    GEO = {"lon0": 0.0, "lat0": 0.0, "dx": 1.0, "dy": 1.0, "pixel_is": "area"}

    def test_an_area_without_a_hole_is_one_ring_along_the_cell_edges(self):
        mask = np.array([[True, False], [True, True]])   # an L of three cells
        rings = rr.water_outlines(mask, self.GEO)
        self.assertEqual(len(rings), 1)
        ring = rings[0]
        self.assertEqual(ring[0], ring[-1])
        self.assertEqual(len(ring), 7)                   # six corners, closed
        self.assertEqual(sorted(map(tuple, ring[:-1])),
                         sorted([(0, 0), (1, 0), (1, -1), (2, -1), (2, -2), (0, -2)]))

    def test_cells_that_touch_at_a_corner_are_one_ring(self):
        mask = np.array([[True, False], [False, True]])
        rings = rr.water_outlines(mask, self.GEO)
        self.assertEqual(len(rings), 1)
        self.assertEqual(len(rings[0]), 9)               # eight corners (the shared one twice), closed

    def test_an_area_with_a_hole_falls_back_to_rectangles(self):
        mask = np.ones((3, 3), dtype=bool)
        mask[1, 1] = False
        rings = rr.water_outlines(mask, self.GEO)
        self.assertEqual(len(rings), 4)                  # no ring may cover the dry cell in the middle


class RowsTest(unittest.TestCase):
    def test_rows_keep_pieces_with_at_least_0_1_m(self):
        geo = area_grid(50.0)
        lat = -geo["dy"] / 2
        lines = {
            "wet": [[0.0, lat], [0.2 * geo["dx"], lat]],                 # 10 m in water
            "dry": [[1.2 * geo["dx"], lat], [1.6 * geo["dx"], lat]],     # 20 m, all dry
        }
        rows = rr.rows_for_rise(lines, np.array([[0.5, 0.0]]), geo)
        self.assertEqual(rows, [{"section": "wet", "under_water_m": 10.0, "deep_m": 10.0}])


if __name__ == "__main__":
    unittest.main()
