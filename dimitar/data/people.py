"""Places and their number of people.

What it does: takes the cities, towns, villages and hamlets of an area from
OpenStreetMap, reads the number of people of each from its population tag,
and ties each place to the nearest road junction.

Reads:  OpenStreetMap through the road library OSMnx (cached); the table of
        junctions made by roads.py.
Writes: nothing by itself. build_scenario.py turns the table into places.json.

A place without a usable population tag has no number of people: the value is
empty (unknown). No default by type of place is filled in, and no number is
ever written as zero (decision 024: no made-up data). The European population
grid is to fill these places later (docs/TASKS.md, task T2c).
"""

import re

import numpy as np
import osmnx as ox
import pandas as pd
from scipy.spatial import cKDTree

WGS84 = "EPSG:4326"
OBSERVED_SOURCE = "OpenStreetMap population tag"
# The label of such a place says how we know the row (it is on the map); it has no number to label.
NO_TAG_SOURCE = ("OpenStreetMap has no usable population tag for this place: the number of people is unknown "
                 "(empty). Not zero, and no default is filled in (decision 024)")


def download_places(area, place_types):
    """The places of the given types inside an outline.

    Input: the outline (longitude and latitude); the list of place types.
    Output: the table of OpenStreetMap features with their tags.
    """
    return ox.features_from_polygon(area, tags={"place": list(place_types)})


def people_from_tag(value):
    """The number of people written in a population tag, or None.

    Input: the tag as OpenStreetMap holds it ("1 234", "1,234", 1234, 1234.0, empty).
    Output: a whole number above zero, or None when the tag gives none.
    A tag of 0 is treated as "no number": zero would read as "nobody lives here".

    Only a plain whole number is accepted, with spaces or commas between the
    thousands, or ending in ".0". Anything else ("4258 (2021)", "500-600",
    "1.234", "12e3") is not read at all: joining its digits would make a
    wrong number that carries the label Observed. The place then has no
    number (unknown).
    """
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return None
    text_value = str(value).strip()
    if not re.fullmatch(r"(\d+|\d{1,3}([  ,]\d{3})+)(\.0+)?", text_value):
        return None
    number = int(re.sub(r"[  ,]", "", text_value.split(".")[0]))
    return number if number > 0 else None


def text(value):
    return value.strip() if isinstance(value, str) and value.strip() else None


def places_table(features, place_types, metric_crs):
    """Turn OpenStreetMap place features into the table of places.

    Input: features = a table with the columns "place", "geometry" and, where
      present, "name", "name:en", "population"; its index is (element, id).
      place_types = the types of place to keep (city, town, village, hamlet).
      metric_crs = a coordinate system in metres.
    Output: a table with id, name, name_local, kind, people, label, source,
      lon, lat, x, y. A place drawn as an area is put at the middle of the area.
      "people" is empty (not a number) where the place has no usable population
      tag; nothing is filled in.

    A place drawn twice (as a point and as an area, see same_place) is kept
    once, so that its people are not counted twice: the entry with a
    population tag wins, then the entry with a name.
    """
    feats = features.loc[features["place"].isin(list(place_types))].copy()
    middle = feats.geometry.to_crs(metric_crs).centroid
    spot = middle.to_crs(WGS84)

    def tag(name):
        return feats[name] if name in feats else pd.Series([None] * len(feats), index=feats.index)

    rows = []
    for (element, number), kind, local, english, population, m, s in zip(
            feats.index, feats["place"], tag("name"), tag("name:en"), tag("population"), middle, spot):
        people = people_from_tag(population)
        local, english = text(local), text(english)
        rows.append({
            "id": f"{element}-{number}",
            "name": english or local,
            "name_local": local,
            "kind": kind,
            "people": people,
            "label": "Observed",
            "source": OBSERVED_SOURCE if people is not None else NO_TAG_SOURCE,
            "lon": round(s.x, 6), "lat": round(s.y, 6), "x": m.x, "y": m.y,
        })
    # Entries with a population tag first, then entries with a name, so that a double keeps the best entry.
    rows.sort(key=lambda r: (r["people"] is None, r["name_local"] is None, r["id"]))
    kept = []
    for row in rows:
        if not any(same_place(row, other) for other in kept):
            kept.append(row)
    kept.sort(key=lambda r: r["id"])
    return pd.DataFrame(kept, columns=["id", "name", "name_local", "kind", "people", "label", "source",
                                       "lon", "lat", "x", "y"])


def same_place(a, b):
    """True if two entries are one place drawn twice (as a point and as an area).

    Input: two rows with kind, name_local, x, y. Output: True or False.
    Two entries of the same type are one place if they carry the same local
    name and lie within 2 km, or if one of them has no name and they lie
    within 500 m.
    """
    if a["kind"] != b["kind"]:
        return False
    apart = float(np.hypot(a["x"] - b["x"], a["y"] - b["y"]))
    if a["name_local"] and b["name_local"]:
        return a["name_local"] == b["name_local"] and apart < 2000
    return apart < 500


def tie_to_junctions(places, junctions):
    """Give each place its nearest road junction.

    Input: the table of places (x, y in metres); the table of junctions
    (id, x, y in the same coordinate system).
    Output: the table of places with two more columns: "junction" (an id) and
    "junction_m" (the distance to it in metres).
    """
    out = places.copy()
    if len(out) == 0:
        out["junction"], out["junction_m"] = [], []
        return out
    distance, index = cKDTree(junctions[["x", "y"]].to_numpy()).query(out[["x", "y"]].to_numpy())
    out["junction"] = junctions["id"].to_numpy()[index]
    out["junction_m"] = np.round(distance, 1)
    return out
