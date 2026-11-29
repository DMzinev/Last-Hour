"""Add the background of the map to map.json of a scenario folder that is already built.

    python -X utf8 dimitar/data/map_extras.py dimitar/scenarios/evros-2026

What it does: reads map.json, network.json and places.json of the folder, and the saved answers of
OpenStreetMap that the recipe of the scenario names (block "map_extras" of
dimitar/data/recipes/<name of the folder>.json), and ADDS these keys to map.json:

    road_classes        {OpenStreetMap road type: [section ids]}    every drawn section exactly once
    road_refs           {road number in Latin letters: [section ids]}
    road_refs_original  {road number in Latin letters: the number as network.json writes it}, where they differ
    bridges             [section ids]                               drawn sections whose piece is a bridge
    place_info          {place id: {name, name_local, kind}}        from places.json
    rivers              [{name, name_latin, kind, lines}]           from saved answers on disk, cut to the box
    border              [line, ...]                                 the state border inside the box
    road_labels         [{text, position, road_class}]              one point about every 10 km of a number
    backdrop_note       text: what is drawn, what is not, source and licence
    settled             [ring, ...]                                 the outlines of the settled area, from the population grid
    settled_note        text: what "settled" is, and what it is not

Reads:  the three files of the folder; the recipe; the saved answers and the tile of the population
        grid named by the recipe.
Writes: map.json of the folder, and nothing else. No server is asked.

It does not build the folder anew. The keys that map.json already has (label, source, sections,
water, places, mapped_area) keep their text byte for byte: the step proves it before it writes and
stops if it cannot. network.json, places.json and every other file of the folder are only read.
Running it twice gives the same file.

Nothing is assumed: a class, a number, a name and a line come from a file. What a file does not
hold is not drawn, and "backdrop_note" (written in the recipe) says so.

"The box" is the smallest and the largest longitude and latitude of the lines of "sections" and of
"mapped_area" of map.json. Rivers, border and the settled area are cut to it.

"settled" is a drawing of a model: the cells of the population grid that hold at least a given
number of people, joined into areas. The number is the team's own choice for drawing (block
"settled" of "map_extras" in the recipe). It is not a map of buildings and no number of people is
taken from it here.
"""

import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pyproj
import rasterio
import rasterio.errors
import rasterio.features
import rasterio.windows
import shapely
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box, shape
from shapely.ops import linemerge, unary_union

WGS84 = "EPSG:4326"

# The keys this step owns. Every other key of map.json is left as it is.
EXTRA_KEYS = ("road_classes", "road_refs", "road_refs_original", "bridges", "place_info",
              "rivers", "border", "road_labels", "backdrop_note", "settled", "settled_note")
# A key the step writes only where the recipe has it, right after the key it explains: the full note
# under the map, for a folder whose "backdrop_note" is a short line (Evros, 29 Nov 2026).
OPTIONAL_KEYS = ("backdrop_note_long",)

# The population grid that "settled" is drawn from. The name of the product stands here once; the
# year of its estimate, the threshold and the tile come from the recipe, the size of a cell from the tile.
GRID_PRODUCT = "GHS-POP R2023A"
GRID_MAKER = "the European Commission's Joint Research Centre"
# What the block "settled" of the recipe may leave out.
SETTLED_DEFAULTS = {"min_people_per_cell": 5, "min_area_m2": 20000, "simplify_m": 40}

# How the file is laid out: build_scenario.py writes map.json with two open levels and three for
# "water". The new keys: one class, number, place, river, border line or label per line.
LEVELS = 2
PER_KEY = {"water": 3, "bridges": 0}

# The order of the classes in "road_classes" (the most important road first); a class that is not
# in this list comes after them, by its name.
ROAD_ORDER = ["motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link",
              "secondary", "secondary_link", "tertiary", "tertiary_link", "unclassified",
              "residential", "living_street", "pedestrian"]

PLACE_KINDS = ("city", "town", "village", "hamlet")
WATER_KINDS = ("river", "stream")

# Greek capital letters of a road number, written in Latin letters. Of these only Α, Ε, Ο and Π
# stand in the road numbers of the folders built so far ("Α21", "ΕΠ14"); the others are the usual
# letter-for-letter spelling and were not needed yet.
GREEK_TO_LATIN = {
    "Α": "A", "Β": "B", "Γ": "G", "Δ": "D", "Ε": "E", "Ζ": "Z", "Η": "I", "Θ": "TH", "Ι": "I",
    "Κ": "K", "Λ": "L", "Μ": "M", "Ν": "N", "Ξ": "X", "Ο": "O", "Π": "P", "Ρ": "R", "Σ": "S",
    "Τ": "T", "Υ": "Y", "Φ": "F", "Χ": "CH", "Ψ": "PS", "Ω": "O",
}


# ---------------------------------------------------------------- the text of the file

def pretty(value, levels, pad="", per_key=None):
    """JSON text in which the outer `levels` levels get one line per entry.

    The same function as pretty() of build_scenario.py, copied so that this step does not load the
    road library (ten seconds); test_map_extras.py checks that the two give the same text.
    Input: a value; how many levels to open up; per_key = another number of levels for the
    entries of this dict. Output: the text.
    """
    if levels <= 0 or not isinstance(value, (dict, list)) or not value:
        return json.dumps(value, ensure_ascii=False, allow_nan=False)
    inner = pad + "  "
    if isinstance(value, dict):
        body = [f"{inner}{json.dumps(k, ensure_ascii=False)}: "
                f"{pretty(v, (per_key or {}).get(k, levels - 1), inner)}" for k, v in value.items()]
        return "{\n" + ",\n".join(body) + "\n" + pad + "}"
    body = [inner + pretty(v, levels - 1, inner) for v in value]
    return "[\n" + ",\n".join(body) + "\n" + pad + "]"


def text_with_extras(old_text, extras):
    """The new text of map.json: the old keys as they are, then the new keys.

    Input: old_text = the file as it is (line ends as "\\n"); extras = the new keys.
    Output: the new text (line ends as "\\n").
    It stops with an error when the text of the old keys would change in any byte.
    """
    stored = json.loads(old_text)
    base = {k: v for k, v in stored.items() if k not in EXTRA_KEYS and k not in OPTIONAL_KEYS}
    base_text = pretty(base, LEVELS, per_key=PER_KEY)
    kept = base_text[:-len("\n}")]              # the old keys, up to the last value
    if len(base) == len(stored):
        if base_text + "\n" != old_text:
            raise ValueError("map.json is not laid out as build_scenario.py writes it: this step would "
                             "change the text of its keys, so nothing was written")
    elif not old_text.startswith(kept + ",\n"):
        raise ValueError("map.json has the new keys already, but the text before them is not what "
                         "build_scenario.py writes: nothing was written")
    new_text = pretty({**base, **extras}, LEVELS, per_key=PER_KEY) + "\n"
    if not new_text.startswith(kept + ",\n"):
        raise ValueError("The text of the old keys of map.json would change: nothing was written")
    return new_text


def old_keys_text(text):
    """The part of the text of map.json that holds the keys this step does not own (for a comparison)."""
    stored = json.loads(text)
    base = {k: v for k, v in stored.items() if k not in EXTRA_KEYS and k not in OPTIONAL_KEYS}
    return pretty(base, LEVELS, per_key=PER_KEY)[:-len("\n}")]


# ---------------------------------------------------------------- positions

def box_of(map_file):
    """The box of the map: (west, south, east, north) of the lines of "sections" and of "mapped_area"."""
    spots = [spot for line in map_file["sections"].values() for spot in line]
    spots += [spot for ring in map_file.get("mapped_area") or [] for spot in ring]
    if not spots:
        raise ValueError("map.json has no line and no mapped area: there is no box to cut to")
    lons = [s[0] for s in spots]
    lats = [s[1] for s in spots]
    return min(lons), min(lats), max(lons), max(lats)


def movers(metric_crs):
    """Two functions for shapely.transform: longitude/latitude to metres, and back."""
    there = pyproj.Transformer.from_crs(WGS84, metric_crs, always_xy=True)
    back = pyproj.Transformer.from_crs(metric_crs, WGS84, always_xy=True)

    def to_metric(xy):
        return np.column_stack(there.transform(xy[:, 0], xy[:, 1]))

    def to_lonlat(xy):
        return np.column_stack(back.transform(xy[:, 0], xy[:, 1]))

    return to_metric, to_lonlat


def line_parts(geometry):
    """The lines of any shape, as a list (points and empty shapes are left out)."""
    if geometry is None or geometry.is_empty:
        return []
    if geometry.geom_type == "LineString":
        return [geometry] if geometry.length > 0 else []
    if hasattr(geometry, "geoms"):
        return [part for g in geometry.geoms for part in line_parts(g)]
    return []


def joined(lines):
    """Join lines that meet end to end. Output: a list of lines, the longest first."""
    lines = [line for line in lines if line.length > 0]
    if not lines:
        return []
    runs = line_parts(linemerge(MultiLineString(lines)))
    return sorted(runs, key=lambda run: (-round(run.length, 6), run.coords[0], run.coords[-1]))


def lines_out(lines_lonlat, simplify_m, decimals, to_metric, to_lonlat, bounds):
    """Lines ready for map.json: simplified in metres, rounded, as lists of [longitude, latitude].

    Input: lines in longitude and latitude that lie inside the box; the tolerance in metres; the
    number of decimals; the two functions of movers(); bounds = the box.
    Output: a list of lines. A line that shrinks to one point is left out. A rounded value never
    leaves the box, because the sides of the box are rounded values themselves.
    """
    west, south, east, north = bounds
    out = []
    for line in lines_lonlat:
        metric = shapely.transform(line, to_metric).simplify(simplify_m)
        points = []
        for lon, lat in shapely.transform(metric, to_lonlat).coords:
            point = [min(max(round(lon, decimals), west), east), min(max(round(lat, decimals), south), north)]
            if not points or points[-1] != point:
                points.append(point)
        if len(points) >= 2:
            out.append(points)
    return out


# ---------------------------------------------------------------- roads and places

def latin_ref(ref: str, prefixes_dropped=()):
    """One road number in Latin letters and digits.

    Input: the number as network.json writes it ("ΕΟ51", "Α21", "9901"); prefixes_dropped = the
    prefixes that only say what kind of road it is and are left out when a digit follows
    (the recipe names them: "ΕΟ" is a national road in Greece).
    Output: "51", "A21", "9901".
    """
    text = ref.strip()
    for prefix in prefixes_dropped:
        if text.startswith(prefix) and text[len(prefix):len(prefix) + 1].isdigit():
            text = text[len(prefix):]
            break
    return "".join(GREEK_TO_LATIN.get(letter, letter) for letter in text)


def road_keys(map_file, pieces, prefixes_dropped=()):
    """What network.json knows about each drawn section: its class, its numbers, whether it is a bridge.

    Input: the map file; pieces = {piece id: piece of network.json}; the prefixes of latin_ref().
    Output: (road_classes, road_refs, road_refs_original, bridges).
    """
    missing = [s for s in map_file["sections"] if s not in pieces]
    if missing:
        raise ValueError(f"map.json draws {len(missing)} sections that network.json does not hold: {missing[:5]}")
    classes, refs, original, bridges = {}, {}, {}, []
    for section in map_file["sections"]:
        piece = pieces[section]
        classes.setdefault(piece["road_type"], []).append(section)
        if piece["bridge"] is True:
            bridges.append(section)
        for part in (piece["ref"] or "").split(";"):
            if not part.strip():
                continue
            latin = latin_ref(part, prefixes_dropped)
            refs.setdefault(latin, []).append(section)
            if latin != part.strip():
                if original.setdefault(latin, part.strip()) != part.strip():
                    raise ValueError(f"Two road numbers of network.json become {latin!r}: "
                                     f"{original[latin]!r} and {part.strip()!r}")
    order = {name: i for i, name in enumerate(ROAD_ORDER)}
    classes = {k: classes[k] for k in sorted(classes, key=lambda k: (order.get(k, len(order)), k))}
    refs = {k: refs[k] for k in sorted(refs)}
    original = {k: original[k] for k in sorted(original)}
    return classes, refs, original, bridges


def place_info(map_file, places):
    """The name, the local name and the kind of every place of the map, from places.json."""
    by_id = {p["id"]: p for p in places}
    out = {}
    for place_id in map_file["places"]:
        if place_id not in by_id:
            raise ValueError(f"map.json has the place {place_id}, places.json does not")
        place = by_id[place_id]
        if place["kind"] not in PLACE_KINDS:
            raise ValueError(f"The place {place_id} has the kind {place['kind']!r}; the page knows {PLACE_KINDS}")
        out[place_id] = {"name": place["name"], "name_local": place.get("name_local") or None, "kind": place["kind"]}
    return out


def road_labels(map_file, pieces, refs, every_km, min_km, decimals, to_metric, to_lonlat):
    """Points where a road number can be written: about one every `every_km` along each number.

    Input: the map file; the pieces of network.json by id; refs = "road_refs"; every_km and
    min_km from the recipe; decimals; the two functions of movers().
    Output: [{"text": number, "position": [lon, lat], "road_class": class of the section there}].
    The length of a number is the sum of length_m (network.json) of its drawn sections; a number
    shorter than min_km gets no point. The points are spread evenly over the drawn lines of the
    number, joined end to end, so each lies on a drawn section of its number. A road drawn as two
    lines (one per direction) counts both.
    """
    out = []
    for text, ids in refs.items():
        km = sum(pieces[i]["length_m"] for i in ids) / 1000.0
        if km < min_km:
            continue
        lines = {i: shapely.transform(LineString(map_file["sections"][i]), to_metric) for i in ids}
        runs = joined(lines.values())
        total = sum(run.length for run in runs)
        if total <= 0:
            continue
        count = max(1, round(km / every_km))
        for n in range(count):
            target = (n + 0.5) * total / count
            for run in runs:
                if target <= run.length:
                    spot = run.interpolate(target)
                    break
                target -= run.length
            else:
                spot = Point(runs[-1].coords[-1])
            section = min(ids, key=lambda i: (lines[i].distance(spot), i))
            lonlat = shapely.transform(spot, to_lonlat)
            out.append({"text": text, "position": [round(lonlat.x, decimals), round(lonlat.y, decimals)],
                        "road_class": pieces[section]["road_type"]})
    return out


# ---------------------------------------------------------------- saved answers of OpenStreetMap

def read_answer(path):
    """A saved answer of OpenStreetMap, read as it is. Output: the parsed file."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"The saved answer {path} is not on this computer; the step asks no server. "
                                f"See dimitar/data/README.md, section 2")
    return json.loads(path.read_text(encoding="utf-8"))


def ways_of(answer):
    """The tagged ways of an answer of the query service: [(way id, tags, line in lon/lat)]."""
    nodes = {e["id"]: (e["lon"], e["lat"]) for e in answer["elements"] if e["type"] == "node"}
    out = []
    for element in answer["elements"]:
        if element["type"] != "way" or not element.get("tags"):
            continue
        if "geometry" in element:
            spots = [(p["lon"], p["lat"]) for p in element["geometry"]]
        else:
            spots = [nodes[n] for n in element["nodes"] if n in nodes]
            if len(spots) != len(element["nodes"]):
                raise ValueError(f"The way {element['id']} names points that the answer does not hold")
        if len(spots) >= 2:
            out.append((element["id"], element["tags"], LineString(spots)))
    return out


def latin_name(tag_sets):
    """The Latin name that the tags give: the most frequent "name:en", else the most frequent "int_name", else ""."""
    for key in ("name:en", "int_name"):
        found = Counter(tags[key] for tags in tag_sets if tags.get(key))
        if found:
            return sorted(found, key=lambda name: (-found[name], name))[0]
    return ""


def rivers(specs, base, bounds, simplify_m, decimals, to_metric, to_lonlat):
    """The rivers and streams of the saved answers, cut to the box and grouped by name and kind.

    Input: specs = [{"answer": path relative to `base`, "kinds": ["river", "stream"]}]; the box;
    the tolerance in metres; decimals; the functions of movers().
    Output: [{"name", "name_latin", "kind", "lines"}], rivers before streams, the longest first.
    "name" is the tag "name" of the ways ("" when they have none). "name_latin" is the tag
    "name:en" or "int_name" of the ways of that name; when no way has one, that of a waterway
    relation of the same name in the same answer; else "".
    """
    frame = box(*bounds)
    groups = {}
    relation_tags = {}
    for spec in specs:
        answer = read_answer(Path(base) / spec["answer"])
        for element in answer["elements"]:
            tags = element.get("tags") or {}
            if element["type"] == "relation" and tags.get("waterway") in spec["kinds"] and tags.get("name"):
                relation_tags.setdefault((tags["name"], tags["waterway"]), []).append(tags)
        for _way_id, tags, line in ways_of(answer):
            kind = tags.get("waterway")
            if kind not in spec["kinds"]:
                continue
            if kind not in WATER_KINDS:
                raise ValueError(f"The recipe asks for waterways of kind {kind!r}; the page knows {WATER_KINDS}")
            group = groups.setdefault((tags.get("name", ""), kind), {"tags": [], "parts": []})
            group["tags"].append(tags)
            group["parts"] += line_parts(line.intersection(frame))
    out = []
    for (name, kind), group in groups.items():
        runs = joined(group["parts"])
        lines = lines_out(runs, simplify_m, decimals, to_metric, to_lonlat, bounds)
        if not lines:
            continue
        latin = latin_name(group["tags"]) or (latin_name(relation_tags.get((name, kind), [])) if name else "")
        metres = sum(shapely.transform(run, to_metric).length for run in runs)
        out.append((WATER_KINDS.index(kind), -round(metres, 1), name,
                    {"name": name, "name_latin": latin, "kind": kind, "lines": lines}))
    out.sort(key=lambda row: row[:3])
    return [row[3] for row in out]


def border(spec, base, bounds, simplify_m, decimals, to_metric, to_lonlat):
    """The state border inside the box, from saved outlines of countries.

    Input: spec = None (no border), or {"outlines": [paths of saved answers of the place search,
    each with the outline of one country], "only_along": optional {"answer": a saved answer of the
    query service, "tags": {key: value}, "within_m": metres}}; the box and the rest as in rivers().
    Output: a list of lines. A stretch that two outlines share is written once.
    "only_along" keeps only the stretches of the border that run along the ways of that answer
    which carry all the tags (for example the ways of a river that OpenStreetMap tags as the state
    border): that leaves out a border that runs through the sea.
    """
    if not spec:
        return []
    frame = box(*bounds)
    parts = []
    for path in spec["outlines"]:
        answer = read_answer(Path(base) / path)
        if not isinstance(answer, list) or len(answer) != 1 or "geojson" not in answer[0]:
            raise ValueError(f"{path} is not a saved answer of the place search with one outline")
        parts += line_parts(shape(answer[0]["geojson"]).boundary.intersection(frame))
    if not parts:
        return []
    lines = unary_union(parts)                  # a stretch shared by two countries stays once
    along = spec.get("only_along")
    if along:
        wanted = [line for _id, tags, line in ways_of(read_answer(Path(base) / along["answer"]))
                  if all(tags.get(k) == v for k, v in along["tags"].items())]
        if not wanted:
            return []
        corridor = shapely.transform(unary_union(wanted), to_metric).buffer(along["within_m"])
        lines = shapely.transform(shapely.transform(lines, to_metric).intersection(corridor), to_lonlat)
        lines = lines.intersection(frame)
    return lines_out(joined(line_parts(lines)), simplify_m, decimals, to_metric, to_lonlat, bounds)


# ---------------------------------------------------------------- the settled area, from the population grid

def polygon_parts(geometry):
    """The polygons of any shape, as a list (lines, points and empty shapes are left out)."""
    if geometry is None or geometry.is_empty:
        return []
    if isinstance(geometry, Polygon):           # the same test as geom_type == "Polygon" in shapely 2
        return [geometry] if geometry.area > 0 else []
    if hasattr(geometry, "geoms"):
        return [part for g in geometry.geoms for part in polygon_parts(g)]
    return []


def grid_path_of(spec, base):
    """The tile of the population grid that the block "settled" names, as rasterio opens it.

    Input: spec = the block ("file" = a path relative to `base`; "tif" = the name of the picture
    inside the file when the file is a zip archive, as the tiles are downloaded); base = the folder
    of the recipe. Output: (the path of the file on disk, the text rasterio opens).
    It stops when the file is not on the computer: nothing is downloaded and nothing is drawn by guess.
    """
    archive = (Path(base) / spec["file"]).resolve()
    if not archive.exists():
        raise FileNotFoundError(f"The tile of the population grid {archive} is not on this computer; the step asks "
                                f"no server. See dimitar/data/README.md, section 2")
    return archive, (f"/vsizip/{archive.as_posix()}/{spec['tif']}" if spec.get("tif") else str(archive))


def settled_areas(grid_path, bounds, min_people, min_area_m2, simplify_m, decimals):
    """The outlines of the settled area inside the box, from a population grid.

    Input: grid_path = the grid as rasterio opens it (one number of people per cell, in a
      projection in metres; a cell without a value is negative or "no data");
      bounds = the box (west, south, east, north) in longitude and latitude;
      min_people = a cell counts as settled when it holds at least this many people;
      min_area_m2 = an area smaller than this is left out; simplify_m = the tolerance of the
      outline, in metres of the grid's own projection; decimals = of the written positions.
    Output: (rings, the side of a cell in metres). A ring is a closed list of [longitude, latitude]
      (the last point is the first), the largest area first.

    Cells that touch, by a side or by a corner, are one area. Its size is the size of its cells
    inside the box. Only the outer line of an area is written: a gap inside it is not drawn, and
    an area that lies inside such a gap is not written a second time. Where two parts of an area
    touch only by a corner, each part is its own ring.
    """
    west, south, east, north = bounds
    with rasterio.open(grid_path) as grid:
        to_grid = pyproj.Transformer.from_crs(WGS84, grid.crs.to_wkt(), always_xy=True)
        to_lonlat = pyproj.Transformer.from_crs(grid.crs.to_wkt(), WGS84, always_xy=True)
        # The sides of the box are not straight in the grid's projection: a point every 0.001 degree.
        frame = shapely.transform(shapely.segmentize(box(west, south, east, north), 0.001),
                                  lambda c: np.column_stack(to_grid.transform(c[:, 0], c[:, 1])))
        window = rasterio.windows.from_bounds(*frame.bounds, transform=grid.transform)
        # Whole cells that cover the frame: the first cell rounded down, the last rounded up.
        first_col, first_row = math.floor(window.col_off), math.floor(window.row_off)
        window = rasterio.windows.Window(first_col, first_row,
                                         math.ceil(window.col_off + window.width) - first_col,
                                         math.ceil(window.row_off + window.height) - first_row)
        try:
            window = window.intersection(rasterio.windows.Window(0, 0, grid.width, grid.height))
        except rasterio.errors.WindowError:
            raise ValueError(f"The box of the map {bounds} lies outside the tile of the population grid {grid_path}")
        values = grid.read(1, window=window)
        corner = grid.window_transform(window)
        cell_m = abs(grid.res[0])
        if abs(grid.res[1]) != cell_m:
            raise ValueError(f"The cells of {grid_path} are not square: {grid.res}")
    if frame.bounds[0] < corner.c or frame.bounds[3] > corner.f or \
            frame.bounds[2] > corner.c + cell_m * values.shape[1] or frame.bounds[1] < corner.f - cell_m * values.shape[0]:
        raise ValueError(f"The tile of the population grid {grid_path} does not cover the whole box of the map {bounds}")
    settled = values >= min_people                  # a negative or missing value is "no data", never settled
    filled = []
    for outline, _value in rasterio.features.shapes(settled.astype("uint8"), mask=settled, connectivity=8,
                                                    transform=corner):
        # One shape per group of touching cells. Where cells touch only by a corner its ring meets
        # itself; make_valid() turns it into parts that touch in a point.
        area = shapely.make_valid(shape(outline)).intersection(frame)
        parts = polygon_parts(area)
        if sum(part.area for part in parts) < min_area_m2:
            continue
        filled += [Polygon(part.exterior) for part in parts]            # the outer line only: gaps are dropped
    rings = []
    for part in polygon_parts(shapely.union_all(filled)) if filled else []:
        outer = Polygon(part.exterior).simplify(simplify_m)
        if outer.is_empty or not isinstance(outer, Polygon):
            continue
        lon, lat = to_lonlat.transform(*np.asarray(outer.exterior.coords).T)
        points = []
        for x, y in zip(lon, lat):
            point = [min(max(round(float(x), decimals), west), east), min(max(round(float(y), decimals), south), north)]
            if not points or points[-1] != point:
                points.append(point)
        if points[0] != points[-1]:
            points.append(points[0])
        if len(points) >= 4:
            rings.append((-round(outer.area, 1), points))
    rings.sort()
    return [points for _area, points in rings], cell_m


def settled(spec, base, bounds, decimals):
    """The two keys of the settled area: the rings and the sentence that says what they are.

    Input: spec = the block "settled" of "map_extras" (None: nothing is drawn); base = the folder
    of the recipe; the box; decimals. Output: (rings, sentence).
    Every number of the sentence comes from the block or from the tile itself, so the sentence
    cannot say another threshold than the one the rings were drawn with.
    """
    if not spec:
        return [], "No settled area is drawn: the recipe names no population grid."
    setting = {**SETTLED_DEFAULTS, **{k: v for k, v in spec.items() if k in SETTLED_DEFAULTS}}
    archive, grid_path = grid_path_of(spec, base)
    year = spec["estimate_year"]
    if f"_E{year}_" not in (spec.get("tif") or archive.name):
        raise ValueError(f"The block 'settled' says the estimate is for {year}; the name of the tile "
                         f"{spec.get('tif') or archive.name} does not")
    rings, cell_m = settled_areas(grid_path, bounds, setting["min_people_per_cell"], setting["min_area_m2"],
                                  setting["simplify_m"], decimals)
    note = (f"Settled areas: where the population grid {GRID_PRODUCT} (estimate for {year}) of {GRID_MAKER} has "
            f"{setting['min_people_per_cell']:g} or more people per {cell_m:g} m cell; the grid is a model, not a "
            f"count, the threshold is the team's own choice for drawing, and this is not a map of buildings.")
    return rings, note


# ---------------------------------------------------------------- the step

def recipe_of(folder):
    """The recipe of a scenario folder: dimitar/data/recipes/<name of the folder>.json."""
    return Path(__file__).resolve().parent / "recipes" / f"{Path(folder).name}.json"


def extras_for(folder, recipe_path=None):
    """The new keys of map.json of a folder. Nothing is written.

    Input: the scenario folder; the recipe (default: by the name of the folder).
    Output: a dict with the keys of EXTRA_KEYS, in that order.
    """
    folder = Path(folder)
    recipe_path = Path(recipe_path) if recipe_path else recipe_of(folder)
    recipe = json.loads(recipe_path.read_text(encoding="utf-8"))
    spec = recipe.get("map_extras")
    if spec is None:
        raise ValueError(f"{recipe_path.name} has no block 'map_extras'")
    base = recipe_path.parent
    map_file = json.loads((folder / "map.json").read_text(encoding="utf-8"))
    pieces = {p["id"]: p for p in json.loads((folder / "network.json").read_text(encoding="utf-8"))["pieces"]}
    places = json.loads((folder / "places.json").read_text(encoding="utf-8"))

    simplify_m = recipe["map"]["line_simplify_m"]
    decimals = recipe["map"]["decimals"]
    to_metric, to_lonlat = movers(recipe["metric_crs"])
    bounds = box_of(map_file)

    classes, refs, original, bridges = road_keys(map_file, pieces, list(spec.get("ref_prefixes_dropped") or {}))
    if not str(spec.get("backdrop_note") or "").strip():
        raise ValueError(f"{recipe_path.name}: 'map_extras' needs a 'backdrop_note' that says what is drawn and what is not")
    settled_rings, settled_note = settled(spec.get("settled"), base, bounds, decimals)
    extras = {
        "road_classes": classes,
        "road_refs": refs,
        "road_refs_original": original,
        "bridges": bridges,
        "place_info": place_info(map_file, places),
        "rivers": rivers(spec.get("rivers") or [], base, bounds, simplify_m, decimals, to_metric, to_lonlat),
        "border": border(spec.get("border"), base, bounds, simplify_m, decimals, to_metric, to_lonlat),
        "road_labels": road_labels(map_file, pieces, refs, spec["label_every_km"], spec["label_min_km"],
                                   decimals, to_metric, to_lonlat),
        "backdrop_note": spec["backdrop_note"],
    }
    if str(spec.get("backdrop_note_long") or "").strip():
        extras["backdrop_note_long"] = spec["backdrop_note_long"]
    extras["settled"] = settled_rings
    extras["settled_note"] = settled_note
    return extras


def raw_files_of(recipe_path):
    """The saved answers and the tile of the population grid that the block 'map_extras' of a recipe names: a list of paths."""
    recipe_path = Path(recipe_path)
    spec = json.loads(recipe_path.read_text(encoding="utf-8")).get("map_extras") or {}
    names = [r["answer"] for r in spec.get("rivers") or []]
    names += list((spec.get("border") or {}).get("outlines") or [])
    if (spec.get("border") or {}).get("only_along"):
        names.append(spec["border"]["only_along"]["answer"])
    if spec.get("settled"):
        names.append(spec["settled"]["file"])
    return [recipe_path.parent / name for name in dict.fromkeys(names)]


def add_to_map(folder, recipe_path=None, say=print):
    """Add the new keys to map.json of a folder, the old keys left byte for byte as they are.

    Input: the scenario folder; the recipe (default: by the name of the folder); say = where the
    summary goes. Output: the new keys.
    The line ends of the file are kept as they are in the file.
    """
    folder = Path(folder)
    recipe_path = Path(recipe_path) if recipe_path else recipe_of(folder)
    path = folder / "map.json"
    old_bytes = path.read_bytes()
    raw = old_bytes.decode("utf-8")
    windows_ends = "\r\n" in raw
    old_text = raw.replace("\r\n", "\n")
    extras = extras_for(folder, recipe_path)
    new_text = text_with_extras(old_text, extras)
    if old_keys_text(new_text) != old_keys_text(old_text):
        raise ValueError("The old keys of map.json would change: nothing was written")
    new_bytes = (new_text.replace("\n", "\r\n") if windows_ends else new_text).encode("utf-8")
    path.write_bytes(new_bytes)

    bounds = box_of(json.loads(old_text))
    say(f"{folder.name}: map.json {len(old_bytes):,} -> {len(new_bytes):,} bytes; old keys unchanged; "
        f"{'the same file as before' if new_bytes == old_bytes else 'file changed'}")
    say(f"  box (west, south, east, north): {bounds}")
    say(f"  road_classes: {len(extras['road_classes'])} classes, "
        f"{sum(len(v) for v in extras['road_classes'].values())} sections "
        f"({', '.join(f'{k} {len(v)}' for k, v in extras['road_classes'].items())})")
    say(f"  road_refs: {len(extras['road_refs'])} numbers on "
        f"{len({i for v in extras['road_refs'].values() for i in v})} sections; "
        f"road_refs_original: {extras['road_refs_original']}")
    say(f"  bridges: {len(extras['bridges'])}; place_info: {len(extras['place_info'])} "
        f"({dict(Counter(p['kind'] for p in extras['place_info'].values()))})")
    for kind in WATER_KINDS:
        rows = [r for r in extras["rivers"] if r["kind"] == kind]
        say(f"  rivers, kind {kind}: {len(rows)} entries, {sum(len(r['lines']) for r in rows)} lines, "
            f"{sum(len(line) for r in rows for line in r['lines'])} points; "
            f"named: {[(r['name'], r['name_latin']) for r in rows if r['name']]}")
    say(f"  border: {len(extras['border'])} lines, {sum(len(line) for line in extras['border'])} points")
    say(f"  road_labels: {len(extras['road_labels'])} points for "
        f"{len({r['text'] for r in extras['road_labels']})} numbers")
    say(f"  settled: {len(extras['settled'])} rings, {sum(len(ring) for ring in extras['settled'])} points")
    say(f"  settled_note: {extras['settled_note']}")
    for key in extras:
        say(f"  bytes of {key}: {len(json.dumps(extras[key], ensure_ascii=False, separators=(',', ':')).encode('utf-8')):,}")
    for raw_file in raw_files_of(recipe_path):
        say(f"  read {raw_file.name}: {raw_file.stat().st_size:,} bytes, "
            f"sha256 {hashlib.sha256(raw_file.read_bytes()).hexdigest()}")
    return extras


def main(arguments):
    if len(arguments) not in (1, 2):
        print("Use: python -X utf8 dimitar/data/map_extras.py <scenario folder> [recipe file]")
        return 2
    add_to_map(arguments[0], arguments[1] if len(arguments) == 2 else None)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
