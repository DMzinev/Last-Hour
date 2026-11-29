"""Tests of the Global Flood Monitoring (GFM) reader, ivan/sources/gfm.py.

Data in:  tiny rasters written by these tests to a temporary folder, in the projection of the real GFM tiles
          (EPSG:27704, Equi7Grid Europe, 20 m cells, uint8, nodata 255). Their values are made up for the tests,
          so that each reading can be checked by hand; the value meanings are those of the GFM Product User
          Manual (cited in the header of gfm.py).
Run:      .venv/bin/python -m unittest ivan/tests/test_sources_gfm.py     (from the repository root)

The reader needs numpy, rasterio and pyproj. Without them every test here skips itself, so that the suite
still runs with the standard library alone.
"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

LIBS = all(importlib.util.find_spec(m) is not None for m in ("numpy", "rasterio", "pyproj"))
SKIP = "the GFM reader needs numpy, rasterio and pyproj (install them in .venv)"

CELL_M = 20.0
EQUI7_EU = "EPSG:27704"   # the CRS the real GFM files state (WGS 84 / Equi7 Europe)
LON, LAT = 26.5, 41.6     # a point near Orestiada; only a place to anchor the tiny rasters


@unittest.skipUnless(LIBS, SKIP)
class GfmReaderTest(unittest.TestCase):
    """Each test writes a 4 x 4 cell scene whose top-left corner lies just west and north of (LON, LAT)."""

    def setUp(self):
        import numpy as np
        from pyproj import Transformer
        self.np = np
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.to_xy = Transformer.from_crs("EPSG:4326", EQUI7_EU, always_xy=True)
        self.to_lonlat = Transformer.from_crs(EQUI7_EU, "EPSG:4326", always_xy=True)
        x, y = self.to_xy.transform(LON, LAT)
        # The scene's corner, on whole 20 m cells, a little west and north of the anchor point.
        self.x0 = (x // CELL_M) * CELL_M - CELL_M
        self.y0 = (y // CELL_M) * CELL_M + 2 * CELL_M

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, values, x0=None):
        """A one-band uint8 GeoTIFF with nodata 255, cells of 20 m; values = rows of cell values."""
        import rasterio
        from rasterio.transform import from_origin
        a = self.np.array(values, dtype="uint8")
        path = self.dir / name
        with rasterio.open(path, "w", driver="GTiff", width=a.shape[1], height=a.shape[0], count=1,
                           dtype="uint8", nodata=255, crs=EQUI7_EU,
                           transform=from_origin(self.x0 if x0 is None else x0, self.y0, CELL_M, CELL_M)) as ds:
            ds.write(a, 1)
        return path

    def step_at(self, row, col, x0=None):
        """A step (length 5 m) at the middle of a cell of the scene, as (length_m, longitude, latitude)."""
        x = (self.x0 if x0 is None else x0) + (col + 0.5) * CELL_M
        y = self.y0 - (row + 0.5) * CELL_M
        lon, lat = self.to_lonlat.transform(x, y)
        return (5.0, lon, lat)

    def read(self, flood, exclusion, steps):
        from ivan.sources.gfm import read
        return read(flood, exclusion, steps)

    def test_a_flagged_cell_is_seen_water(self):
        f = self.write("f.tif", [[0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]])
        e = self.write("e.tif", [[0] * 4] * 4)
        layer = self.read([f], [e], {"p": [self.step_at(1, 1)]})
        self.assertEqual(layer["p"][0]["water"], True)
        self.assertEqual(layer["p"][0]["seen"], True)
        self.assertIsNone(layer["p"][0]["depth_m"])
        self.assertEqual(layer["p"][0]["cannot_judge"], False)

    def test_a_judged_cell_without_flood_is_dry(self):
        f = self.write("f.tif", [[0] * 4] * 4)
        e = self.write("e.tif", [[0] * 4] * 4)
        reading = self.read([f], [e], {"p": [self.step_at(2, 2)]})["p"][0]
        self.assertEqual(reading["water"], False)
        self.assertEqual(reading["cannot_judge"], False)
        self.assertEqual(reading["looked"], True)

    def test_an_excluded_cell_is_cannot_judge_and_never_dry(self):
        # The manual: an excluded cell carries 0 (no flood) in the flood layer.
        f = self.write("f.tif", [[0] * 4] * 4)
        e = self.write("e.tif", [[0, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]])
        reading = self.read([f], [e], {"p": [self.step_at(1, 2)]})["p"][0]
        self.assertEqual(reading["cannot_judge"], True)
        self.assertIsNone(reading["water"])
        self.assertIsNone(reading["depth_m"])

    def test_a_nodata_cell_is_unknown_as_not_covered(self):
        # The manual: 255 in the flood layer is "no data (i.e. for locations not covered by the Sentinel-1
        # satellite)"; the exclusion layer carries the same no-data. So: unknown, not a mask verdict.
        f = self.write("f.tif", [[255, 0, 0, 0], [0] * 4, [0] * 4, [0] * 4])
        e = self.write("e.tif", [[255, 0, 0, 0], [0] * 4, [0] * 4, [0] * 4])
        reading = self.read([f], [e], {"p": [self.step_at(0, 0)]})["p"][0]
        self.assertIsNone(reading["water"])
        self.assertEqual(reading["cannot_judge"], False)
        self.assertEqual(reading["looked"], False)

    def test_no_flood_without_an_exclusion_verdict_is_unknown_not_dry(self):
        # A slice whose exclusion file is not given: a 0 may be an excluded cell, so it is not dry.
        f = self.write("f.tif", [[0] * 4] * 4)
        reading = self.read([f], [], {"p": [self.step_at(3, 3)]})["p"][0]
        self.assertIsNone(reading["water"])

    def test_flood_without_an_exclusion_file_is_still_seen_water(self):
        # The manual: a flood cell under the exclusion mask is set to 0, so a 1 is never an excluded cell.
        f = self.write("f.tif", [[1] * 4] * 4)
        reading = self.read([f], [], {"p": [self.step_at(0, 3)]})["p"][0]
        self.assertEqual(reading["water"], True)
        self.assertEqual(reading["seen"], True)

    def test_a_step_outside_every_scene_is_unknown(self):
        f = self.write("f.tif", [[1] * 4] * 4)
        e = self.write("e.tif", [[0] * 4] * 4)
        far = self.step_at(0, 50)  # 1 km east of the 80 m scene
        reading = self.read([f], [e], {"p": [far]})["p"][0]
        self.assertIsNone(reading["water"])
        self.assertEqual(reading["cannot_judge"], False)
        self.assertEqual(reading["seen"], False)
        self.assertIsNone(reading["depth_m"])

    def test_two_adjacent_scenes_of_one_pass_read_as_one(self):
        east = self.x0 + 4 * CELL_M
        f1 = self.write("f1.tif", [[1] * 4] * 4)
        e1 = self.write("e1.tif", [[0] * 4] * 4)
        f2 = self.write("f2.tif", [[0] * 4] * 4, x0=east)
        e2 = self.write("e2.tif", [[0, 1, 0, 0]] + [[0] * 4] * 3, x0=east)
        steps = {"p": [self.step_at(0, 0), self.step_at(0, 0, x0=east), self.step_at(0, 1, x0=east)]}
        readings = self.read([f1, f2], [e1, e2], steps)["p"]
        self.assertEqual([x["water"] for x in readings], [True, False, None])
        self.assertEqual([x["cannot_judge"] for x in readings], [False, False, True])

    def test_one_reading_per_step_in_order(self):
        f = self.write("f.tif", [[1, 0, 0, 0]] + [[0] * 4] * 3)
        e = self.write("e.tif", [[0] * 4] * 4)
        steps = {"a": [self.step_at(0, 0), self.step_at(0, 1)], "b": []}
        layer = self.read([f], [e], steps)
        self.assertEqual([x["water"] for x in layer["a"]], [True, False])
        self.assertEqual(layer["b"], [])

    def test_a_value_the_manual_does_not_define_stops_the_read(self):
        f = self.write("f.tif", [[7] * 4] * 4)
        e = self.write("e.tif", [[0] * 4] * 4)
        with self.assertRaises(ValueError):
            self.read([f], [e], {"p": [self.step_at(1, 1)]})

    def test_the_layer_gives_an_observed_row_through_combine(self):
        from ivan.sources.combine import flood_rows
        f = self.write("f.tif", [[1, 1, 1, 1]] + [[0] * 4] * 3)
        e = self.write("e.tif", [[0] * 4] * 4)
        steps = {"p": [self.step_at(0, c) for c in range(4)] + [self.step_at(2, 0)]}
        layer = self.read([f], [e], steps)
        rows, _ = flood_rows("d1", steps, {"gfm": layer}, 0.3, set())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["under_water_m"], 20.0)
        self.assertEqual(rows[0]["observed_water_m"], 20.0)
        self.assertEqual(rows[0]["evidence"], "observed")
        self.assertIsNone(rows[0]["deep_m"])


if __name__ == "__main__":
    unittest.main()
