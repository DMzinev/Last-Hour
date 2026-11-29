"""Build a scenario folder (agreement A, docs/SPEC.md, section 4.3) from a recipe.

    python -X utf8 dimitar/data/build_scenario.py dimitar/data/recipes/evros-2026.json

What it does: runs the three measuring steps (roads.py, people.py, water.py)
for the scenario described by the recipe and writes the files of the folder.

Reads:  the recipe (a JSON file: the area, the dates and their map packages,
        the options, the traffic counts, the sources); OpenStreetMap through
        the cache folder named in the recipe; the map packages; and, where
        the recipe names them, a file of closure records and the file of
        dated facts behind those records.
Writes: scenario.json, network.json, places.json, flood.json, options.json,
        records.json, counts.json and map.json into the folder named by "out"
        in the recipe. It prints a summary of what it measured.

Everything special to one scenario is in its recipe. This file and the three
steps hold no name, date or number of a scenario: another scenario is another
recipe. Every path of a recipe is relative to the folder of the recipe.

A recipe may have a "water" block (map packages of a flood: flood.json gets
rows) or none (a scenario built from written closure records: flood.json has
the agreed keys and no rows). Its "records" block is either a ready list or
says which file of closure records to place on the network; its "options"
block is either a ready list or says which options of that file to take.
Of the placed records, records.json gets those that hold on every date of
the scenario; the others are written into scenario.json under
"records_on_some_dates" (see records_for_the_engine()).

This step only measures. It never decides whether a road is closed: a closure
record is copied with the status that its pages wrote.
"""

import heapq
import json
import math
import re
import sys
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import shapely
from shapely.geometry import Point

sys.path.insert(0, str(Path(__file__).resolve().parent))   # the three steps lie next to this file

import agreement_files  # noqa: E402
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
             "kind": p["kind"], "junction": p["junction"], "people": people_or_none(p["people"]),
             "label": p["label"], "source": p["source"]} for p in places.to_dict("records")]


def people_or_none(value):
    """A number of people as a whole number, or None where it is unknown. Never zero for "unknown"."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    return int(value)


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
    {"min_length_m": number}, {"no_ref": true}, {"bridge": true}. A piece
    matches a name if any of its names equals it, a ref if any of its road
    numbers equals it, road_types if its road type is one of them,
    min_length_m if it is at least that long, no_ref if it carries no road
    number at all, and bridge if it is a bridge piece.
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
    if where.get("no_ref"):
        keep &= pieces["refs"].map(lambda refs: not refs).to_numpy()
    if where.get("bridge"):
        keep &= pieces["bridge"].to_numpy(dtype=bool)
    return list(pieces["id"][keep])


def where_text(where):
    """A description of pieces_where() in words, for a text that a person reads."""
    parts = []
    if "ref" in where:
        parts.append(f"with the road number '{where['ref']}'")
    if "name" in where:
        parts.append(f"named '{where['name']}'")
    if where.get("no_ref"):
        parts.append("without a road number")
    if "road_types" in where:
        parts.append("of road type " + " or ".join(where["road_types"]))
    if "min_length_m" in where:
        parts.append(f"at least {where['min_length_m']} m long")
    return " and ".join(parts) if parts else "of any road"


def options_file(options, pieces, wet_ids, placed=None):
    """The content of options.json.

    Input: the "options" block of the recipe; the table of pieces; wet_ids =
    the pieces that have a flood row on any date; placed = {record id: the
    section the record was put on} (place_records()).
    Output: the options, each step with the ids of the sections it sets.

    A step names what it sets in one of two ways:
    - {"status": ..., "where": {...}}: roads by name or road number. Only
      pieces that touch water on some date are named: setting a dry piece
      would change nothing.
    - {"status": ..., "record": id}: the section that a closure record stands
      on. A record that could not be placed stops the run: an option cannot
      be compared on a place that is not on the network.
    - {"status": ..., "sections": [ids], "expect": {...}}: sections named by
      their id, for a stated what-if of a hypothetical scenario (no water map
      names them). Each id must be a piece of the network and must match the
      description under "expect" (pieces_where()), or the run stops: an id
      typed wrongly must not close another road in silence.
    """
    known_places = placed or {}         # no records placed: an option that sets a record stops the run
    out = []
    for option in options:
        steps = []
        for step in option["steps"]:
            chosen = {}
            for rule in step["set"]:
                if "record" in rule:
                    if rule["record"] not in known_places:
                        raise ValueError(f"Option '{option['id']}' sets the record '{rule['record']}', "
                                         "which is not placed on the network")
                    chosen[known_places[rule["record"]]] = rule["status"]
                    continue
                if "sections" in rule:
                    fitting = set(pieces_where(pieces, rule.get("expect", {})))
                    for piece_id in rule["sections"]:
                        if piece_id not in fitting:
                            raise ValueError(f"Option '{option['id']}' names the section '{piece_id}', which is not "
                                             f"a piece of the network {where_text(rule.get('expect', {}))}"
                                             + (" on a bridge" if rule.get("expect", {}).get("bridge") else ""))
                        chosen[piece_id] = rule["status"]
                    continue
                for piece_id in pieces_where(pieces, rule["where"]):
                    if piece_id in wet_ids:
                        chosen[piece_id] = rule["status"]
            steps.append({"name": step["name"], "set": chosen, "days": step["days"],
                          "label": step["label"], "source": step["source"]})
        entry = {"id": option["id"], "name": option["name"]}
        # What an option says about itself beyond its steps (options_from_listed()) is copied as it is.
        for key in ("compute", "not_computed_because", "steps_start_from"):
            if key in option:
                entry[key] = option[key]
        entry["steps"] = steps
        out.append(entry)
    return out


def options_from_listed(spec, listed):
    """Options that a side file lists, in the form of the "options" block of a recipe.

    Input: spec = the "options" block of a recipe that takes its options from
      a file: "set" = {option id: [for each step, the list of things it
      sets]}, and optionally "source_adds" = {option id: [for each step, a
      sentence to put after the source text, or null]} and
      "steps_start_from" (a word that says what the sections do that a step
      does not set; copied to every option).
      listed = the options of the file: id, name, steps (what, days, label,
      source).
    Output: a list as options_file() reads it.

    The name, the number of days, the label and the source of a step are
    copied from the file and never changed: an empty number of days stays
    empty. The recipe only says which section a step sets, because the file
    describes that in words. An option of the file without an entry in "set",
    an entry without an option, or a different number of steps stops the run.

    An option of such a file is a sequence of repairs: its cost is counted
    over the days of its steps. So an option with a step whose number of days
    the file leaves empty cannot be counted. It is marked for a program:
    "compute" is false and "not_computed_because" is the source text of the
    file for that step. Every other option gets "compute": true. Nothing is
    put in the place of the empty number.
    """
    known = {o["id"] for o in listed}
    extra = sorted(set(spec["set"]) - known)
    if extra:
        raise ValueError(f"The recipe sets options that the file does not list: {extra}")
    out = []
    for option in listed:
        sets = spec["set"].get(option["id"])
        if sets is None or len(sets) != len(option["steps"]):
            raise ValueError(f"The recipe must say what each of the {len(option['steps'])} steps of option "
                             f"'{option['id']}' sets")
        adds = spec.get("source_adds", {}).get(option["id"]) or [None] * len(sets)
        if len(adds) != len(sets):
            raise ValueError(f"'source_adds' of option '{option['id']}' needs one entry for each step")
        steps = [{"name": step["what"], "set": rules, "days": step["days"], "label": step["label"],
                  "source": step["source"] + ((" " if step["source"].endswith(".") else ". ") + add if add else "")}
                 for step, rules, add in zip(option["steps"], sets, adds)]
        empty = [step for step in option["steps"] if step["days"] is None]
        entry = {"id": option["id"], "name": option["name"], "compute": not empty}
        if empty:
            entry["not_computed_because"] = " ".join(step["source"] for step in empty)
        if "steps_start_from" in spec:
            entry["steps_start_from"] = spec["steps_start_from"]
        entry["steps"] = steps
        out.append(entry)
    return out


def notes_from_listed(spec, listed):
    """Notes that are copied from blocks of a side file, so that they cannot differ from it.

    Input: spec = [{"lead": the words before the copied text, "key": [the
      path of a block in the file]}, ...]; listed = the content of the file.
    Output: one text per entry of spec.
    A block is a text, a list of texts, or a dict or a list of dicts with the
    text under "what" or "note" and, optionally, fact ids under "facts"
    (they are put after the text in brackets). Several texts are numbered.
    """
    out = []
    for item in spec:
        block = listed
        for key in item["key"]:
            block = block[key]
        texts = []
        for part in block if isinstance(block, list) else [block]:
            if isinstance(part, dict):
                text = part.get("what") or part.get("note")
                if text is None:
                    raise ValueError(f"The block {item['key']} of the side file has an entry with no text "
                                     "under 'what' or 'note': there is nothing to copy")
                if part.get("facts"):
                    text += " (" + ", ".join(part["facts"]) + ")"
            else:
                text = part
            texts.append(text if text.endswith(".") else text + ".")
        if len(texts) > 1:
            texts = [f"({n}) {text}" for n, text in enumerate(texts, 1)]
        out.append(item["lead"] + " " + " ".join(texts))
    return out


def unknown_fact_ids(value, facts):
    """The fact ids named in any text of a value that the facts file does not hold.

    Input: any nested value; facts = {fact id: fact}.
    Output: a sorted list of ids. What counts as a fact id is read from the
    ids of the file themselves: a word of the same form (the same letters,
    the same number of digits).
    """
    forms = {re.sub(r"\d", r"\\d", re.escape(fact_id)) for fact_id in facts}
    text = json.dumps(value, ensure_ascii=False)
    named = set()
    for form in forms:
        named.update(re.findall(r"(?<![A-Za-z0-9])" + form + r"(?![A-Za-z0-9])", text))
    return sorted(named - set(facts))


# ---------------------------------------------------------------- routes on the pieces

def junction_of(places, name):
    """The junction of a named place.

    Input: the table of places with their junctions; a name, English or local
    (of two places with one name, the larger). Output: the junction id.
    """
    found = places.loc[(places["name"] == name) | (places["name_local"] == name)]
    if found.empty:
        raise ValueError(f"The recipe names the place '{name}', which is not in the study area")
    return found.sort_values(["people", "id"], ascending=[False, True]).iloc[0]["junction"]


def fastest_route(pieces, start, end, without=()):
    """The fastest route between two junctions over the road pieces.

    Input: the table of pieces (id, from, to, length_m, speed_kmh); two
      junction ids; without = ids of pieces that may not be used.
    Output: {"pieces": [ids in order], "km": length, "minutes": time}, or
      None when there is no route.
    The time of a piece is its length at its speed. Kilometres are measured
    along the fastest route, not along the shortest one (requirement C3 of
    docs/SPEC.md does the same).
    """
    without = set(without)
    near = {}
    for piece_id, a, b, metres, speed in zip(pieces["id"], pieces["from"], pieces["to"],
                                             pieces["length_m"], pieces["speed_kmh"]):
        if piece_id in without:
            continue
        minutes = float(metres) / 1000 / float(speed) * 60
        near.setdefault(a, []).append((b, piece_id, minutes, float(metres)))
        near.setdefault(b, []).append((a, piece_id, minutes, float(metres)))
    best, came, done = {start: 0.0}, {}, set()
    heap = [(0.0, str(start), start)]
    while heap:
        so_far, _, here = heapq.heappop(heap)
        if here in done:
            continue
        done.add(here)
        if here == end:
            break
        for nxt, piece_id, minutes, metres in near.get(here, ()):
            if nxt not in done and so_far + minutes < best.get(nxt, math.inf):
                best[nxt] = so_far + minutes
                came[nxt] = (here, piece_id, metres)
                heapq.heappush(heap, (so_far + minutes, str(nxt), nxt))
    if end not in done:
        return None
    ids, total, here = [], 0.0, end
    while here != start:
        here, piece_id, metres = came[here]
        ids.append(piece_id)
        total += metres
    return {"pieces": ids[::-1], "km": total / 1000, "minutes": best[end]}


# ---------------------------------------------------------------- closure records

def pages_text(fact):
    """The pages of one dated fact as a text: each page's name and the date it carries."""
    return "; ".join(s["name"] + (f", {s['published']}" if s.get("published") else "") for s in fact["sources"])


def record_source(record, facts, records_file, facts_file):
    """The source text of one closure record: the pages and their dates, by fact id.

    Input: the record (id, reliability, events with fact ids); facts = {fact
    id: fact with its "sources"}; the names of the two files.
    Output: one text. A fact id that the facts file does not hold stops the run.
    """
    ids = []
    for event in record["events"]:
        for fact_id in event.get("facts", []):
            if fact_id not in ids:
                ids.append(fact_id)
    missing = [f for f in ids if f not in facts]
    if missing or not ids:
        raise ValueError(f"Record '{record['id']}' names facts that {facts_file} does not hold, or none: {missing}")
    pages = " ".join(f"{fact_id}: {pages_text(facts[fact_id])}." for fact_id in ids)
    return (f"Closure record '{record['id']}' of {records_file} (who speaks: {record['reliability']}). "
            f"The pages and the dates they carry, by fact id of {facts_file}: {pages}")


def next_bridge_piece(table, chosen, point):
    """The bridge piece of a table that lies nearest to a point, the chosen piece left out.

    Input: a table of bridge pieces (id, geometry in metres); the index of
    the chosen piece; a point in metres.
    Output: (metres, piece id), or (None, None) when there is no other piece.
    """
    others = table.drop(index=chosen, errors="ignore")
    if others.empty:
        return None, None
    distance = others.geometry.distance(point).sort_values(kind="stable")
    return round(float(distance.iloc[0]), 1), others.at[distance.index[0], "id"]


def records_for_the_engine(entries, dates, which):
    """Which placed records go into records.json, and which are kept beside it.

    Input: entries = the placed records (each with "holds_on"); the dates of
      the scenario; which = "holds_on_every_date" or "all".
    Output: (for records.json, the others).

    The agreed form of records.json has no field that says on which date a
    record holds: a reader of that form lays every record on every date. With
    "holds_on_every_date" only the records that hold on every date go into
    records.json, so that such a reader gets a state that the pages support
    on each date; the others are returned for a list beside it. With "all"
    every placed record goes into records.json, which needs a reader that
    obeys "holds_on".
    """
    if which == "all":
        return list(entries), []
    if which != "holds_on_every_date":
        raise ValueError(f"'in_records_file' must be 'holds_on_every_date' or 'all', not '{which}'")
    every = {d["id"] for d in dates}
    always = [e for e in entries if every <= set(e["holds_on"])]
    return always, [e for e in entries if not every <= set(e["holds_on"])]


def place_records(spec, listed, facts, pieces, places, dates):
    """Put written closure records on bridge pieces of the network.

    Input:
      spec = the "records" block of a recipe: "from_file" and "facts_file"
        (names, for the source texts), "max_m_from_point", "place_label" and
        "place" = {record id: {"where": which road, "between": [place,
        place] for a record without a stated point, "second_look": {"lat",
        "lon", "from"} (a point from another source, to compare with),
        "note": a sentence for the reader}}.
      listed = the records of the file (id, what, status, kind, reliability,
        events, days, placement). facts = {fact id: fact}.
      pieces = the table of roads.py (the line of a piece in metres);
      places = the table of places with their junctions.
      dates = the dates of the recipe; a date names in "closed" the ids of
        the records that the file reports closed on it.
    Output: (entries, not_placed, placed, checks).
      entries: one entry per placed record, in the form of records.json
        (records_for_the_engine() then says which of them go into that file).
      not_placed: [{"id", "what", "reason"}] for the records left out.
      placed: {record id: section id}.
      checks: one entry per placed record: how far it stands from its point,
        and how far the next bridge piece of the same road and the next
        bridge piece of any road are.

    How a record is placed:
    - The file marks it "not placed": it stays out, with the file's reason.
    - The file states a point: the record goes on the nearest bridge piece of
      the named road, if that piece is at most max_m_from_point away. The
      position written is the stated point.
    - The file states a rule in words and no point: the recipe turns it into
      "the bridge piece of the named road on the fastest route between two
      places". The record is placed only if exactly one such piece exists;
      the position written is the middle of that piece.
    Nothing is forced: a record whose bridge is not found is left out and
    its reason is returned. The status, the kind, the events, the numbers of
    days and every other key of a record except "placement" are copied from
    the file as they are; an empty value stays empty.
    """
    crs = pieces.crs
    bridges = pieces.loc[pieces["bridge"].to_numpy(dtype=bool)]
    known = {r["id"] for r in listed}
    for date in dates:
        unknown = sorted(set(date.get("closed", [])) - known)
        if unknown:
            raise ValueError(f"Date '{date['id']}' names records that the file does not hold: {unknown}")
    limit = spec["max_m_from_point"]
    entries, not_placed, placed, checks = [], [], {}, []

    def left_out(record, reason, rule=None):
        note = (rule or {}).get("note")
        not_placed.append({"id": record["id"], "what": record["what"],
                           "reason": reason + (" " + note if note else "")})

    for record in listed:
        placement = record.get("placement") or {}
        rule = spec["place"].get(record["id"])
        if placement.get("label") == "not placed":
            left_out(record, f"The file of records marks it 'not placed': {placement.get('how')}.", rule)
            continue
        if rule is None:
            raise ValueError(f"The recipe has no placing rule for the record '{record['id']}'")
        on_road = bridges.loc[bridges["id"].isin(pieces_where(pieces, rule.get("where", {})))]
        road = where_text(rule.get("where", {}))
        check = {"what": f"How far the record '{record['id']}' stands from its stated point", "record": record["id"]}
        if placement.get("lat") is not None and placement.get("lon") is not None:
            lat, lon = placement["lat"], placement["lon"]
            if on_road.empty:
                left_out(record, f"No bridge piece {road} is in the network.", rule)
                continue
            point = gpd.GeoSeries([Point(lon, lat)], crs=WGS84).to_crs(crs).iloc[0]
            distance = on_road.geometry.distance(point).sort_values(kind="stable")
            nearest, metres = distance.index[0], round(float(distance.iloc[0]), 1)
            if metres > limit:
                left_out(record, f"The nearest bridge piece {road} is {metres} m from the stated point "
                                 f"({lat}, {lon}), more than the {limit} m allowed.", rule)
                continue
            how = (f"The file of records states a point ({placement.get('how')}). The record stands on the nearest "
                   f"bridge piece {road}, {metres} m from that point.")
            measured_from = "that point"
            check.update({"stated_point": [lat, lon], "placed_m_from_point": metres, "allowed_m": limit})
        else:
            if "between" not in rule:
                left_out(record, f"The file of records states no point ({placement.get('how')}), and the recipe "
                                 "has no rule that can be carried out on the network.", rule)
                continue
            a, b = rule["between"]
            route = fastest_route(pieces, junction_of(places, a), junction_of(places, b))
            on_route = on_road.loc[on_road["id"].isin(route["pieces"])] if route else on_road.iloc[0:0]
            # With no route, on_route is empty, so "route is None" changes nothing; it tells that route is set below.
            if route is None or len(on_route) != 1:
                found = "no route was found" if route is None else (
                    f"{len(on_route)} bridge pieces {road} lie on the fastest route between {a} and {b} "
                    f"({round(route['km'], 1)} km over today's OpenStreetMap roads)"
                    + (": " + ", ".join(on_route["id"]) if len(on_route) else ""))
                left_out(record, f"The file of records states a rule, not a point ({placement.get('how')}). Carried "
                                 f"out on the network: {found}; exactly one is needed, and nothing is forced.", rule)
                continue
            nearest, metres = on_route.index[0], None
            point = on_route.geometry.iloc[0].interpolate(0.5, normalized=True)
            middle = gpd.GeoSeries([point], crs=crs).to_crs(WGS84).iloc[0]
            lat, lon = round(middle.y, 7), round(middle.x, 7)
            how = (f"The file of records states a rule, not a point ({placement.get('how')}). Carried out on the "
                   f"network: the only bridge piece {road} on the fastest route between {a} and {b} "
                   f"({round(route['km'], 1)} km over today's OpenStreetMap roads). The position written is the "
                   f"middle of that piece.")
            measured_from = "the middle of the piece"
            check.update({"stated_point": None, "placed_m_from_point": None, "allowed_m": limit})
        # The other bridges that the record could be confused with: the nearest other bridge piece of the
        # same named road, and the nearest other bridge piece of any road (requirement O5 of docs/SPEC.md
        # speaks of the nearest other crossing, whatever its road).
        same_m, _ = next_bridge_piece(on_road, nearest, point)
        any_m, any_id = next_bridge_piece(bridges, nearest, point)
        how += (" The next nearest bridge piece " + road + (f" is {same_m} m from {measured_from}"
                                                            if same_m is not None else " does not exist")
                + "; the next nearest bridge piece of any road "
                + (f"is {any_m} m from it ({any_id})." if any_m is not None else "does not exist."))
        check.update({"next_nearest_bridge_piece_of_the_same_road_m": same_m,
                      "next_nearest_bridge_piece_of_any_road_m": any_m,
                      "next_nearest_bridge_piece_of_any_road": any_id})
        section = pieces.at[nearest, "section"]
        look = rule.get("second_look")
        if look:
            point = gpd.GeoSeries([Point(look["lon"], look["lat"])], crs=WGS84).to_crs(crs).iloc[0]
            apart = round(float(pieces.geometry[nearest].distance(point)), 1)
            how += f" A second look: the piece is {apart} m from the point {look['lat']}, {look['lon']} ({look['from']})."
            check.update({"second_look_point": [look["lat"], look["lon"]], "second_look_m": apart,
                          "second_look_from": look["from"]})
        if rule.get("note"):
            how += " " + rule["note"]
        placed[record["id"]] = section
        dated = [e["date"] for e in record["events"] if e.get("date")]
        entry = {
            "id": record["id"], "section": section, "lat": lat, "lon": lon,
            "status": record["status"], "kind": record["kind"],
            "what": record["what"], "reliability": record["reliability"],
            "source": record_source(record, facts, spec["from_file"], spec["facts_file"]),
            "time": dated[0] if dated else None,
            "holds_on": [d["id"] for d in dates if record["id"] in d.get("closed", [])],
            "events": record["events"], "days": record["days"],
        }
        # Whatever else the file says about the record is copied as it is; only its "placement"
        # block is not, because the entry says where the record stands in its own fields.
        for extra, value in record.items():
            if extra != "placement" and extra not in entry:
                entry[extra] = value
        entry.update({"position_error_m": None, "interference": None, "satellite_systems": None,
                      "galileo_satellites": None,
                      "placed_how": how, "placed_m_from_point": metres, "place_label": spec["place_label"]})
        entries.append(entry)
        check.update({"section": section, "bridge_piece_length_m": float(pieces.at[nearest, "length_m"]),
                      "label": "Derived",
                      "source": f"The distance between the point and the line of the piece in network.json "
                                f"(OpenStreetMap). The points are those of {spec['from_file']}"
                                + (" and of the second look named above" if look else "")
                                + ". A person must still confirm that this is the bridge the pages mean"})
        checks.append(check)
    return entries, not_placed, placed, checks


def dates_of_records(dates, placed):
    """The dates of a scenario whose states come from closure records: the "dates" of scenario.json.

    Input: the dates of the recipe (id, label, what, and "closed" = the ids
    of the records that the file reports closed on that date); placed =
    {record id: section}.
    Output: the dates, each with "records_that_hold" (the placed records of
    its "closed") and "closed_but_not_placed" (the others: closures that the
    state of this date lacks). Every other key of a date is copied.
    """
    out = []
    for date in dates:
        entry = {k: v for k, v in date.items() if k != "closed"}
        entry["records_that_hold"] = [r for r in date.get("closed", []) if r in placed]
        entry["closed_but_not_placed"] = [r for r in date.get("closed", []) if r not in placed]
        out.append(entry)
    return out


def route_checks(spec, pieces, places, placed):
    """How much longer the fastest routes get without the piece of one record: entries for scenario.json.

    Input: spec = {"record": id, "pairs": [[place, place], ...], "source":
    text}; the tables of pieces and places; placed = {record id: section}.
    Output: one entry per pair: whether a route exists with and without the
    piece, its kilometres and minutes both ways, and the difference. A route
    that does not exist gives empty values, never zero.
    The label is Derived when every piece on both routes has a tagged speed,
    and Assumed when one of them has an assumed speed: the weakest input decides.
    """
    if spec["record"] not in placed:
        return []
    section = placed[spec["record"]]
    closed = set(pieces["id"][(pieces["section"] == section).to_numpy()])
    speed_label = dict(zip(pieces["id"], pieces["speed_label"]))
    out = []
    for a, b in spec["pairs"]:
        start, end = junction_of(places, a), junction_of(places, b)
        with_piece, without = fastest_route(pieces, start, end), fastest_route(pieces, start, end, closed)
        used = [i for r in (with_piece, without) if r for i in r["pieces"]]
        assumed = sum(1 for i in used if speed_label[i] != "Observed")

        def value(route, key, digits):
            return round(route[key], digits) if route else None

        if with_piece is not None and without is not None:
            extra_km = round(without["km"] - with_piece["km"], 2)
            extra_minutes = round(without["minutes"] - with_piece["minutes"], 1)
        else:
            extra_km = extra_minutes = None       # a pair with no route one way has no difference: unknown
        out.append({
            "what": f"Fastest route {a} - {b}, with and without the piece of the record '{spec['record']}'",
            "from": a, "to": b, "section_removed": section,
            "route_with_the_piece": with_piece is not None, "route_without_the_piece": without is not None,
            "km_with": value(with_piece, "km", 2), "minutes_with": value(with_piece, "minutes", 1),
            "km_without": value(without, "km", 2), "minutes_without": value(without, "minutes", 1),
            "extra_km": extra_km,
            "extra_minutes": extra_minutes,
            "fastest_route_uses_the_piece": bool(with_piece and closed & set(with_piece["pieces"])),
            "pieces_on_the_two_routes": len(used), "of_which_with_an_assumed_speed": assumed,
            "label": "Assumed" if assumed else "Derived",
            "source": "Computed by the build from network.json: the fastest route by the length and the speed of "
                      "each piece, kilometres measured along that route. " + spec["source"],
        })
    return out


def routes_note(entries):
    """One sentence for the notes that sums up the entries of route_checks(), or None when there are none.

    It is written by the build, so that the size of the detour is said in
    words next to the numbers and cannot differ from them.
    """
    if not entries:
        return None
    cut = [e for e in entries if e["route_with_the_piece"] and not e["route_without_the_piece"]]
    both = [e for e in entries if e["extra_km"] is not None]
    text = (f"ROUTE CHECK, to read before any cost of this scenario is shown: without the section "
            f"{entries[0]['section_removed']}, {len(cut)} of the {len(entries)} checked pairs of places have no route.")
    if both:
        km, minutes = [e["extra_km"] for e in both], [e["extra_minutes"] for e in both]
        unused = sum(1 for e in both if not e["fastest_route_uses_the_piece"])
        weakest = "Assumed" if any(e["label"] == "Assumed" for e in both) else "Derived"
        text += (f" For the {len(both)} pairs that keep a route, the fastest route gets longer by {min(km)} to "
                 f"{max(km)} km and by {min(minutes)} to {max(minutes)} minutes; the fastest route of {unused} of "
                 f"them does not cross the section at all. The label of these figures is {weakest}; their limits "
                 f"are in the source text of each entry of 'checks'.")
    return text


def parts_of_the_network(pieces, without=()):
    """Which junctions can reach each other over the road pieces.

    Input: the table of pieces (id, from, to); without = ids of pieces that
    may not be used. Output: {junction id: a number of its part of the
    network}; two junctions have a route exactly when their numbers are equal.
    """
    without = set(without)
    near = {}
    for piece_id, a, b in zip(pieces["id"], pieces["from"], pieces["to"]):
        near.setdefault(a, [])
        near.setdefault(b, [])
        if piece_id not in without:
            near[a].append(b)
            near[b].append(a)
    part = {}
    for number, start in enumerate(near):
        if start in part:
            continue
        part[start], todo = number, [start]
        while todo:
            for nxt in near[todo.pop()]:
                if nxt not in part:
                    part[nxt] = number
                    todo.append(nxt)
    return part


def date_state_checks(spec, dates, placed, pieces, places, main_town):
    """What the state of each date does to the routes between the places: entries for scenario.json.

    Input: spec = {"source": text}; dates = the dates as dates_of_records()
      gives them (each with "records_that_hold"); placed = {record id:
      section}; the tables of pieces and places; main_town = a place id.
    Output: one entry per date that has a record: the sections of all its
      records taken away together, how many pairs of places then have no
      route, and which places have no route to the main town, with their
      people.
    Whether a route exists does not depend on any speed, so the counts are
    Derived from the network. The number of people carries the weakest label
    of the places it sums.
    """
    before = parts_of_the_network(pieces)
    rows = places.to_dict("records")
    town = next(p["junction"] for p in rows if p["id"] == main_town)
    out = []
    for date in dates:
        records = date.get("records_that_hold", [])
        if not records:
            continue
        sections = [placed[r] for r in records]
        closed = set(pieces["id"][pieces["section"].isin(sections).to_numpy()])
        after = parts_of_the_network(pieces, closed)
        had = lost = 0
        for i, a in enumerate(rows):
            for b in rows[i + 1:]:
                if before[a["junction"]] == before[b["junction"]]:
                    had += 1
                    lost += after[a["junction"]] != after[b["junction"]]
        cut = [p for p in rows if before[p["junction"]] == before[town] and after[p["junction"]] != after[town]]
        people = [p["people"] for p in cut]
        known = bool(cut) and all(v is not None and v == v for v in people)     # v == v is false for "not a number"
        out.append({
            "what": f"The state of the date '{date['id']}': the network without the sections of every record that "
                    f"holds on it",
            "date": date["id"], "records": list(records), "sections_removed": sections,
            "pairs_of_places_with_a_route_before": had, "pairs_of_places_that_lose_their_route": lost,
            "places_without_a_route_to_the_main_town": [text_or_none(p["name"]) or text_or_none(p["name_local"])
                                                        or p["id"] for p in cut],
            "people_of_those_places": int(sum(people)) if known else None,
            "label": "Assumed" if any(p["label"] == "Assumed" for p in cut) else "Derived",
            "source": "Counted by the build from network.json and places.json: two places have a route when their "
                      "junctions are joined by road pieces. No speed is used. " + spec["source"],
        })
    return out


def date_states_note(entries):
    """One sentence for the notes that sums up the entries of date_state_checks(), or None when there are none."""
    if not entries:
        return None
    parts = []
    for e in entries:
        count = len(e["sections_removed"])
        text = (f"on '{e['date']}', with the {count} section{'s' if count != 1 else ''} of its records taken away "
                f"together, {e['pairs_of_places_that_lose_their_route']} of the "
                f"{e['pairs_of_places_with_a_route_before']} pairs of places have no route")
        if e["places_without_a_route_to_the_main_town"]:
            people = e["people_of_those_places"]
            text += (" and " + ", ".join(e["places_without_a_route_to_the_main_town"])
                     + (f" ({people} people)" if people is not None else "") + " cannot reach the main town")
        parts.append(text)
    return ("STATE OF EACH DATE, to read before any cost of this scenario is shown: " + "; ".join(parts)
            + ". A pair without a route is not a detour of some minutes: its trips cannot be made. The counts "
              "are in 'checks'.")


def places_expected_check(names, places):
    """Whether the places that the recipe expects are in the study area: one entry for scenario.json."""
    have = set(places["name"].dropna()) | set(places["name_local"].dropna())
    missing = [n for n in names if n not in have]
    return {"what": "Places that the recipe expects inside the study area", "expected": list(names),
            "missing": missing, "label": "Observed",
            "source": "The place names of places.json (OpenStreetMap). A missing place is reported, never invented"}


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
    place with the most people is taken, among the places that have a number,
    and the text says so.
    """
    if name:
        found = places.loc[(places["name"] == name) | (places["name_local"] == name)]
        if found.empty:
            raise ValueError(f"The recipe names the main town '{name}', which is not in the study area")
        row = found.sort_values(["people", "id"], ascending=[False, True]).iloc[0]
        return row["id"], f"The main town ({name}) is named in the recipe of the scenario."
    counted = places.loc[places["people"].notna()]
    if counted.empty:
        raise ValueError("No place has a number of people and the recipe names no main town: name one in the recipe")
    row = counted.sort_values(["people", "id"], ascending=[False, True]).iloc[0]
    return row["id"], (f"The main town ({row['name']}) is not named in the recipe: the build took the place with the "
                       f"most people ({int(row['people'])}, {row['label']}).")


def people_check(spec, places, mapped_area):
    """Requirement D6: the people of our places inside the mapped area next to the service's estimate."""
    inside = places.loc[shapely.contains_xy(mapped_area, places["x"].to_numpy(), places["y"].to_numpy())]
    known = inside.loc[inside["people"].notna()]
    ours = int(known["people"].sum())
    return {
        "what": "People of our places inside the area that the service mapped. Our figure counts only the places "
                "that have a number: it is a lower bound while some places have none",
        "ours": ours, "places_counted": int(len(known)),
        "places_without_a_number": int(len(inside) - len(known)),
        "service_estimate": spec["service_estimate"], "difference": ours - spec["service_estimate"],
        "difference_share": round((ours - spec["service_estimate"]) / spec["service_estimate"], 3),
        "of_which_from_the_population_grid": int(known.loc[known["label"] == "Modelled", "people"].sum()),
        "label": "Modelled" if (known["label"] == "Modelled").any() else "Derived",
        "source": "Ours: the sum of people of places.json for the places inside mapped_area of map.json that "
                  "have a number: a population tag of OpenStreetMap, or the population grid where the recipe "
                  "names one. No default is filled in for the others (decision 024). "
                  "The service's: " + spec["source"],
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
    place_types = recipe["places"]["types"]
    places = people.tie_to_junctions(
        people.places_table(people.download_places(area, place_types), place_types, crs), junctions)
    # Places without a population tag take their people from the population grid, where the recipe names one
    # and its file is on this computer. Without the file they stay unknown: nothing is filled in.
    grid_summary, grid = None, recipe["places"].get("grid")
    if grid:
        archive = (base / grid["file"]).resolve()
        if archive.exists():
            say("People from the population grid ...")
            share, _, _ = people.grid_people_by_place(
                places, f"/vsizip/{archive.as_posix()}/{grid['tif']}", area, crs)
            places, grid_summary = people.fill_from_grid(places, share, grid)
        else:
            say(f"The population grid {archive.name} is not on this computer: places without a tag stay unknown")
    # A way for people on foot that a field report stands on: one section of its own, joined to no road.
    # Added after the places are tied to junctions, so that no place is tied to it.
    on_foot = []
    for extra in recipe["roads"].get("sections_on_foot", []):
        line, tags = roads.way_from_saved_answer(base / extra["answer"], extra["way"])
        junctions, pieces, said = roads.add_section_on_foot(junctions, pieces, extra, line, tags, crs)
        on_foot.append(dict(said, why=extra["why"]))

    # A recipe without a "water" block has no flood map: flood.json then takes its head from the
    # "flood" block of the recipe and has no rows, and the map file has empty water for each date.
    spec = recipe.get("water")
    if spec is not None and spec["kind"] != "cems_package":
        raise ValueError(f"The recipe asks for water of kind '{spec['kind']}'; only 'cems_package' is built")
    rows_by_date, water_for_map, mapped_area, per_date = {}, {}, None, {}
    if spec is not None:             # no water block: no flood rows, and the map has empty water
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

    # Closure records: a ready list in the recipe, or a file of records to place on the network.
    records, not_placed, placed, record_checks, listed_file = recipe["records"], [], {}, [], None
    records_beside, copied_notes, facts, facts_file = None, [], None, None
    if isinstance(records, dict):
        say("Closure records ...")
        records_spec = records
        facts_file = records_spec["facts_file"]
        listed_file = json.loads((base / records_spec["from_file"]).read_text(encoding="utf-8"))
        facts = {f["id"]: f for f in
                 json.loads((base / facts_file).read_text(encoding="utf-8"))["facts"]}
        all_placed, not_placed, placed, record_checks = place_records(
            records_spec, listed_file["records"], facts, pieces, places, recipe["dates"])
        records, records_beside = records_for_the_engine(
            all_placed, recipe["dates"], records_spec.get("in_records_file", "holds_on_every_date"))
        copied_notes = notes_from_listed(records_spec.get("notes_from_file", []), listed_file)

    # The options: a ready list in the recipe, or the options that a side file lists.
    options = recipe["options"]
    if isinstance(options, dict):
        side = json.loads((base / options["from_file"]).read_text(encoding="utf-8"))
        for key in options["key"]:
            side = side[key]
        options = options_from_listed(options, side)
    # The dates of a scenario without a flood map come from its records.
    record_dates = dates_of_records(recipe["dates"], placed) if spec is None else None
    if record_dates is not None and isinstance(recipe["records"], list):
        # Records that the recipe gives ready (a field report, for example) say themselves on which
        # dates they hold: the list of each date is taken from them, so that the two cannot disagree.
        for entry in record_dates:
            entry["records_that_hold"] = [r["id"] for r in records if entry["id"] in r.get("holds_on", [])]

    checks = []
    if "flooded_km" in recipe.get("checks", {}):
        c = recipe["checks"]["flooded_km"]
        checks.extend(flooded_km_check(c, rows_by_date[c["date"]], pieces))
    if "people_in_mapped_area" in recipe.get("checks", {}) and mapped_area is not None:
        checks.append(people_check(recipe["checks"]["people_in_mapped_area"], places, mapped_area))
    if grid_summary is not None:
        checks.append(grid_summary)
    if spec is not None and spec.get("depth_classes"):
        for date, rows in rows_by_date.items():
            checks.append(depth_sources_check(date, rows, spec["depth_classes"]["check_source"]))
    if "places_expected" in recipe.get("checks", {}):
        checks.append(places_expected_check(recipe["checks"]["places_expected"], places))
    route_entries = []
    if "routes_without" in recipe.get("checks", {}):
        route_entries = route_checks(recipe["checks"]["routes_without"], pieces, places, placed)
    checks.extend(route_entries)

    main_town, main_town_note = main_town_of(places, recipe["scenario"].get("main_town"))
    state_entries = []
    if "date_states" in recipe.get("checks", {}) and record_dates is not None:
        state_entries = date_state_checks(recipe["checks"]["date_states"], record_dates, placed, pieces, places,
                                          main_town)
    checks.extend(state_entries)
    checks.extend(record_checks)

    scenario = dict(recipe["scenario"])
    if spec is not None:
        scenario["dates"] = [{"id": d["id"], "label": d["label"], "satellite": d["satellite"],
                              "time_utc": d["time_utc"], "product": d["stem"]} for d in recipe["dates"]]
    else:
        scenario["dates"] = record_dates
    scenario["main_town"] = main_town
    if records_beside is not None:
        scenario["records_on_some_dates"] = records_beside
    scenario["sources"] = recipe["sources"]
    # The notes of the recipe, then what is copied from the side file, then what only the build can count.
    scenario["notes"] = list(recipe["notes"]) + copied_notes
    scenario["notes"] += [n for n in (main_town_note, parallel_note(pieces)) if n]
    scenario["notes"] += [n for n in (routes_note(route_entries), date_states_note(state_entries)) if n]
    scenario["notes"] += [f"Not placed, and so not in records.json: the record '{r['id']}' ({r['what']}). {r['reason']}"
                          for r in not_placed]
    scenario["notes"] += [
        f"SECTION ON FOOT, to read before the report that stands on it: the section '{s['id']}' is way {s['way']} of "
        f"OpenStreetMap, of type '{s['road_type']}' ({s['length_m']} m, a bridge: {'yes' if s['bridge'] else 'no'}). "
        f"It carries no road for cars. It is in network.json as one piece with two junctions of its own, joined to no "
        f"road: no car is routed over it and it changes no route and no cost. {s['why']}"
        for s in on_foot]
    scenario["checks"] = checks
    # What agreement A gained with specification version 5: the region here, traffic.json and
    # sources.json below. They come from a side file that the recipe names with "agreement".
    extras = None
    if recipe.get("agreement"):
        extras = json.loads((base / recipe["agreement"]).read_text(encoding="utf-8"))
        if extras["scenario"] != scenario["id"]:
            raise ValueError(f"{recipe['agreement']} is for '{extras['scenario']}', the recipe for '{scenario['id']}'")
        scenario["region"] = agreement_files.region_block(extras["region"]) if extras.get("region") else None
    if facts is not None:
        # A fact id in any text of the folder must be an id of the facts file: a wrong id would send a
        # reader to a page that does not say what the folder says.
        unknown = unknown_fact_ids([scenario, records, options], facts)
        if unknown:
            raise ValueError(f"The folder would name fact ids that {facts_file} does not hold: {unknown}")

    options_out = options_file(options, pieces, wet_ids, placed)
    map_spec = recipe["map"]
    if spec is None:
        water_for_map = {d["id"]: {"deep": [], "shallow": []} for d in recipe["dates"]}
    map_file = {
        "label": map_spec["label"], "source": map_spec["source"],
        "sections": lines_for_map(pieces, wet_ids | set(placed.values()) | {s["id"] for s in on_foot}
                                  | {r["section"] for r in records if r.get("section")}
                                  | {s for o in options_out for step in o["steps"] for s in step["set"]},
                                  map_spec, crs),
        "water": water_for_map,
        "places": {p.id: [round(p.lon, map_spec["decimals"]), round(p.lat, map_spec["decimals"])]
                   for p in places.itertuples()},
        "mapped_area": water_step.rings(mapped_area, crs, map_spec["decimals"]) if mapped_area is not None else [],
    }

    counts = counts_file(recipe["counts"], recipe.get("counts_place_label"), pieces, places)
    sizes = {
        "scenario.json": write(folder, "scenario.json", scenario, 3),
        "network.json": write(folder, "network.json", network_file(junctions, pieces, recipe["roads"]), 2),
        "places.json": write(folder, "places.json", places_file(places), 1),
        "flood.json": write(folder, "flood.json",
                            flood_file(rows_by_date, spec if spec is not None else recipe["flood"]), 2),
        "options.json": write(folder, "options.json", options_out, 5),
        "records.json": write(folder, "records.json", records, 3),
        "counts.json": write(folder, "counts.json", counts, 2),
        "map.json": write(folder, "map.json", map_file, 2, per_key={"water": 3}),
    }
    if extras is not None:
        traffic = agreement_files.traffic_rows(extras["traffic"], places_file(places))
        # Where on the network the counting station of a corridor stands, as counts.json places it.
        stations = {c["station"]: c for c in counts if c.get("station")}
        for row in traffic:
            at = stations.get(row["station"])
            row["counted_at"] = None if at is None else {
                "section": at["section"], "placed": at["placed"], "label": at["place_label"]}
        sizes["traffic.json"] = write(folder, "traffic.json", traffic, 2)
        sizes["sources.json"] = write(folder, "sources.json",
                                      agreement_files.sources_rows(extras["raw_inputs"], base), 2)
    summary = {
        "folder": str(folder),
        "pieces": int(len(pieces)), "bridge_pieces": int(pieces["bridge"].sum()), "junctions": int(len(junctions)),
        "pieces_with_a_tagged_speed": int((pieces["speed_label"] == "Observed").sum()),
        "places": int(len(places)), "people": int(places["people"].sum()),
        "places_with_a_number_of_people": int(places["people"].notna().sum()),
        "places_with_a_population_tag": int((places["source"] == people.OBSERVED_SOURCE).sum()),
        "places_without_a_number_of_people": int(places["people"].isna().sum()),
        "main_town": main_town,
        "per_date": per_date,
        "pieces_with_water_on_any_date": len(wet_ids),
        "lines_in_map": len(map_file["sections"]),
        "checks": checks,
        "file_sizes_bytes": sizes,
        "seconds": round(time.time() - started, 1),
    }
    if listed_file is not None and records_beside is not None:     # the two are set together, from a file of records
        summary["records_placed"] = placed
        summary["records_in_records_json"] = [r["id"] for r in records]
        summary["records_on_some_dates"] = [r["id"] for r in records_beside]
        summary["records_not_placed"] = not_placed
    return summary


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python -X utf8 dimitar/data/build_scenario.py <recipe.json> [output folder]")
    summary = build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(json.dumps(plain(summary), ensure_ascii=False, indent=2))
