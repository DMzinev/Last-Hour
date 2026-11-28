"""Build a scenario folder (agreement A, docs/SPEC.md, section 4.3) from a recipe.

    python -X utf8 dimitar/data/build_scenario.py dimitar/data/recipes/evros-2026.json

What it does: runs the three measuring steps (roads.py, people.py, water.py)
for the scenario described by the recipe and writes the files of the folder.

Reads:  the recipe (a JSON file: the area, the dates and their map packages,
        the options, the traffic counts, the sources); OpenStreetMap through
        the cache folder named in the recipe; the map packages.
Writes: scenario.json, network.json, places.json, flood.json, options.json,
        records.json, counts.json and map.json into the folder named by "out"
        in the recipe. It prints a summary of what it measured.

Everything special to one scenario is in its recipe. This file and the three
steps hold no name, date or number of a scenario: another scenario is another
recipe. Every path of a recipe is relative to the folder of the recipe.

This step only measures. It never decides whether a road is closed.
"""

import json
import math
import sys
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import shapely

sys.path.insert(0, str(Path(__file__).resolve().parent))   # the three steps lie next to this file

import people  # noqa: E402
import roads  # noqa: E402
import water as water_step  # noqa: E402

WGS84 = "EPSG:4326"


# ---------------------------------------------------------------- writing files

def plain(value):
    """Make a value fit for a JSON file: plain numbers and texts, and None for "unknown".

    Input: any nested value (numbers of numpy, missing values, tuples).
    Output: the same value built from dict, list, str, int, float, bool, None.
    A missing value ("not a number") becomes None, never 0.
    """
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return None if math.isnan(value) else float(value)
    return value


def pretty(value, levels, pad="", per_key=None):
    """JSON text in which the outer `levels` levels get one line per entry.

    Input: a value; how many levels to open up; per_key = for the entries of
    this dict, another number of levels (so a big table gets one row per line
    and a row stays on its line).
    Output: the text.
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


def write(folder, name, value, levels, per_key=None):
    """Write one file of the scenario folder. Output: its size in bytes."""
    path = Path(folder) / name
    path.write_text(pretty(plain(value), levels, per_key=per_key) + "\n", encoding="utf-8")
    return path.stat().st_size


# ---------------------------------------------------------------- the files, one function each

def network_file(junctions, pieces, spec):
    """The content of network.json. Input: the two tables of roads.py; the "roads" block of the recipe."""
    return {
        "label": spec["label"],
        "source": spec["source"],
        "junctions": [{"id": j.id, "lon": j.lon, "lat": j.lat} for j in junctions.itertuples()],
        "pieces": [{
            "id": p["id"], "from": p["from"], "to": p["to"], "length_m": p["length_m"],
            "speed_kmh": p["speed_kmh"], "speed_label": p["speed_label"], "section": p["section"],
            "road_type": p["road_type"], "bridge": bool(p["bridge"]), "name": p["name"],
            "ref": ";".join(p["refs"]) if p["refs"] else None,
        } for p in pieces.drop(columns="geometry").to_dict("records")],
    }


def places_file(places):
    """The content of places.json. Input: the table of people.py with its junctions."""
    return [{"id": p["id"], "name": text_or_none(p["name"]), "name_local": text_or_none(p["name_local"]),
             "kind": p["kind"], "junction": p["junction"], "people": int(p["people"]),
             "label": p["label"], "source": p["source"]} for p in places.to_dict("records")]


def text_or_none(value):
    return value if isinstance(value, str) and value else None


def flood_file(rows_by_date, spec):
    """The content of flood.json. Input: {date id: table of water.measure()}; the "water" block of the recipe."""
    rows = []
    for date, table in rows_by_date.items():
        for r in table.to_dict("records"):
            rows.append({"date": date, "section": r["section"], "under_water_m": r["under_water_m"],
                         "observed_water_m": r["observed_water_m"], "deep_m": r["deep_m"],
                         "depth_known_m": r["depth_known_m"], "evidence": r["evidence"],
                         "bridge_over_water": r["bridge_over_water"]})
    return {"depth_limit_m": spec["depth_limit_m"], "label": spec["label"], "source": spec["source"],
            "fields": spec.get("fields", {}), "rows": rows}


def pieces_where(pieces, where):
    """The ids of the pieces that match a description.

    Input: where = any of {"name": text}, {"ref": text}, {"road_types": [texts]},
    {"min_length_m": number}. A piece matches a name if any of its names
    equals it, a ref if any of its road numbers equals it, road_types if its
    road type is one of them, and min_length_m if it is at least that long.
    Output: a list of piece ids, in the order of the table.
    """
    keep = np.ones(len(pieces), dtype=bool)
    if "name" in where:
        keep &= pieces["names"].map(lambda names: where["name"] in names).to_numpy()
    if "ref" in where:
        keep &= pieces["refs"].map(lambda refs: where["ref"] in refs).to_numpy()
    if "road_types" in where:
        keep &= pieces["road_type"].isin(where["road_types"]).to_numpy()
    if "min_length_m" in where:
        keep &= (pieces["length_m"] >= where["min_length_m"]).to_numpy()
    return list(pieces["id"][keep])


def options_file(options, pieces, wet_ids):
    """The content of options.json.

    Input: the "options" block of the recipe (a step names roads by name or
    road number); the table of pieces; wet_ids = the pieces that have a flood
    row on any date.
    Output: the options, each step with the ids of the sections it sets.
    A step only names pieces that touch water on some date: setting a dry
    piece would change nothing.
    """
    out = []
    for option in options:
        steps = []
        for step in option["steps"]:
            chosen = {}
            for rule in step["set"]:
                for piece_id in pieces_where(pieces, rule["where"]):
                    if piece_id in wet_ids:
                        chosen[piece_id] = rule["status"]
            steps.append({"name": step["name"], "set": chosen, "days": step["days"],
                          "label": step["label"], "source": step["source"]})
        out.append({"id": option["id"], "name": option["name"], "steps": steps})
    return out


def spot_of(near, places):
    """The point that a count's description names. Output: (x, y) in metres.

    Input: near = {"place": name} or {"between": [name, name]} (the middle of
    the two places); the table of places. A name is looked up in the English
    and in the local names; of two places with one name, the larger is taken.
    """
    def place(name):
        found = places.loc[(places["name"] == name) | (places["name_local"] == name)]
        if found.empty:
            raise ValueError(f"The recipe names the place '{name}', which is not in the study area")
        row = found.sort_values("people", ascending=False).iloc[0]
        return row["x"], row["y"]

    points = [place(near["place"])] if "place" in near else [place(n) for n in near["between"]]
    return float(np.mean([p[0] for p in points])), float(np.mean([p[1] for p in points]))


def counts_file(counts, place_label, pieces, places):
    """The content of counts.json.

    Input: the "counts" block of the recipe; the label text for the place of
    a station; the tables of pieces and places.
    Output: the counts, each on the piece of the named road that lies nearest
    to the described spot. The source gives no coordinates, so this place is
    Derived and "to verify"; the count itself keeps its own label.

    A road number can lie on more than one road: the old road through a town
    and the bypass around it. So a count may narrow the choice with
    "road_types" (for example ["trunk"]) and "min_length_m" (so that a stub of
    a few metres at a junction is not taken). A count may also carry
    "range_vehicles_per_day" ([lowest, highest], for a count that is a range
    to check against) and "use_note" (why it has its use); both are copied.
    """
    out = []
    for count in counts:
        where = {"ref": count["road"]}
        limits = ""
        if count.get("road_types"):
            where["road_types"] = count["road_types"]
            limits += " of road type " + " or ".join(count["road_types"])
        if count.get("min_length_m"):
            where["min_length_m"] = count["min_length_m"]
            limits += f", at least {count['min_length_m']} m long,"
        ids = pieces_where(pieces, where)
        if not ids:
            raise ValueError(f"No road piece{limits} has the road number '{count['road']}' in the study area")
        on_road = pieces.loc[pieces["id"].isin(ids)]
        x, y = spot_of(count["near"], places)
        distance = on_road.geometry.distance(shapely.Point(x, y))
        nearest = distance.idxmin()
        described = (f"the place {count['near']['place']}" if "place" in count["near"]
                     else "the middle between the places " + " and ".join(count["near"]["between"]))
        entry = {
            "section": on_road.at[nearest, "section"], "station": count["station"], "where": count["where"],
            "vehicles_per_day": count["vehicles_per_day"], "by_class": count["by_class"],
            "year": count["year"], "month": count["month"], "label": count["label"], "source": count["source"],
            "use": count["use"],
        }
        for extra in ("use_note", "range_vehicles_per_day"):
            if extra in count:
                entry[extra] = count[extra]
        entry["placed"] = (f"On the piece of road {count['road']}{limits} nearest to {described} "
                           f"({round(float(distance.at[nearest]))} m away; road type "
                           f"{on_road.at[nearest, 'road_type']}, name {on_road.at[nearest, 'name'] or 'none'})")
        entry["place_label"] = place_label
        out.append(entry)
    return out


def lines_for_map(pieces, wet_ids, spec, metric_crs):
    """The lines of map.json: the main road types and every piece that touches water on any date."""
    drawn = pieces.loc[pieces["road_type"].isin(spec["road_types"]) | pieces["id"].isin(wet_ids)]
    lines = gpd.GeoSeries(drawn.geometry.simplify(spec["line_simplify_m"]).values, crs=metric_crs).to_crs(WGS84)
    out = {}
    for piece_id, line in zip(drawn["id"], lines):
        points = []
        for lon, lat in line.coords:
            point = [round(lon, spec["decimals"]), round(lat, spec["decimals"])]
            if not points or points[-1] != point:
                points.append(point)
        if len(points) == 1:            # a very short piece: keep it as a line of two equal points
            points.append(points[0])
        out[piece_id] = points
    return out


def flooded_km_check(spec, rows, pieces):
    """Requirement D3: our flooded kilometres by road type next to the service's own figures."""
    table = rows.merge(pieces[["id", "road_type"]], left_on="section", right_on="id")
    out = []
    for group in spec["groups"]:
        part = table.loc[table["road_type"].isin(group["road_types"])]
        ours = round(float(part["under_water_m"].sum()) / 1000, 2)
        seen = part["observed_water_m"].dropna()
        entry = {
            "what": f"Flooded kilometres on {spec['date']}: {group['name']}",
            "ours_km": ours, "service_km": group["service_km"],
            "difference_km": round(ours - group["service_km"], 2),
            "ours_seen_km": round(float(seen.sum()) / 1000, 2) if len(seen) == len(part) else None,
            "service_seen_km": group.get("service_seen_km"),
            "within_tolerance": abs(ours - group["service_km"]) <= spec["tolerance_km"],
            "tolerance_km": spec["tolerance_km"],
            "label": "Modelled",
            "source": "Ours: the sum of under_water_m (seen and modelled water) of flood.json for the road types "
                      + ", ".join(group["road_types"]) + ". The service's: " + spec["source"],
        }
        if group.get("cause_of_difference"):
            entry["cause_of_difference"] = group["cause_of_difference"]
        out.append(entry)
    return out


def depth_sources_check(date, rows, source):
    """How far the two depth sources of one date agree, on the roads: one entry for scenario.json.

    Input: the date id; the table of water.measure() for it; the source text.
    Output: kilometres of road in water, deep by either source (the deep_m of
    flood.json), deep by each source alone, and the kilometres on which the
    picture says "below the limit" while a class says "at least the limit".
    """
    def km(column):
        return round(float(rows[column].sum()) / 1000, 2)

    return {
        "what": f"Depth sources on {date}: the depth picture against the depth classes, on the road pieces",
        "under_water_km": km("under_water_m"),
        "depth_known_km": km("depth_known_m"),
        "deep_km": round(float(rows["deep_m"].dropna().astype(float).sum()) / 1000, 2),
        "deep_by_picture_km": km("deep_by_picture_m"),
        "deep_by_class_km": km("deep_by_class_m"),
        "sources_disagree_km": km("sources_disagree_m"),
        "label": "Modelled",
        "source": source,
    }


def parallel_note(pieces):
    """One sentence for the notes: how many pieces cannot be told apart by their two junctions.

    Input: the table of pieces (from, to). Output: a text, or None when
    every piece is the only one between its two junctions and none is a loop.
    """
    loops = int((pieces["from"] == pieces["to"]).sum())
    times = {}
    for a, b in zip(pieces["from"], pieces["to"]):
        if a != b:
            times[frozenset((a, b))] = times.get(frozenset((a, b)), 0) + 1
    shared = [n for n in times.values() if n > 1]
    if not loops and not shared:
        return None
    return (f"Address a piece by its id, never by its two junctions: {len(shared)} pairs of junctions are joined by "
            f"more than one piece ({sum(shared)} pieces; their ids end in -0, -1, -2 ...), and {loops} pieces "
            f"start and end at the same junction. A road graph keyed by the two junctions would lose one of two "
            f"parallel roads. Counted by the build from network.json.")


def main_town_of(places, name=None):
    """The id of the main town, and a sentence that says how it was chosen.

    Input: the table of places; name = the place named in the recipe, or None.
    Output: (place id, text). A named place is looked up in the English and
    the local names (of two with one name, the larger). Without a name the
    place with the most people is taken, assumed numbers included, and the
    text says so, because an assumed default can then decide the choice.
    """
    if name:
        found = places.loc[(places["name"] == name) | (places["name_local"] == name)]
        if found.empty:
            raise ValueError(f"The recipe names the main town '{name}', which is not in the study area")
        row = found.sort_values(["people", "id"], ascending=[False, True]).iloc[0]
        return row["id"], f"The main town ({name}) is named in the recipe of the scenario."
    row = places.sort_values(["people", "id"], ascending=[False, True]).iloc[0]
    return row["id"], (f"The main town ({row['name']}) is not named in the recipe: the build took the place with the "
                       f"most people ({int(row['people'])}, {row['label']}).")


def people_check(spec, places, mapped_area):
    """Requirement D6: the people of our places inside the mapped area next to the service's estimate."""
    inside = places.loc[shapely.contains_xy(mapped_area, places["x"].to_numpy(), places["y"].to_numpy())]
    ours = int(inside["people"].sum())
    assumed = int(inside.loc[inside["label"] == "Assumed", "people"].sum())
    return {
        "what": "People of our places inside the area that the service mapped",
        "ours": ours, "of_which_assumed": assumed, "places_counted": int(len(inside)),
        "service_estimate": spec["service_estimate"], "difference": ours - spec["service_estimate"],
        "difference_share": round((ours - spec["service_estimate"]) / spec["service_estimate"], 3),
        "label": "Assumed",
        "source": "Ours: the sum of people of places.json for the places inside mapped_area of map.json "
                  "(population tags and our defaults). The service's: " + spec["source"],
    }


# ---------------------------------------------------------------- the run

def build(recipe_path, out=None, say=print):
    """Build the scenario folder of one recipe.

    Input: the path of the recipe; out = another folder to write to (default:
    the "out" of the recipe); say = where progress lines go.
    Output: a summary (a dict) of what was measured and written.
    """
    started = time.time()
    recipe_path = Path(recipe_path).resolve()
    base = recipe_path.parent
    recipe = json.loads(recipe_path.read_text(encoding="utf-8"))
    crs = recipe["metric_crs"]
    folder = Path(out) if out else (base / recipe["out"])
    folder.mkdir(parents=True, exist_ok=True)

    roads.use_cache(base / recipe["cache"])
    area = roads.study_area(recipe["area"], base)
    say("Roads ...")
    junctions, pieces = roads.cut_into_pieces(roads.download_roads(area), crs,
                                              speed_like=recipe["roads"].get("speed_like"))
    say("Places ...")
    defaults = recipe["places"]["defaults"]
    places = people.tie_to_junctions(
        people.places_table(people.download_places(area, defaults), defaults, crs), junctions)

    spec = recipe["water"]
    if spec["kind"] != "cems_package":
        raise ValueError(f"The recipe asks for water of kind '{spec['kind']}'; only 'cems_package' is built")
    rows_by_date, water_for_map, mapped_area, per_date = {}, {}, None, {}
    for date in recipe["dates"]:
        say(f"Water of {date['id']} ...")
        w = water_step.read_cems_package(base / date["zip"], date["stem"], spec["layers"], crs,
                                         depth_classes=spec.get("depth_classes"))
        rows, samples = water_step.measure(pieces, w, spec["depth_limit_m"], spec["sample_step_m"],
                                           spec["observed_min_m"])
        rows_by_date[date["id"]] = rows
        water_for_map[date["id"]] = water_step.outlines(w, spec["depth_limit_m"], recipe["map"]["water_simplify_m"],
                                                        recipe["map"]["water_min_area_m2"])
        if mapped_area is None:
            mapped_area = w.mapped_area
        values, times = np.unique(samples, return_counts=True)
        top = int(np.argmax(times)) if len(values) else None
        per_date[date["id"]] = {
            "rows": int(len(rows)),
            "bridge_pieces_touching_water": int(rows["bridge_over_water"].sum()),
            "pieces_with_unknown_observed_water_m": int(rows["observed_water_m"].isna().sum()),
            "pieces_with_unknown_deep_m": int(rows["deep_m"].isna().sum()),
            "pieces_with_depth_for_only_a_part_of_their_water": int(
                (rows["deep_m"].notna() & (rows["depth_known_m"] < rows["under_water_m"] - 2 * spec["sample_step_m"])).sum()),
            "evidence_observed": int((rows["evidence"] == "observed").sum()),
            "depth_samples": int(len(samples)),
            "most_frequent_depth_m": float(values[top]) if top is not None else None,
            "samples_with_that_depth": int(times[top]) if top is not None else None,
            "seen_water_ha": round(w.seen.area / 1e4, 1),
            "any_water_ha": round(w.any_water.area / 1e4, 1),
            "pieces_not_wholly_inside_the_image": int((~shapely.covers(w.image, pieces.geometry.values)).sum()),
        }
    wet_ids = set().union(*[set(t["section"]) for t in rows_by_date.values()]) if rows_by_date else set()

    checks = []
    if "flooded_km" in recipe.get("checks", {}):
        c = recipe["checks"]["flooded_km"]
        checks.extend(flooded_km_check(c, rows_by_date[c["date"]], pieces))
    if "people_in_mapped_area" in recipe.get("checks", {}) and mapped_area is not None:
        checks.append(people_check(recipe["checks"]["people_in_mapped_area"], places, mapped_area))
    if spec.get("depth_classes"):
        for date, rows in rows_by_date.items():
            checks.append(depth_sources_check(date, rows, spec["depth_classes"]["check_source"]))

    main_town, main_town_note = main_town_of(places, recipe["scenario"].get("main_town"))
    scenario = dict(recipe["scenario"])
    scenario["dates"] = [{"id": d["id"], "label": d["label"], "satellite": d["satellite"], "time_utc": d["time_utc"],
                          "product": d["stem"]} for d in recipe["dates"]]
    scenario["main_town"] = main_town
    scenario["sources"] = recipe["sources"]
    # The notes of the recipe, then what only the build can count.
    scenario["notes"] = list(recipe["notes"]) + [n for n in (main_town_note, parallel_note(pieces)) if n]
    scenario["checks"] = checks

    map_spec = recipe["map"]
    map_file = {
        "label": map_spec["label"], "source": map_spec["source"],
        "sections": lines_for_map(pieces, wet_ids, map_spec, crs),
        "water": water_for_map,
        "places": {p.id: [round(p.lon, map_spec["decimals"]), round(p.lat, map_spec["decimals"])]
                   for p in places.itertuples()},
        "mapped_area": water_step.rings(mapped_area, crs, map_spec["decimals"]) if mapped_area is not None else [],
    }

    sizes = {
        "scenario.json": write(folder, "scenario.json", scenario, 3),
        "network.json": write(folder, "network.json", network_file(junctions, pieces, recipe["roads"]), 2),
        "places.json": write(folder, "places.json", places_file(places), 1),
        "flood.json": write(folder, "flood.json", flood_file(rows_by_date, spec), 2),
        "options.json": write(folder, "options.json", options_file(recipe["options"], pieces, wet_ids), 5),
        "records.json": write(folder, "records.json", recipe["records"], 1),
        "counts.json": write(folder, "counts.json",
                             counts_file(recipe["counts"], recipe["counts_place_label"], pieces, places), 2),
        "map.json": write(folder, "map.json", map_file, 2, per_key={"water": 3}),
    }
    return {
        "folder": str(folder),
        "pieces": int(len(pieces)), "bridge_pieces": int(pieces["bridge"].sum()), "junctions": int(len(junctions)),
        "pieces_with_a_tagged_speed": int((pieces["speed_label"] == "Observed").sum()),
        "places": int(len(places)), "people": int(places["people"].sum()),
        "places_with_a_population_tag": int((places["label"] == "Observed").sum()),
        "main_town": main_town,
        "per_date": per_date,
        "pieces_with_water_on_any_date": len(wet_ids),
        "lines_in_map": len(map_file["sections"]),
        "checks": checks,
        "file_sizes_bytes": sizes,
        "seconds": round(time.time() - started, 1),
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python -X utf8 dimitar/data/build_scenario.py <recipe.json> [output folder]")
    summary = build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(json.dumps(plain(summary), ensure_ascii=False, indent=2))
