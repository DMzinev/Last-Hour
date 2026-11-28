"""Check a scenario folder against agreement A (docs/SPEC.md, section 4.3).

The data work writes a scenario folder; the engine reads it. This check says
in plain words what is wrong with a folder, so that a mistake in the data is
found here and not as a strange number on the page.

    python -I -X utf8 dimitar/data/check_folder.py contracts/worked-example

Prints one line for each problem. "ERROR": the folder breaks the agreement.
"WARNING": allowed, but a person should read it. Ends with code 1 on an error.

Plain Python only: no library is needed to run it.
"""

import json
import sys
from pathlib import Path

REQUIRED = ["scenario.json", "network.json", "places.json", "flood.json", "options.json",
            "records.json", "counts.json", "map.json"]
OPTIONAL = ["trips.json"]
LABELS = {"Observed", "Derived", "Modelled", "Fitted", "Assumed"}
STATUSES = {"open", "slow", "closed"}
KINDS = {"measured", "replay_of_record", "simulated"}
COUNT_USES = {"fit", "upper_limit", "check_range"}
SCENARIO_FIELDS = ["id", "name", "kind", "banner", "country", "dates", "main_town", "sources"]
PIECE_FIELDS = ["id", "from", "to", "length_m", "speed_kmh", "section", "road_type", "bridge"]
PART_M = 20     # the 20 m of rule P1 (docs/SPEC.md): from so many metres of water a section changes its status


def read(folder, name):
    """The content of one file of the folder, or None if it is missing or is not valid JSON."""
    path = Path(folder) / name
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def has_label(item):
    return isinstance(item, dict) and item.get("label") in LABELS and bool(item.get("source"))


def reachable(pieces, start):
    """The junctions that can be reached from one junction before the flood."""
    near = {}
    for p in pieces:
        near.setdefault(p["from"], set()).add(p["to"])
        near.setdefault(p["to"], set()).add(p["from"])
    seen, todo = {start}, [start]
    while todo:
        for nxt in near.get(todo.pop(), ()):
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    return seen


def check(folder):
    """Return a list of (level, message). level is "ERROR" or "WARNING"."""
    out = []
    err = lambda m: out.append(("ERROR", m))        # noqa: E731
    warn = lambda m: out.append(("WARNING", m))     # noqa: E731

    data = {}
    for name in REQUIRED + OPTIONAL:
        data[name] = read(folder, name)
        if data[name] is None and (name in REQUIRED or (Path(folder) / name).exists()):
            err(f"{name}: the file is missing or cannot be read")
    if out:
        return out
    sc, net, places, flood = data["scenario.json"], data["network.json"], data["places.json"], data["flood.json"]
    options, records, counts, map_, trips = (data["options.json"], data["records.json"], data["counts.json"],
                                             data["map.json"], data["trips.json"])

    # ---- scenario.json ----
    for field in SCENARIO_FIELDS:
        if field not in sc:
            err(f"scenario.json: the field '{field}' is missing")
    if any(level == "ERROR" for level, _ in out):
        return out
    if sc["kind"] not in ("real", "hypothetical"):
        err("scenario.json: 'kind' must be 'real' or 'hypothetical'")
    if sc["kind"] == "hypothetical" and "hypothetical" not in str(sc["banner"]).lower():
        err("scenario.json: a hypothetical scenario must say 'Hypothetical' in its banner")
    dates = [d.get("id") for d in sc["dates"]]
    if not dates or len(set(dates)) != len(dates):
        err("scenario.json: 'dates' must hold at least one date, each with its own id")
    if not all(has_label(s) for s in sc["sources"]):
        err("scenario.json: every source needs a label and a source text")

    # ---- network.json ----
    junctions = {j.get("id") for j in net.get("junctions", [])}
    if any(j.get("lon") is None or j.get("lat") is None for j in net.get("junctions", [])):
        err("network.json: a junction has no position")
    pieces = net.get("pieces", [])
    lack = sorted({f for p in pieces for f in PIECE_FIELDS if p.get(f) is None})
    if lack or not pieces:
        err(f"network.json: no pieces, or some pieces lack {lack}")
        return out
    if len({p["id"] for p in pieces}) != len(pieces):
        err("network.json: piece ids are not unique")
    loose = [p["id"] for p in pieces if p["from"] not in junctions or p["to"] not in junctions]
    if loose:
        err(f"network.json: {len(loose)} pieces end at a junction that is not listed, for example {loose[0]}")
    bad = [p["id"] for p in pieces if not (p["length_m"] > 0 and p["speed_kmh"] > 0)]
    if bad:
        err(f"network.json: {len(bad)} pieces have no length or no speed, for example {bad[0]}")
    odd = [p["id"] for p in pieces if p["speed_kmh"] and not 3 <= p["speed_kmh"] <= 160]
    if odd:
        warn(f"network.json: {len(odd)} pieces have a speed below 3 or above 160 km/h, for example {odd[0]}")
    long_bridges = [p["id"] for p in pieces if p["bridge"] and p["length_m"] > 1000]
    if long_bridges:
        warn(f"network.json: {len(long_bridges)} bridge pieces are longer than 1 km, for example {long_bridges[0]}. "
             "Are roads cut at the ends of bridges?")
    if not has_label(net):
        err("network.json: the file needs a label and a source")
    loops = [p["id"] for p in pieces if p["from"] == p["to"]]
    between = {}
    for p in pieces:
        if p["from"] != p["to"]:
            between.setdefault(frozenset((p["from"], p["to"])), []).append(p["id"])
    shared = [ids for ids in between.values() if len(ids) > 1]
    if loops or shared:
        example = shared[0][0] if shared else loops[0]
        warn(f"network.json: {len(shared)} pairs of junctions are joined by more than one piece "
             f"({sum(len(ids) for ids in shared)} pieces) and {len(loops)} pieces start and end at the same junction, "
             f"for example {example}. A piece must be addressed by its id, never by its two junctions")
    sections = {}
    for p in pieces:
        sections.setdefault(p["section"], []).append(p)
    length = {s: sum(p["length_m"] for p in ps) for s, ps in sections.items()}
    with_bridge = {s for s, ps in sections.items() if any(p["bridge"] for p in ps)}

    # ---- places.json ----
    place_ids = {p.get("id") for p in places}
    for p in places:
        where = f"places.json, place {p.get('id')}"
        if p.get("junction") not in junctions:
            err(f"{where}: its junction is not in network.json")
        if p.get("people") == 0:
            err(f"{where}: 0 people. Write an empty value when the number is unknown, never zero")
        if not has_label(p):
            err(f"{where}: needs a label and a source")
    if sc["main_town"] not in place_ids:
        err("scenario.json: 'main_town' is not the id of a place")
    elif not any(level == "ERROR" for level, _ in out):
        main = next(p["junction"] for p in places if p["id"] == sc["main_town"])
        can = reachable(pieces, main)
        lost = [p["name"] for p in places if p["junction"] not in can]
        if lost:
            warn(f"{len(lost)} places have no route to the main town even before the flood, for example {lost[0]}. "
                 "Is the study area too small, or a road missing?")
    unknown_people = [p["name"] for p in places if p.get("people") is None]
    if unknown_people and trips is None:
        warn(f"places.json: {len(unknown_people)} places have no number of people and there is no trips.json, "
             f"for example {unknown_people[0]}")

    # ---- flood.json ----
    if not has_label(flood):
        err("flood.json: the file needs a label and a source")
    # Rows where deep_m is a number although 20 m or more of the water have no known depth
    # (only where the folder has the added field depth_known_m). Rule P1 has no case for them.
    part_known = {}
    for r in flood.get("rows", []):
        water, deep, known = r.get("under_water_m"), r.get("deep_m"), r.get("depth_known_m")
        if None not in (water, deep, known) and deep < PART_M and water - known >= PART_M:
            part_known.setdefault(r.get("date"), []).append(r)
    for date, found in sorted(part_known.items(), key=lambda item: str(item[0])):
        plain_rows = [r for r in found if r.get("evidence") == "observed" and not r.get("bridge_over_water")]
        worst = max(found, key=lambda r: r["under_water_m"] - r["depth_known_m"])
        warn(f"flood.json, {date}: {len(found)} rows have a number in 'deep_m' below {PART_M} m although {PART_M} m "
             f"or more of their water have no known depth ('under_water_m' - 'depth_known_m'); {len(plain_rows)} of "
             f"them are neither a bridge nor water that only the model shows, so rule P1 would call them slow, not "
             f"closed. For example {worst['section']}: {worst['under_water_m']} m under water, depth known for "
             f"{worst['depth_known_m']} m. Agree with the engine's author how such a row is read")
    for n, r in enumerate(flood.get("rows", []), 1):
        where = f"flood.json, row {n} ({r.get('date')}, {r.get('section')})"
        if r.get("date") not in dates:
            err(f"{where}: its date is not a date of the scenario")
        if r.get("section") not in sections:
            err(f"{where}: its section is not in network.json")
            continue
        water, deep = r.get("under_water_m"), r.get("deep_m")
        if water is None or water < 0:
            err(f"{where}: 'under_water_m' is missing")
        elif water > length[r["section"]] + 5:
            err(f"{where}: more metres under water ({water}) than the section is long ({length[r['section']]})")
        elif deep is not None and deep > water + 5:
            err(f"{where}: more deep metres than metres under water")
        if r.get("evidence") not in ("observed", "modelled"):
            err(f"{where}: 'evidence' must be 'observed' or 'modelled'")
        if not isinstance(r.get("bridge_over_water"), bool):
            err(f"{where}: 'bridge_over_water' must be true or false")
        elif r["bridge_over_water"] and r["section"] not in with_bridge:
            err(f"{where}: a bridge over the water is reported, but the section has no bridge piece")

    # ---- options.json ----
    for o in options:
        for n, step in enumerate(o.get("steps", []), 1):
            where = f"options.json, option {o.get('id')}, step {n}"
            if set(step.get("set", {})) - set(sections):
                err(f"{where}: it names a section that is not in network.json")
            if set(step.get("set", {}).values()) - STATUSES:
                err(f"{where}: a status must be one of {sorted(STATUSES)}")
            if step.get("days") is not None and not step["days"] > 0:
                err(f"{where}: 'days' must be above zero, or empty")
            if not has_label(step):
                err(f"{where}: needs a label and a source")
    if not options:
        warn("options.json: no option to compare")

    # ---- trips.json (only where trips are given) ----
    for n, t in enumerate(trips or [], 1):
        where = f"trips.json, row {n}"
        if t.get("from") not in place_ids or t.get("to") not in place_ids:
            err(f"{where}: it names a place that is not in places.json")
        if not (t.get("trips_per_day") or 0) > 0 or not has_label(t):
            err(f"{where}: needs trips per day above zero, a label and a source")

    # ---- records.json ----
    for n, r in enumerate(records, 1):
        where = f"records.json, entry {n}"
        if r.get("section") not in sections:
            err(f"{where}: its section is not in network.json")
        if r.get("kind") not in KINDS or r.get("status") not in ("open", "closed"):
            err(f"{where}: 'kind' must be one of {sorted(KINDS)} and 'status' open or closed")
        if not r.get("source"):
            err(f"{where}: no source")
        if r.get("lat") is None or r.get("lon") is None:
            err(f"{where}: no position")
        if r.get("kind") == "replay_of_record" and (r.get("galileo_satellites") or r.get("satellite_systems")
                                                    or r.get("position_error_m")):
            err(f"{where}: a record replayed from a source must leave the position fields of the phone empty")
        if r.get("kind") == "measured" and not r.get("galileo_satellites"):
            warn(f"{where}: a measured report without Galileo satellites does not serve requirement X7")

    # ---- counts.json ----
    for n, c in enumerate(counts, 1):
        where = f"counts.json, entry {n}"
        if c.get("section") not in sections:
            err(f"{where}: its section is not in network.json. Does the study area reach the station?")
        if not (c.get("vehicles_per_day") or 0) > 0 or not c.get("year") or not has_label(c):
            err(f"{where}: needs vehicles per day, a year, a label and a source")
        if c.get("use") not in COUNT_USES:
            err(f"{where}: 'use' must be one of {sorted(COUNT_USES)}")
        span = c.get("range_vehicles_per_day")
        if span is not None and not (isinstance(span, list) and len(span) == 2 and 0 < span[0] <= span[1]):
            err(f"{where}: 'range_vehicles_per_day' must be [lowest, highest], both above zero")
        if c.get("use") == "check_range" and span is None:
            warn(f"{where}: a count marked 'check_range' gives no 'range_vehicles_per_day' to check against")

    # ---- map.json ----
    if not has_label(map_):
        err("map.json: the file needs a label and a source")
    if set(map_.get("sections", {})) - set(sections):
        err("map.json: a line is given for a section that is not in network.json")
    if set(map_.get("places", {})) - place_ids:
        err("map.json: a position is given for a place that is not in places.json")
    if set(map_.get("water", {})) - set(dates):
        err("map.json: water is given for a date that is not a date of the scenario")
    undrawn = {r["section"] for r in flood.get("rows", []) if r.get("section") in sections} - set(map_.get("sections", {}))
    if undrawn:
        warn(f"map.json: {len(undrawn)} sections under water have no line to draw, for example {sorted(undrawn)[0]}")
    return out


if __name__ == "__main__":
    problems = check(sys.argv[1])
    for level, message in problems:
        print(f"{level}: {message}")
    if not problems:
        print("No problems found.")
    sys.exit(1 if any(level == "ERROR" for level, _ in problems) else 0)
