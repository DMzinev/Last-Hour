"""A what-if flood from a river rise: water depth on the roads if the river stands R metres above its surface.

Purpose:  give a scenario without a published flood map (Gabrovo) a depth of water on its roads, made by us
          from open data with a method anyone can run again (decision 037). It is a what-if of the river
          standing R metres above its usual surface: not a forecast, not a return period.
Data in:  the Copernicus DEM GLO-30 tiles that cover the window (1 arc-second float32 GeoTIFFs; a SURFACE
          model, so buildings, trees and bridge decks stand in it as high ground); the river line under
          "rivers" of the scenario's map.json (OpenStreetMap); the road pieces of network.json and their
          drawn lines under "sections" of map.json (network.json holds no line, only the two junctions).
Data out: rows.json in the output folder (per rise: piece id, metres under water, metres 0.3 m deep or more),
          water.json (the wet cells as rings along the cell edges, deep and shallow, for map.json) and one PNG per rise for
          looking.

The method, step by step (decision 037; two people implement it separately, so it is followed to the letter):
  1. River cells: every DEM cell of the window that holds a point of the river line walked in 10 m steps.
  2. River level of a river cell: the lowest DEM value of its 3 x 3 cells (the river surface, not a bank or a
     bridge deck).
  3. Height above the river of every cell: its DEM value minus the level of the NEAREST river cell (straight
     line between cell centres). No flow routing: a stated simplification.
  4. Depth at a rise R: R minus the height, where that is above 0; otherwise dry.
  5. Only water joined to a wet river cell through wet cells (8 neighbours) is kept.
  6. Roads walked in 5 m steps; a step counts with its own length and the depth of the cell holding its middle.

What it cannot say: 30 m cells with a vertical error of a few metres (the publisher states an absolute accuracy
under 4 m at 90 %), so a rise of 1 m is inside the noise of the ground heights; it shows which low stretches go
under first, not the depth at one bridge. A bridge deck is not told from the water under it. Tributaries,
sewers, levees and walls are not in it.

Run (the tile is downloaded data: run with -I, from a folder that is not the tile's):
    python3 -I dimitar/data/river_rise.py <scenario folder> <output folder> --tiles <tile.tif> ... --rises 1 2 3

numpy and Pillow only.
"""

import argparse
import hashlib
import json
import math
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, TiffImagePlugin

M_PER_DEG = 111320.0     # plain metres per degree of latitude, as the method states (not a geodesic)
RIVER_STEP_M = 10.0      # step 1 of the method
ROAD_STEP_M = 5.0        # step 6 of the method
DEEP_FROM_M = 0.3        # depth from which a metre counts as deep (our requirement P3; depth_limit_m)
KEEP_FROM_M = 0.1        # a piece gets a row from 0.1 m under water (after rounding)
WINDOW_PAD_DEG = 0.01    # the window: the box of all road pieces widened by this on each side
RASTER_TYPE_KEY = 1025   # GTRasterTypeGeoKey: 1 PixelIsArea (tie point at a cell corner), 2 PixelIsPoint (centre)


# ---------------------------------------------------------------- georeferencing

def read_georeferencing(tags):
    """The georeferencing of a GeoTIFF from its own tags.

    In:  tags, a mapping of TIFF tag number to value (Pillow's im.tag_v2): 33550 ModelPixelScale,
         33922 ModelTiepoint, 34735 the GeoKey directory.
    Out: {"lon0", "lat0"}: the position of the tie point moved to cell (0, 0); {"dx", "dy"}: cell size in
         degrees; "raster_type": the value of GTRasterTypeGeoKey; "pixel_is": "area" or "point".
    A file without the raster type is refused: whether the tie point is a corner or a centre moves every cell
    by half, and it is not guessed.
    """
    scale, tie, keys = tags[33550], tags[33922], tags[34735]
    dx, dy = float(scale[0]), float(scale[1])
    i, j, x, y = tie[0], tie[1], tie[3], tie[4]
    raster_type = None
    # Header of 4 shorts, then one entry of 4 shorts per key: id, tag location (0 = the value itself), count, value.
    for n in range(int(keys[3])):
        key_id, location, _, value = keys[4 + 4 * n: 8 + 4 * n]
        if key_id == RASTER_TYPE_KEY and location == 0:
            raster_type = int(value)
    if raster_type not in (1, 2):
        raise ValueError(f"The GeoKey directory has no usable GTRasterTypeGeoKey (found {raster_type!r})")
    return {"lon0": float(x) - i * dx, "lat0": float(y) + j * dy, "dx": dx, "dy": dy,
            "raster_type": raster_type, "pixel_is": "area" if raster_type == 1 else "point"}


def _offset(geo):
    """Half a cell where the tie point is a cell corner, none where it is a cell centre."""
    return 0.5 if geo["pixel_is"] == "area" else 0.0


def cell_of(geo, lon, lat):
    """(row, col) of the cell that holds a position. A position on a cell edge goes to the cell east or south."""
    if geo["pixel_is"] == "area":
        return (math.floor((geo["lat0"] - lat) / geo["dy"]), math.floor((lon - geo["lon0"]) / geo["dx"]))
    return (math.floor((geo["lat0"] - lat) / geo["dy"] + 0.5), math.floor((lon - geo["lon0"]) / geo["dx"] + 0.5))


def cell_centre(geo, row, col):
    """(lon, lat) of the centre of a cell."""
    off = _offset(geo)
    return (geo["lon0"] + (col + off) * geo["dx"], geo["lat0"] - (row + off) * geo["dy"])


def mosaic(tiles):
    """Tiles of one column (same longitudes and cell size) stacked north over south into one grid.

    In:  tiles, a list of (georeferencing, array) in any order.
    Out: (georeferencing of the stacked grid, the stacked array). Tiles that do not meet edge to edge, or do
    not share their longitudes, cell size and raster type, are refused rather than joined with a gap.
    """
    tiles = sorted(tiles, key=lambda tile: -tile[0]["lat0"])
    first = tiles[0][0]
    for (upper, upper_cells), (lower, _) in zip(tiles, tiles[1:]):
        same = all(upper[k] == lower[k] for k in ("lon0", "dx", "dy", "pixel_is"))
        meets = math.isclose(upper["lat0"] - upper_cells.shape[0] * upper["dy"], lower["lat0"], abs_tol=1e-9)
        if not (same and meets):
            raise ValueError("The tiles are not one column of edge-to-edge tiles of the same grid")
    return first, np.vstack([cells for _, cells in tiles])


def window_of(lines, pad=WINDOW_PAD_DEG):
    """The smallest box (lon_min, lat_min, lon_max, lat_max) around all points of the lines, widened by pad."""
    lons = [p[0] for line in lines for p in line]
    lats = [p[1] for line in lines for p in line]
    return (min(lons) - pad, min(lats) - pad, max(lons) + pad, max(lats) + pad)


def crop(geo, shape, window):
    """The cells of the window: those whose centre lies inside the box (a choice of this implementation).

    Out: (r0, r1, c0, c1), half-open ranges of the tile, and the georeferencing of the cropped array.
    """
    lon_min, lat_min, lon_max, lat_max = window
    off = _offset(geo)
    c0 = max(0, math.ceil((lon_min - geo["lon0"]) / geo["dx"] - off))
    c1 = min(shape[1], math.floor((lon_max - geo["lon0"]) / geo["dx"] - off) + 1)
    r0 = max(0, math.ceil((geo["lat0"] - lat_max) / geo["dy"] - off))
    r1 = min(shape[0], math.floor((geo["lat0"] - lat_min) / geo["dy"] - off) + 1)
    sub = {**geo, "lon0": geo["lon0"] + c0 * geo["dx"], "lat0": geo["lat0"] - r0 * geo["dy"]}
    return (r0, r1, c0, c1), sub


# ---------------------------------------------------------------- walking a line

def _metres(a, b):
    """Plain metres between two [lon, lat] points; the cosine is taken at their mean latitude."""
    k = M_PER_DEG * math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot((b[0] - a[0]) * k, (b[1] - a[1]) * M_PER_DEG)


def _walker(line):
    """The cumulative metres at each vertex of a line, and a function from metres along it to [lon, lat]."""
    cum = [0.0]
    for a, b in zip(line, line[1:]):
        cum.append(cum[-1] + _metres(a, b))

    def at(s):
        # Linear between the two vertices that hold s; the segments are short, so this is plain interpolation.
        for n in range(1, len(cum)):
            if s <= cum[n] or n == len(cum) - 1:
                seg = cum[n] - cum[n - 1]
                t = 0.0 if seg == 0 else min(1.0, max(0.0, (s - cum[n - 1]) / seg))
                a, b = line[n - 1], line[n]
                return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
        return (line[0][0], line[0][1])

    return cum, at


def points_along(line, step_m):
    """The points of a line every step_m metres from its start, and its end point (step 1 of the method)."""
    cum, at = _walker(line)
    total = cum[-1]
    count = int(total // step_m)
    points = [at(n * step_m) for n in range(count + 1)]
    points.append((line[-1][0], line[-1][1]))
    return points


def steps_along(line, step_m):
    """The steps of a line: (lon, lat of the middle, metres), each step_m long except perhaps the last."""
    cum, at = _walker(line)
    total = cum[-1]
    steps, start = [], 0.0
    while start < total:
        end = min(start + step_m, total)
        lon, lat = at((start + end) / 2)
        steps.append((lon, lat, end - start))
        start = end
    return steps


# ---------------------------------------------------------------- the model

def river_cells(geo, shape, lines, step_m=RIVER_STEP_M):
    """Step 1: the sorted cells (row, col) of the window that hold a point of the river walked every step_m."""
    cells = set()
    for line in lines:
        for lon, lat in points_along(line, step_m):
            r, c = cell_of(geo, lon, lat)
            if 0 <= r < shape[0] and 0 <= c < shape[1]:
                cells.add((r, c))
    return sorted(cells)


def river_levels(dem, cells):
    """Step 2: the level of each river cell, the lowest DEM value of its 3 x 3 cells.

    At the edge of the array only the cells inside it count (a choice; the window is padded 0.01 degrees, so
    no river cell next to a road lies at its edge).
    """
    return np.array([float(dem[max(r - 1, 0):r + 2, max(c - 1, 0):c + 2].min()) for r, c in cells])


def height_above_river(dem, geo, cells, levels):
    """Step 3: every cell's DEM value minus the level of the nearest river cell (straight line, plain metres).

    The distance between two cell centres uses the cosine at their mean latitude. Where two river cells are
    exactly as near, the first in (row, col) order is taken (a choice). Out: a float64 array of dem's shape.
    """
    rows, cols = dem.shape
    lon_c = np.array([cell_centre(geo, 0, c)[0] for c in range(cols)])
    river_lon = np.array([cell_centre(geo, r, c)[0] for r, c in cells])
    river_lat = np.array([cell_centre(geo, r, c)[1] for r, c in cells])
    height = np.empty(dem.shape, dtype=np.float64)
    for r in range(rows):
        lat = cell_centre(geo, r, 0)[1]
        k = M_PER_DEG * np.cos(np.radians((lat + river_lat) / 2))
        d2 = ((lon_c[:, None] - river_lon[None, :]) * k[None, :]) ** 2 + (((lat - river_lat) * M_PER_DEG) ** 2)[None, :]
        nearest = np.argmin(d2, axis=1)
        height[r] = dem[r].astype(np.float64) - levels[nearest]
    return height


def depth_for_rise(height, rise_m):
    """Step 4: rise minus height where that is above 0. A dry cell is 0.0: a result of the model, not unknown."""
    depth = rise_m - height
    return np.where(depth > 0, depth, 0.0)


def connected_water(depth, cells):
    """Step 5: True for a wet cell joined to a wet river cell through wet cells (8 neighbours count)."""
    wet = depth > 0
    kept = np.zeros(depth.shape, dtype=bool)
    todo = deque()
    for r, c in cells:
        if wet[r, c] and not kept[r, c]:
            kept[r, c] = True
            todo.append((r, c))
    rows, cols = depth.shape
    while todo:
        r, c = todo.popleft()
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and wet[nr, nc] and not kept[nr, nc]:
                    kept[nr, nc] = True
                    todo.append((nr, nc))
    return kept


def road_metres(line, depth, geo, step_m=ROAD_STEP_M, deep_from=DEEP_FROM_M):
    """Step 6 for one piece: (metres with depth above 0, metres with depth at or above deep_from), one decimal.

    A step's middle outside the array is refused: the window holds every road piece, so it would be a bug.
    """
    under = deep = 0.0
    for lon, lat, length in steps_along(line, step_m):
        r, c = cell_of(geo, lon, lat)
        if not (0 <= r < depth.shape[0] and 0 <= c < depth.shape[1]):
            raise ValueError(f"A road step at {lon:.5f}, {lat:.5f} lies outside the window")
        d = depth[r, c]
        if d > 0:
            under += length
        if d >= deep_from:
            deep += length
    return round(under, 1), round(deep, 1)


def rows_for_rise(lines, depth, geo):
    """The rows of one rise: {"section", "under_water_m", "deep_m"} for each piece with at least 0.1 m in water.

    In: lines, a mapping of piece id to its line; depth, the kept depth of the window (dry = 0).
    """
    rows = []
    for section, line in lines.items():
        under, deep = road_metres(line, depth, geo)
        if under >= KEEP_FROM_M:
            rows.append({"section": section, "under_water_m": under, "deep_m": deep})
    return rows


# ---------------------------------------------------------------- outputs for the map and for looking

def water_rings(mask, geo, decimals=5):
    """The cells of mask as closed rectangles of [lon, lat]: runs of one row, joined with equal runs below.

    The rectangles follow the cell edges; no cell is left out and none is added.
    """
    off = 0.5 - _offset(geo)    # from a cell's index to its west or north edge, in cells
    open_runs, done = {}, []
    for r in range(mask.shape[0] + 1):
        runs = set()
        if r < mask.shape[0]:
            row = np.concatenate(([False], mask[r], [False]))
            edges = np.flatnonzero(row[1:] != row[:-1])
            runs = {(int(a), int(b)) for a, b in zip(edges[::2], edges[1::2])}
        for run in list(open_runs):
            if run not in runs:
                done.append((open_runs.pop(run), r, run[0], run[1]))
        for run in runs:
            open_runs.setdefault(run, r)
    rings = []
    for r0, r1, c0, c1 in sorted(done):
        west = round(geo["lon0"] + (c0 - off) * geo["dx"], decimals)
        east = round(geo["lon0"] + (c1 - off) * geo["dx"], decimals)
        north = round(geo["lat0"] - (r0 - off) * geo["dy"], decimals)
        south = round(geo["lat0"] - (r1 - off) * geo["dy"], decimals)
        rings.append([[west, south], [east, south], [east, north], [west, north], [west, south]])
    return rings


def _components(mask):
    """The cells of mask grouped into areas joined side or corner (8 neighbours), each a list of (row, col)."""
    seen = np.zeros(mask.shape, dtype=bool)
    areas = []
    for r, c in zip(*np.nonzero(mask)):
        if seen[r, c]:
            continue
        seen[r, c] = True
        area, todo = [], deque([(int(r), int(c))])
        while todo:
            cr, cc = todo.popleft()
            area.append((cr, cc))
            for nr, nc in ((cr + dr, cc + dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1)):
                if 0 <= nr < mask.shape[0] and 0 <= nc < mask.shape[1] and mask[nr, nc] and not seen[nr, nc]:
                    seen[nr, nc] = True
                    todo.append((nr, nc))
        areas.append(area)
    return areas


def _loops(cells):
    """The closed outlines of a set of cells, as lists of grid corners (row edge, col edge), corners only."""
    members = set(cells)
    following = {}
    for r, c in cells:
        # The sides of a cell that face a cell outside the set, each walked clockwise around the cell.
        if (r - 1, c) not in members:
            following.setdefault((r, c), []).append((r, c + 1))
        if (r, c + 1) not in members:
            following.setdefault((r, c + 1), []).append((r + 1, c + 1))
        if (r + 1, c) not in members:
            following.setdefault((r + 1, c + 1), []).append((r + 1, c))
        if (r, c - 1) not in members:
            following.setdefault((r + 1, c), []).append((r, c))
    loops = []
    while following:
        # Start where only one side leaves, so that the first step is never a choice.
        start = next((v for v, ends in following.items() if len(ends) == 1), next(iter(following)))
        loop, here, heading = [start], start, None
        while True:
            ends = following[here]
            nxt = ends[0]
            if len(ends) > 1 and heading is not None:
                # Two cells that touch at this corner only: turn left, onto the other cell, so that cells joined
                # at a corner share one outline (the interior lies to the right of the walk).
                left = (-heading[1], heading[0])
                nxt = next((e for e in ends if (e[0] - here[0], e[1] - here[1]) == left), nxt)
            ends.remove(nxt)
            if not ends:
                del following[here]
            heading = (nxt[0] - here[0], nxt[1] - here[1])
            if nxt == start:
                break
            loop.append(nxt)
            here = nxt
        # Keep the corners only: drop a point that lies on the straight line of its two neighbours.
        corners = [p for n, p in enumerate(loop)
                   if (loop[n - 1][0] - p[0]) * (loop[(n + 1) % len(loop)][1] - p[1])
                   != (loop[n - 1][1] - p[1]) * (loop[(n + 1) % len(loop)][0] - p[0])]
        loops.append(corners)
    return loops


def water_outlines(mask, geo, decimals=5):
    """The cells of mask as closed rings of [lon, lat] along the cell edges, for the "water" block of map.json.

    An area of cells joined side or corner with a single outline becomes one ring. An area with a dry island inside it
    (more than one outline) becomes rectangles (water_rings), because the page fills each ring and a ring
    around the island would cover it. No cell is left out and none is added.
    """
    off = 0.5 - _offset(geo)
    rings = []
    for area in _components(mask):
        loops = _loops(area)
        if len(loops) == 1:
            ring = [[round(geo["lon0"] + (j - off) * geo["dx"], decimals),
                     round(geo["lat0"] - (i - off) * geo["dy"], decimals)] for i, j in loops[0]]
            rings.append(ring + [ring[0]])
        else:
            part = np.zeros(mask.shape, dtype=bool)
            part[tuple(np.array(area).T)] = True
            rings += water_rings(part, geo, decimals)
    return rings


def picture(path, dem, depth, geo, river_lines, road_lines, scale=1):
    """A PNG of the window for looking: ground shaded grey by height, water blue (darker = deep), river, roads."""
    low, high = np.percentile(dem, 1), np.percentile(dem, 99)
    grey = (np.clip((dem - low) / (high - low), 0, 1) * 160 + 70).astype(np.uint8)
    rgb = np.stack([grey, grey, grey], axis=-1)
    rgb[(depth > 0) & (depth < DEEP_FROM_M)] = (120, 180, 255)
    rgb[depth >= DEEP_FROM_M] = (20, 70, 200)
    image = Image.fromarray(rgb, "RGB")
    if scale != 1:
        image = image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(image)
    edge = 0.5 - _offset(geo)    # image pixels start at the cell edge; a PixelIsPoint tie point is a centre

    def xy(p):
        return (((p[0] - geo["lon0"]) / geo["dx"] + edge) * scale,
                ((geo["lat0"] - p[1]) / geo["dy"] + edge) * scale)

    for line in road_lines:
        draw.line([xy(p) for p in line], fill=(250, 250, 250), width=1)
    for line in river_lines:
        draw.line([xy(p) for p in line], fill=(0, 200, 255), width=2)
    image.save(path)


# ---------------------------------------------------------------- the command line

def main(arguments=None):
    """Read the tile and the scenario folder, run the model for each rise, write the outputs."""
    # __doc__ is None under python -OO; the help then has no description line.
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0] if __doc__ else None)
    parser.add_argument("scenario")
    parser.add_argument("out")
    parser.add_argument("--tiles", nargs="+", required=True,
                        help="the DEM tiles that cover the window, one column of 1 x 1 degree tiles")
    parser.add_argument("--rises", type=float, nargs="+", default=[1.0, 2.0, 3.0])
    parser.add_argument("--river", default="Yantra", help="name_latin of the river under 'rivers' of map.json")
    args = parser.parse_args(arguments)
    scenario, out = Path(args.scenario), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    network = json.loads((scenario / "network.json").read_text(encoding="utf-8"))
    map_file = json.loads((scenario / "map.json").read_text(encoding="utf-8"))
    lines = {p["id"]: map_file["sections"][p["section"]] for p in network["pieces"]}
    rivers = [line for river in map_file["rivers"] if river.get("name_latin") == args.river for line in river["lines"]]
    if not rivers:
        raise ValueError(f"map.json has no river named {args.river!r}")

    Image.MAX_IMAGE_PIXELS = None    # a tile is 3600 x 3600 cells, above Pillow's guard against huge images
    read = []
    for path in args.tiles:
        with Image.open(path) as image:
            if not isinstance(image, TiffImagePlugin.TiffImageFile):
                raise ValueError(f"{path} is not a GeoTIFF; its georeferencing cannot be read")
            read.append((read_georeferencing(image.tag_v2), np.asarray(image)))
    geo_tile, tile = mosaic(read)
    window = window_of(lines.values())
    covered = (geo_tile["lon0"], geo_tile["lat0"] - tile.shape[0] * geo_tile["dy"],
               geo_tile["lon0"] + tile.shape[1] * geo_tile["dx"], geo_tile["lat0"])
    if not (covered[0] <= window[0] and covered[1] <= window[1] and window[2] <= covered[2] and window[3] <= covered[3]):
        raise ValueError(f"The tiles cover {covered}, not the whole window {window}: name the missing tile")
    (r0, r1, c0, c1), geo = crop(geo_tile, tile.shape, window)
    dem = tile[r0:r1, c0:c1].astype(np.float64)
    if not np.isfinite(dem).all():
        raise ValueError("The window holds cells without a height; the method has no rule for them")

    cells = river_cells(geo, dem.shape, rivers)
    levels = river_levels(dem, cells)
    height = height_above_river(dem, geo, cells, levels)

    result = {
        "georeferencing": {**geo_tile, "grid_shape": list(tile.shape),
                           "tiles": [{"file": Path(path).name, "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                                      "lon0": geo["lon0"], "lat0": geo["lat0"], "raster_type": geo["raster_type"],
                                      "pixel_is": geo["pixel_is"]} for path, (geo, _) in zip(args.tiles, read)]},
        "window": {"lon_min": window[0], "lat_min": window[1], "lon_max": window[2], "lat_max": window[3],
                   "cells": [r1 - r0, c1 - c0], "tile_rows": [r0, r1], "tile_cols": [c0, c1]},
        "river_cells": len(cells),
        "rises": {}, "wet_cells": {}, "deep_cells": {},
    }
    water = {}
    for rise in args.rises:
        key = f"{rise:g}"
        depth = depth_for_rise(height, rise)
        depth = np.where(connected_water(depth, cells), depth, 0.0)
        result["rises"][key] = rows_for_rise(lines, depth, geo)
        result["wet_cells"][key] = int((depth > 0).sum())
        result["deep_cells"][key] = int((depth >= DEEP_FROM_M).sum())
        water[key] = {"deep": water_outlines(depth >= DEEP_FROM_M, geo),
                      "shallow": water_outlines((depth > 0) & (depth < DEEP_FROM_M), geo)}
        picture(out / f"rise-{key}m.png", dem, depth, geo, rivers, lines.values())
    (out / "rows.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    (out / "water.json").write_text(json.dumps(water), encoding="utf-8")
    for key in result["rises"]:
        print(f"rise {key} m: {result['wet_cells'][key]} wet cells, {len(result['rises'][key])} pieces with water, "
              f"{len(water[key]['deep'])} deep and {len(water[key]['shallow'])} shallow rings")


if __name__ == "__main__":
    main()
