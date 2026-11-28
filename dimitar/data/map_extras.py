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

Reads:  the three files of the folder; the recipe; the saved answers named by the recipe.
Writes: map.json of the folder, and nothing else. No server is asked.

It does not build the folder anew. The keys that map.json already has (label, source, sections,
water, places, mapped_area) keep their text byte for byte: the step proves it before it writes and
stops if it cannot. network.json, places.json and every other file of the folder are only read.
Running it twice gives the same file.

Nothing is assumed: a class, a number, a name and a line come from a file. What a file does not
hold is not drawn, and "backdrop_note" (written in the recipe) says so.

"The box" is the smallest and the largest longitude and latitude of the lines of "sections" and of
"mapped_area" of map.json. Rivers and border are cut to it.
"""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pyproj
import shapely
from shapely.geometry import LineString, MultiLineString, Point, box, shape
from shapely.ops import linemerge, unary_union

WGS84 = "EPSG:4326"

# The keys this step owns. Every other key of map.json is left as it is.
EXTRA_KEYS = ("road_classes", "road_refs", "road_refs_original", "bridges", "place_info",
              "rivers", "border", "road_labels", "backdrop_note")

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
    base = {k: v for k, v in stored.items() if k not in EXTRA_KEYS}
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
    base = {k: v for k, v in stored.items() if k not in EXTRA_KEYS}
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

def latin_ref(ref, prefixes_dropped=()):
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
    return {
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


def raw_files_of(recipe_path):
    """The saved answers that the block 'map_extras' of a recipe names: a list of paths."""
    recipe_path = Path(recipe_path)
    spec = json.loads(recipe_path.read_text(encoding="utf-8")).get("map_extras") or {}
    names = [r["answer"] for r in spec.get("rivers") or []]
    names += list((spec.get("border") or {}).get("outlines") or [])
    if (spec.get("border") or {}).get("only_along"):
        names.append(spec["border"]["only_along"]["answer"])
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
    for key in EXTRA_KEYS:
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
