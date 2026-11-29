# What it does: packs results files, map files and, for a scenario that has no
#   results file yet, the small files of its scenario folder into ONE classic
#   script file, because a page opened from disk may not read data files. The text
#   of each file is copied as it is, without the white space between its values;
#   no number is changed, rounded or reformatted.
# What it reads:
#   default       every ivan/results/*.json, each with the map file
#                 dimitar/scenarios/<id>/map.json (if it exists); and every
#                 contracts/<id>.results.json (the engine's own output for the
#                 worked example) with contracts/<id>/map.json, unless the
#                 engine's results hold a file with the same id;
#   --fixtures    every contracts/<id>.results.json (the example of agreement B:
#                 the engine's own output for the worked example), each with
#                 the map file contracts/<id>/map.json (if it exists);
#                 every dimitar/web/fixtures/*.results.json (test data of the
#                 page; none at the moment), without a map;
#                 every dimitar/web/fixtures/<id>.folder/ (a hand-made scenario
#                 folder without a results file, test data);
#                 and, for a packed scenario, dimitar/web/fixtures/<id>.story.json
#                 (the "story" block of a map file, written as TEST DATA for a
#                 scenario whose own map file must not be changed).
#   both modes    every folder dimitar/scenarios/<id>/ that has a scenario.json
#                 and no results file: its scenario.json, map.json, records.json,
#                 options.json, counts.json, traffic.json and places.json (the
#                 last one only for the names of the places on the map).
#                 network.json and flood.json are NOT packed: too large, and not
#                 needed to draw.
#                 A folder with a file that cannot be read (another tool may be
#                 writing it at this moment) is left out and named on the screen
#                 of this tool; the rest is packed.
#   never         anything in dimitar/results/ or dimitar/engine/: those hold
#                 unfinished work on a method that was replaced.
# What it gives: dimitar/web/data/data.js, which sets one global:
#   window.NEXT_HOUR_DATA = { packed: {mode, first_given, files, sources}, order: [ids],
#                             results: {<id>: results file},
#                             maps:    {<id>: map file},
#                             folders: {<id>: {scenario, records, options, counts, traffic, places}},
#                             stories: {<id>: story block, test data only} }
#   A scenario without a map file has no entry in "maps"; the page still works.
#   A scenario is in "results" or in "folders", never in both.
#   "order" lists the scenarios by id. With --first <id> that scenario stands
#   first and "first_given" is true: the page then opens with it. Without
#   --first the page opens with the first scenario of its own switch (past,
#   present, future, then the scenarios without a story).
#   "sources" says for each scenario which file was packed as what ("results",
#   "map", "scenario", "records", "options", "counts", "traffic", "places",
#   "story"), with the size of the file in bytes at that moment (null for a
#   file that was not there). The tests of the page read it to tell when
#   data.js is older than a source file: run this tool again then.
#
# Run from the project folder:
#   python -X utf8 dimitar/publish.py              (the engine's results)
#   python -X utf8 dimitar/publish.py --fixtures   (the contract example and the page's test data)
#   optional: --first <id>   the scenario the page opens with

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS_DIR = ROOT / "ivan" / "results"
# The examples of the two agreements. A results file contracts/<id>.results.json
# has its map file in the scenario folder next to it: contracts/<id>/map.json.
CONTRACTS_DIR = ROOT / "contracts"
SCENARIOS_DIR = HERE / "scenarios"
FIXTURES_DIR = HERE / "web" / "fixtures"
OUT_FILE = HERE / "web" / "data" / "data.js"
# bytes. Requirement X6 of docs/SPEC.md no longer holds the packed file to 20 MB (the owner's word of 29 Nov 2026:
# the Gabrovo results make it 43.7 MB). The guard stays against a pack that grows unnoticed: GitHub warns at 50 MB and
# refuses a file over 100 MB.
SIZE_LIMIT = 60_000_000
GLOBAL_NAME = "NEXT_HOUR_DATA"

# The files of a scenario folder that are packed when the folder has no results
# file. The first one must be there; each of the others may be missing.
FOLDER_KINDS = ["scenario", "map", "records", "options", "counts", "traffic", "places"]
FOLDER_ENDING = ".folder"
STORY_ENDING = ".story.json"
RESULTS_ENDING = ".results.json"


def refuse_constant(name):
    raise ValueError("the file holds %s, which is not valid in a results file" % name)


# A text of JSON, or a run of white space outside any text.
WHITE_SPACE_OUTSIDE_TEXTS = re.compile(r'("(?:\\.|[^"\\])*")|\s+')


def without_white_space(text):
    """The same JSON with the white space between its values left out. A text in quotes is kept
    as it is, and so is every number, character for character: nothing is parsed or written anew."""
    return WHITE_SPACE_OUTSIDE_TEXTS.sub(lambda found: found.group(1) or "", text)


def read_json_text(path):
    """Returns the text of a JSON file without a leading byte-order mark and without the white
    space between its values (a results file written with one value per line is then about half
    as large). The text is parsed once only to make sure it is valid; the parsed value is thrown away."""
    text = path.read_text(encoding="utf-8-sig").strip()
    json.loads(text, parse_constant=refuse_constant)
    text = without_white_space(text)
    # Two characters are legal in JSON but end a line in older script readers.
    return text.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def relative(path):
    return path.relative_to(ROOT).as_posix()


def find_results(fixtures):
    """Returns a list of (id, results file, map file or None, the place where the
    map file is looked for or None), sorted by id."""
    found = []
    if fixtures:
        taken = set()
        # The example of agreement B first: the engine's own output.
        for results_file in sorted(CONTRACTS_DIR.glob("*" + RESULTS_ENDING)):
            scenario_id = results_file.name[: -len(RESULTS_ENDING)]
            found.append((scenario_id, results_file, CONTRACTS_DIR / scenario_id / "map.json"))
            taken.add(scenario_id)
        # Then the page's own test results, if any; an id of the contract wins.
        for results_file in sorted(FIXTURES_DIR.glob("*" + RESULTS_ENDING)):
            scenario_id = results_file.name[: -len(RESULTS_ENDING)]
            if scenario_id not in taken:
                found.append((scenario_id, results_file, None))
        found.sort(key=lambda item: item[0])
    else:
        taken = set()
        for results_file in sorted(RESULTS_DIR.glob("*.json")):
            scenario_id = results_file.stem
            found.append((scenario_id, results_file, SCENARIOS_DIR / scenario_id / "map.json"))
            taken.add(scenario_id)
        # The example of agreement B is the engine's own output for the worked example. It is
        # shown beside the real scenarios (docs/SPEC.md, section 3.10, line 1); its banner says
        # that it is hypothetical. A results file of the engine with the same id wins.
        for results_file in sorted(CONTRACTS_DIR.glob("*" + RESULTS_ENDING)):
            scenario_id = results_file.name[: -len(RESULTS_ENDING)]
            if scenario_id not in taken:
                found.append((scenario_id, results_file, CONTRACTS_DIR / scenario_id / "map.json"))
        found.sort(key=lambda item: item[0])
    return [(i, r, m if (m is not None and m.exists()) else None, m) for i, r, m in found]


def find_folders(fixtures, taken):
    """Returns a list of (id, folder, True if the folder is test data), sorted by id:
    the scenario folders that have a scenario.json and no results file. "taken" are
    the ids that already have a results file."""
    found = []
    left_out = set(taken)
    if fixtures:
        for folder in sorted(FIXTURES_DIR.glob("*" + FOLDER_ENDING)):
            scenario_id = folder.name[: -len(FOLDER_ENDING)]
            if folder.is_dir() and (folder / "scenario.json").exists() and scenario_id not in left_out:
                found.append((scenario_id, folder, True))
                left_out.add(scenario_id)
    if SCENARIOS_DIR.is_dir():
        for folder in sorted(SCENARIOS_DIR.iterdir()):
            if folder.is_dir() and (folder / "scenario.json").exists() and folder.name not in left_out:
                found.append((folder.name, folder, False))
    return sorted(found, key=lambda item: item[0])


def find_stories(ids):
    """The story files of the test data, by scenario id."""
    stories = {}
    for scenario_id in ids:
        story_file = FIXTURES_DIR / (scenario_id + STORY_ENDING)
        if story_file.exists():
            stories[scenario_id] = story_file
    return stories


def order_ids(ids, first):
    """Returns (the ids in order, True if --first named a packed scenario). No
    scenario is named in this tool: without --first the ids stand by name, and
    the page opens with the first scenario of its own switch."""
    ordered = sorted(ids)
    if first and first in ordered:
        return [first] + [i for i in ordered if i != first], True
    return ordered, False


def source_entry(scenario_id, kind, path, there):
    return {"id": scenario_id, "kind": kind, "file": relative(path),
            "bytes": path.stat().st_size if there else None}


def read_folder(scenario_id, folder):
    """Returns (the text of each packed file by kind, the source entries) of one
    scenario folder. Raises ValueError or OSError if a file cannot be read."""
    texts = {}
    sources = []
    for kind in FOLDER_KINDS:
        path = folder / (kind + ".json")
        if path.exists():
            texts[kind] = read_json_text(path)
            sources.append(source_entry(scenario_id, kind, path, True))
        else:
            # Written down, so that a file that appears later is noticed.
            sources.append(source_entry(scenario_id, kind, path, False))
    return texts, sources


def build_script(results_inputs, folder_inputs, story_files, mode, first):
    """Returns (the text of data.js, the lines to print, the ids that were packed)."""
    files = []
    sources = []
    results_parts = []
    maps_parts = []
    folders_parts = []
    stories_parts = []
    report = []
    packed_ids = []

    for scenario_id, results_file, map_file, map_place in results_inputs:
        results_parts.append("%s: %s" % (json.dumps(scenario_id), read_json_text(results_file)))
        files.append(relative(results_file))
        sources.append(source_entry(scenario_id, "results", results_file, True))
        map_text = "no map file"
        if map_file is not None:
            maps_parts.append("%s: %s" % (json.dumps(scenario_id), read_json_text(map_file)))
            files.append(relative(map_file))
            sources.append(source_entry(scenario_id, "map", map_file, True))
            map_text = "%s (%d bytes)" % (relative(map_file), map_file.stat().st_size)
        elif map_place is not None:
            # No map file was there: written down, so that a map that appears later is noticed.
            sources.append(source_entry(scenario_id, "map", map_place, False))
        packed_ids.append(scenario_id)
        report.append("  %s: %s (%d bytes); map: %s"
                      % (scenario_id, relative(results_file), results_file.stat().st_size, map_text))

    for scenario_id, folder, is_test_data in folder_inputs:
        try:
            texts, folder_sources = read_folder(scenario_id, folder)
        except (ValueError, OSError) as error:
            report.append("  NOT PACKED: %s (%s): a file could not be read (%s). Run the tool again when the folder is whole."
                          % (scenario_id, relative(folder), error))
            continue
        if "map" in texts:
            maps_parts.append("%s: %s" % (json.dumps(scenario_id), texts["map"]))
        inner = ["%s: %s" % (json.dumps(kind), texts[kind]) for kind in FOLDER_KINDS if kind in texts and kind != "map"]
        folders_parts.append("%s: {\n%s\n}" % (json.dumps(scenario_id), ",\n".join(inner)))
        sources.extend(folder_sources)
        there = [entry for entry in folder_sources if entry["bytes"] is not None]
        files.extend(entry["file"] for entry in there)
        packed_ids.append(scenario_id)
        report.append("  %s: NO RESULTS FILE YET; the folder %s%s: %s"
                      % (scenario_id, relative(folder), " (test data)" if is_test_data else "",
                         ", ".join("%s.json (%d bytes)" % (entry["kind"], entry["bytes"]) for entry in there)))
        missing = [entry["kind"] + ".json" for entry in folder_sources if entry["bytes"] is None]
        if missing:
            report.append("      not there: %s" % ", ".join(missing))

    for scenario_id in packed_ids:
        story_file = story_files.get(scenario_id)
        if story_file is not None:
            stories_parts.append("%s: %s" % (json.dumps(scenario_id), read_json_text(story_file)))
            files.append(relative(story_file))
            sources.append(source_entry(scenario_id, "story", story_file, True))
            report.append("  %s: story of the test data: %s (%d bytes)"
                          % (scenario_id, relative(story_file), story_file.stat().st_size))

    ids, first_given = order_ids(packed_ids, first)
    if first and not first_given:
        report.append("  NOT FOUND: --first %s names no packed scenario. The page opens with the first scenario of its own switch."
                      % first)
    packed = {"mode": mode, "first_given": first_given, "files": files, "sources": sources}
    lines = [
        "// What it is: the data of the page, packed by dimitar/publish.py (mode: %s)." % mode,
        "// What it reads: nothing. What it gives: the global %s." % GLOBAL_NAME,
        "// Do not edit by hand: run the tool again. The numbers are copied as they are in the source files.",
        "(function (root) {",
        "root.%s = {" % GLOBAL_NAME,
        "packed: %s," % json.dumps(packed),
        "order: %s," % json.dumps(ids),
        "results: {",
        ",\n".join(results_parts),
        "},",
        "maps: {",
        ",\n".join(maps_parts),
        "},",
        "folders: {",
        ",\n".join(folders_parts),
        "},",
        "stories: {",
        ",\n".join(stories_parts),
        "}",
        "};",
        '})(typeof window !== "undefined" ? window : globalThis);',
        "",
    ]
    return "\n".join(lines), report, ids, first_given


def main():
    parser = argparse.ArgumentParser(description="Pack results files, map files and scenario folders into dimitar/web/data/data.js")
    parser.add_argument("--fixtures", action="store_true", help="pack the page's test data instead of the engine's results")
    parser.add_argument("--first", default=None, help="the id of the scenario the page opens with")
    args = parser.parse_args()

    mode = "fixtures" if args.fixtures else "results"
    results_inputs = find_results(args.fixtures)
    folder_inputs = find_folders(args.fixtures, [i for i, _, _, _ in results_inputs])
    if not results_inputs and not folder_inputs:
        where = relative(FIXTURES_DIR) if args.fixtures else relative(RESULTS_DIR)
        print("Nothing packed: no results file in %s and no scenario folder in %s. data.js was not touched."
              % (where, relative(SCENARIOS_DIR)))
        return 1
    # A story file belongs to the test data: it is looked for in --fixtures mode only.
    wanted = [i for i, _, _, _ in results_inputs] + [i for i, _, _ in folder_inputs]
    story_files = find_stories(wanted) if args.fixtures else {}

    script, report, ids, first_given = build_script(results_inputs, folder_inputs, story_files, mode, args.first)
    if not ids:
        print("Nothing packed: no scenario could be read. data.js was not touched.")
        for line in report:
            print(line)
        return 1
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(script, encoding="utf-8", newline="\n")

    print("Mode: %s" % mode)
    for line in report:
        print(line)
    if first_given:
        print("Opens with: %s" % ids[0])
    else:
        print("Opens with: the first scenario of the page's own switch (past, present, future, then the rest by id)")
    size = OUT_FILE.stat().st_size
    print("Written: %s (%d bytes)" % (relative(OUT_FILE), size))
    if size > SIZE_LIMIT:
        # The guard against a pack that grows unnoticed (see SIZE_LIMIT).
        print("TOO LARGE: %s is over %d bytes. Do not commit it: pack fewer scenarios." % (relative(OUT_FILE), SIZE_LIMIT))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
