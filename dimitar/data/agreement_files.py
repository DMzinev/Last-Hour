"""The three things that agreement A gained on 28 Nov 2026 (docs/SPEC.md, version 5 and later).

What it does: writes traffic.json (the daily traffic of each corridor), sources.json
(where every raw input came from, with a checksum of the downloaded file) and the
block `region` of scenario.json (the region's output per person per day).

Reads:  a recipe of these three things, dimitar/data/recipes/<scenario>.agreement.json;
        the raw files that the recipe names (only to compute their checksums);
        places.json of the scenario folder (to turn a place name into its id).
Writes: traffic.json and sources.json into the scenario folder, and `region` into
        its scenario.json. Nothing else in the folder is changed.

Run from the repository folder:
    python -I -X utf8 dimitar/data/agreement_files.py dimitar/data/recipes/evros-2026.agreement.json
        dimitar/scenarios/evros-2026 [--out <another folder>]

Nothing is invented here. A number comes from the recipe, with its label and source.
A value that the recipe does not give is written as empty (null), never as zero.
"""

import argparse
import hashlib
import json
import shutil
from pathlib import Path

LABELS = ["Observed", "Derived", "Modelled", "Declared", "Assumed"]

# What a traffic value is (docs/SPEC.md, requirement C4). "given" is for the worked example only.
# "unknown": no count and no study of that road; the value is empty and the corridor gets no euros.
# "upper_limit": the stretch itself was not counted; the value is a count on a neighbouring stretch of the
# same road, and the engine prices it and marks every figure from it "at most" (docs/SPEC.md, C4). The row
# says in `upper_limit` why that count is a ceiling here.
KINDS = ["count", "transport_study", "upper_limit", "unknown", "given"]

DAYS_PER_YEAR = 365


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, content):
    Path(path).write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def weakest(labels):
    """The label of a value that rests on several inputs: that of its weakest input."""
    for label in labels:
        if label not in LABELS:
            raise ValueError(f"The label {label!r} is not one of {LABELS}")
    return max(labels, key=LABELS.index)


# ---------------------------------------------------------------- checksums

def checksum_of_file(path):
    """The SHA-256 checksum of one file, as 64 hexadecimal characters."""
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def checksum_of_folder(folder):
    """One checksum for a folder of downloaded answers.

    Input: the folder. Output: the SHA-256 of the lines "<checksum>  <file name>" of its files,
    sorted by file name; and the number of files. An empty folder gives (None, 0).
    """
    files = sorted(path for path in Path(folder).rglob("*") if path.is_file())
    if not files:
        return None, 0
    lines = [f"{checksum_of_file(path)}  {path.relative_to(folder).as_posix()}" for path in files]
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest(), len(files)


# ---------------------------------------------------------------- sources.json

def sources_rows(entries, base):
    """The rows of sources.json: one per raw input (docs/SPEC.md, requirement V1).

    Input:  entries  the recipe's list; each has provider, address, licence, downloaded (a date
                     or None) and one of: `file` or `folder` (a path relative to `base`), or
                     neither, when the raw file is not in our hands
            base     the folder that the paths are relative to
    Output: rows with what, provider, address, licence, downloaded, checksum, checksum_of, note.
    The checksum is computed here, from the file itself. A file that is not there gives an empty
    checksum and a note that says so: a missing value is never filled in.
    """
    rows = []
    for entry in entries:
        for field in ("what", "provider", "address", "licence"):
            if not entry.get(field):
                raise ValueError(f"A raw input has no '{field}': {entry.get('what') or entry}")
        checksum, checksum_of, notes = None, None, [entry["note"]] if entry.get("note") else []
        if entry.get("file"):
            path = Path(base) / entry["file"]
            checksum_of = Path(entry["file"]).name
            if path.is_file():
                checksum = checksum_of_file(path)
            else:
                notes.append("The file was not on the computer that prepared this folder: no checksum")
        elif entry.get("folder"):
            checksum, count = checksum_of_folder(Path(base) / entry["folder"])
            checksum_of = (f"{count} downloaded answers: the SHA-256 of the list of their checksums "
                           "and names, sorted by name")
            if checksum is None:
                notes.append("The downloaded answers were not on the computer that prepared this folder: "
                             "no checksum")
        else:
            notes.append("The raw file is not in our hands: no checksum")
        if entry.get("expected_checksum") and checksum and checksum != entry["expected_checksum"]:
            raise ValueError(f"{entry['what']}: the checksum of the file ({checksum}) is not the one "
                             f"its provider's record states ({entry['expected_checksum']})")
        rows.append({
            "what": entry["what"],
            "provider": entry["provider"],
            "address": entry["address"],
            "licence": entry["licence"],
            "downloaded": entry.get("downloaded"),
            "checksum": checksum,
            "checksum_kind": "SHA-256" if checksum else None,
            "checksum_of": checksum_of,
            "note": " ".join(notes) or None,
        })
    return rows


# ---------------------------------------------------------------- region

def region_block(entry):
    """The block `region` of scenario.json (docs/SPEC.md, requirement D10).

    Input:  the recipe's block: code, name, year, gross_value_added_million_eur,
            population_thousand, label, source.
    Output: the same, plus output_per_person_per_day_eur =
            gross value added / population / 365 days, rounded to two places.
    If one of the two figures is missing the output is empty, not zero.
    """
    added, people = entry.get("gross_value_added_million_eur"), entry.get("population_thousand")
    per_day = None
    if added is not None and people:
        per_day = round(added * 1_000_000 / (people * 1_000) / DAYS_PER_YEAR, 2)
    weakest([entry["label"]])
    return {
        "code": entry["code"],
        "name": entry.get("name"),
        "output_per_person_per_day_eur": per_day,
        "year": entry.get("year"),
        "gross_value_added_million_eur": added,
        "population_thousand": people,
        "days_per_year": DAYS_PER_YEAR,
        "label": entry["label"],
        "source": entry["source"],
    }


# ---------------------------------------------------------------- traffic.json

def traffic_rows(entries, places):
    """The rows of traffic.json: one per corridor (docs/SPEC.md, requirement D7).

    Input:  entries  the recipe's list. Each names its two ends by place name or place id
                     (`from`, `to`), and gives vehicles_per_day as value, low and high
            places   the content of places.json
    Output: rows with id, from and to (place ids), from_name, to_name, vehicles_per_day,
            vehicle_classes, year, month, kind, provider, label, source, and the notes.
    The two ends of a corridor come from the source of its traffic value and are never chosen by
    us (decision 024, no made-up data): a row whose ends are labelled Assumed is refused. The label
    of a row is the weakest of the label of the count and the label of its two ends.
    """
    by_id = {place["id"]: place for place in places}
    by_name = {}
    for place in places:
        by_name.setdefault(place["name"], []).append(place)

    def place_of(text, where):
        if text in by_id:
            return by_id[text]
        found = by_name.get(text, [])
        if len(found) != 1:
            raise ValueError(f"{where}: {len(found)} places are named {text!r} in places.json; one is needed")
        return found[0]

    rows, seen = [], set()
    for entry in entries:
        where = f"corridor {entry.get('id')!r}"
        if not entry.get("id") or entry["id"] in seen:
            raise ValueError(f"{where}: every corridor needs an id of its own")
        seen.add(entry["id"])
        if entry["kind"] not in KINDS:
            raise ValueError(f"{where}: kind {entry['kind']!r} is not one of {KINDS}")
        if "Assumed" in (entry["label"], entry["ends_label"]):
            raise ValueError(f"{where}: its traffic or its two ends are labelled Assumed. A corridor is listed only "
                             "when a source gives its traffic and names its two ends (decision 024); otherwise "
                             "leave it out and say why under 'not_included'")
        start, end = place_of(entry["from"], where), place_of(entry["to"], where)
        if start["id"] == end["id"]:
            raise ValueError(f"{where}: its two ends are the same place")

        vehicles = entry["vehicles_per_day"]
        value, low, high = vehicles.get("value"), vehicles.get("low"), vehicles.get("high")
        if (value is None) != (entry["kind"] == "unknown"):
            raise ValueError(f"{where}: kind {entry['kind']!r} does not fit a value of {value}; only a corridor "
                             "of kind 'unknown' has an empty value, and it must have one")
        limit = entry.get("upper_limit")
        if (limit is not None) != (entry["kind"] == "upper_limit"):
            raise ValueError(f"{where}: 'upper_limit' goes with the kind 'upper_limit', and only with it")
        if limit is not None and not (isinstance(limit, str) and limit.strip()):
            raise ValueError(f"{where}: 'upper_limit' is a sentence that says why the count of another stretch "
                             "is a ceiling for this one")
        if value is None:
            if low is not None or high is not None:
                raise ValueError(f"{where}: a range without a value")
        else:
            if value <= 0:
                raise ValueError(f"{where}: unknown traffic is written as empty, never as {value}")
            if (low is None) != (high is None):
                raise ValueError(f"{where}: give both ends of the range, or neither")
            if low is not None and not low <= value <= high:
                raise ValueError(f"{where}: the value {value} lies outside its range {low} to {high}")

        rows.append({
            "id": entry["id"],
            "from": start["id"],
            "to": end["id"],
            "from_name": start["name"],
            "to_name": end["name"],
            "road": entry.get("road"),
            "station": entry.get("station"),
            "vehicles_per_day": {"value": value, "low": low, "high": high},
            "upper_limit": limit,
            "vehicle_classes": entry.get("vehicle_classes"),
            "year": entry.get("year"),
            "month": entry.get("month"),
            "range_note": entry.get("range_note"),
            "kind": entry["kind"],
            "provider": entry.get("provider"),
            "ends_label": entry["ends_label"],
            "ends_note": entry["ends_note"],
            "label": weakest([entry["label"], entry["ends_label"]]),
            "source": entry["source"],
        })
    return rows


# ---------------------------------------------------------------- the folder

def add_to_folder(recipe, folder, base, out=None):
    """Write traffic.json, sources.json and `region` for one scenario folder.

    Input:  recipe  the content of <scenario>.agreement.json
            folder  the scenario folder to read
            base    the folder that the recipe's raw paths are relative to
            out     where to write; None writes into `folder` itself. Another folder
                    gets a copy of every file of `folder` first.
    Output: the folder written to.
    """
    folder = Path(folder)
    target = folder
    if out is not None:
        target = Path(out)
        target.mkdir(parents=True, exist_ok=True)
        for path in folder.glob("*.json"):
            shutil.copy(path, target / path.name)

    scenario = read_json(target / "scenario.json")
    if recipe["scenario"] != scenario["id"]:
        raise ValueError(f"The recipe is for {recipe['scenario']!r}, the folder holds {scenario['id']!r}")
    scenario["region"] = region_block(recipe["region"]) if recipe.get("region") else None
    write_json(target / "scenario.json", scenario)
    write_json(target / "traffic.json", traffic_rows(recipe["traffic"], read_json(target / "places.json")))
    write_json(target / "sources.json", sources_rows(recipe["raw_inputs"], base))
    return target


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Write traffic.json, sources.json and the region.")
    parser.add_argument("recipe", type=Path, help="dimitar/data/recipes/<scenario>.agreement.json")
    parser.add_argument("folder", type=Path, help="the scenario folder")
    parser.add_argument("--out", type=Path, help="write a copy here instead of changing the folder")
    chosen = parser.parse_args(arguments)
    target = add_to_folder(read_json(chosen.recipe), chosen.folder, chosen.recipe.parent, chosen.out)
    traffic, sources = read_json(target / "traffic.json"), read_json(target / "sources.json")
    region = read_json(target / "scenario.json")["region"]
    print(f"{target}: {len(traffic)} corridors, {len(sources)} raw inputs "
          f"({sum(1 for row in sources if row['checksum'])} with a checksum), "
          f"region {region['code'] if region else None}")


if __name__ == "__main__":
    main()
