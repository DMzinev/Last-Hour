"""A backdrop for the map of the page: relief, rivers, lakes and woods. Optional, and only a picture.

What it does: for one scenario it makes two pictures of the relief (for the dark and
the light look of the page) from one tile of the Copernicus elevation model, and takes
rivers, lakes and woods from answers of OpenStreetMap's query service that are on disk.
The page shows them only when the user switches them on (js/views/map.js). Nothing of
this enters a number: the engine never reads it.

Reads:  the map file of the scenario, dimitar/scenarios/<id>/map.json (for the area);
        an elevation tile (a GeoTIFF in degrees, heights in metres);
        a folder with water.json and woods.json (answers of the Overpass service, "out geom").
        These raw files are downloads and are never committed (dimitar/data/raw/).
Writes: dimitar/web/data/backdrop.js (one entry per scenario; the other entries are kept)
        and dimitar/web/data/relief-<id>-light.png, relief-<id>-dark.png.

Run from the repository folder:
    python -X utf8 dimitar/data/backdrop.py evros-2026
        --dem dimitar/data/raw/copernicus-dem/Copernicus_DSM_COG_10_N41_00_E026_00_DEM.tif
        --osm dimitar/data/raw/slides-osm

Labels: the relief is Modelled (a surface model made from satellite radar measurements);
rivers, lakes and woods are Observed (the map as OpenStreetMap held it on the day of the answer).
The colours, the light from the north-west and the 2.5 times taller relief are our own
choices for drawing: Assumed, and of no consequence for any number.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.windows import from_bounds
from shapely.geometry import LineString, Polygon, box
from shapely.ops import polygonize, unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCENARIOS = ROOT / "dimitar" / "scenarios"
OUT_DIR = ROOT / "dimitar" / "web" / "data"
OUT_FILE = OUT_DIR / "backdrop.js"
PREFIX = "var NEXT_HOUR_BACKDROP = "

MARGIN_DEG = 0.10           # the backdrop reaches this far beyond the drawn roads
PIXELS_PER_DEGREE = 1600    # of latitude: about 70 m to a pixel
TALLER = 2.5                # the relief is drawn this many times taller, so that low hills show
FADE = 0.18                 # the picture fades out over this part of its width at each edge
SIMPLIFY_DEG = 0.0002       # about 20 m: a backdrop needs no finer line
SMALLEST_WOOD_DEG2 = 4e-6   # about 3.5 hectares
SMALLEST_WATER_DEG2 = 5e-7

# Height in metres -> colour, for the two looks of the page.
STOPS = [0, 30, 80, 150, 250, 400]
LIGHT = [(222, 236, 208), (229, 239, 214), (236, 241, 220), (242, 238, 219), (240, 229, 206), (231, 216, 191)]
DARK = [(23, 35, 30), (26, 38, 32), (30, 41, 34), (35, 44, 36), (41, 47, 38), (48, 51, 41)]


def area_of(map_file, dem_bounds):
    """The box of the backdrop: the drawn roads with a margin, cut to what the elevation tile covers."""
    xs, ys = [], []
    for line in map_file["sections"].values():
        for lon, lat in line:
            xs.append(lon)
            ys.append(lat)
    west, east = max(min(xs) - MARGIN_DEG, dem_bounds.left), min(max(xs) + MARGIN_DEG, dem_bounds.right)
    south, north = max(min(ys) - MARGIN_DEG, dem_bounds.bottom), min(max(ys) + MARGIN_DEG, dem_bounds.top)
    if west >= east or south >= north:
        raise ValueError("The elevation tile does not cover the area of this scenario.")
    return west, south, east, north


def relief_pictures(dem_path, area, scenario_id):
    """Write the two pictures of the relief. Out: their names and the box they cover."""
    west, south, east, north = area
    k = math.cos(math.radians((south + north) / 2))
    width, height = int((east - west) * k * PIXELS_PER_DEGREE), int((north - south) * PIXELS_PER_DEGREE)
    with rasterio.open(dem_path) as source:
        window = from_bounds(west, south, east, north, source.transform)
        z = source.read(1, window=window, out_shape=(height, width), resampling=Resampling.cubic,
                        boundless=True, fill_value=0).astype("float32")
    metre = 111320 / PIXELS_PER_DEGREE  # one pixel, in metres, both ways
    gy, gx = np.gradient(z * TALLER, metre)
    # Light from the north-west, 45 degrees up; rows run to the south.
    light = (0.5 * gx + 0.5 * gy + 0.7071) / np.sqrt(gx * gx + gy * gy + 1)
    ys, xs = np.mgrid[0:height, 0:width]
    edge = np.minimum(np.minimum(xs, width - 1 - xs) / (FADE * width), np.minimum(ys, height - 1 - ys) / (FADE * height))
    edge = np.clip(edge, 0, 1)
    alpha = (255 * edge * edge * (3 - 2 * edge)).astype("uint8")
    names = {}
    for look, colours, strength, low, high in (("light", LIGHT, 0.75, 0.62, 1.12), ("dark", DARK, 1.6, 0.45, 1.9)):
        shade = np.clip(0.9 + strength * (light - 0.7071), low, high)
        rgb = np.stack([np.interp(z, STOPS, [c[i] for c in colours]) for i in range(3)])
        rgb = np.clip(rgb * shade, 0, 255).astype("uint8")
        name = "relief-%s-%s.png" % (scenario_id, look)
        with rasterio.open(OUT_DIR / name, "w", driver="PNG", width=width, height=height, count=4, dtype="uint8") as target:
            target.write(np.concatenate([rgb, alpha[None]]))
        names[look] = "data/" + name
    return names, [[round(south, 5), round(west, 5)], [round(north, 5), round(east, 5)]]


def rings_of(item):
    """The areas of one way or relation of an Overpass answer, as shapely polygons."""
    if item.get("type") == "way" and item.get("geometry"):
        points = [(p["lon"], p["lat"]) for p in item["geometry"]]
        return [Polygon(points)] if len(points) >= 4 and points[0] == points[-1] else []
    if item.get("type") == "relation":
        lines = [LineString([(p["lon"], p["lat"]) for p in member["geometry"]])
                 for member in item.get("members", [])
                 if member.get("role") == "outer" and member.get("geometry") and len(member["geometry"]) >= 2]
        return list(polygonize(unary_union(lines))) if lines else []
    return []


def line_of(item):
    if item.get("type") == "way" and item.get("geometry") and len(item["geometry"]) >= 2:
        return LineString([(p["lon"], p["lat"]) for p in item["geometry"]])
    return None


def as_rings(shape, smallest):
    """Outer rings of a shape as lists of [lon, lat], small ones left out."""
    parts = getattr(shape, "geoms", [shape])
    rings = []
    for part in parts:
        if part.geom_type == "Polygon" and part.area >= smallest:
            rings.append([[round(x, 5), round(y, 5)] for x, y in part.exterior.coords])
    return rings


def as_lines(shape):
    parts = getattr(shape, "geoms", [shape])
    return [[[round(x, 5), round(y, 5)] for x, y in part.coords]
            for part in parts if part.geom_type == "LineString" and len(part.coords) >= 2]


def land_and_water(osm_folder, area):
    """Rivers, lakes and woods inside the box, simplified. Out: three lists of lines of [lon, lat]."""
    frame = box(*area)
    woods, waters, rivers = [], [], []
    for name in ("water.json", "woods.json"):
        file = Path(osm_folder) / name
        if not file.exists():
            continue
        for item in json.loads(file.read_text(encoding="utf-8")).get("elements", []):
            tags = item.get("tags", {})
            if tags.get("waterway") in ("river", "canal"):
                line = line_of(item)
                if line is not None:
                    rivers.extend(as_lines(line.intersection(frame).simplify(SIMPLIFY_DEG)))
            elif tags.get("landuse") == "forest" or tags.get("natural") == "wood":
                for shape in rings_of(item):
                    woods.extend(as_rings(shape.buffer(0).intersection(frame).simplify(SIMPLIFY_DEG), SMALLEST_WOOD_DEG2))
            elif tags.get("natural") == "water":
                for shape in rings_of(item):
                    waters.extend(as_rings(shape.buffer(0).intersection(frame).simplify(SIMPLIFY_DEG), SMALLEST_WATER_DEG2))
    return woods, waters, rivers


def read_existing():
    if not OUT_FILE.exists():
        return {}
    text = OUT_FILE.read_text(encoding="utf-8")
    return json.loads(text[text.index(PREFIX) + len(PREFIX):].rstrip().rstrip(";"))


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Relief, rivers, lakes and woods for the map of the page (optional backdrop).")
    parser.add_argument("scenario", help="the id of the scenario, for example evros-2026")
    parser.add_argument("--dem", type=Path, required=True, help="the elevation tile (GeoTIFF)")
    parser.add_argument("--osm", type=Path, required=True, help="the folder with water.json and woods.json")
    parser.add_argument("--day", default="29 Nov 2026", help="the day of the OpenStreetMap answers, for the note")
    chosen = parser.parse_args(arguments)

    map_file = json.loads((SCENARIOS / chosen.scenario / "map.json").read_text(encoding="utf-8"))
    with rasterio.open(chosen.dem) as source:
        area = area_of(map_file, source.bounds)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pictures, bounds = relief_pictures(chosen.dem, area, chosen.scenario)
    woods, waters, rivers = land_and_water(chosen.osm, area)

    everything = read_existing()
    everything[chosen.scenario] = {
        "relief": {"light": pictures["light"], "dark": pictures["dark"], "bounds": bounds},
        "woods": woods,
        "water_areas": waters,
        "water_lines": rivers,
        "note": ("Relief, rivers, lakes and woods are a backdrop that you switched on: no number of this page uses them. "
                 "Relief: the Copernicus elevation model (Copernicus DEM, GLO-30), a surface model made from satellite radar "
                 "measurements (label Modelled), drawn 2.5 times taller, lit from the north-west, fading out at the edge of "
                 "the one tile that was used. Rivers, lakes and woods: OpenStreetMap, as it was on %s (label Observed)." % chosen.day),
        "credit": ("Relief: Copernicus DEM, © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, "
                   "provided under COPERNICUS by the European Union and ESA. Rivers, lakes, woods: © OpenStreetMap contributors."),
    }
    header = ("// Written by dimitar/data/backdrop.py: an optional backdrop for the map (relief, rivers, lakes, woods).\n"
              "// The page loads this file only when the backdrop is switched on. Nothing here enters a number.\n")
    OUT_FILE.write_text(header + PREFIX + json.dumps(everything, ensure_ascii=False, separators=(",", ":")) + ";\n",
                        encoding="utf-8", newline="\n")
    print("%s: %d woods, %d lakes, %d river lines; pictures %s; %d bytes in %s"
          % (chosen.scenario, len(woods), len(waters), len(rivers), ", ".join(sorted(pictures.values())),
             OUT_FILE.stat().st_size, OUT_FILE.name))
    return 0


if __name__ == "__main__":
    sys.exit(main())
