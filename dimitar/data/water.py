"""Water on the roads: metres of each road piece under water, and the water outlines for the map.

What it does: lays the road pieces over the flood map of one date and
measures, for each piece that touches water:
  - the metres in any water (seen by the satellite, or added by the model);
  - the metres in water that the satellite saw;
  - the metres in water at least as deep as a limit (0.3 m in the recipes).
It also draws the water of the date as two sets of outlines for the map:
deep (at or above the limit) and shallow (below it, or no depth value).

The depth can come from two sources of the same package: a depth picture (one
value per pixel) and areas of depth classes ("0.50 to 1.00" and so on). They
do not always agree. A metre counts as deep when either source says so; the
metres on which they disagree are counted and reported, never hidden.

Reads:  the map package of one date (a zip file of the Copernicus emergency
        service, read in place: shapefiles and one depth picture); the table of
        pieces made by roads.py.
Writes: nothing by itself. build_scenario.py turns the results into
        flood.json and into the water part of map.json.

This step only measures. Whether a road is closed is decided by the engine.
"""

import math
import zipfile
from dataclasses import dataclass

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import rasterio.features
import rasterio.transform
import shapely
from pyproj import Transformer
from shapely import STRtree
from shapely.geometry import LineString, shape
from shapely.geometry.base import BaseGeometry
from shapely.ops import split

WGS84 = "EPSG:4326"


class DepthGrid:
    """A depth picture held in memory: a grid of water depths in metres.

    Input: values = a 2-D array; transform = the grid's affine transform;
    crs = the coordinate system of the grid; nodata = the value that means
    "no depth here" (or None).
    """

    def __init__(self, values, transform, crs, nodata=None):
        self.values = np.asarray(values, dtype="float32")
        self.transform = transform
        self.crs = crs
        self.nodata = nodata

    def at(self, xs, ys, crs):
        """The depth at points.

        Input: arrays xs, ys in the coordinate system `crs`.
        Output: an array of depths in metres; "not a number" where the grid
        has no value or the point is off the grid.
        """
        xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
        if len(xs) == 0:
            return np.array([], dtype="float32")
        if str(crs) != str(self.crs):
            xs, ys = Transformer.from_crs(crs, self.crs, always_xy=True).transform(xs, ys)
        rows, cols = rasterio.transform.rowcol(self.transform, xs, ys)
        rows, cols = np.asarray(rows), np.asarray(cols)
        inside = (rows >= 0) & (rows < self.values.shape[0]) & (cols >= 0) & (cols < self.values.shape[1])
        out = np.full(len(xs), np.nan, dtype="float32")
        out[inside] = self.values[rows[inside], cols[inside]]
        if self.nodata is not None:
            out[out == np.float32(self.nodata)] = np.nan
        return out

    def area_at_least(self, limit, crs):
        """The area where the depth is at or above a limit, as one shape in `crs`."""
        mask = np.isfinite(self.values) & (self.values >= np.float32(limit))
        if self.nodata is not None:
            mask &= self.values != np.float32(self.nodata)
        cells = [shape(s) for s, _ in rasterio.features.shapes(mask.astype("uint8"), mask=mask,
                                                              transform=self.transform)]
        if not cells:
            return shapely.Polygon()
        return gpd.GeoSeries(cells, crs=self.crs).to_crs(crs).union_all()


@dataclass
class Water:
    """The flood map of one date, in a coordinate system in metres.

    seen:        the water the satellite saw (one shape; may be empty).
    any_water:   seen water together with the water added by the model.
    image:       the outline of the satellite image the seen water was read
                 from, or None if it is not known. Outside it the satellite
                 saw nothing, so "seen water" is unknown there, not zero.
    mapped_area: the outline of the area the map was made for, or None.
    depth:       a DepthGrid, or None if the date has no depth picture.
    crs:         the coordinate system of the shapes.
    depth_classes: the areas of depth classes as a list of (at_least_m, shape):
                 inside the shape the water is at least that deep by the
                 class of the area. None if the date has no such layer.
    """
    seen: BaseGeometry
    any_water: BaseGeometry
    image: BaseGeometry | None
    mapped_area: BaseGeometry | None
    depth: DepthGrid | None
    crs: str
    depth_classes: list[tuple[float, BaseGeometry]] | None = None


def image_of_the_flood(outlines, seen_table):
    """The outline of the satellite image that the seen water was read from.

    Input: outlines = the table of image outlines of a package (column
      "or_src_id": the number of each image); seen_table = the table of seen
      water (column "dmg_src_id": the number of the image it was read from).
    Output: one shape.

    A package holds the image before the flood and the image of the flood.
    Taking both would call a piece "looked at" where only the older image
    lies, and its unknown seen water would be written as zero. So when the
    package does not say which outline is the right one, the run stops with
    a message instead of guessing. A package with one outline needs no choice.
    """
    if len(outlines) == 1:
        return outlines.geometry.union_all()
    if "or_src_id" not in outlines or "dmg_src_id" not in seen_table:
        raise ValueError("The package holds several image outlines and no numbers ('or_src_id', 'dmg_src_id') "
                         "that say which one the seen water was read from")
    of_the_date = outlines.loc[outlines["or_src_id"].isin(set(seen_table["dmg_src_id"]))]
    if of_the_date.empty:
        raise ValueError(f"No image outline has the number that the seen water names: outlines "
                         f"{sorted(set(outlines['or_src_id']))}, seen water {sorted(set(seen_table['dmg_src_id']))}")
    return of_the_date.geometry.union_all()


def classes_table(table, column, at_least_m):
    """Turn a table of depth-class areas into a list of (at_least_m, shape).

    Input: table = the areas, each with the name of its class in `column`;
      at_least_m = {class name: the smallest depth of the class in metres}.
    Output: one (smallest depth, shape) for each class that has areas.
    A class name that the recipe does not explain stops the run: its depth
    would be a guess.
    """
    unknown = sorted(set(table[column]) - set(at_least_m))
    if unknown:
        raise ValueError(f"The depth-class layer has classes that the recipe does not explain: {unknown}")
    return [(float(at_least_m[name]), part.geometry.union_all()) for name, part in table.groupby(column)]


def read_cems_package(zip_path, stem, layers, metric_crs, suffix="_v1", depth_classes=None):
    """Read one map package of the Copernicus emergency service.

    Input: zip_path = the package; stem = the start of every file name in it
      (for example "EMSR868_AOI01_DEL_PRODUCT"); layers = the layer names for
      "seen", "modelled", "depth", "image" and "mapped_area"; metric_crs = a
      coordinate system in metres; depth_classes = None, or {"layer": name,
      "column": name, "at_least_m": {class name: metres}} for the layer of
      depth-class areas.
    Output: a Water.

    The package holds two image outlines: the image before the flood and the
    image the water was read from. The second is the one whose number
    ("or_src_id") is named by the seen water ("dmg_src_id").
    """
    def layer(name):
        return gpd.read_file(f"zip://{zip_path}!{stem}_{name}{suffix}.shp").to_crs(metric_crs)

    seen_table = layer(layers["seen"])
    seen = seen_table.geometry.union_all()
    any_water = seen.union(layer(layers["modelled"]).geometry.union_all())
    image = image_of_the_flood(layer(layers["image"]), seen_table)

    with zipfile.ZipFile(zip_path) as z:
        picture = z.read(f"{stem}_{layers['depth']}{suffix}.tif")
    with rasterio.MemoryFile(picture) as memory, memory.open() as src:
        depth = DepthGrid(src.read(1), src.transform, src.crs, src.nodata)

    classes = None
    if depth_classes:
        classes = classes_table(layer(depth_classes["layer"]), depth_classes["column"], depth_classes["at_least_m"])

    return Water(seen=seen, any_water=any_water, image=image,
                 mapped_area=layer(layers["mapped_area"]).geometry.union_all(), depth=depth, crs=metric_crs,
                 depth_classes=classes)


def deep_by_class(water, depth_limit_m):
    """The area where the depth classes say "at least the limit deep", as one shape (may be empty).

    Only a class whose smallest depth is at or above the limit counts. A class
    that starts below the limit ("Below 0.50" with a limit of 0.3 m) says
    nothing sure about the limit, so it adds nothing here.
    """
    shapes = [s for at_least, s in (water.depth_classes or []) if at_least >= depth_limit_m]
    return shapely.union_all(shapes) if shapes else shapely.Polygon()


def parts_of(geom):
    """The single polygons of a shape, as a list (empty for an empty shape)."""
    if geom is None or geom.is_empty:
        return []
    return [g for g in getattr(geom, "geoms", [geom]) if g.geom_type == "Polygon" and not g.is_empty]


class Layer:
    """A water shape prepared for many quick questions: its polygons and a search tree."""

    def __init__(self, geom):
        self.parts = np.array(parts_of(geom), dtype=object)
        shapely.prepare(self.parts)
        self.tree = STRtree(self.parts) if len(self.parts) else None

    def near(self, line):
        """The polygons that the line touches."""
        if self.tree is None:
            return []
        return [self.parts[i] for i in self.tree.query(line, predicate="intersects")]


def measure(pieces, water, depth_limit_m=0.3, step_m=5.0, observed_min_m=20.0):
    """Measure the metres of each road piece under water on one date.

    Input: pieces = the table of roads.py (id, length_m, bridge, and the line
      in the coordinate system of `water`); water = a Water;
      depth_limit_m = from which depth a metre counts as "deep";
      step_m = the distance between depth samples along a piece;
      observed_min_m = from how many seen metres the row says "observed".
    Output: (rows, samples).
      rows: a table with one row for each piece that has at least 0.1 m in water:
        section, under_water_m, observed_water_m, deep_m, depth_known_m,
        evidence, bridge_over_water, and three columns for checks that are
        not written to the folder: deep_by_picture_m, deep_by_class_m,
        sources_disagree_m.
      samples: every value read from the depth picture, as one array (for checks).

    How each number is measured:
    - under_water_m: the length of the line inside any water.
    - observed_water_m: the length inside the water the satellite saw. None
      when the piece is not wholly inside the outline of the satellite image:
      the satellite did not look there, so the value is unknown, not zero.
    - deep_m: the piece is cut into steps of about `step_m`; the middle of
      each step is one sample. Only samples inside the water outline count,
      because a depth pixel is about 30 m wide and spills over the edge of
      the water. A sample is deep when the depth picture has a value at or
      above the limit there, or when it lies in a depth-class area whose
      smallest depth is at or above the limit. deep_m is the number of deep
      samples times the step. None when neither source says anything usable
      at any sample.
    - depth_known_m: the number of samples at which the depth is known, times
      the step: the picture has a value, or a class says "at least the limit".
      The sources can cover only a part of the water; then deep_m speaks for
      that part only, and this number says how long that part is.
    - deep_by_picture_m, deep_by_class_m: the deep metres by each source alone.
      sources_disagree_m: the metres where the picture has a value below the
      limit and a class says "at least the limit" (counted as deep).
    - The lines are measured in a flat coordinate system; each length is
      scaled so that the whole line equals the piece's length_m.
    """
    any_layer, seen_layer = Layer(water.any_water), Layer(water.seen)
    class_layer = Layer(deep_by_class(water, depth_limit_m))
    limit = np.float32(depth_limit_m)
    if water.image is not None:
        shapely.prepare(water.image)

    rows, samples = [], []
    for piece_id, line, length_m, bridge in zip(pieces["id"], pieces.geometry, pieces["length_m"], pieces["bridge"]):
        near = any_layer.near(line)
        if not near or line.length == 0:
            continue
        scale = length_m / line.length
        # The polygons of one layer do not overlap, so the lengths can be added.
        wet_m = sum(line.intersection(p).length for p in near) * scale
        under_water_m = min(round(wet_m, 1), length_m)
        if under_water_m < 0.1:
            continue

        if water.image is not None and not shapely.covers(water.image, line):
            observed_water_m = None
        else:
            observed_water_m = min(
                round(sum(line.intersection(p).length for p in seen_layer.near(line)) * scale, 1), under_water_m)

        deep_m, depth_known_m, by_picture_m, by_class_m, disagree_m = None, 0.0, 0.0, 0.0, 0.0
        if water.depth is not None or class_layer.tree is not None:
            steps = max(1, math.ceil(line.length / step_m))
            step = line.length / steps
            points = shapely.line_interpolate_point(line, (np.arange(steps) + 0.5) * step)
            xs, ys = shapely.get_x(points), shapely.get_y(points)
            wet = np.zeros(steps, dtype=bool)
            for p in near:
                wet |= shapely.contains_xy(p, xs, ys)
            xs, ys = xs[wet], ys[wet]
            value = (water.depth.at(xs, ys, water.crs) if water.depth is not None
                     else np.full(len(xs), np.nan, dtype="float32"))
            has_value = np.isfinite(value)
            picture_deep = has_value & (np.nan_to_num(value, nan=0.0) >= limit)
            class_deep = np.zeros(len(xs), dtype=bool)
            for p in class_layer.near(line):
                class_deep |= shapely.contains_xy(p, xs, ys)
            known = has_value | class_deep

            def metres(mask):
                """The length of the samples of a mask, never more than the wet length."""
                return min(round(float(mask.sum()) * step * scale, 1), under_water_m)

            if has_value.any():
                samples.append(value[has_value])
            if known.any():
                deep_m = metres(picture_deep | class_deep)
                depth_known_m = metres(known)
                by_picture_m, by_class_m = metres(picture_deep), metres(class_deep)
                disagree_m = metres(class_deep & has_value & ~picture_deep)

        rows.append({
            "section": piece_id,
            "under_water_m": under_water_m,
            "observed_water_m": observed_water_m,
            "deep_m": deep_m,
            "depth_known_m": depth_known_m,
            "evidence": ("observed" if observed_water_m is not None and observed_water_m >= observed_min_m
                         else "modelled"),
            "bridge_over_water": bool(bridge),
            "deep_by_picture_m": by_picture_m,
            "deep_by_class_m": by_class_m,
            "sources_disagree_m": disagree_m,
        })
    # The two columns that can be unknown hold None for "unknown", so that it is never read as a number.
    kinds = {"section": object, "under_water_m": float, "observed_water_m": object, "deep_m": object,
             "depth_known_m": float, "evidence": object, "bridge_over_water": bool,
             "deep_by_picture_m": float, "deep_by_class_m": float, "sources_disagree_m": float}
    table = pd.DataFrame({name: pd.Series([r[name] for r in rows], dtype=kind) for name, kind in kinds.items()})
    return table, (np.concatenate(samples) if samples else np.array([], dtype="float32"))


def without_holes(polygon):
    """Cut a polygon that has holes into polygons that have none.

    Input: one polygon. Output: a list of polygons that cover the same area.
    The map file gives each water area as one closed outline, which cannot
    carry a dry island. So a polygon with an island is cut by a straight
    north-south line through the island; the two halves have no island.
    """
    if not polygon.interiors:
        return [polygon]
    x = shapely.Polygon(polygon.interiors[0]).representative_point().x
    _, south, _, north = polygon.bounds
    out = []
    for part in split(polygon, LineString([(x, south - 1.0), (x, north + 1.0)])).geoms:
        if part.geom_type == "Polygon" and not part.is_empty:
            out.extend(without_holes(part))
    return out


def tidy(geom, min_area_m2):
    """Drop the polygons smaller than a limit and fill the holes smaller than it."""
    kept = []
    for p in parts_of(geom):
        if p.area < min_area_m2:
            continue
        holes = [h for h in p.interiors if shapely.Polygon(h).area >= min_area_m2]
        kept.append(shapely.Polygon(p.exterior, holes))
    return shapely.union_all(kept) if kept else shapely.Polygon()


def rings(geom, crs, decimals=5):
    """The outlines of a shape as lists of [lon, lat] points, rounded.

    Input: a shape in `crs`. Output: a list of closed outlines; each polygon
    with a dry island is first cut into polygons without one.
    """
    whole = [q for p in parts_of(geom) for q in without_holes(p)]
    if not whole:
        return []
    out = []
    for p in gpd.GeoSeries(whole, crs=crs).to_crs(WGS84):
        ring = []
        for lon, lat in p.exterior.coords:
            point = [round(lon, decimals), round(lat, decimals)]
            if not ring or ring[-1] != point:
                ring.append(point)
        if len(ring) >= 4:
            out.append(ring)
    return out


def outlines(water, depth_limit_m=0.3, simplify_m=20.0, min_area_m2=2000.0):
    """The water of one date as two sets of outlines for the map.

    Input: a Water; the depth limit; simplify_m = how far an outline may move
      when it is simplified; min_area_m2 = areas and dry islands smaller than
      this are left out.
    Output: {"deep": [...], "shallow": [...]}, each a list of closed outlines
      of [lon, lat] points. "deep" is water at or above the limit by the depth
      picture or by a depth class (the same rule as deep_m of measure());
      "shallow" is all other water (below the limit, or no depth value). The
      two do not overlap: "shallow" is the simplified water minus "deep".
    """
    all_water = tidy(shapely.make_valid(water.any_water.simplify(simplify_m)), min_area_m2)
    deep = deep_by_class(water, depth_limit_m)
    if water.depth is not None:
        deep = deep.union(water.depth.area_at_least(depth_limit_m, water.crs))
    if not deep.is_empty:
        deep = shapely.make_valid(deep).intersection(water.any_water)
        deep = tidy(shapely.make_valid(deep.simplify(simplify_m)).intersection(all_water), min_area_m2)
    shallow = tidy(all_water.difference(deep), min_area_m2)
    return {"deep": rings(deep, water.crs), "shallow": rings(shallow, water.crs)}
