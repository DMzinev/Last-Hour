"""Tests of dimitar/data/hazard_map.py: reading the published flood hazard map and laying it over the roads.

Every test builds its own tiny tiled GeoTIFF in bytes (a header written by hand with struct, Deflate tiles of
4 x 4 cells), so no download and no scenario folder is needed. They are unittest.TestCase classes so that they
run on a machine without pytest:

    python3 -m unittest dimitar/tests/test_hazard_map.py

What they prove:
- the header, the georeferencing and one tile are read from the bytes alone (no GDAL);
- the tile of a point, a point exactly on a tile edge (it belongs to the tile east or south of the edge),
  a point outside the raster, and the tiles that a box of longitude and latitude needs;
- nodata (-9999), NaN and values at or below 0 are dry;
- a road piece half in water gives half its metres; a depth of exactly 0.3 m is deep;
- water in a river-channel cell is not counted as flooded road; it is carried in river_cell_m, and a bridge
  piece over it is a bridge over water;
- a piece outside the tiles held has no row and is listed as unknown;
- the water for the map is closed clockwise rectangles, one per run of a row, deep, shallow and river channel apart.
"""

import math
import struct
import sys
import unittest
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))

import hazard_map as hm  # noqa: E402

M_PER_DEG = 111320.0
CELL_M = 10.0                       # cells of 10 m, near the equator, so metres can be counted by hand
CELL_DEG = CELL_M / M_PER_DEG
TILE = 4                            # tiles of 4 x 4 cells; the raster is 8 x 8 cells, so 2 x 2 tiles
NODATA = -9999.0


def tiff_bytes(arrays, dtype="<f4", nodata="-9999", x0=0.0, y0=0.0, pixel_is=1, without=()):
    """A classic little-endian tiled GeoTIFF of 2 x 2 tiles of 4 x 4 cells, as bytes.

    arrays: four (4, 4) arrays, tiles in row order (0 = north-west, 1 = north-east, 2 = south-west, 3 = south-east).
    The tags are those of the JRC files: size, bits, Deflate, sample format, tile size, tile offsets and byte
    counts, ModelPixelScale, ModelTiepoint, GeoKeyDirectory (EPSG 4326, raster type pixel_is) and GDAL_NODATA.
    without: the numbers of simple tags (one short value) to leave out, to make a broken file for a test.
    """
    bits = 64 if dtype.endswith("8") else 32
    blobs = [zlib.compress(np.asarray(a, dtype=dtype).tobytes()) for a in arrays]
    geokeys = [1, 1, 0, 3, 1024, 0, 1, 2, 1025, 0, 1, pixel_is, 2048, 0, 1, 4326]
    extra = {   # tag: (type, values) for the values that do not fit in the 4 bytes of an entry
        33550: (12, [CELL_DEG, CELL_DEG, 0.0]),
        33922: (12, [0.0, 0.0, 0.0, x0, y0, 0.0]),
        34735: (3, geokeys),
        42113: (2, nodata.encode() + b"\0"),
    }
    fmt = {3: "H", 4: "I", 12: "d"}
    entries = [(256, 3, 1, 8), (257, 3, 1, 8), (258, 3, 1, bits), (259, 3, 1, 8), (277, 3, 1, 1),
               (284, 3, 1, 1), (322, 3, 1, TILE), (323, 3, 1, TILE), (339, 3, 1, 3)]
    entries = [e for e in entries if e[0] not in without]
    count = len(entries) + 2 + len(extra)
    ifd_at = 8
    data_at = ifd_at + 2 + 12 * count + 4
    data = b""
    places = {}
    for tag, (typ, values) in extra.items():
        raw = values if typ == 2 else struct.pack("<" + fmt[typ] * len(values), *values)
        places[tag] = (typ, len(values), data_at + len(data))
        data += raw
    offsets_at = data_at + len(data)
    counts_at = offsets_at + 16
    tiles_at = counts_at + 16
    offsets, at = [], tiles_at
    for blob in blobs:
        offsets.append(at)
        at += len(blob)
    data += struct.pack("<4I", *offsets) + struct.pack("<4I", *[len(b) for b in blobs])
    ifd = []
    for tag, typ, cnt, value in entries:
        ifd.append(struct.pack("<HHIHH", tag, typ, cnt, value, 0))
    ifd.append(struct.pack("<HHII", 324, 4, 4, offsets_at))
    ifd.append(struct.pack("<HHII", 325, 4, 4, counts_at))
    for tag, (typ, cnt, where) in places.items():
        ifd.append(struct.pack("<HHII", tag, typ, cnt, where))
    ifd.sort(key=lambda e: struct.unpack("<H", e[:2])[0])
    head = b"II" + struct.pack("<HI", 42, ifd_at) + struct.pack("<H", count) + b"".join(ifd) + b"\0\0\0\0"
    assert len(head) == data_at
    return head + data + b"".join(blobs)


def source_of(blob):
    """A byte source over bytes held in memory, as the module expects: read(offset, length) -> bytes."""
    return lambda offset, length: blob[offset:offset + length]


def dry_tiles():
    return [np.full((TILE, TILE), NODATA) for _ in range(4)]


def grid_of(tiles, held=(0, 1, 2, 3), dtype="<f4"):
    """A Grid of the hand-made raster holding only the tiles in held."""
    read = source_of(tiff_bytes(tiles, dtype=dtype))
    header = hm.read_header(read)
    return hm.Grid(header, {i: hm.read_tile(read, header, i) for i in held})


def centre(row, col):
    """[lon, lat] of the centre of a cell of the 8 x 8 raster."""
    return [(col + 0.5) * CELL_DEG, -(row + 0.5) * CELL_DEG]


def along_row(row, col0, col1):
    """A line along the middle of a row, from the west edge of col0 to the west edge of col1."""
    lat = -(row + 0.5) * CELL_DEG
    return [[col0 * CELL_DEG, lat], [col1 * CELL_DEG, lat]]


class HeaderAndTile(unittest.TestCase):
    def test_header_reads_size_tiles_georeferencing_and_nodata(self):
        header = hm.read_header(source_of(tiff_bytes(dry_tiles(), x0=20.0, y0=45.0)))
        self.assertEqual((header["width"], header["height"]), (8, 8))
        self.assertEqual((header["tile_w"], header["tile_h"], header["tiles_across"]), (4, 4, 2))
        self.assertEqual(header["dtype"], "<f4")
        self.assertEqual(header["nodata"], -9999.0)
        self.assertAlmostEqual(header["x0"], 20.0)
        self.assertAlmostEqual(header["y0"], 45.0)
        self.assertAlmostEqual(header["dx"], CELL_DEG)

    def test_read_tile_returns_the_cells_of_that_tile(self):
        tiles = [np.arange(16, dtype=float).reshape(4, 4) + 100 * k for k in range(4)]
        read = source_of(tiff_bytes(tiles))
        header = hm.read_header(read)
        np.testing.assert_array_equal(hm.read_tile(read, header, 2), tiles[2].astype("<f4"))

    def test_read_tile_of_float64_file(self):
        tiles = [np.full((4, 4), float(k)) for k in range(4)]
        read = source_of(tiff_bytes(tiles, dtype="<f8"))
        header = hm.read_header(read)
        self.assertEqual(header["dtype"], "<f8")
        self.assertEqual(float(hm.read_tile(read, header, 3)[0, 0]), 3.0)

    def test_pixel_is_point_is_refused(self):
        with self.assertRaises(ValueError):
            hm.read_header(source_of(tiff_bytes(dry_tiles(), pixel_is=2)))

    def test_file_without_its_width_is_refused(self):
        # Without tag 256 the width is unknown: refused like any file this reader does not handle,
        # not a TypeError from adding None to the tile width.
        with self.assertRaises(ValueError):
            hm.read_header(source_of(tiff_bytes(dry_tiles(), without=(256,))))

    def test_file_without_its_sample_size_is_refused(self):
        with self.assertRaises(ValueError):
            hm.read_header(source_of(tiff_bytes(dry_tiles(), without=(258,))))


class TilesOfPlaces(unittest.TestCase):
    def setUp(self):
        self.header = hm.read_header(source_of(tiff_bytes(dry_tiles())))

    def test_tile_of_a_point(self):
        lon, lat = centre(6, 5)                       # south-east tile, row 2 and column 1 inside it
        self.assertEqual(hm.tile_of(self.header, lon, lat), (3, 2, 1))

    def test_point_exactly_on_a_tile_edge_belongs_east_and_south(self):
        lon = 4 * CELL_DEG                            # the edge between tile columns 0 and 1
        lat = -4 * CELL_DEG                           # the edge between tile rows 0 and 1
        self.assertEqual(hm.tile_of(self.header, lon, lat), (3, 0, 0))

    def test_point_outside_the_raster_has_no_tile(self):
        self.assertIsNone(hm.tile_of(self.header, -CELL_DEG / 2, -CELL_DEG / 2))
        self.assertIsNone(hm.tile_of(self.header, 8 * CELL_DEG, -CELL_DEG / 2))

    def test_tiles_for_a_box(self):
        lon, lat = centre(1, 1)
        self.assertEqual(hm.tiles_for_box(self.header, lon, lat, lon, lat), [0])
        west, north = centre(1, 1)
        east, south = centre(6, 6)
        self.assertEqual(hm.tiles_for_box(self.header, west, south, east, north), [0, 1, 2, 3])
        east, south = centre(2, 6)
        self.assertEqual(hm.tiles_for_box(self.header, west, south, east, north), [0, 1])


class DryAndWet(unittest.TestCase):
    def test_nodata_nan_zero_and_below_zero_are_dry(self):
        for value in (NODATA, float("nan"), 0.0, -0.5):
            self.assertEqual(hm.depth_of(value, NODATA), 0.0, value)
        self.assertAlmostEqual(hm.depth_of(0.25, NODATA), 0.25)


class RoadMetres(unittest.TestCase):
    def test_piece_half_in_water_gives_half_its_metres(self):
        tiles = dry_tiles()
        tiles[0][1, 0:2] = 0.2                          # row 1, columns 0-1 wet, shallow
        depth = grid_of(tiles)
        channel = grid_of(dry_tiles())
        m = hm.piece_metres(along_row(1, 0, 4), depth, channel)
        assert m is not None                            # the tiles are held, so the metres are known
        self.assertAlmostEqual(m["under_water_m"], 20.0, places=1)
        self.assertAlmostEqual(m["deep_m"], 0.0)
        self.assertAlmostEqual(m["length_m"], 40.0, places=1)

    def test_depth_of_exactly_the_limit_is_deep(self):
        tiles = dry_tiles()
        tiles[0][1, :] = 0.3
        m = hm.piece_metres(along_row(1, 0, 4), grid_of(tiles), grid_of(dry_tiles()), deep_from=0.3)
        assert m is not None
        self.assertAlmostEqual(m["deep_m"], 40.0, places=1)

    def test_channel_water_is_not_flooded_road(self):
        tiles = dry_tiles()
        tiles[0][1, :] = 0.5
        water = dry_tiles()
        water[0][1, 2:4] = 1.0                          # the river channel under the east half
        m = hm.piece_metres(along_row(1, 0, 4), grid_of(tiles), grid_of(water, dtype="<f8"))
        assert m is not None
        self.assertAlmostEqual(m["under_water_m"], 20.0, places=1)
        self.assertAlmostEqual(m["deep_m"], 20.0, places=1)
        self.assertAlmostEqual(m["river_cell_m"], 20.0, places=1)

    def test_piece_outside_the_tiles_held_is_unknown(self):
        depth = grid_of(dry_tiles(), held=(0,))
        line = along_row(1, 2, 6)                       # runs from tile 0 into tile 1, which is not held
        self.assertIsNone(hm.piece_metres(line, depth, grid_of(dry_tiles())))


class FloodRows(unittest.TestCase):
    def setUp(self):
        tiles = dry_tiles()
        tiles[0][1, :] = 0.5                            # row 1 of tile 0: wet and deep
        water = dry_tiles()
        water[0][1, :] = 1.0                            # ... and all of it the river channel
        tiles[0][3, 0:2] = 0.4                          # row 3, columns 0-1: wet outside the channel
        self.depth = grid_of(tiles, held=(0, 2, 3))
        self.channel = grid_of(water, dtype="<f8")
        self.lines = {"bridge": along_row(1, 0, 4), "street": along_row(1, 0, 4),
                      "dry": along_row(2, 0, 4), "far": along_row(1, 4, 8), "lane": along_row(3, 0, 4)}
        self.pieces = [{"id": k, "section": k, "bridge": k == "bridge"} for k in self.lines]

    def rows(self):
        rows, unknown = hm.flood_rows("flood-100-year", self.pieces, self.lines, self.depth, self.channel)
        return {r["section"]: r for r in rows}, unknown

    def test_bridge_over_channel_water_is_a_bridge_over_water(self):
        rows, _ = self.rows()
        self.assertTrue(rows["bridge"]["bridge_over_water"])
        self.assertAlmostEqual(rows["bridge"]["river_cell_m"], 40.0, places=1)

    def test_street_in_channel_cells_is_not_under_water(self):
        rows, _ = self.rows()
        street = rows["street"]
        self.assertFalse(street["bridge_over_water"])
        self.assertEqual(street["under_water_m"], 0.0)
        self.assertEqual(street["deep_m"], 0.0)
        self.assertAlmostEqual(street["river_cell_m"], 40.0, places=1)

    def test_row_carries_date_evidence_and_known_depth(self):
        rows, _ = self.rows()
        lane = rows["lane"]
        self.assertEqual(lane["date"], "flood-100-year")
        self.assertEqual(lane["evidence"], "modelled")
        self.assertAlmostEqual(lane["under_water_m"], 20.0, places=1)
        self.assertAlmostEqual(lane["deep_m"], 20.0, places=1)
        self.assertEqual(lane["depth_known_m"], lane["under_water_m"])

    def test_dry_piece_has_no_row_and_piece_outside_tiles_is_unknown(self):
        rows, unknown = self.rows()
        self.assertNotIn("dry", rows)
        self.assertNotIn("far", rows)
        self.assertEqual(unknown, ["far"])


def signed_area(ring):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:])) / 2


class MapWater(unittest.TestCase):
    def test_runs_of_a_row_become_closed_clockwise_rectangles(self):
        tiles = dry_tiles()
        tiles[0][1, 0:2] = 0.5                          # deep, outside the channel
        tiles[0][1, 3] = 0.1                            # shallow, outside the channel
        tiles[0][2, 0] = 0.8                            # in the channel
        water = dry_tiles()
        water[0][2, 0] = 1.0
        out = hm.water_rings(grid_of(tiles), grid_of(water, dtype="<f8"), decimals=8)
        self.assertEqual(len(out["deep"]), 1)
        self.assertEqual(len(out["shallow"]), 1)
        self.assertEqual(len(out["river_channel"]), 1)
        ring = out["deep"][0]
        self.assertEqual(ring[0], ring[-1])
        self.assertLess(signed_area(ring), 0)           # clockwise, as the water of the Evros map.json
        lons = sorted({p[0] for p in ring})
        lats = sorted({p[1] for p in ring})
        self.assertTrue(math.isclose(lons[0], 0.0, abs_tol=1e-9))
        self.assertTrue(math.isclose(lons[1], 2 * CELL_DEG, abs_tol=1e-8))
        self.assertTrue(math.isclose(lats[1], -1 * CELL_DEG, abs_tol=1e-8))
        self.assertTrue(math.isclose(lats[0], -2 * CELL_DEG, abs_tol=1e-8))

    def test_cells_outside_the_box_give_no_ring(self):
        tiles = dry_tiles()
        tiles[0][1, 0] = 0.5                            # inside the box
        tiles[3][3, 3] = 0.5                            # far south-east, outside it
        west, north = centre(0, 0)
        east, south = centre(2, 2)
        out = hm.water_rings(grid_of(tiles), grid_of(dry_tiles(), dtype="<f8"), box=(west, south, east, north))
        self.assertEqual(len(out["deep"]), 1)


if __name__ == "__main__":
    unittest.main()
