"""Reader of a Copernicus Emergency Management Service (CEMS) rapid-mapping package, as one LAYER.

Purpose:  let the engine read a CEMS rapid-mapping product itself, instead of taking the rows the data build
          (dimitar/data/water.py) made from it, and answer in the common LAYER form of ivan/sources/__init__.py.
Data in:  one package as the service delivers it (the zip, read in place) or a folder holding its files; the
          names follow the service's form <stem>_<layer><suffix>.shp / .tif, for example
          EMSR868_AOI01_DEL_PRODUCT_observedEventA_v1.shp. Layers read: observedEventA, modelledEventA,
          imageFootprintA, areaOfInterestA, floodDepthA (.shp: depth classes; .tif: depth picture).
          The steps of the road pieces (ivan.sources.steps.piece_steps).
Data out: {piece id: [one reading per step]}; a reading is
          {"water", "seen", "depth_m", "cannot_judge", "looked", "depth_at_least", "depth_sources_disagree"}.
          LABELS says what each key is, its label and its source.

The rules, each with the line of dimitar/data/water.py it follows (so that combine.flood_rows gives from this
layer the rows the data build gave):
  C1 Water: a step is wet when its sample point lies inside the union of observedEventA and modelledEventA
     (lines 176-177; point test shapely.contains_xy, line 298). Seen when it lies inside observedEventA.
  C2 The image: of the package's image outlines only the one whose or_src_id is named by the seen water's
     dmg_src_id counts (the other is the image before the flood); one outline needs no choice; several and
     no match stop with ValueError, never a guess (lines 116-139). "looked" is True inside it (line 284,
     "covers": a point on the outline counts as inside).
  C3 Depth picture (floodDepthA .tif): the value of the cell under the sample point, the point first moved
     into the picture's own system, which differs between packages (EPSG:4326 on 19 Feb, EPSG:32635 on
     24 Feb); the nodata value and points off the picture give no depth (lines 58-77).
  C4 Depth classes (floodDepthA .shp, column "value"): the smallest depth of the class whose area holds the
     point, read from the class name ("Below 0.50" -> 0.0, "0.50 to 1.00" -> 0.5, "Above 4.00" -> 4.0; the
     same values as dimitar/data/recipes/evros-2026.json water.depth_classes.at_least_m). A name of another
     form stops with ValueError (lines 151-153). It is a lower bound only ("depth_at_least" True), and
     combine.py counts a lower bound below the limit as unknown (line 201).
  C5 The two depth sources together: a step is deep when either says so, and the metres where they disagree
     are shown, never hidden (lines 13-14, 303-319). One reading carries one depth, so where the picture has
     a value: depth_m is the picture's value, or the class's lower bound when that is larger (then
     "depth_sources_disagree" True); this keeps, for every limit, water.py's "known" (the picture has a value)
     and "deep" (either source at or above the limit). Without a picture value: the class's lower bound.
  C6 Outside areaOfInterestA the product says nothing: water None (unknown) and no depth. Here this reader
     differs from water.py, which read no water there as dry (it measured only pieces near water, line 274),
     so native rows can only be fewer, never more.
  C7 CEMS has no mask of its own: "cannot_judge" is always False.
What water.py reads and this reader ignores, as water.py does: maximumFloodExtentA, the source table
(source_v1.dbf; it holds the image time), summaryTable, the map PDF and the json/lyr/sld/xml copies.

Needs numpy, rasterio, pyproj, shapely and geopandas, imported inside read() so the core imports without them.
"""
import re
import zipfile
from pathlib import Path

LABELS = {
    "water": {"label": "Modelled", "source": "CEMS observedEventA (Observed) united with modelledEventA "
              "(the service's model); None outside areaOfInterestA"},
    "seen": {"label": "Observed", "source": "CEMS observedEventA: water read from the satellite image"},
    "looked": {"label": "Derived", "source": "CEMS imageFootprintA, the outline of the image of the flood"},
    "depth_m": {"label": "Modelled", "source": "CEMS floodDepthA: the depth picture (.tif) and the areas of "
                "depth classes (.shp), both modelled by the service"},
    "depth_at_least": {"label": "Derived", "source": "True when depth_m is a depth class's smallest depth"},
    "depth_sources_disagree": {"label": "Derived", "source": "True when the depth class's smallest depth is "
                               "larger than the depth picture's value at the step"},
    "cannot_judge": {"label": "Declared", "source": "CEMS rapid mapping has no mask: always False"},
}

_NUMBER = r"(\d+(?:\.\d+)?)"
_CLASS_FORMS = ((re.compile(rf"Below {_NUMBER}"), lambda m: 0.0),
                (re.compile(rf"{_NUMBER} to {_NUMBER}"), lambda m: float(m.group(1))),
                (re.compile(rf"Above {_NUMBER}"), lambda m: float(m.group(1))))


def class_lower_bound(name):
    """The smallest depth in metres of a depth class, read from its name (rule C4).

    Input: a class name of the service, such as "0.50 to 1.00". Output: a float.
    Raises ValueError for a name of any other form: its depth would be a guess.
    """
    for form, bound in _CLASS_FORMS:
        match = form.fullmatch(str(name).strip())
        if match:
            return bound(match)
    raise ValueError(f"The depth-class layer has a class whose name gives no depth: {name!r}")


class _Files:
    """The files of one package, in a zip or a folder: finds the stem and opens layers by name."""

    def __init__(self, package):
        self.path = Path(package)
        self.is_zip = self.path.is_file()
        if self.is_zip:
            with zipfile.ZipFile(self.path) as z:
                names = [Path(n).name for n in z.namelist()]
        else:
            names = [p.name for p in self.path.iterdir()]
        found = {(m.group(1), m.group(2)) for m in
                 (re.fullmatch(r"(.+)_observedEventA(_v\d+)\.shp", n) for n in names) if m}
        if len(found) != 1:
            raise ValueError(f"{self.path}: expected one '<stem>_observedEventA_v<n>.shp', found {sorted(found)}")
        self.stem, self.suffix = found.pop()

    def name(self, layer, ext):
        return f"{self.stem}_{layer}{self.suffix}.{ext}"

    def table(self, layer):
        """One shapefile layer as a GeoDataFrame in EPSG:4326 (the steps' system)."""
        import geopandas as gpd
        where = (f"zip://{self.path}!{self.name(layer, 'shp')}" if self.is_zip
                 else str(self.path / self.name(layer, "shp")))
        frame = gpd.read_file(where)
        return frame if frame.crs is not None and frame.crs.to_epsg() == 4326 else frame.to_crs("EPSG:4326")

    def picture_at(self, lons, lats):
        """The depth picture's value at points (rule C3): a float64 array, NaN where it gives no depth."""
        import rasterio
        if self.is_zip:
            with zipfile.ZipFile(self.path) as z:
                data = z.read(self.name("floodDepthA", "tif"))
            with rasterio.MemoryFile(data) as memory, memory.open() as src:
                return _sample(src, lons, lats)
        with rasterio.open(self.path / self.name("floodDepthA", "tif")) as src:
            return _sample(src, lons, lats)


def _sample(src, lons, lats):
    """The cell values of an open picture under points given in EPSG:4326 (water.py lines 65-77)."""
    import numpy as np
    import rasterio
    from pyproj import Transformer
    xs, ys = lons, lats
    if src.crs.to_epsg() != 4326:
        xs, ys = Transformer.from_crs("EPSG:4326", src.crs, always_xy=True).transform(lons, lats)
    values = src.read(1).astype("float32")
    rows, cols = rasterio.transform.rowcol(src.transform, xs, ys)
    rows, cols = np.asarray(rows), np.asarray(cols)
    inside = (rows >= 0) & (rows < values.shape[0]) & (cols >= 0) & (cols < values.shape[1])
    out = np.full(len(lons), np.nan, dtype="float32")
    out[inside] = values[rows[inside], cols[inside]]
    if src.nodata is not None:
        out[out == np.float32(src.nodata)] = np.nan
    return out.astype("float64")


def _image_of_the_flood(footprints, seen_table):
    """The outline of the image the seen water was read from (rule C2, water.py lines 116-139)."""
    if len(footprints) == 1:
        return footprints.geometry.union_all()
    if "or_src_id" not in footprints or "dmg_src_id" not in seen_table:
        raise ValueError("The package holds several image outlines and no numbers ('or_src_id', 'dmg_src_id') "
                         "that say which one the seen water was read from")
    of_the_date = footprints.loc[footprints["or_src_id"].isin(set(seen_table["dmg_src_id"]))]
    if of_the_date.empty:
        raise ValueError(f"No image outline has the number that the seen water names: outlines "
                         f"{sorted(set(footprints['or_src_id']))}, seen water {sorted(set(seen_table['dmg_src_id']))}")
    return of_the_date.geometry.union_all()


def _reading(in_area, wet, seen, looked, picture, bound):
    """One reading by rules C1-C7. picture, bound: the picture's value and the class's bound, or None."""
    if not in_area:
        return {"water": None, "seen": False, "looked": False, "depth_m": None, "cannot_judge": False,
                "depth_at_least": False, "depth_sources_disagree": False}
    disagree = picture is not None and bound is not None and bound > picture
    if picture is not None:
        depth, at_least = (bound if disagree else picture), False
    else:
        depth, at_least = bound, bound is not None
    return {"water": wet, "seen": seen, "looked": looked, "depth_m": depth, "cannot_judge": False,
            "depth_at_least": at_least, "depth_sources_disagree": disagree}


def read(package, steps):
    """Read one CEMS rapid-mapping package at the steps of the road pieces.

    Input: package = the path of the zip as the service delivers it, or of a folder with its files;
      steps = ivan.sources.steps.piece_steps(...) {piece id: [(length_m, longitude, latitude), ...]}.
    Output: a LAYER {piece id: [one reading per step, in the order of the steps]} (rules C1-C7 of the header);
      a piece without steps gets [].
    Assumptions: the shapes and the steps are compared in EPSG:4326 (water.py compared them in EPSG:32635;
      a point's side of a polygon edge can differ only within millimetres of the edge).
    """
    import numpy as np
    import shapely

    files = _Files(package)
    seen_table = files.table("observedEventA")
    seen_water = seen_table.geometry.union_all()
    any_water = seen_water.union(files.table("modelledEventA").geometry.union_all())
    image = _image_of_the_flood(files.table("imageFootprintA"), seen_table)
    area = files.table("areaOfInterestA").geometry.union_all()
    classes_table = files.table("floodDepthA")
    if "value" not in classes_table:
        raise ValueError(f"{files.name('floodDepthA', 'shp')} has no column 'value' with the depth classes")
    classes = [(class_lower_bound(name), part.geometry.union_all()) for name, part in classes_table.groupby("value")]

    order = [(piece, i) for piece, piece_steps in steps.items() for i in range(len(piece_steps))]
    lons = np.array([steps[p][i][1] for p, i in order], dtype="float64")
    lats = np.array([steps[p][i][2] for p, i in order], dtype="float64")
    layer = {piece: [] for piece in steps}
    if not order:
        return layer

    for geom in (seen_water, any_water, image, area):
        shapely.prepare(geom)
    in_area = shapely.contains_xy(area, lons, lats)
    wet = shapely.contains_xy(any_water, lons, lats)
    seen = shapely.contains_xy(seen_water, lons, lats)
    looked = shapely.intersects_xy(image, lons, lats)
    bound = np.full(len(order), np.nan)
    for at_least, geom in classes:
        shapely.prepare(geom)
        inside = shapely.contains_xy(geom, lons, lats)
        bound[inside] = np.fmax(bound[inside], at_least)
    picture = files.picture_at(lons, lats)

    def number(x):
        return None if np.isnan(x) else float(x)

    for k, (piece, _) in enumerate(order):
        layer[piece].append(_reading(bool(in_area[k]), bool(wet[k]), bool(seen[k]), bool(looked[k]),
                                     number(picture[k]), number(bound[k])))
    return layer
