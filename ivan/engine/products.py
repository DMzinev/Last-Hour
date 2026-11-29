"""The water of a date read by the engine itself from Copernicus products (our requirements, section 4.3, "water").

Purpose:  let a date of scenario.json name its water products instead of bringing finished rows in flood.json:
          the engine cuts the road pieces into steps (ivan/sources/steps.py), reads each product into a layer
          with its reader (one module per product in ivan/sources/), and turns the layers into the date's flood
          rows (ivan/sources/combine.py). From there on the rows are like flood.json's: rule P1, costs, options.
Data in:  the scenario folder (scenario.json dates with "water", network.json, map.json lines) and the data
          folder named by the command's --data, which holds the products.
Data out: flood rows per date in the form of flood.json, and per date a label and a source text that name the
          products and say what they could and could not judge.

A product entry says how it is used ("use", our requirements 4.3). "water" (the default): its layer becomes the date's
rows, as above. "evidence" (owner's decision 1 of 29 Nov 2026): its layer is read and measured per road section,
and NEVER turned into rows, so it changes no status and no figure; the engine only writes sentences about it (the
date's "water_evidence", the rows' "evidence_note", section 4.4). Why: on Evros the Global Flood Monitoring pass is
a second algorithm on the image the rapid-mapping product used, and its only effect on a headline figure would be
water outside that product's area, which nobody has checked. Road that no product used as water could judge stays
open (decision 3: making it closed would invent closures, 385 km at Tsarevo); the date's sentences say how much.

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

    label          the label of the water it gives (our requirements, section 2), for the date's figures
    libraries      the import names it needs, checked before it runs
    files          entry -> the paths, relative to the data folder, that the entry names
    form_problems  entry -> what does not fit in the entry's own keys (an empty list if it fits)
    describe       entry -> a short text naming the product, for the date's source text
    read           (entry, data folder, steps) -> a LAYER (form in ivan/sources/__init__.py)
    plain          the product in plain words, for the sentences a reader sees ("Global Flood Monitoring pass");
                   its last word names it again ("this pass")
    """
    label: str
    libraries: tuple
    files: Callable
    form_problems: Callable
    describe: Callable
    read: Callable
    plain: str = "Copernicus product"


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
        plain="Copernicus rapid-mapping product",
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
        plain="Global Flood Monitoring pass",
    ),
}

USES = ("water", "evidence")


def _use(entry):
    """How an entry is used: "water" unless it says otherwise (today's behaviour)."""
    return entry.get("use", "water") if isinstance(entry, dict) else "water"


def dates_with_products(scenario):
    """The dates of scenario.json that name water products (of any use)."""
    return [date for date in scenario["dates"] if "water" in date]


def _entries(date, use):
    """The entries of a date's "water" list used as `use`."""
    return [entry for entry in date.get("water", []) if _use(entry) == use]


def _evidence_form(entry):
    """What does not fit in the keys that only an evidence entry has ("pass", "same_image_as")."""
    out = []
    if "pass" in entry and not (isinstance(entry["pass"], str) and entry["pass"].strip()):
        out.append(f"'pass' must name the pass in words (for example \"24 Feb 2026, 04:22 UTC\"), not {entry['pass']!r}")
    same = entry.get("same_image_as")
    if same is not None and not (isinstance(same, str) and same.strip()):
        out.append(f"'same_image_as' must name the product made from the same image, or be null, not {same!r}")
    return out


def _under(data_folder, path):
    """The full path of `path` inside the data folder, or None when it leads out of it.

    Lexical (os.path.normpath), so "../" cannot leave the folder; a link the owner put inside the folder is
    followed, since the data folder is the owner's own (it holds downloads, never code).
    """
    root = os.path.normpath(os.path.abspath(data_folder))
    full = os.path.normpath(os.path.join(root, path))
    return full if os.path.commonpath([root, full]) == root else None


def problems(folder, data, data_folder):
    """What does not fit in the "water" blocks of scenario.json; an empty list if it fits (our requirements 4.3).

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
        used_as = {_use(entry) for entry in entries}
        # Only products used as water clash with flood.json's rows or a river rise: an evidence pass makes no row.
        if "water" in used_as and date["id"] in rows_on:
            out.append(f"{where} names water products and flood.json has rows for the date too; a date has one "
                       "or the other, not both")
        if "water" in used_as and "what_if" in date:
            out.append(f"{where} names water products and states a what-if river rise; a date has one or the "
                       "other, not both")
        if "evidence" in used_as and "what_if" in date:
            out.append(f"{where} names an evidence product on a what-if date; a what-if date is a premise, not an "
                       "event, so no satellite pass saw its water")
        for entry in entries:
            if _use(entry) not in USES:
                out.append(f"{where} 'use' must be \"water\" or \"evidence\", not {_use(entry)!r}")
                continue
            if _use(entry) == "evidence":
                out += [f"{where} {problem}" for problem in _evidence_form(entry)]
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
            if data_folder is None and _use(entry) == "evidence":
                # Evidence changes no figure, so a run without the satellite files is still a true run: the pass
                # is not read, and the date says so (evidence_block). A product used as water is refused below.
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


def _km(metres):
    """Kilometres as a whole number, for a reader; "less than 1 km" rather than a 0 that would read as none."""
    if 0 < metres < 500:
        return "less than 1 km"
    return f"{round(metres / 1000):,} km"


# What one reading says about its step: water, dry (judged no water), cannot (the product says it cannot tell),
# nothing (outside the product, or no reading). Only "dry" is ever called dry.
CLASSES = ("water", "dry", "cannot", "nothing")

# The words of each class in the source text of a date read from products (unchanged since P5).
_CLASS_WORDS = {"water": "water", "dry": "no water", "cannot": "cannot judge", "nothing": "says nothing"}

# The statuses with which a section counts as open for routing.
_OPEN = ("open", "confirmed_open")


def _class(reading):
    if reading is None:
        return "nothing"
    if reading.get("cannot_judge"):
        return "cannot"
    if reading.get("water") is True:
        return "water"
    if reading.get("water") is False:
        return "dry"
    return "nothing"


def _layer_readings(name, layer, piece, count):
    """The readings of one layer for one piece; None for each step when the layer does not name the piece."""
    readings = layer.get(piece)
    if readings is None:
        return [None] * count
    if len(readings) != count:
        raise ValueError(f"Layer '{name}' has {len(readings)} readings for piece '{piece}', which has {count} "
                         "steps: the layer was not made from these steps")
    return readings


def _judged(name, layer, steps):
    """One sentence: what one layer said about the steps it was given (water, no water, cannot judge, nothing)."""
    sums = dict.fromkeys(CLASSES, 0.0)
    for piece, piece_steps in steps.items():
        for (length, _, _), reading in zip(piece_steps, layer.get(piece, [])):
            sums[_class(reading)] += length
    return f"{name}: " + ", ".join(f"{_CLASS_WORDS[key]} {_metres(value)}" for key, value in sums.items())


def _steps(folder):
    """(lengths, bridges, steps) of the folder's pieces: ivan/sources/steps.py at every STEP_M."""
    lengths, bridges = steps_module.piece_facts(folder)
    return lengths, bridges, steps_module.piece_steps(steps_module.piece_lines(folder), STEP_M, lengths)


def date_rows(folder, data, data_folder):
    """The flood rows of every date that names products used as water, and what the engine says about each.

    In:  folder, data, data_folder as for problems(), which must have returned no problem.
    Out: (rows, about). rows: flood rows in the form of flood.json (plus combine.py's extra fields), "section"
         being the piece's section; about: {date id: {"labels", "water", "unjudged_m", "no_line_m"}}, "water" a
         sentence for the source texts, "unjudged_m" the metres of road with a line on which no product gave a
         verdict (cannot judge, or says nothing), "no_line_m" the metres of the pieces without a line.
    Assumptions: every piece with a line in map.json has a section of its own (checked by problems()); a piece
      without a line has no step, so no product can answer for it and it gets no row (unknown, not dry). A piece
      with no row is open for rule P1 (decision 3): no evidence of water, which the date's sentences state.
    """
    dated = [date for date in dates_with_products(data["scenario"]) if _entries(date, "water")]
    if not dated:
        return [], {}
    lengths, bridges, steps = _steps(folder)
    section_of = {piece["id"]: piece["section"] for piece in data["network"]["pieces"]}
    stepped = sum(1 for piece_steps in steps.values() if piece_steps)
    total_m = sum(length for piece_steps in steps.values() for length, _, _ in piece_steps)
    no_line_m = sum(length for piece, length in lengths.items() if not steps.get(piece))
    rows, about = [], {}
    for date in dated:
        layers, named, labels, judged = {}, [], [], []
        for entry in _entries(date, "water"):
            reader = READERS[entry["source"]]
            name = entry["source"] if entry["source"] not in layers else f"{entry['source']} #{len(layers) + 1}"
            layers[name] = reader.read(entry, data_folder, steps)
            named.append(reader.describe(entry))
            labels.append(reader.label)
            judged.append(_judged(name, layers[name], steps))
        date_rows_, _ = combine.flood_rows(date["id"], steps, layers, data["flood"]["depth_limit_m"], bridges)
        rows += [{**row, "section": section_of[row["section"]]} for row in date_rows_]
        unjudged_m = 0.0
        for piece, piece_steps in steps.items():
            by_layer = [_layer_readings(name, layer, piece, len(piece_steps)) for name, layer in layers.items()]
            for index, (length, _, _) in enumerate(piece_steps):
                if all(_class(readings[index]) in ("cannot", "nothing") for readings in by_layer):
                    unjudged_m += length
        about[date["id"]] = {
            "labels": labels,
            "water": (f"the water of this date is read by the engine from {'; '.join(named)}, at every {STEP_M:g} m "
                      f"of the {stepped:,} of {len(lengths):,} road pieces that have a line in map.json "
                      f"({_metres(total_m)}); a piece without a line has no reading (unknown, not dry). "
                      f"What each product said, in metres of road: {'; '.join(judged)}. A step the product cannot "
                      "judge or says nothing about is unknown, never dry"),
            "unjudged_m": unjudged_m,
            "no_line_m": no_line_m,
        }
    return rows, about


def date_evidence(folder, data, data_folder):
    """What each product used as evidence showed, per date and road section (never rows: decision 1).

    In:  folder, data, data_folder as for problems(), which must have returned no problem.
    Out: {date id: {"passes": [{"entry", "reader", "sections": {section: {class: metres}}, "totals": {class:
         metres}}], "lined_m": metres of road with a line}} for the dates with an evidence entry; {} without.
         The classes are CLASSES; a section appears only when one of its pieces has a line (steps).
    """
    dated = [date for date in dates_with_products(data["scenario"]) if _entries(date, "evidence")]
    if not dated:
        return {}
    if data_folder is None:
        # No data folder: nothing is read. "not_read" lets the date say so, where a reader would look for the pass.
        return {date["id"]: {"passes": [], "lined_m": 0.0, "not_read": len(_entries(date, "evidence"))}
                for date in dated}
    _, _, steps = _steps(folder)
    section_of = {piece["id"]: piece["section"] for piece in data["network"]["pieces"]}
    lined_m = sum(length for piece_steps in steps.values() for length, _, _ in piece_steps)
    out = {}
    for date in dated:
        passes = []
        for entry in _entries(date, "evidence"):
            reader = READERS[entry["source"]]
            layer = reader.read(entry, data_folder, steps)
            sections, totals = {}, dict.fromkeys(CLASSES, 0.0)
            for piece, piece_steps in steps.items():
                if not piece_steps:
                    continue
                sums = sections.setdefault(section_of[piece], dict.fromkeys(CLASSES, 0.0))
                readings = _layer_readings(entry["source"], layer, piece, len(piece_steps))
                for (length, _, _), reading in zip(piece_steps, readings):
                    sums[_class(reading)] += length
                    totals[_class(reading)] += length
            passes.append({"entry": entry, "reader": reader, "sections": sections, "totals": totals})
        out[date["id"]] = {"passes": passes, "lined_m": lined_m}
    return out


def seen_sections(evidence):
    """The sections on which some evidence pass of one date saw water on at least OBSERVED_MIN_M metres (the
    threshold from which the data build calls water "seen", combine.py R6). evidence: one date of date_evidence."""
    return {section for one in (evidence or {}).get("passes", [])
            for section, sums in one["sections"].items() if sums["water"] >= combine.OBSERVED_MIN_M}


def _pass_name(one):
    """The pass in plain words: "The Global Flood Monitoring pass of 24 Feb 2026, 04:22 UTC", or "... of this date"."""
    when = one["entry"].get("pass")
    return f"The {one['reader'].plain} of {when}" if when else f"The {one['reader'].plain} of this date"


def _sections_named(sections, names):
    """The sections grouped by road name for a sentence: at most five groups, then "and N more road sections".
    A section without a name is an unnamed road section; an id is never shown."""
    counts = {}
    for section in sections:
        name = (names.get(section) or "").strip() or None
        counts[name] = counts.get(name, 0) + 1
    named = sorted(((name, n) for name, n in counts.items() if name), key=lambda pair: (-pair[1], pair[0]))
    groups = [(f"{name}, {n} sections" if n > 1 else name, n) for name, n in named]
    if None in counts:
        n = counts[None]
        groups.append((f"{n} unnamed road section{'s' if n > 1 else ''}", n))
    words = [text for text, _ in groups[:5]]
    rest = sum(n for _, n in groups[5:])
    if rest:
        words.append(f"and {rest} more road section{'s' if rest > 1 else ''}")
    return "; ".join(words)


def evidence_block(evidence, about, statuses, names):
    """The sentences of one date's "water_evidence" (our requirements 4.4), or None when there is nothing to say.

    In:  evidence  the date's entry of date_evidence(), or None; about  the date's entry of date_rows()'s about, or
         None (a date whose water does not come from products); statuses  {section: status} of the date, by rule
         P1; names  {section: road name or None}
    Out: {"sentences": [text], "labels": [label of each input], "source": text}; the caller takes the weakest label.
    """
    sentences, labels, sources = [], [], []
    for one in (evidence or {}).get("passes", []):
        name, noun = _pass_name(one), one["reader"].plain.split()[-1]
        totals = one["totals"]
        # "cannot" (the product says so) and "nothing" (no value, or a 0 that no exclusion layer vouches for) are
        # one thing to a reader: road the pass gives no verdict on. Neither is dry.
        no_verdict = totals["cannot"] + totals["nothing"]
        open_seen = [section for section, sums in one["sections"].items()
                     if sums["water"] >= combine.OBSERVED_MIN_M and statuses.get(section, "open") in _OPEN]
        if totals["water"] < 1 and totals["dry"] < 1:
            # A pass that judged no road must not read as "it saw no water": that would be taken for dry roads.
            sentences.append(f"{name} shows water on no road of the map and judges none of it dry, so it says "
                             f"nothing about the roads. It is shown as evidence only: it changes no figure.")
        elif open_seen:
            many = len(open_seen) > 1
            sentences.append(
                f"{name}{',' if one['entry'].get('pass') else ''} saw water on {len(open_seen)} road "
                f"section{'s' if many else ''} that the calculation counts as open "
                f"({_sections_named(open_seen, names)}). {'They are' if many else 'It is'} not in the figures: "
                f"this {noun} is shown as evidence only.")
        else:
            sentences.append(f"{name}{',' if one['entry'].get('pass') else ''} saw water on no road section that the "
                             f"calculation counts as open. This {noun} is shown as evidence only: it changes no figure.")
        if no_verdict >= 1 and (totals["water"] >= 1 or totals["dry"] >= 1):
            sentences.append(f"It gives no verdict on {_km(no_verdict)} of the {_km(evidence['lined_m'])} of road "
                             "with a line on the map.")
        if one["entry"].get("same_image_as"):
            sentences.append(f"It is the same satellite image that {one['entry']['same_image_as'].strip()} was made "
                             "from: a second reading of one image, not a second observation.")
        # What it saw or judged is the reader's label; the metres it could not judge are counted by the engine.
        labels += [one["reader"].label, "Derived"]
        sources.append(one["reader"].describe(one["entry"]))
    not_read = (evidence or {}).get("not_read", 0)
    if not_read:
        many = not_read > 1
        sentences.append(f"{'The' if many else 'A'} satellite pass{'es' if many else ''} that the scenario names as "
                         f"evidence for this date {'were' if many else 'was'} not read in this run, because no data "
                         "folder was given. Evidence changes no figure, so every number here is as it would be "
                         "with it.")
        labels.append("Derived")
        sources.append("the scenario's own list of evidence products; no file was opened")
    if about and (about["unjudged_m"] >= 1 or about["no_line_m"] >= 1):
        no_line = (f", and {_km(about['no_line_m'])} of road has no line on the map to read a product along"
                   if about["no_line_m"] >= 1 else "")
        sentences.append(f"No product could judge {_km(about['unjudged_m'])} of road on this date{no_line}. They "
                         "count as open because nothing shows water on them.")
        labels.append("Derived")
        sources.append(f"the steps on which no product used as water gave a verdict; {about['water']}")
    if not sentences:
        return None
    return {"sentences": sentences, "labels": labels,
            "source": "Engine: what the products of this date showed, measured along the road lines of map.json: "
                      + "; ".join(sources)}


def _road_km(one, lined_m):
    """The kilometres one evidence pass speaks of, one decimal: the page shows them and may not compute them."""
    totals = one["totals"]
    return {"total": round(lined_m / 1000, 1), "seen_dry": round(totals["dry"] / 1000, 1),
            "seen_wet": round(totals["water"] / 1000, 1),
            "not_judged": round((totals["cannot"] + totals["nothing"]) / 1000, 1)}


def evidence_figures(evidence):
    """The figures beside the sentences of one date's "water_evidence" (our requirements 4.4), as numbers.

    In:  evidence  the date's entry of date_evidence(), or None
    Out: {} when no pass was read; else {"road_km": of the first pass}, and with several passes also "passes":
         [{"name": as the sentences write it, "road_km"}]. "not_judged" is "could not judge" plus "not covered":
         neither is dry. The block's label covers them.
    """
    passes = (evidence or {}).get("passes", [])
    if not passes:
        return {}
    listed = [{"name": _pass_name(one), "road_km": _road_km(one, evidence["lined_m"])} for one in passes]
    figures = {"road_km": listed[0]["road_km"]}
    if len(listed) > 1:
        figures["passes"] = listed
    return figures


def evidence_notes(evidence, sections):
    """One plain sentence per section on what the evidence passes of one date showed on it ("evidence_note").

    In:  evidence  the date's entry of date_evidence(), or None; sections  the section ids of the date's rows
    Out: {section: text or None}; None when no pass has a verdict on the section (no line, or not covered).
    """
    notes = {}
    for section in sections:
        said = []
        for one in (evidence or {}).get("passes", []):
            sums = one["sections"].get(section)
            if not sums:
                continue
            parts = [(f"saw water on {_metres(sums['water'])}", sums["water"]),
                     (f"judged {_metres(sums['dry'])}", sums["dry"]),
                     (f"could not judge {_metres(sums['cannot'])}", sums["cannot"])]
            parts = [text for text, metres in parts if round(metres) >= 1]
            if not parts:
                continue
            parts[0] += " of this road section"
            parts = [text + " dry" if text.startswith("judged") else text for text in parts]
            listed = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
            said.append(f"{_pass_name(one)} {listed}; it is shown as evidence and does not change the status.")
        notes[section] = " ".join(said) or None
    return notes
