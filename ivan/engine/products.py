"""The water of a date read by the engine itself from Copernicus products (docs/SPEC.md, section 4.3, "water").

Purpose:  let a date of scenario.json name its water products instead of bringing finished rows in flood.json:
          the engine cuts the road pieces into steps (ivan/sources/steps.py), reads each product into a layer
          with its reader (one module per product in ivan/sources/), and turns the layers into the date's flood
          rows (ivan/sources/combine.py). From there on the rows are like flood.json's: rule P1, costs, options.
Data in:  the scenario folder (scenario.json dates with "water", network.json, map.json lines) and the data
          folder named by the command's --data, which holds the products.
Data out: flood rows per date in the form of flood.json, and per date a label and a source text that name the
          products and say what they could and could not judge.

The calculation core needs only the standard library: this module imports the readers' libraries never itself;
each reader imports them inside its functions, and the libraries are checked (importlib.util.find_spec) before
any reader runs, so that a missing one is refused by name instead of failing half-way.
"""
import importlib.util
import os
from pathlib import Path
from typing import Callable, NamedTuple

from ivan.sources import combine, steps as steps_module

# The step of the walk along a piece: the recipes' sample_step_m (dimitar/data/water.py; ivan/sources/steps.py).
STEP_M = 5.0

GEO_LIBRARIES = ("numpy", "rasterio", "pyproj", "shapely", "geopandas")


class Reader(NamedTuple):
    """What the engine needs to know about one product.

    label          the label of the water it gives (docs/SPEC.md, section 2), for the date's figures
    libraries      the import names it needs, checked before it runs
    files          entry -> the paths, relative to the data folder, that the entry names
    form_problems  entry -> what does not fit in the entry's own keys (an empty list if it fits)
    describe       entry -> a short text naming the product, for the date's source text
    read           (entry, data folder, steps) -> a LAYER (form in ivan/sources/__init__.py)
    """
    label: str
    libraries: tuple
    files: Callable
    form_problems: Callable
    describe: Callable
    read: Callable


def _strings(entry, key, may_be_empty):
    """A problem text if entry[key] is not a list of non-empty strings, else None."""
    value = entry.get(key)
    if not isinstance(value, list) or not all(isinstance(v, str) and v.strip() for v in value):
        return f"'{key}' must be a list of file paths under the data folder, not {value!r}"
    if not value and not may_be_empty:
        return f"'{key}' names no file"
    return None


def _cems_form(entry):
    package = entry.get("package")
    if not isinstance(package, str) or not package.strip():
        return [f"'package' must be the path of the package under the data folder, not {package!r}"]
    return []


def _gfm_form(entry):
    return [p for p in (_strings(entry, "flood", False), _strings(entry, "exclusion", True)) if p]


def _cems_read(entry, data_folder, steps):
    from ivan.sources import cems_rapid_mapping
    return cems_rapid_mapping.read(Path(data_folder) / entry["package"], steps)


def _gfm_read(entry, data_folder, steps):
    from ivan.sources import gfm
    return gfm.read([Path(data_folder) / f for f in entry["flood"]],
                    [Path(data_folder) / f for f in entry["exclusion"]], steps)


# The label of each product's water follows flood.json's use today: a CEMS package's water joins the service's
# modelled water to the seen water (flood.json's label "Modelled", never upgraded); GFM's is only water that its
# algorithm classified on a Sentinel-1 image (the reader's header: Observed).
READERS = {
    "cems_rapid_mapping": Reader(
        label="Modelled",
        libraries=GEO_LIBRARIES,
        files=lambda entry: [entry["package"]],
        form_problems=_cems_form,
        describe=lambda entry: (f"Copernicus Emergency Management Service rapid-mapping package {entry['package']} "
                                "(water the satellite saw, observedEventA, Observed, inside the image outline; "
                                "water and depth added by the service's model, Modelled)"),
        read=_cems_read,
    ),
    "gfm": Reader(
        label="Observed",
        libraries=("numpy", "rasterio", "pyproj"),
        files=lambda entry: list(entry["flood"]) + list(entry["exclusion"]),
        form_problems=_gfm_form,
        describe=lambda entry: (f"Copernicus Global Flood Monitoring, one Sentinel-1 pass: flood "
                                f"{', '.join(Path(f).name for f in entry['flood'])}; exclusion "
                                f"{', '.join(Path(f).name for f in entry['exclusion']) or 'none given'} "
                                "(water seen on the radar image, Observed; no depth)"),
        read=_gfm_read,
    ),
}


def dates_with_products(scenario):
    """The dates of scenario.json that name water products."""
    return [date for date in scenario["dates"] if "water" in date]


def _under(data_folder, path):
    """The full path of `path` inside the data folder, or None when it leads out of it.

    Lexical (os.path.normpath), so "../" cannot leave the folder; a link the owner put inside the folder is
    followed, since the data folder is the owner's own (it holds downloads, never code).
    """
    root = os.path.normpath(os.path.abspath(data_folder))
    full = os.path.normpath(os.path.join(root, path))
    return full if os.path.commonpath([root, full]) == root else None


def problems(folder, data, data_folder):
    """What does not fit in the "water" blocks of scenario.json; an empty list if it fits (docs/SPEC.md 4.3).

    In:  folder  the scenario folder; data  read_folder's data so far (flood rows of flood.json only);
         data_folder  the command's --data, or None
    Out: a list of problem texts, each naming its date.
    """
    dated = dates_with_products(data["scenario"])
    if not dated:
        return []
    out = []
    rows_on = {row["date"] for row in data["flood"]["rows"]}
    missing = set()
    for date in dated:
        where = f"scenario.json, date {date['id']!r}, water,"
        entries = date["water"]
        if not isinstance(entries, list) or not entries:
            out.append(f"{where} must be a list of products, each with its 'source'")
            continue
        if date["id"] in rows_on:
            out.append(f"{where} names water products and flood.json has rows for the date too; a date has one "
                       "or the other, not both")
        if "what_if" in date:
            out.append(f"{where} names water products and states a what-if river rise; a date has one or the "
                       "other, not both")
        for entry in entries:
            source = entry.get("source") if isinstance(entry, dict) else None
            if source not in READERS:
                out.append(f"{where} names the unknown source {source!r}; the engine reads "
                           f"{', '.join(sorted(READERS))}")
                continue
            reader = READERS[source]
            form = reader.form_problems(entry)
            out += [f"{where} {source}: {problem}" for problem in form]
            if form:
                continue
            missing |= {name for name in reader.libraries if importlib.util.find_spec(name) is None}
            if data_folder is None:
                out.append(f"{where} names products and the command was given no data folder (--data <folder>)")
                continue
            for path in reader.files(entry):
                full = _under(data_folder, path)
                if full is None:
                    out.append(f"{where} {source}: the file {path!r} is not under the data folder {data_folder}")
                elif not os.path.exists(full):
                    out.append(f"{where} {source}: the file {path!r} is not found in the data folder {data_folder}")
    if missing:
        out.append(f"reading the water products of scenario.json needs {', '.join(sorted(missing))}, not installed "
                   "here; install them, or bring the water as flood.json rows: the folder's own flood.json rows "
                   "need none")
    out += _section_problems(folder, data["network"])
    return out


def _section_problems(folder, network):
    """A section of several pieces cannot be read: map.json draws one line per section, so its pieces' steps
    cannot be told apart (ivan/sources/steps.py gives each piece the whole line)."""
    if not (Path(folder) / "map.json").exists():
        return ["the dates name water products and the folder has no map.json, whose lines give the steps"]
    lines = steps_module.piece_lines(folder)
    count = {}
    for piece in network["pieces"]:
        if piece["id"] in lines:
            count[piece["section"]] = count.get(piece["section"], 0) + 1
    return [f"section {section!r} has {n} pieces and one line in map.json: the products cannot be read per piece"
            for section, n in sorted(count.items()) if n > 1]


def _metres(value):
    return f"{round(value):,} m"


def _judged(name, layer, steps):
    """One sentence: what one layer said about the steps it was given (water, no water, cannot judge, nothing)."""
    sums = {"water": 0.0, "no water": 0.0, "cannot judge": 0.0, "says nothing": 0.0}
    for piece, piece_steps in steps.items():
        for (length, _, _), reading in zip(piece_steps, layer.get(piece, [])):
            if reading.get("cannot_judge"):
                sums["cannot judge"] += length
            elif reading.get("water") is True:
                sums["water"] += length
            elif reading.get("water") is False:
                sums["no water"] += length
            else:
                sums["says nothing"] += length
    return f"{name}: " + ", ".join(f"{key} {_metres(value)}" for key, value in sums.items())


def date_rows(folder, data, data_folder):
    """The flood rows of every date that names products, and what the engine says about each such date.

    In:  folder, data, data_folder as for problems(), which must have returned no problem.
    Out: (rows, about). rows: flood rows in the form of flood.json (plus combine.py's extra fields), "section"
         being the piece's section; about: {date id: {"label", "water"}}, "water" a sentence for the source texts.
    Assumptions: every piece with a line in map.json has a section of its own (checked by problems()); a piece
      without a line has no step, so no product can answer for it and it gets no row (unknown, not dry).
    """
    dated = dates_with_products(data["scenario"])
    if not dated:
        return [], {}
    lengths, bridges = steps_module.piece_facts(folder)
    steps = steps_module.piece_steps(steps_module.piece_lines(folder), STEP_M, lengths)
    section_of = {piece["id"]: piece["section"] for piece in data["network"]["pieces"]}
    stepped = sum(1 for piece_steps in steps.values() if piece_steps)
    total_m = sum(length for piece_steps in steps.values() for length, _, _ in piece_steps)
    rows, about = [], {}
    for date in dated:
        layers, named, labels, judged = {}, [], [], []
        for entry in date["water"]:
            reader = READERS[entry["source"]]
            name = entry["source"] if entry["source"] not in layers else f"{entry['source']} #{len(layers) + 1}"
            layers[name] = reader.read(entry, data_folder, steps)
            named.append(reader.describe(entry))
            labels.append(reader.label)
            judged.append(_judged(name, layers[name], steps))
        date_rows_, _ = combine.flood_rows(date["id"], steps, layers, data["flood"]["depth_limit_m"], bridges)
        rows += [{**row, "section": section_of[row["section"]]} for row in date_rows_]
        about[date["id"]] = {
            "labels": labels,
            "water": (f"the water of this date is read by the engine from {'; '.join(named)}, at every {STEP_M:g} m "
                      f"of the {stepped:,} of {len(lengths):,} road pieces that have a line in map.json "
                      f"({_metres(total_m)}); a piece without a line has no reading (unknown, not dry). "
                      f"What each product said, in metres of road: {'; '.join(judged)}. A step the product cannot "
                      "judge or says nothing about is unknown, never dry"),
        }
    return rows, about
