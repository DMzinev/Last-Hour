"""Places and their number of people.

What it does: takes the cities, towns, villages and hamlets of an area from
OpenStreetMap, reads the number of people of each from its population tag,
and ties each place to the nearest road junction.

Reads:  OpenStreetMap through the road library OSMnx (cached); the table of
        junctions made by roads.py.
Writes: nothing by itself. build_scenario.py turns the table into places.json.

A place without a usable population tag has no number of people: the value is
empty (unknown). No default by type of place is filled in, and no number is
ever written as zero (decision 024: no made-up data).

Where the recipe names a population grid and its file is on the computer,
such a place takes the people of the grid cells that lie nearest to it
(docs/TASKS.md, task T2c). That number is labelled Modelled: the grid is a
model, and "nearest" is our rule for sharing it among places.
"""

import math
import re

import numpy as np
import osmnx as ox
import pandas as pd
import rasterio
import rasterio.transform
import rasterio.windows
import shapely
from pyproj import Transformer
# KDTree, not cKDTree: SciPy's current name for the same tree (its query calls cKDTree's); cKDTree lives in a
# compiled module the type checker cannot read.
from scipy.spatial import KDTree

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
    distance, index = KDTree(junctions[["x", "y"]].to_numpy()).query(out[["x", "y"]].to_numpy())
    out["junction"] = junctions["id"].to_numpy()[index]
    out["junction_m"] = np.round(distance, 1)
    return out


# ---------------------------------------------------------------- the population grid

def covering_window(window):
    """The whole cells that a window in decimal cells touches.

    The start is rounded down and the END is rounded up, each on its own, so
    that no column on the east and no row on the south is left out. Rounding
    the start and the length separately can stop one cell short (found on
    29 Nov 2026: the map tool's own rounding lost one column of the Gabrovo
    area; its twelve cells held no people, so no stored number changed).
    """
    col_start = math.floor(window.col_off)
    row_start = math.floor(window.row_off)
    col_end = math.ceil(window.col_off + window.width)
    row_end = math.ceil(window.row_off + window.height)
    return rasterio.windows.Window(col_start, row_start, col_end - col_start, row_end - row_start)

def grid_people_by_place(places, grid_path, area, metric_crs):
    """Share the people of a population grid among the places: each cell goes to its nearest place.

    Input: places = the table of places (x, y in metres of metric_crs);
      grid_path = the grid as rasterio opens it (a .tif, or "zip://<archive>!<file.tif>"):
      one number of people per cell, cells without a value negative or "no data";
      area = the outline of the study area (longitude and latitude);
      metric_crs = the coordinate system in metres of the places.
    Output: (people per place as decimal numbers, in the order of the table;
      the people of all the cells counted; the number of cells counted).

    Only cells whose middle lies inside the study area are counted, so the sum
    over the places is the grid's own total for the area. "Nearest" is measured
    in metres between the middle of the cell and the point of the place. This
    is our rule for sharing a grid among places, not a count of each village.
    """
    with rasterio.open(grid_path) as grid:
        to_grid = Transformer.from_crs(WGS84, grid.crs.to_wkt(), always_xy=True)
        outline = shapely.transform(area, lambda c: np.column_stack(to_grid.transform(c[:, 0], c[:, 1])))
        left, bottom, right, top = outline.bounds
        window = covering_window(rasterio.windows.from_bounds(left, bottom, right, top, transform=grid.transform))
        window = window.intersection(rasterio.windows.Window(0, 0, grid.width, grid.height))
        values = grid.read(1, window=window).astype("float64")
        if grid.nodata is not None:
            values[values == grid.nodata] = np.nan
        corner = grid.window_transform(window)
        to_metric = Transformer.from_crs(grid.crs.to_wkt(), metric_crs, always_xy=True)
    rows, cols = np.nonzero(values > 0)            # a negative or missing value is "no data", not people
    people = values[rows, cols]
    x, y = rasterio.transform.xy(corner, rows, cols, offset="center")
    x, y = np.asarray(x, dtype="float64"), np.asarray(y, dtype="float64")
    inside = shapely.contains_xy(outline, x, y)
    people, x, y = people[inside], x[inside], y[inside]
    metres_x, metres_y = to_metric.transform(x, y)
    _, nearest = KDTree(places[["x", "y"]].to_numpy()).query(np.column_stack([metres_x, metres_y]))
    share = np.bincount(nearest, weights=people, minlength=len(places))
    return share, float(people.sum()), int(len(people))


def fill_from_grid(places, share, spec):
    """Give the places without a population tag the people of the grid cells nearest to them.

    Input: places = the table of places; share = people per place from
      grid_people_by_place(); spec = the "grid" block of the recipe ("name",
      "label", "source").
    Output: (the table, a summary for the checks of scenario.json).

    A place with a population tag keeps its tag. A place whose cells hold no
    people stays unknown: an empty value, never zero.
    """
    out = places.copy()
    tagged = out["people"].notna().to_numpy()
    filled = 0
    for i in np.nonzero(~tagged)[0]:
        index = out.index[i]
        number = int(round(share[i]))
        if number > 0:
            out.at[index, "people"] = number
            out.at[index, "label"] = spec["label"]
            out.at[index, "source"] = (f"No population tag in OpenStreetMap. {spec['name']}: the sum of the grid cells "
                                       "of the study area that lie nearer to this place than to any other place of "
                                       f"places.json (our rule for sharing the grid). {spec['source']}")
            filled += 1
        else:
            out.at[index, "source"] = out.at[index, "source"] + f". {spec['name']} has no people in the cells nearest to this place"
    summary = {
        "what": f"People of the study area by the population grid ({spec['name']}), next to the population tags",
        "grid_people_in_study_area": round(float(share.sum())),
        "places_filled_from_the_grid": filled,
        "people_filled_from_the_grid": int(out.loc[~tagged, "people"].sum()),
        "places_still_without_a_number": int(out["people"].isna().sum()),
        "places_with_a_population_tag": int(tagged.sum()),
        "their_people_by_tag": int(out.loc[tagged, "people"].sum()),
        "their_people_by_grid": round(float(share[tagged].sum())),
        "label": spec["label"],
        "source": "Counted by the build. Each cell of the grid inside the study area goes to the place nearest to its "
                  "middle. A place with a population tag keeps the tag (Observed) and its grid figure is shown here "
                  "only for comparison; a place without a tag takes its grid figure. The two kinds of number are of "
                  "different years and makers, so the total of places.json is not the grid's total. " + spec["source"],
    }
    return out, summary
