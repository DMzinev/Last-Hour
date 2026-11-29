"""The elevation.json of a scenario folder: heights of road steps above the river (requirement P4, docs/SPEC.md 4.3).

Purpose:  give the engine (ivan/engine/elevation.py) the heights it needs to compute the water of a what-if river
          rise itself: per road piece, one entry per step of about 5 m with the step's height above the nearest
          river cell and the smallest river rise at which water joined to the river reaches it.
Data in:  Copernicus DEM GLO-30 tiles (1 arc-second float32 GeoTIFFs; a SURFACE model, so buildings, trees and
          bridge decks stand in it as high ground); the lines under "rivers" and "sections" of the folder's
          map.json (OpenStreetMap; network.json holds only the two junctions of a piece, not its line);
          network.json for the list of pieces.
Data out: elevation.json in the form of docs/SPEC.md section 4.3; optionally water.json, the wet cells of chosen
          rises as rectangles in the form of the "water" block of map.json.

The method (stated by the team on 29 Nov 2026; followed to the letter, its simplifications kept):
  1. The tiles are joined into one grid over the window: the box of all road lines, widened by 0.01 degree.
  2. River cells: every cell holding a point of a river line walked in 10 m steps. 1 degree of latitude is
     111,320 m, 1 degree of longitude 111,320 m x cos(latitude): a plain scale, not a geodesic.
  3. River level of a river cell: the lowest elevation of its 3 x 3 cells (the water surface, not a bank or deck).
  4. Height above the river of every cell: its elevation minus the level of the NEAREST river cell (straight line
     between cell centres). No flow routing.
  5. Reached-at rise of every cell: the smallest rise R at which the cell is joined to a river cell through cells
     whose height above the river is below R (8 neighbours).
  6. Road pieces walked in 5 m steps (the last shorter); a step counts with its own length and takes the cell of
     its middle point.

What it cannot say: 30 m cells with a vertical error of a few metres, so it shows which low stretches go under
first as the river rises, not the depth at one bridge; a bridge deck is not told from the water under it;
tributaries not drawn in map.json, sewers, levees and walls are not in it. Checked against two real events on
29 Nov 2026 it did not pass as a depth source; it is an illustration, not a validated depth, not a return period.

Run (the tiles are downloaded data: run with -I, from a folder that is not the tiles'):
    python3 -I dimitar/data/elevation_file.py <scenario folder> <elevation.json> --tiles <tile.tif> ... \
        [--max-rise 5] [--water water.json --rises 1 2 3]

numpy and Pillow only.
"""

import argparse
import heapq
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, TiffImagePlugin

M_PER_DEG = 111320.0     # metres per degree of latitude, as the method states (a plain scale, not a geodesic)
RIVER_STEP_M = 10.0      # method step 2
ROAD_STEP_M = 5.0        # method step 6; also "step_m" of the file
MAX_RISE_M = 5.0         # the highest rise the file serves ("max_rise_m"); steps reached higher are left out
WINDOW_PAD_DEG = 0.01    # method step 1
DEEP_FROM_M = 0.3        # depth from which a metre counts as deep (flood.json's depth_limit_m), for water.json
DECIMALS_M = 2           # heights and lengths in the file to 0.01 m
DECIMALS_DEG = 5         # ring corners in water.json, as the other rings of map.json (about 1 m)

# GeoTIFF tags: ModelPixelScale, ModelTiepoint, the GeoKey directory; GeoKey 1025 is GTRasterTypeGeoKey.
TAG_SCALE, TAG_TIEPOINT, TAG_GEOKEYS, KEY_RASTER_TYPE = 33550, 33922, 34735, 1025
PIXEL_IS_POINT = 2


def read_georeferencing(tags):
    """The corner and cell size of a north-up GeoTIFF in degrees, from the file's own tags.

    In:  tags  a mapping of tag number to value (Pillow's tag_v2, or a dict in a test)
    Out: {"west", "north", "dlon", "dlat"}: the outer corner of cell (row 0, col 0) and the cell size.
    With PixelIsPoint (GeoKey 1025 = 2, as in the Copernicus DEM) the tie point is the CENTRE of cell (0, 0), so
    the corner lies half a cell west and north of it; otherwise the tie point is the corner.
    """
    dlon, dlat = float(tags[TAG_SCALE][0]), float(tags[TAG_SCALE][1])
    tie = tags[TAG_TIEPOINT]
    if tie[0] != 0 or tie[1] != 0:
        raise ValueError(f"the tie point is at raster ({tie[0]}, {tie[1]}), not (0, 0); not handled")
    keys = tags.get(TAG_GEOKEYS) or ()
    raster_type = None
    for at in range(4, len(keys) - 3, 4):           # entries of 4 after the header of 4
        if keys[at] == KEY_RASTER_TYPE:
            raster_type = keys[at + 3]
    west, north = float(tie[3]), float(tie[4])
    if raster_type == PIXEL_IS_POINT:
        west, north = west - dlon / 2, north + dlat / 2
    return {"west": west, "north": north, "dlon": dlon, "dlat": dlat}


def cell_of(geo, lon, lat):
    """(row, col) of the cell that holds a point; it may lie outside the grid (the caller checks)."""
    return math.floor((geo["north"] - lat) / geo["dlat"]), math.floor((lon - geo["west"]) / geo["dlon"])


def cell_centre(geo, row, col):
    """(lon, lat) of the centre of a cell."""
    return geo["west"] + (col + 0.5) * geo["dlon"], geo["north"] - (row + 0.5) * geo["dlat"]


def read_tile(path):
    """(elevation array, georeferencing) of one GeoTIFF tile. A NoData value, if the file states one, is NaN."""
    Image.MAX_IMAGE_PIXELS = None                    # a tile is 3600 x 3600 cells; Pillow would refuse it
    with Image.open(path) as image:
        if not isinstance(image, TiffImagePlugin.TiffImageFile):
            raise ValueError(f"{path} is not a GeoTIFF; its georeferencing cannot be read")
        tags = image.tag_v2
        geo = read_georeferencing(tags)
        nodata = tags.get(42113)
        dem = np.asarray(image, dtype=np.float32).copy()
    if nodata is not None:
        dem[dem == float(str(nodata).strip("\x00"))] = np.nan
    return dem, geo


def join_tiles(tiles, west, south, east, north):
    """One grid over a window, the cells taken from tiles of the same cell size and alignment.

    In:  tiles  [(array, geo), ...]; west, south, east, north  the window in degrees
    Out: (array, geo): every cell that the window touches; a cell no tile holds is NaN (unknown, never 0).
    """
    first = tiles[0][1]
    dlon, dlat = first["dlon"], first["dlat"]
    for _, geo in tiles:
        if (geo["dlon"], geo["dlat"]) != (dlon, dlat):
            raise ValueError("the tiles have different cell sizes")
        for key, size in (("west", dlon), ("north", dlat)):
            offset = (geo[key] - first[key]) / size
            if abs(offset - round(offset)) > 1e-6:
                raise ValueError("the tiles are not on one grid")
    top, left = cell_of(first, west, north)
    bottom, right = cell_of(first, east, south)
    grid = {"west": first["west"] + left * dlon, "north": first["north"] - top * dlat, "dlon": dlon, "dlat": dlat}
    dem = np.full((bottom - top + 1, right - left + 1), np.nan, dtype=np.float32)
    for array, geo in tiles:
        row0 = round((geo["north"] - grid["north"]) / dlat) * -1   # the grid row of the tile's row 0
        col0 = round((geo["west"] - grid["west"]) / dlon)
        rows = slice(max(row0, 0), min(row0 + array.shape[0], dem.shape[0]))
        cols = slice(max(col0, 0), min(col0 + array.shape[1], dem.shape[1]))
        if rows.start < rows.stop and cols.start < cols.stop:
            dem[rows, cols] = array[rows.start - row0:rows.stop - row0, cols.start - col0:cols.stop - col0]
    return dem, grid


def window_of(lines, pad=WINDOW_PAD_DEG):
    """(west, south, east, north) of the box around all points of the lines, widened by pad degrees."""
    lons = [point[0] for line in lines for point in line]
    lats = [point[1] for line in lines for point in line]
    return min(lons) - pad, min(lats) - pad, max(lons) + pad, max(lats) + pad


def metres(a, b):
    """Straight-line metres between two (lon, lat) points by the method's plain scale, cos of the mean latitude."""
    across = (b[0] - a[0]) * M_PER_DEG * math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot(across, (b[1] - a[1]) * M_PER_DEG)


def _at_distance(line, cumulative, distance):
    """The (lon, lat) point that lies `distance` metres along a line whose vertex distances are `cumulative`."""
    for at in range(1, len(line)):
        if distance <= cumulative[at] or at == len(line) - 1:
            leg = cumulative[at] - cumulative[at - 1]
            share = 0.0 if leg == 0 else (distance - cumulative[at - 1]) / leg
            a, b = line[at - 1], line[at]
            return a[0] + share * (b[0] - a[0]), a[1] + share * (b[1] - a[1])
    return tuple(line[0])


def _cumulative(line):
    cumulative = [0.0]
    for a, b in zip(line, line[1:]):
        cumulative.append(cumulative[-1] + metres(a, b))
    return cumulative


def river_cells(geo, shape, lines, step_m=RIVER_STEP_M):
    """Method step 2: the cells holding a point of a river line walked in step_m steps (both ends included).

    Out: sorted list of (row, col) inside the grid; points outside the grid are not cells of it.
    """
    cells = set()
    for line in lines:
        cumulative = _cumulative(line)
        count = math.floor(cumulative[-1] / step_m)
        distances = [n * step_m for n in range(count + 1)] + [cumulative[-1]]
        for distance in distances:
            row, col = cell_of(geo, *_at_distance(line, cumulative, distance))
            if 0 <= row < shape[0] and 0 <= col < shape[1]:
                cells.add((row, col))
    return sorted(cells)


def river_levels(dem, cells):
    """Method step 3: the level of each river cell, the lowest elevation of its 3 x 3 cells (clipped at the edge).

    NaN cells are skipped; a river cell whose 3 x 3 holds no known value has the level NaN.
    """
    levels = []
    for row, col in cells:
        block = dem[max(row - 1, 0):row + 2, max(col - 1, 0):col + 2]
        levels.append(float(np.nanmin(block)) if np.any(~np.isnan(block)) else math.nan)
    return levels


def height_above_river(dem, geo, cells, levels, rows_per_block=4):
    """Method step 4: every cell's elevation minus the level of its nearest river cell, in metres.

    The distance between cell centres uses the plain scale with cos of the measuring cell's latitude (over a
    window of 0.4 degree this moves a distance by well under 1 %). Ties go to the first river cell in row
    order. Brute force over all river cells, a few rows at a time, so it is exact; a NaN cell stays NaN.
    """
    river_lon = np.array([cell_centre(geo, r, c)[0] for r, c in cells])
    river_lat = np.array([cell_centre(geo, r, c)[1] for r, c in cells])
    river_level = np.array(levels, dtype=np.float64)
    rows, cols = dem.shape
    lons = geo["west"] + (np.arange(cols) + 0.5) * geo["dlon"]
    height = np.full(dem.shape, np.nan)
    for top in range(0, rows, rows_per_block):
        block_rows = np.arange(top, min(top + rows_per_block, rows))
        lats = geo["north"] - (block_rows + 0.5) * geo["dlat"]
        for at, lat in zip(block_rows, lats):
            dx = (lons[:, None] - river_lon[None, :]) * math.cos(math.radians(lat))
            dy = lat - river_lat[None, :]
            nearest = np.argmin(dx * dx + dy * dy, axis=1)
            height[at] = dem[at] - river_level[nearest]
    return height


def reached_at(height, cells, max_rise=MAX_RISE_M):
    """Method step 5: per cell, the smallest river rise at which water joined to a river cell reaches it.

    In:  height  heights above the river (NaN = unknown); cells  the river cells; max_rise  where to stop
    Out: an array of the same shape; infinity where no rise up to max_rise reaches the cell (and on every
         unknown cell, which water never crosses). A priority queue from the river cells: each cell takes the
         larger of its own height and the smallest value by which a neighbour (of 8) reaches it, so the value
         is never below the cell's own height. A river cell starts at its own height.
    """
    reached = np.full(height.shape, np.inf)
    queue = []
    for row, col in cells:
        own = height[row, col]
        if not np.isnan(own) and own < reached[row, col]:
            reached[row, col] = own
            heapq.heappush(queue, (float(own), row, col))
    rows, cols = height.shape
    while queue:
        value, row, col = heapq.heappop(queue)
        if value > reached[row, col]:
            continue                                  # an older, larger entry of a cell already settled
        if value > max_rise:
            break
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                r, c = row + dr, col + dc
                if (dr or dc) and 0 <= r < rows and 0 <= c < cols and not np.isnan(height[r, c]):
                    candidate = max(value, float(height[r, c]))
                    if candidate < reached[r, c]:
                        reached[r, c] = candidate
                        heapq.heappush(queue, (candidate, r, c))
    reached[reached > max_rise] = np.inf
    return reached


def road_steps(line, step_m=ROAD_STEP_M):
    """Method step 6: (length_m, lon, lat) of each step of step_m along a line, the point being its middle.

    The last step is shorter. A remainder that would round to 0.00 m joins the step before, so that no step of
    the file has a length of 0 (which the engine refuses) and no metre is lost.
    """
    cumulative = _cumulative(line)
    total = cumulative[-1]
    count = max(1, math.ceil(total / step_m))
    if count > 1 and round(total - (count - 1) * step_m, DECIMALS_M) == 0:
        count -= 1
    steps = []
    for n in range(count):
        start = n * step_m
        end = total if n == count - 1 else start + step_m
        lon, lat = _at_distance(line, cumulative, (start + end) / 2)
        steps.append((end - start, lon, lat))
    return steps


def piece_steps(line, geo, height, reached, max_rise=MAX_RISE_M):
    """The entries of one piece for elevation.json: [length_m, height_above_river_m, reached_at_rise_m] per step
    reached at or below max_rise, in order, to 0.01 m. A step outside the grid or on an unknown cell is not
    listed: the file has nothing to say of it (unknown, never dry)."""
    entries = []
    for length, lon, lat in road_steps(line):
        row, col = cell_of(geo, lon, lat)
        if not (0 <= row < height.shape[0] and 0 <= col < height.shape[1]):
            continue
        value = reached[row, col]
        if not math.isfinite(value) or round(float(value), DECIMALS_M) > max_rise:
            continue
        entries.append([round(length, DECIMALS_M), round(float(height[row, col]), DECIMALS_M),
                        round(float(value), DECIMALS_M)])
    return entries


def elevation_pieces(lines, geo, height, reached, max_rise=MAX_RISE_M):
    """{piece id: entries} for every piece with at least one listed step; a piece with none is left out."""
    pieces = {}
    for piece, line in lines.items():
        entries = piece_steps(line, geo, height, reached, max_rise)
        if entries:
            pieces[piece] = entries
    return pieces


def elevation_document(pieces, source, what, max_rise=MAX_RISE_M):
    """The content of elevation.json (docs/SPEC.md 4.3). Every figure is Modelled: heights of a surface model."""
    whole = int(max_rise) if float(max_rise).is_integer() else max_rise
    return {"label": "Modelled", "source": source, "what": what, "step_m": int(ROAD_STEP_M),
            "max_rise_m": whole, "pieces": pieces}


def _ring(geo, top, bottom, left, right, decimals):
    """A closed ring around the cells top..bottom (rows) x left..right (cols), corners rounded."""
    west = round(geo["west"] + left * geo["dlon"], decimals)
    east = round(geo["west"] + (right + 1) * geo["dlon"], decimals)
    north = round(geo["north"] - top * geo["dlat"], decimals)
    south = round(geo["north"] - (bottom + 1) * geo["dlat"], decimals)
    return [[west, north], [east, north], [east, south], [west, south], [west, north]]


def _rectangles(mask):
    """Rectangles (top, bottom, left, right) covering exactly the True cells: the runs of each row, then the same
    run in the rows right under it merged into one. Nothing is dropped and nothing is added."""
    open_runs, done = {}, []
    for row in range(mask.shape[0]):
        runs, col = [], 0
        cells = mask[row]
        while col < mask.shape[1]:
            if cells[col]:
                start = col
                while col < mask.shape[1] and cells[col]:
                    col += 1
                runs.append((start, col - 1))
            else:
                col += 1
        still = {}
        for run in runs:
            still[run] = open_runs.pop(run, row)    # the row where this run began
        done += [(top, row - 1, left, right) for (left, right), top in open_runs.items()]
        open_runs = still
    done += [(top, mask.shape[0] - 1, left, right) for (left, right), top in open_runs.items()]
    return sorted(done)


def water_rings(height, reached, geo, rise, deep_from=DEEP_FROM_M, decimals=DECIMALS_DEG):
    """{"deep": rings, "shallow": rings} of the cells under water at a rise, as the engine reads elevation.json:
    a cell is under water when reached_at < rise, its depth is rise - height, deep from deep_from (rounded to 6
    places first, as the engine does, so that float noise does not make a depth of exactly the limit shallow)."""
    wet = reached < rise
    depth = np.round(rise - height, 6)
    deep = wet & (depth >= deep_from)
    shallow = wet & ~deep
    return {"deep": [_ring(geo, top, bottom, left, right, decimals)
                     for top, bottom, left, right in _rectangles(deep)],
            "shallow": [_ring(geo, top, bottom, left, right, decimals)
                        for top, bottom, left, right in _rectangles(shallow)]}


def river_lines(map_file):
    """Every line under "rivers" of map.json."""
    return [line for river in map_file.get("rivers") or [] for line in river["lines"]]


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Write elevation.json of a scenario folder (requirement P4).")
    parser.add_argument("folder", type=Path, help="the scenario folder (network.json, map.json)")
    parser.add_argument("output", type=Path, help="the elevation.json to write")
    parser.add_argument("--tiles", type=Path, nargs="+", required=True, help="Copernicus DEM GLO-30 GeoTIFFs")
    parser.add_argument("--max-rise", type=float, default=MAX_RISE_M)
    parser.add_argument("--source", required=True, help="the text of the file's source")
    parser.add_argument("--what", required=True, help="the text of the file's what")
    parser.add_argument("--water", type=Path, help="also write water.json, rings per rise")
    parser.add_argument("--rises", type=float, nargs="*", default=[], help="rises in metres for --water")
    parser.add_argument("--arrays", type=Path, help="also save the grid arrays (.npz) for checking")
    args = parser.parse_args(arguments)

    network = json.loads((args.folder / "network.json").read_text(encoding="utf-8"))
    map_file = json.loads((args.folder / "map.json").read_text(encoding="utf-8"))
    lines = {piece["id"]: map_file["sections"][piece["section"]] for piece in network["pieces"]}
    dem, geo = join_tiles([read_tile(path) for path in args.tiles], *window_of(lines.values()))
    cells = river_cells(geo, dem.shape, river_lines(map_file))
    height = height_above_river(dem, geo, cells, river_levels(dem, cells))
    reached = reached_at(height, cells, args.max_rise)
    pieces = elevation_pieces(lines, geo, height, reached, args.max_rise)
    document = elevation_document(pieces, args.source, args.what, args.max_rise)
    args.output.write_text(json.dumps(document, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"grid {dem.shape} cells, {int(np.isnan(dem).sum())} unknown; {len(cells)} river cells; "
          f"{len(pieces)} of {len(lines)} pieces, {sum(len(s) for s in pieces.values())} steps")
    if args.water:
        water = {f"rise-{rise:g}m": water_rings(height, reached, geo, rise) for rise in args.rises}
        args.water.write_text(json.dumps(water, separators=(",", ":")) + "\n", encoding="utf-8")
        for date, block in water.items():
            print(f"{date}: {len(block['deep'])} deep and {len(block['shallow'])} shallow rings")
    if args.arrays:
        np.savez_compressed(args.arrays, dem=dem, height=height, reached=reached, cells=np.array(cells),
                            geo=np.array([geo["west"], geo["north"], geo["dlon"], geo["dlat"]]))


if __name__ == "__main__":
    main()
