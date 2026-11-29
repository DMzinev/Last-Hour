"""Roads of a study area, cut into pieces.

What it does: takes the drivable roads of an area from OpenStreetMap and cuts
them into pieces. A piece runs between two junctions, or between a junction
and the end of a bridge, so that a bridge is always a piece of its own.

Reads:  the "area" block of a recipe (the outline of the study area, or how to
        build it); OpenStreetMap through the road library OSMnx (answers are
        kept in a cache folder, so a second run needs no internet).
Writes: nothing by itself. build_scenario.py turns the two tables returned by
        cut_into_pieces() into network.json.

This step only measures. It knows nothing about water, money or rules.
"""

import json
from pathlib import Path

import geopandas as gpd
import osmnx as ox
import pandas as pd
from shapely.geometry import LineString, box, shape

WGS84 = "EPSG:4326"


def use_cache(folder):
    """Keep the answers of OpenStreetMap in one folder and reuse them.

    Input: the cache folder. Output: none (it sets the options of the library).
    The timeout is part of the request text, so it must stay the same for a
    saved answer to be found again.
    """
    ox.settings.use_cache = True
    ox.settings.cache_folder = str(folder)
    ox.settings.requests_timeout = 300
    ox.settings.max_query_area_size = 50_000 * 1_000_000   # one request for the whole area


def build_area(how, base):
    """Build the outline of a study area from its description in the recipe.

    Input: how = {"union_of": [parts], "inside_country": name or None}. A part
    is {"file": path, "where": {column: value}} (shapes of a file, the path
    relative to `base`) or {"box": [west, south, east, north]} in degrees.
    Output: one shape in longitude and latitude.
    "inside_country" asks OpenStreetMap for the outline of the country (one
    small request) and keeps only what lies inside it.
    """
    parts = []
    for part in how["union_of"]:
        if "box" in part:
            parts.append(box(*part["box"]))
        else:
            table = gpd.read_file(Path(base) / part["file"]).to_crs(WGS84)
            for column, value in part.get("where", {}).items():
                table = table.loc[table[column] == value]
            parts.append(table.geometry.union_all())
    area = gpd.GeoSeries(parts, crs=WGS84).union_all()
    if how.get("inside_country"):
        country = ox.geocode_to_gdf(how["inside_country"]).geometry.union_all()
        area = area.intersection(country)
    return area


def study_area(spec, base):
    """The outline of the study area of a recipe.

    Input: spec = the "area" block of the recipe ("file", and "built_from" for
    the first run); base = the folder of the recipe.
    Output: one shape in longitude and latitude.
    The outline is built once and written next to the recipe. Later runs read
    the file, so the area does not change when OpenStreetMap changes a border.
    """
    path = Path(base) / spec["file"]
    if path.exists():
        collection = json.loads(path.read_text(encoding="utf-8"))
        return gpd.GeoSeries([shape(f["geometry"]) for f in collection["features"]], crs=WGS84).union_all()
    area = build_area(spec["built_from"], base)
    collection = {"type": "FeatureCollection", "features": [{
        "type": "Feature",
        "properties": {"what": "study area", "built_from": json.dumps(spec["built_from"], ensure_ascii=False)},
        "geometry": json.loads(gpd.GeoSeries([area], crs=WGS84).to_json())["features"][0]["geometry"],
    }]}
    path.write_text(json.dumps(collection, ensure_ascii=False), encoding="utf-8")
    return area


def download_roads(area):
    """The drivable roads inside an outline, as OpenStreetMap draws them.

    Input: the outline (longitude and latitude). Output: a road graph of the
    library in which every bend of a road is still a point. Only the largest
    connected part of the network is kept (the library's default), so no
    piece is an island before the flood.
    """
    return ox.graph_from_polygon(area, network_type="drive", simplify=False)


# Road types of OpenStreetMap, the most important first.
ROAD_TYPES = ["motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential",
              "living_street", "motorway_link", "trunk_link", "primary_link", "secondary_link", "tertiary_link"]


def one_road_type(value):
    """The road type of a piece, as one text.

    Input: the "highway" tag: one text, or a list when the piece joins
    stretches of several types (the type changed between two junctions).
    Output: one text. Of several types the most important is taken (the order
    of ROAD_TYPES; unknown types last, by alphabet). The library would take
    "the first of the list", and that order changes from run to run.
    """
    if not isinstance(value, (list, tuple)):
        return value
    texts = [v for v in value if isinstance(v, str)]
    if not texts:
        return None
    return min(texts, key=lambda t: (ROAD_TYPES.index(t) if t in ROAD_TYPES else len(ROAD_TYPES), t))


def all_texts(value):
    """Every text of a tag, as a sorted tuple. "A;B" in OpenStreetMap means two values."""
    values = value if isinstance(value, (list, tuple)) else [value]
    out = set()
    for v in values:
        if isinstance(v, str):
            out.update(t.strip() for t in v.split(";") if t.strip())
    return tuple(sorted(out))


def is_bridge(value):
    """True if the bridge tag says the road is on a bridge ("yes", "viaduct", ...)."""
    values = value if isinstance(value, (list, tuple)) else [value]
    return any(isinstance(v, str) and v not in ("no", "") for v in values)


def has_value(value):
    """True if a tag holds something (not empty, not a missing value)."""
    if isinstance(value, (list, tuple)):
        return any(has_value(v) for v in value)
    return value is not None and not (isinstance(value, float) and pd.isna(value)) and value != ""


def borrow_speeds(g, speed_like):
    """Give a road type that has no tagged speed anywhere the assumed speed of a similar type.

    Input: g = a road graph on which the library has already written
      "speed_kph"; speed_like = {road type: the similar road type}.
    Output: {road type: the speed it was given}; the graph is changed in place.

    Why: for a type without any tagged speed the library takes the mean of
    the mean speeds of the other types. In one area that made a living street
    faster than a residential street. The borrowed value is the one that the
    library gives an untagged piece of the similar type: the mean of the
    tagged speeds of that type. A type that has a tagged speed of its own is
    left alone, and so is a type whose similar type has none.
    """
    tagged, untagged = {}, {}
    for _, _, tags in g.edges(data=True):
        (tagged if has_value(tags.get("maxspeed")) else untagged).setdefault(tags.get("highway"), []).append(tags)
    given = {}
    for kind, similar in (speed_like or {}).items():
        if kind in tagged or kind not in untagged or similar not in tagged:
            continue
        if similar in untagged:
            given[kind] = untagged[similar][0]["speed_kph"]
        else:
            given[kind] = sum(t["speed_kph"] for t in tagged[similar]) / len(tagged[similar])
        for tags in untagged[kind]:
            tags["speed_kph"] = given[kind]
    return given


def cut_into_pieces(graph, metric_crs, speed_like=None):
    """Cut a road graph into pieces at junctions and at the ends of bridges.

    Input: graph = a road graph of the library with every bend as a point, in
    longitude and latitude; metric_crs = a coordinate system in metres for the
    area; speed_like = None, or {road type: similar road type} for
    borrow_speeds().
    Output: (junctions, pieces).
      junctions: a table with id (text), lon, lat, x, y (x and y in metres).
      pieces: a table with id, from, to, length_m, speed_kmh, speed_label,
        section, road_type, bridge, name, names, refs, and the line in metres.

    Choices:
    - Cutting at bridge ends matters: in an earlier test a 1.6 km stretch of a
      main road counted as "a bridge over water" only because a short bridge
      lay somewhere on it.
    - One piece is one section: "section" equals "id".
    - One-way streets are treated as two-way: the two directions of a road
      become one piece.
    - The speed is the speed limit tagged in OpenStreetMap (label Observed).
      Where there is no tag, the library fills in the mean of the tagged
      limits of the same road type in this graph (label Assumed). A road type
      with no tagged limit at all gets the value of the similar type named in
      `speed_like`; without such a name the library gives it the mean of the
      means of the other types (also Assumed).
    - A piece that joins stretches with several names keeps all of them in
      "names" (sorted); "name" is the first. The same for road numbers ("refs").
    """
    g = ox.simplify_graph(graph, edge_attrs_differ=["bridge"])
    for _, _, tags in g.edges(data=True):
        tags["highway"] = one_road_type(tags.get("highway"))    # before the speeds, which go by road type
    g = ox.routing.add_edge_speeds(g)
    borrow_speeds(g, speed_like)
    spots = {n: (d["x"], d["y"]) for n, d in g.nodes(data=True)}       # longitude, latitude
    g = ox.project_graph(g, to_crs=metric_crs)
    edges = ox.graph_to_gdfs(ox.convert.to_undirected(g), nodes=False).reset_index()

    def column(name):
        return edges[name] if name in edges else pd.Series([None] * len(edges))

    ids = edges["u"].astype(str) + "-" + edges["v"].astype(str) + "-" + edges["key"].astype(str)
    names = column("name").map(all_texts)
    pieces = gpd.GeoDataFrame({
        "id": ids,
        "from": edges["u"].astype(str),
        "to": edges["v"].astype(str),
        "length_m": edges["length"].astype(float).round(1),
        "speed_kmh": edges["speed_kph"].astype(float).round(1),
        "speed_label": column("maxspeed").map(lambda v: "Observed" if has_value(v) else "Assumed"),
        "section": ids,
        "road_type": edges["highway"].map(one_road_type),
        "bridge": column("bridge").map(is_bridge),
        "name": names.map(lambda t: t[0] if t else None),
        "names": names,
        "refs": column("ref").map(all_texts),
    }, geometry=edges.geometry.values, crs=metric_crs)

    used = sorted(set(edges["u"]) | set(edges["v"]))
    junctions = pd.DataFrame({
        "id": [str(n) for n in used],
        "lon": [round(spots[n][0], 6) for n in used],
        "lat": [round(spots[n][1], 6) for n in used],
        "x": [g.nodes[n]["x"] for n in used],
        "y": [g.nodes[n]["y"] for n in used],
    })
    return junctions, pieces


# ---------------------------------------------------------------- a section that is not a road for cars

def way_from_saved_answer(path, way_id):
    """The line and the tags of one way of OpenStreetMap, read from a saved answer of its query service.

    Input: path = the answer as the service gave it (a JSON file with "elements": nodes with a
      position, ways with the ids of their nodes or with a "geometry"); way_id = the number of the way.
    Output: (the line in longitude and latitude, the tags of the way).
    Nothing is asked from a server: the file is read as it is.
    """
    elements = json.loads(Path(path).read_text(encoding="utf-8"))["elements"]
    ways = [e for e in elements if e["type"] == "way" and e["id"] == way_id]
    if len(ways) != 1:
        raise ValueError(f"{Path(path).name} holds {len(ways)} ways with the number {way_id}; one is needed")
    way = ways[0]
    if "geometry" in way:
        spots = [(p["lon"], p["lat"]) for p in way["geometry"]]
    else:
        nodes = {e["id"]: (e["lon"], e["lat"]) for e in elements if e["type"] == "node"}
        missing = [n for n in way["nodes"] if n not in nodes]
        if missing:
            raise ValueError(f"{Path(path).name}: the way {way_id} names points that the file does not hold: {missing}")
        spots = [nodes[n] for n in way["nodes"]]
    return LineString(spots), way.get("tags", {})


def add_section_on_foot(junctions, pieces, spec, line, tags, metric_crs):
    """Add one way for people on foot as a section of its own, joined to no road.

    Why: a field report must stand on a section of the network. A report that was measured on a
    bridge for people on foot has no section among the roads for cars. The bridge is added as one
    piece with two junctions of its own, so that it is in the network and no car is routed over
    it: it changes no route and no cost.

    Input: the tables of cut_into_pieces(); spec = the entry of the recipe: "id" (the id of the
      new section), "way" (the number of the way in OpenStreetMap), "speed_kmh" and "speed_label"
      (the files need a speed on every piece; it prices nothing here); line, tags = the way as
      way_from_saved_answer() gives it; metric_crs = the coordinate system of the tables.
    Output: (junctions, pieces, what was added as a dict for the notes of the scenario).
    """
    if spec["id"] in set(pieces["id"]):
        raise ValueError(f"The network already has a section with the id '{spec['id']}'")
    metric = gpd.GeoSeries([line], crs=WGS84).to_crs(metric_crs).iloc[0]
    ends = [(f"{spec['id']}-a", line.coords[0], metric.coords[0]), (f"{spec['id']}-b", line.coords[-1], metric.coords[-1])]
    more_junctions = pd.DataFrame({
        "id": [e[0] for e in ends],
        "lon": [round(e[1][0], 6) for e in ends], "lat": [round(e[1][1], 6) for e in ends],
        "x": [e[2][0] for e in ends], "y": [e[2][1] for e in ends],
    })
    names = all_texts(tags.get("name")) or ((spec["name"],) if spec.get("name") else ())
    row = gpd.GeoDataFrame({
        "id": [spec["id"]], "from": [ends[0][0]], "to": [ends[1][0]],
        "length_m": [round(float(metric.length), 1)],
        "speed_kmh": [float(spec["speed_kmh"])], "speed_label": [spec["speed_label"]],
        "section": [spec["id"]], "road_type": [tags.get("highway")], "bridge": [is_bridge(tags.get("bridge"))],
        "name": [names[0] if names else None], "names": [names], "refs": [all_texts(tags.get("ref"))],
    }, geometry=[metric], crs=metric_crs)
    said = {"id": spec["id"], "way": spec["way"], "road_type": tags.get("highway"),
            "bridge": is_bridge(tags.get("bridge")), "length_m": round(float(metric.length), 1),
            # A name tag of only ";" or spaces leaves no text: then the map gave no name (None), not a crash.
            "name_in_openstreetmap": names[0] if names and tags.get("name") else None}
    return (pd.concat([junctions, more_junctions], ignore_index=True),
            pd.concat([pieces, row], ignore_index=True), said)
