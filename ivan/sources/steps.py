"""Road pieces cut into steps: the places at which every product reader answers.

Purpose:  give every reader the same sample points, so that their layers line up step by step.
Data in:  a scenario folder's map.json ("sections": {section id: [[longitude, latitude], ...]}) and
          network.json ("pieces": each with id, section, length_m, bridge).
Data out: per piece id, its steps as (length_m, longitude, latitude of the step's middle).

How a piece is walked is the rule of dimitar/data/water.py (lines 277 and 292-294): the line is cut into
max(1, ceil(length / step_m)) equal steps (a piece of 12 m gives 3 steps of 4 m, not 5, 5 and 2 m), the
middle of each step is its sample point, and the step lengths are scaled so that the whole line equals the
piece's length_m of network.json.

Lengths along the line: water.py measures them in a projected system (UTM, EPSG:32635 for Evros) and then
scales them to length_m. Here they are great-circle lengths on the mean Earth sphere (the haversine
formula, the same OSMnx uses for length_m); the scaling to length_m removes the difference in total length,
so only the number of steps can differ, and only for a line whose length lies within the UTM scale error
(about 0.04 % at Evros) of a multiple of step_m. A plain formula is therefore close enough and pyproj is not
needed. Checked on Evros: see the report of this lane (not a test, since map.json lines are simplified).

Known limit: map.json holds the lines simplified to about 10 m and rounded to 5 decimals (about 1 m), and
only for the main road types and the pieces wet on some date of the data build. A piece without a line
gets no steps, so no reader can answer for it and it has no flood row (unknown, not dry).
"""
import json
import math
from pathlib import Path

EARTH_RADIUS_M = 6371008.8  # the mean Earth radius (IUGG); the value OSMnx uses for great-circle lengths


def _metres(a, b):
    """The great-circle length in metres between two [longitude, latitude] points (haversine)."""
    lon1, lat1, lon2, lat2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(min(1.0, math.sqrt(h)))


def _point_at(line, parts, distance):
    """The [longitude, latitude] at a distance along a line, straight between its points.

    Input: the line's points; parts = the length of each of its segments; distance in metres.
    Over 5 m a straight line in degrees and one on the sphere lie within millimetres of each other.
    """
    for (a, b), part in zip(zip(line, line[1:]), parts):
        if distance <= part and part > 0:
            t = distance / part
            return a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        distance -= part
    return line[-1][0], line[-1][1]


def piece_steps(lines_by_piece, step_m=5.0, lengths_m=None):
    """Cut each piece's line into steps.

    Input: lines_by_piece = {piece id: [[longitude, latitude], ...]}; step_m = the longest step (5 m, the
      recipes' sample_step_m); lengths_m = None, or {piece id: the piece's length_m} to scale the steps to.
    Output: {piece id: [(length_m, longitude, latitude), ...]}, the middle of each step, in the order of the
      line. A line of zero length (map.json keeps a very short piece as two equal points) gets no steps:
      its length on the ground is unknown here, and water.py skipped such lines too (line 275).
    """
    out = {}
    for piece_id, line in lines_by_piece.items():
        parts = [_metres(a, b) for a, b in zip(line, line[1:])]
        total = sum(parts)
        if total == 0:
            out[piece_id] = []
            continue
        count = max(1, math.ceil(total / step_m))
        step = total / count
        scale = 1.0
        if lengths_m is not None and lengths_m.get(piece_id) is not None:
            scale = lengths_m[piece_id] / total
        steps = []
        for i in range(count):
            lon, lat = _point_at(line, parts, (i + 0.5) * step)
            steps.append((step * scale, lon, lat))
        out[piece_id] = steps
    return out


def _read(folder, name):
    return json.loads((Path(folder) / name).read_text(encoding="utf-8"))


def piece_lines(folder):
    """The line of each road piece of a scenario folder.

    Input: the folder (dimitar/scenarios/<id>/). Reads map.json "sections" and network.json "pieces"
      (each piece names its section).
    Output: {piece id: [[longitude, latitude], ...]} for every piece whose section has a line in map.json.
      Pieces without a line are left out (see the known limit in the header).
    """
    sections = _read(folder, "map.json").get("sections", {})
    return {p["id"]: sections[p["section"]] for p in _read(folder, "network.json")["pieces"]
            if p.get("section") in sections}


def piece_facts(folder):
    """The stated length and the bridge flag of every piece of a scenario folder.

    Input: the folder. Reads network.json "pieces".
    Output: ({piece id: length_m}, {ids of the pieces that are bridges}), for piece_steps(lengths_m=...) and
      combine.flood_rows(bridges=...).
    """
    pieces = _read(folder, "network.json")["pieces"]
    return {p["id"]: p["length_m"] for p in pieces}, {p["id"] for p in pieces if p.get("bridge")}
