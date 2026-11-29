"""Reader of the Copernicus Global Flood Monitoring (GFM): one Sentinel-1 pass as a LAYER of road steps.

Purpose:  let the engine read the GFM flood extent itself, step by step along the road pieces, in the common
          LAYER form of ivan/sources/__init__.py, so that combine.flood_rows can turn it into flood rows.
Data in:  the ENSEMBLE_FLOOD GeoTIFFs of ONE satellite pass (its adjacent scenes, "slices") and their exclusion
          layers (ENSEMBLE_EXCLAYER in the 2026 near-real-time files, EXCLUSION_LAYER in the 2023 archive files),
          as downloaded from the GFM catalogue (https://stac.eodc.eu/api/v1/collections/GFM); and the steps of
          ivan.sources.steps.piece_steps.
Data out: {piece id: [one reading per step]}; each reading has "water", "seen", "depth_m", "cannot_judge" and
          "looked" (meanings in __init__.py). Label of every reading: Observed (Sentinel-1 radar image, classified
          by the GFM ensemble algorithm), source: the file names given.

What the values mean (never guessed; from the GFM Product User Manual, "Global Flood Monitoring (GFM) -
Product User Manual", GFM Deliverable 5.2, version V20251201, https://extwiki.eodc.eu/gfm_assets/gfm4.0_pum_2025.pdf,
read on 29 Nov 2026):
  Flood layer (section 3.1, pages 6-7): 1 = Flood, 0 = No flood, 255 = No data "if all three individual
    algorithms used to compute the flood ensemble return no data (i.e. for locations not covered by the
    Sentinel-1 satellite)". A flood pixel under the Exclusion Mask or the Reference Water Mask is set to
    0 (No flood): so a 0 on its own is NOT dry, and a 1 is never an excluded pixel.
  Exclusion Mask (section 3.4, pages 10-11): a binary mask, 1 (TRUE) = "the SAR data does not contain the
    necessary information for a robust flood delineation" (no sensitivity, water look-alikes, strong
    topography, radar shadows); "Any no-data areas from the flood mapping algorithm are forwarded to this
    layer and added as no-data values" (255, the files' stated nodata).
The files themselves state only nodata 255 and uint8 (checked by the probe lane); no value table is in them.

How a step is read (one pass = several slices on the same grid; the slices are combined cell by cell):
  flood value of the pass = 1 where any slice says 1, else 0 where any slice says 0, else 255;
  exclusion value of the pass = 1 where any exclusion file says 1, else 0 where any says 0, else none.
  excluded (exclusion 1)          -> cannot_judge True, water None   (the product says it cannot tell)
  flood 1                         -> water True, seen True           (a satellite saw flood water)
  flood 0 and exclusion 0         -> water False                     (judged, no flood seen)
  flood 0, no exclusion verdict   -> water None                      (its exclusion file is not given: the 0
                                                                      may be an excluded pixel, so not dry)
  flood 255 (and not excluded)    -> water None                      (not covered by the satellite: unknown)
  outside every slice             -> water None
  depth_m is always None: the GFM gives no depth. "looked" is True exactly where water is True or False.
Known limits: the Reference Water Mask is not read (its file is not on this machine), so a road step over
  normal water (a bridge over the river's usual bed) reads as "no flood", which is what the flood layer says.
  Value checks cover the cells sampled, not the whole tile.

The projection: each step's longitude and latitude (WGS 84) are transformed with pyproj to the CRS that each
file states (Equi7Grid Europe, EPSG:27704, for the files on this machine), never to an assumed one. A step
takes the value of the 20 m cell that holds its middle point.

Needs numpy, rasterio and pyproj; they are imported inside the functions, so that ivan.sources and the
calculation core import without them.
"""

FLOOD, NO_FLOOD, NO_DATA = 1, 0, 255  # the flood layer's values, from the manual (header)
EXCLUDED, NOT_EXCLUDED = 1, 0         # the exclusion mask's values, from the manual (header)
KNOWN_VALUES = {0, 1, 255}            # any other value is not defined by the manual and stops the read

# The reading of each class of step (see the header for how a step gets its class).
READINGS = {
    "flood":    {"water": True,  "seen": True,  "depth_m": None, "cannot_judge": False, "looked": True},
    "dry":      {"water": False, "seen": False, "depth_m": None, "cannot_judge": False, "looked": True},
    "excluded": {"water": None,  "seen": False, "depth_m": None, "cannot_judge": True,  "looked": False},
    "no_exclusion_verdict":
                {"water": None,  "seen": False, "depth_m": None, "cannot_judge": False, "looked": False},
    "outside":  {"water": None,  "seen": False, "depth_m": None, "cannot_judge": False, "looked": False},
}


def _sample(path, lon, lat):
    """The value of one GFM file at each point.

    Input: path of a one-band GFM GeoTIFF; lon, lat = numpy arrays (WGS 84 degrees).
    Output: a uint8 numpy array, the cell value at each point, NO_DATA (255) for a point outside the file.
    Assumptions: the file states its CRS and nodata 255 (the manual's no data); otherwise it is refused.
      Only the window that holds the points is read, since a GFM tile is 15000 x 15000 cells.
    """
    import numpy as np
    import rasterio
    from pyproj import CRS, Transformer
    from rasterio.windows import Window

    with rasterio.open(path) as ds:
        if ds.crs is None:
            raise ValueError(f"{path}: the file states no CRS, so its cells cannot be placed")
        if ds.nodata != NO_DATA:
            raise ValueError(f"{path}: nodata is {ds.nodata}, not {NO_DATA} as the GFM manual defines")
        to_file = Transformer.from_crs("EPSG:4326", CRS.from_wkt(ds.crs.to_wkt()), always_xy=True)
        x, y = to_file.transform(lon, lat)
        x, y, inv = np.asarray(x), np.asarray(y), ~ds.transform  # map metres -> (column, row), fractional
        col = inv.a * x + inv.b * y + inv.c
        row = inv.d * x + inv.e * y + inv.f
        good = np.isfinite(col) & np.isfinite(row)
        col = np.where(good, np.floor(col), -1).astype(np.int64)
        row = np.where(good, np.floor(row), -1).astype(np.int64)
        inside = (row >= 0) & (row < ds.height) & (col >= 0) & (col < ds.width)
        out = np.full(len(lon), NO_DATA, dtype=np.uint8)
        if inside.any():
            r0, r1 = int(row[inside].min()), int(row[inside].max()) + 1
            c0, c1 = int(col[inside].min()), int(col[inside].max()) + 1
            a = ds.read(1, window=Window(c0, r0, c1 - c0, r1 - r0))
            out[inside] = a[row[inside] - r0, col[inside] - c0]
    unknown = set(np.unique(out).tolist()) - KNOWN_VALUES
    if unknown:
        raise ValueError(f"{path}: values {sorted(unknown)} are not defined by the GFM manual")
    return out


def _pass_value(files, lon, lat, positive):
    """One value per point for several slices of one pass: `positive` where any slice has it, else the other
    valid value (0 or 1) where any slice has it, else NO_DATA (rule in the header)."""
    import numpy as np
    value = np.full(len(lon), NO_DATA, dtype=np.uint8)
    for path in files:
        v = _sample(path, lon, lat)
        value = np.where(v == positive, positive, np.where((value == NO_DATA) & (v != NO_DATA), v, value))
    return value


def step_classes(flood_files, exclusion_files, steps):
    """The class of each step for one pass: "flood", "dry", "excluded", "no_exclusion_verdict" or "outside".

    Input: flood_files = paths of the ENSEMBLE_FLOOD files of one pass; exclusion_files = paths of their
      exclusion layers (any number, possibly fewer than the slices); steps = {piece id: [(length_m, lon,
      lat), ...]} from ivan.sources.steps.piece_steps.
    Output: {piece id: [class per step, in the order of the steps]}.
    Assumptions: the files belong to one pass (the caller groups them; nothing here checks the times).
    """
    import numpy as np
    flat = [(pid, s[1], s[2]) for pid, piece in steps.items() for s in piece]
    out = {pid: [] for pid in steps}
    if not flat:
        return out
    lon = np.array([s[1] for s in flat], dtype=float)
    lat = np.array([s[2] for s in flat], dtype=float)
    flood = _pass_value(flood_files, lon, lat, FLOOD)
    excl = _pass_value(exclusion_files, lon, lat, EXCLUDED)
    for (pid, _, _), f, e in zip(flat, flood.tolist(), excl.tolist()):
        if e == EXCLUDED:
            c = "excluded"
        elif f == FLOOD:
            c = "flood"
        elif f == NO_FLOOD and e == NOT_EXCLUDED:
            c = "dry"
        elif f == NO_FLOOD:
            c = "no_exclusion_verdict"
        else:
            c = "outside"
        out[pid].append(c)
    return out


def read(flood_files, exclusion_files, steps):
    """One GFM pass as a LAYER (form in ivan/sources/__init__.py).

    Input: as step_classes.
    Output: {piece id: [reading per step]}; each reading a new dict (see READINGS and the header).
    """
    classes = step_classes(flood_files, exclusion_files, steps)
    return {pid: [dict(READINGS[c]) for c in cs] for pid, cs in classes.items()}
