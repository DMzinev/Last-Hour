"""The published river flood hazard map laid over the road pieces: flood rows of 10-, 100- and 500-year floods.

Purpose:  give the Gabrovo what-if the water depth of a published map, "River flood hazard maps for Europe and
          the Mediterranean Basin region" v3.1.1 of the Joint Research Centre for the Copernicus Emergency
          Management Service (EFAS), DOI 10.2905/1D128B6C-A4EE-4858-9E34-6210707F3C81. A return period is a
          modelled flood of that yearly probability: not a forecast and not a flood that happened (Modelled).
Data in:  byte ranges of the tiled GeoTIFFs Europe_RP<N>_filled_depth.tif (float32, metres) and
          Europe_permanent_water_bodies.tif (float64, 1 = river channel), read over HTTP or from the ranges saved
          by "fetch"; the road pieces of network.json and their drawn lines under "sections" of map.json.
Data out: "fetch": the ranges and a manifest.json in a data folder. "build": flood_rows.json (rows in the form
          of flood.json, our requirements section 4.3, with river_cell_m added, and unknown_pieces) and water.json
          (per date {"deep", "shallow", "river_channel"} rings in the form of the "water" block of map.json).

Why no GDAL: the files are classic TIFFs with Deflate tiles of 256 x 256 cells and no predictor, so the header,
one entry of the tile index and one tile are enough to read a place, with struct, zlib and numpy. Only the
tiles that cover the roads are fetched (byte ranges), never the whole 300 MB file.

The river channel is the hard part. The cells are 3 arc-seconds (about 70 x 90 m) and in the centre of Gabrovo
every wet cell at a bridge is a cell of the permanent-water layer: water in the river, not on a deck or a street.
So the metres of a piece in a wet channel cell are never counted as flooded road (under_water_m, deep_m); they
are carried in river_cell_m, and a bridge piece with any water is a bridge over water, which the engine calls
unclear (ivan/engine/status.py) because the map cannot tell the deck from the river.

Run (the ranges are downloaded data: run with -I, from a folder that is not the data folder):
    python3 -I dimitar/data/hazard_map.py fetch <scenario folder> <data folder>
    python3 -I dimitar/data/hazard_map.py build <scenario folder> <data folder> <output folder>
"""

import argparse
import datetime
import json
import math
import struct
import sys
import time
import zlib
from pathlib import Path

import numpy as np

BASE_URL = "https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/CEMS-EFAS/flood_hazard/"
DEPTH_FILES = {"flood-10-year": "Europe_RP10_filled_depth.tif",
               "flood-100-year": "Europe_RP100_filled_depth.tif",
               "flood-500-year": "Europe_RP500_filled_depth.tif"}
CHANNEL_FILE = "Europe_permanent_water_bodies.tif"
USER_AGENT = "generic-client/1.0"   # a generic client name: no person or project in a request

M_PER_DEG = 111320.0     # plain metres per degree, as dimitar/data/river_rise.py, so both what-ifs measure alike
ROAD_STEP_M = 5.0        # a road is read every 5 m; a step's depth is that of the cell holding its middle
DEEP_FROM_M = 0.3        # depth from which a metre counts as deep (our requirement P3; depth_limit_m of the folder)
KEEP_FROM_M = 0.1        # a piece gets a row from 0.1 m in water (after rounding), as the Evros rows
EDGE_TOL = 1e-9          # a point within this many cells of a cell edge is on the edge (floating-point noise)
HEADER_BYTES = 16384     # the first read of a file: the IFD and most tag values of these files lie in it
BOX_PAD_DEG = 0.01       # the box of the roads widened by this on each side before the tiles are listed

# The texts of flood_rows.json: what the rows are and what each figure means. Every limit stated here was checked
# in the research of 29 Nov 2026, except where it says "not checked".
SOURCE = (
    "Joint Research Centre for the Copernicus Emergency Management Service (EFAS), River flood hazard maps for "
    "Europe and the Mediterranean Basin region, version 3.1.1, DOI 10.2905/1D128B6C-A4EE-4858-9E34-6210707F3C81: "
    "the depth maps of the 10-, 100- and 500-year floods (Europe_RP10/RP100/RP500_filled_depth.tif, metres) and "
    "the permanent-water layer (Europe_permanent_water_bodies.tif), read as byte ranges on 29 Nov 2026 "
    "(dimitar/data/hazard_map.py). A return period is a modelled flood of that yearly probability: not a forecast "
    "and not a flood that happened. Cells of 3 arc-seconds (about 70 x 90 m). Road pieces from OpenStreetMap, read "
    "every 5 m along their drawn lines of map.json; a step takes the depth of the cell that holds its middle. In the "
    "centre of Gabrovo every wet cell at a bridge is a cell of the river channel (the permanent-water layer): water "
    "in the river under the bridge, not on its deck or on a street; those metres are kept apart in river_cell_m and "
    "never counted as flooded road. Water outside the channel lies mainly in the north of the city (about 42.89 to "
    "42.92 N), 1 to 8 m deep in a repeating pattern that may be an artefact of the model's terrain (not checked). "
    "Small rivers and tributaries, flash floods, flood defences and bridge decks are not in the map. Licence: the "
    "dataset's copyright.txt says CC BY 4.0, its README.txt says ODbL 1.0 (both recorded)")
FIELDS = {
    "under_water_m": {"label": "Modelled", "what": "Metres of the piece in cells of the map with a depth above 0 "
                      "that are NOT river channel. At least 0.1 m here or in river_cell_m, or the piece has no row"},
    "deep_m": {"label": "Modelled", "what": "Of under_water_m, the metres where the map's depth is at or above "
               "depth_limit_m (0.3 m). Channel cells are never counted here"},
    "depth_known_m": {"label": "Modelled", "what": "Equal to under_water_m: the map gives a depth in every wet "
                      "cell, so no water of unknown depth is left"},
    "river_cell_m": {"label": "Modelled", "what": "Metres of the piece in wet cells that the permanent-water layer "
                     "marks as the river channel. The cell is about 70 x 90 m, so a street beside the river shares "
                     "it; the map says nothing of the road there, so these metres are not flooded road. Kept so "
                     "that nothing is hidden. An added field, not in the worked example"},
    "evidence": {"label": "Derived", "what": "'modelled' for every row: water that a model shows and no satellite "
                 "saw"},
    "bridge_over_water": {"label": "Derived", "what": "True when the piece is a bridge (network.json) and any of it "
                          "lies in a wet cell, channel or not. The map cannot tell the deck from the river, so the "
                          "engine calls such a bridge unclear, to be checked first"},
    "depth_limit_m": {"label": "Assumed", "what": "The depth from which a metre counts as deep (our requirements, "
                      "requirement P3)"},
    "unknown_pieces": {"label": "Derived", "what": "Per date, the pieces with a step outside the tiles read: their "
                       "water is unknown (no row), never dry"},
}

# TIFF field types: struct code and size in bytes.
TYPES = {1: ("B", 1), 2: ("s", 1), 3: ("H", 2), 4: ("I", 4), 11: ("f", 4), 12: ("d", 8), 16: ("Q", 8)}
DTYPES = {(32, 3): "f4", (64, 3): "f8"}


# ---------------------------------------------------------------- reading the file

def read_header(read):
    """The header of a classic tiled GeoTIFF of one band, from a byte source.

    In:  read(offset, length) -> bytes.
    Out: a dict: width, height, tile_w, tile_h, tiles_across, dtype ("<f4" ...), compression, nodata (float or
         None), x0, y0 (the north-west corner of cell 0, 0), dx, dy (degrees per cell), offsets and counts (the
         file offset and field type of the tile index arrays, tags 324 and 325).
    Refuses (ValueError) what this reader does not handle: BigTIFF, strips, more than one band, a predictor,
    a compression other than none or Deflate, a CRS other than EPSG 4326, and PixelIsPoint (the JRC files are
    PixelIsArea, checked in the research; a PixelIsPoint file would need a half-cell shift).
    """
    head = read(0, HEADER_BYTES)
    order = "<" if head[:2] == b"II" else ">"
    if struct.unpack(order + "H", head[2:4])[0] != 42:
        raise ValueError("not a classic TIFF (BigTIFF is not handled)")
    ifd = struct.unpack(order + "I", head[4:8])[0]
    count = struct.unpack(order + "H", read(ifd, 2))[0]
    entries = read(ifd + 2, 12 * count)
    tags = {}
    for n in range(count):
        tag, typ, cnt = struct.unpack(order + "HHI", entries[12 * n:12 * n + 8])
        code, size = TYPES[typ]
        inline = entries[12 * n + 8:12 * n + 12]
        if tag in (324, 325):
            if size * cnt <= 4:
                raise ValueError("a tile index of one entry is not handled")
            tags[tag] = (struct.unpack(order + "I", inline)[0], typ)
            continue
        raw = inline[:size * cnt] if size * cnt <= 4 else read(struct.unpack(order + "I", inline)[0], size * cnt)
        tags[tag] = raw.rstrip(b"\0").decode("latin1") if typ == 2 else struct.unpack(order + code * cnt, raw)

    def one(tag, default=None):
        return tags[tag][0] if tag in tags else default

    if 322 not in tags or 324 not in tags:
        raise ValueError("not a tiled TIFF")
    if one(277, 1) != 1 or one(317, 1) != 1:
        raise ValueError("only one band and no predictor are handled")
    if one(259) not in (1, 8, 32946):
        raise ValueError(f"compression {one(259)} is not handled")
    bits = one(258)
    # A file that does not state its sample size has no type: it falls to the refusal just below.
    dtype = DTYPES.get((bits, one(339, 1))) if bits is not None else None
    if dtype is None:
        raise ValueError(f"sample type {one(258)} bits, format {one(339, 1)} is not handled")
    keys = tags.get(34735, ())
    geokeys = {keys[i]: keys[i + 3] for i in range(4, len(keys), 4)}
    if geokeys.get(1025, 1) != 1:
        raise ValueError("PixelIsPoint is not handled: the cells would need a half-cell shift")
    if geokeys.get(2048) != 4326:
        raise ValueError("only longitude and latitude (EPSG 4326) are handled")
    scale, tie = tags[33550], tags[33922]
    width, tile_w = one(256), one(322)
    if width is None:
        raise ValueError("the file does not state its width (tag 256)")
    nodata = tags.get(42113)
    return {"width": width, "height": one(257), "tile_w": tile_w, "tile_h": one(323),
            "tiles_across": (width + tile_w - 1) // tile_w, "dtype": order + dtype, "compression": one(259),
            "nodata": float(nodata) if nodata else None,
            "dx": scale[0], "dy": scale[1], "x0": tie[3] - tie[0] * scale[0], "y0": tie[4] + tie[1] * scale[1],
            "offsets": tags[324], "counts": tags[325]}


def _index_entry(read, header, where, index):
    offset, typ = header[where]
    code, size = TYPES[typ]
    return struct.unpack(header["dtype"][0] + code, read(offset + size * index, size))[0]


def read_tile(read, header, index):
    """One tile as a (tile_h, tile_w) array of the file's own type. Reads two index entries and the tile."""
    offset = _index_entry(read, header, "offsets", index)
    length = _index_entry(read, header, "counts", index)
    raw = read(offset, length)
    if header["compression"] != 1:
        raw = zlib.decompress(raw)
    return np.frombuffer(raw, dtype=header["dtype"]).reshape(header["tile_h"], header["tile_w"])


def _cell(value):
    """The whole cell index of a position counted in cells; a point on an edge belongs to the cell after it."""
    near = round(value)
    return int(near) if abs(value - near) < EDGE_TOL else math.floor(value)


def cell_of(header, lon, lat):
    """(row, col) of the cell holding a point in the whole raster, or None outside it."""
    row = _cell((header["y0"] - lat) / header["dy"])
    col = _cell((lon - header["x0"]) / header["dx"])
    if 0 <= row < header["height"] and 0 <= col < header["width"]:
        return row, col
    return None


def tile_of(header, lon, lat):
    """(tile index, row in the tile, column in the tile) of a point, or None outside the raster."""
    cell = cell_of(header, lon, lat)
    if cell is None:
        return None
    row, col = cell
    index = (row // header["tile_h"]) * header["tiles_across"] + col // header["tile_w"]
    return index, row % header["tile_h"], col % header["tile_w"]


def tiles_for_box(header, west, south, east, north):
    """The sorted tile indexes that a box of longitude and latitude needs (the parts inside the raster)."""
    def clamp(value, top):
        return min(max(value, 0), top - 1)
    r0 = clamp(_cell((header["y0"] - north) / header["dy"]), header["height"]) // header["tile_h"]
    r1 = clamp(_cell((header["y0"] - south) / header["dy"]), header["height"]) // header["tile_h"]
    c0 = clamp(_cell((west - header["x0"]) / header["dx"]), header["width"]) // header["tile_w"]
    c1 = clamp(_cell((east - header["x0"]) / header["dx"]), header["width"]) // header["tile_w"]
    return [r * header["tiles_across"] + c for r in range(r0, r1 + 1) for c in range(c0, c1 + 1)]


class Grid:
    """A raster of which only some tiles are held: the header and {tile index: array}."""

    def __init__(self, header, tiles):
        self.header = header
        self.tiles = tiles

    def value_at(self, lon, lat):
        """The cell value at a point, or None when its tile is not held (unknown, never dry)."""
        where = tile_of(self.header, lon, lat)
        if where is None or where[0] not in self.tiles:
            return None
        index, row, col = where
        return float(self.tiles[index][row, col])


def depth_of(value, nodata):
    """The water depth in metres of a cell value: nodata, NaN and values at or below 0 are dry (0.0)."""
    if value is None:
        raise ValueError("an unknown cell has no depth; the caller decides what unknown means")
    if math.isnan(value) or (nodata is not None and value == nodata) or value <= 0:
        return 0.0
    return value


def is_channel(value, nodata):
    """True for a cell of the permanent-water layer that marks the river channel (value 1)."""
    return value is not None and not math.isnan(value) and value != nodata and value > 0


# ---------------------------------------------------------------- roads

def _metres(a, b):
    """Plain metres between two [lon, lat] points; the cosine is taken at their mean latitude."""
    k = M_PER_DEG * math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot((b[0] - a[0]) * k, (b[1] - a[1]) * M_PER_DEG)


def steps_along(line, step_m=ROAD_STEP_M):
    """The steps of a line: (lon, lat of the middle, metres), each step_m long except perhaps the last of a
    segment. Steps restart at each vertex, so a middle always lies on the drawn line."""
    for a, b in zip(line, line[1:]):
        length = _metres(a, b)
        start = 0.0
        while start < length:
            end = min(start + step_m, length)
            t = (start + end) / 2 / length
            yield a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), end - start
            start = end


def piece_metres(line, depth, channel, deep_from=DEEP_FROM_M, step_m=ROAD_STEP_M):
    """The metres of one road piece by the water of one map, or None when any step lies outside the tiles held.

    In:  the piece's drawn line; the depth Grid of one return period; the permanent-water Grid.
    Out: {"length_m", "under_water_m", "deep_m", "river_cell_m"}, unrounded:
         under_water_m  metres in wet cells (depth above 0) OUTSIDE the river channel;
         deep_m         of those, metres at or above deep_from;
         river_cell_m   metres in wet cells of the river channel (the map says nothing of the road there).
    A piece partly outside the tiles is wholly unknown: a partial count would read as a dry rest.
    """
    total = under = deep = river = 0.0
    nodata_d, nodata_c = depth.header["nodata"], channel.header["nodata"]
    for lon, lat, metres in steps_along(line, step_m):
        value, mark = depth.value_at(lon, lat), channel.value_at(lon, lat)
        if value is None or mark is None:
            return None
        total += metres
        d = depth_of(value, nodata_d)
        if d <= 0:
            continue
        if is_channel(mark, nodata_c):
            river += metres
        else:
            under += metres
            if d >= deep_from:
                deep += metres
    return {"length_m": total, "under_water_m": under, "deep_m": deep, "river_cell_m": river}


def flood_rows(date_id, pieces, lines, depth, channel, deep_from=DEEP_FROM_M):
    """The flood rows of one date and the pieces whose water is unknown.

    In:  date id; the pieces of network.json (id, section, bridge); {section: line} from map.json; the Grids.
    Out: (rows, unknown section ids). A row is kept from 0.1 m in water, inside or outside the channel, so
         that no channel water is hidden. evidence is "modelled" (water that a model shows and no satellite
         saw); depth_known_m equals under_water_m because the map gives a depth in every wet cell.
         bridge_over_water is True for a bridge piece with any water, channel or not.
    """
    rows, unknown = [], []
    for piece in pieces:
        m = piece_metres(lines[piece["section"]], depth, channel, deep_from)
        if m is None:
            unknown.append(piece["section"])
            continue
        under, deep, river = (round(m[k], 1) for k in ("under_water_m", "deep_m", "river_cell_m"))
        if under < KEEP_FROM_M and river < KEEP_FROM_M:
            continue
        rows.append({"date": date_id, "section": piece["section"], "under_water_m": under, "deep_m": deep,
                     "depth_known_m": under, "river_cell_m": river, "evidence": "modelled",
                     "bridge_over_water": bool(piece.get("bridge"))})
    return rows, unknown


# ---------------------------------------------------------------- water for the map

def _mosaic(grid):
    """The held tiles of a Grid as one array over the rectangle of tiles they span (NaN where not held),
    and the (row, col) of its first cell in the whole raster."""
    h = grid.header
    rows = sorted({i // h["tiles_across"] for i in grid.tiles})
    cols = sorted({i % h["tiles_across"] for i in grid.tiles})
    out = np.full(((rows[-1] - rows[0] + 1) * h["tile_h"], (cols[-1] - cols[0] + 1) * h["tile_w"]), np.nan)
    for index, tile in grid.tiles.items():
        r = (index // h["tiles_across"] - rows[0]) * h["tile_h"]
        c = (index % h["tiles_across"] - cols[0]) * h["tile_w"]
        out[r:r + h["tile_h"], c:c + h["tile_w"]] = tile
    return out, rows[0] * h["tile_h"], cols[0] * h["tile_w"]


def _same_grid(a, b):
    keys = ("width", "height", "tile_w", "tile_h", "dx", "dy", "x0", "y0")
    return all(math.isclose(a[k], b[k], rel_tol=0, abs_tol=1e-12) for k in keys)


def water_rings(depth, channel, deep_from=DEEP_FROM_M, decimals=5, box=None):
    """The wet cells as rings for map.json: {"deep", "shallow", "river_channel"}.

    One closed rectangle per run of equal cells in a row, along the cell edges, clockwise ([west, south] first,
    then north-west, north-east, south-east, [west, south] again), as the water of the Evros map.json.
    deep and shallow are wet cells OUTSIDE the river channel (deep from deep_from); river_channel holds the wet
    cells of the channel whatever their depth. The two grids must share one cell layout (they do: both are
    3 arc-seconds from the same corner, checked by build) and the channel grid must hold the depth grid's tiles.
    box (west, south, east, north), when given, keeps only the cells that hold or touch it, so that the map
    file carries the water around the roads and not that of the whole tiles.
    """
    if not _same_grid(depth.header, channel.header):
        raise ValueError("the depth and channel files do not share one grid")
    d, r0, c0 = _mosaic(depth)
    c = np.full(d.shape, np.nan)
    for index in depth.tiles:
        if index not in channel.tiles:
            raise ValueError(f"the channel tile {index} is not held")
        h = depth.header
        r = (index // h["tiles_across"]) * h["tile_h"] - r0
        k = (index % h["tiles_across"]) * h["tile_w"] - c0
        c[r:r + h["tile_h"], k:k + h["tile_w"]] = channel.tiles[index]
    nodata_d, nodata_c = depth.header["nodata"], channel.header["nodata"]
    wet = np.isfinite(d) & (d > 0) & ((d != nodata_d) if nodata_d is not None else True)
    in_channel = np.isfinite(c) & (c > 0) & ((c != nodata_c) if nodata_c is not None else True)
    classes = {"deep": wet & ~in_channel & (d >= deep_from), "shallow": wet & ~in_channel & (d < deep_from),
               "river_channel": wet & in_channel}
    h = depth.header
    if box is not None:
        west, south, east, north = box
        lons = h["x0"] + (c0 + np.arange(d.shape[1])) * h["dx"]      # west edges of the columns
        lats = h["y0"] - (r0 + np.arange(d.shape[0])) * h["dy"]      # north edges of the rows
        inside = np.outer((lats - h["dy"] <= north) & (lats >= south), (lons + h["dx"] >= west) & (lons <= east))
        classes = {name: mask & inside for name, mask in classes.items()}
    out = {}
    for name, mask in classes.items():
        rings = []
        for r in range(mask.shape[0]):
            row = np.concatenate(([False], mask[r], [False]))
            edges = np.flatnonzero(row[1:] != row[:-1])
            north = round(h["y0"] - (r0 + r) * h["dy"], decimals)
            south = round(h["y0"] - (r0 + r + 1) * h["dy"], decimals)
            for a, b in zip(edges[::2], edges[1::2]):
                west = round(h["x0"] + (c0 + a) * h["dx"], decimals)
                east = round(h["x0"] + (c0 + b) * h["dx"], decimals)
                rings.append([[west, south], [west, north], [east, north], [east, south], [west, south]])
        out[name] = rings
    return out


# ---------------------------------------------------------------- sources of bytes

def http_source(url, log):
    """A byte source over HTTP range requests that records every range it reads in log [(offset, bytes)]."""
    import requests   # only fetch needs the network; build and the tests run without it

    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT

    def read(offset, length):
        for start, blob in log:   # a range already read (the IFD lies in the first read) is not asked again
            if start <= offset and offset + length <= start + len(blob):
                return blob[offset - start:offset - start + length]
        for attempt in range(3):
            try:
                answer = session.get(url, headers={"Range": f"bytes={offset}-{offset + length - 1}"}, timeout=120)
                if answer.status_code != 206 or len(answer.content) != length:
                    raise IOError(f"{url} {offset}+{length}: status {answer.status_code}, {len(answer.content)} B")
                log.append((offset, answer.content))
                return answer.content
            except (IOError, requests.RequestException):
                if attempt == 2:
                    raise
                time.sleep(5)
    return read


def saved_source(folder):
    """A byte source over the ranges that fetch saved in folder (files <offset>-<length>.bin).

    A read that no saved range covers is refused: build must read exactly what fetch read.
    """
    ranges = []
    for path in sorted(Path(folder).glob("*.bin")):
        offset, length = (int(x) for x in path.stem.split("-"))
        ranges.append((offset, length, path))
    cache = {}

    def read(offset, length):
        for start, size, path in ranges:
            if start <= offset and offset + length <= start + size:
                if path not in cache:
                    cache[path] = path.read_bytes()
                return cache[path][offset - start:offset - start + length]
        raise IOError(f"{folder}: no saved range holds {offset}+{length}")
    return read


# ---------------------------------------------------------------- the scenario

def road_box(scenario):
    """(west, south, east, north) of the drawn lines of all pieces of network.json, widened by BOX_PAD_DEG."""
    pieces = json.loads((scenario / "network.json").read_text())["pieces"]
    lines = json.loads((scenario / "map.json").read_text())["sections"]
    spots = [p for piece in pieces for p in lines[piece["section"]]]
    lons, lats = [p[0] for p in spots], [p[1] for p in spots]
    return (min(lons) - BOX_PAD_DEG, min(lats) - BOX_PAD_DEG, max(lons) + BOX_PAD_DEG, max(lats) + BOX_PAD_DEG)


def fetch(scenario, data):
    """Read the header and the tiles of the road box of the four files; save each range and a manifest.json."""
    box = road_box(scenario)
    manifest = {"fetched_on": datetime.date.today().isoformat(), "base_url": BASE_URL, "box": box,
                "user_agent": USER_AGENT, "files": []}
    for name in list(DEPTH_FILES.values()) + [CHANNEL_FILE]:
        log = []
        read = http_source(BASE_URL + name, log)
        header = read_header(read)
        tiles = tiles_for_box(header, *box)
        for index in tiles:
            read_tile(read, header, index)
        folder = data / Path(name).stem
        folder.mkdir(parents=True, exist_ok=True)
        for offset, blob in log:
            (folder / f"{offset}-{len(blob)}.bin").write_bytes(blob)
        manifest["files"].append({"file": name, "url": BASE_URL + name, "folder": folder.name, "tiles": tiles,
                                  "byte_ranges": [[o, len(b)] for o, b in log],
                                  "bytes": sum(len(b) for _o, b in log)})
        print(f"{name}: {len(tiles)} tiles, {len(log)} ranges, {sum(len(b) for _o, b in log)} bytes")
    (data / "manifest.json").write_text(json.dumps(manifest, indent=1))


def load_grid(data, name):
    """The Grid of one saved file: its header and every tile the manifest lists for it."""
    manifest = json.loads((data / "manifest.json").read_text())
    entry = next(f for f in manifest["files"] if f["file"] == name)
    read = saved_source(data / entry["folder"])
    header = read_header(read)
    return Grid(header, {i: read_tile(read, header, i) for i in entry["tiles"]})


def build(scenario, data, out):
    """flood_rows.json and water.json of the three return periods (see the file header)."""
    network = json.loads((scenario / "network.json").read_text())
    lines = json.loads((scenario / "map.json").read_text())["sections"]
    channel = load_grid(data, CHANNEL_FILE)
    rows, unknown, water = [], {}, {}
    for date_id, name in DEPTH_FILES.items():
        depth = load_grid(data, name)
        if not _same_grid(depth.header, channel.header):
            raise ValueError(f"{name} and {CHANNEL_FILE} do not share one grid")
        date_rows, missing = flood_rows(date_id, network["pieces"], lines, depth, channel)
        rows += date_rows
        unknown[date_id] = missing
        water[date_id] = water_rings(depth, channel, box=road_box(scenario))
    out.mkdir(parents=True, exist_ok=True)
    rows_file = {"depth_limit_m": DEEP_FROM_M, "label": "Modelled", "source": SOURCE, "fields": FIELDS,
                 "rows": rows, "unknown_pieces": unknown}
    (out / "flood_rows.json").write_text(json.dumps(rows_file, indent=1, ensure_ascii=False))
    (out / "water.json").write_text(json.dumps(water))
    return rows, unknown, water


def main(arguments=None):
    # __doc__ is None under python -OO; the help then has no description line.
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0] if __doc__ else None)
    parser.add_argument("step", choices=("fetch", "build"))
    parser.add_argument("scenario", type=Path)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path, nargs="?")
    args = parser.parse_args(arguments)
    if args.step == "fetch":
        fetch(args.scenario, args.data)
    else:
        if args.out is None:
            parser.error("build needs an output folder")
        rows, unknown, _water = build(args.scenario, args.data, args.out)
        print(f"{len(rows)} rows; unknown pieces per date: { {k: len(v) for k, v in unknown.items()} }")


if __name__ == "__main__":
    sys.exit(main())
