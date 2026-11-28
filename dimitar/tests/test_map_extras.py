"""The background of the map: dimitar/data/map_extras.py and the keys it adds to map.json.

The first tests are hand-made cases that need no folder and no download. The others read the three
scenario folders as they are stored; a folder that is absent, or that has not got the new keys yet,
is skipped. The tests that work the keys out again need the saved answers of OpenStreetMap in
dimitar/data/raw/ (not in the repository) and are skipped without them.

What they prove:
- the keys this step does not own keep their text: the stored map.json without the new keys is,
  byte for byte, the file as it was before the step (pinned by a checksum taken on 29 Nov 2026;
  a folder that is built anew with other lines needs a new checksum here);
- every id of the new keys is a drawn section; every drawn section has exactly one class;
- every point for a road number lies within 30 m of a drawn section of that number;
- rivers and border lie inside the box of the map;
- the step gives the same file when it is run again, and touches no other file;
- no file of a folder is over 5 MB.

Run from the repository folder:  python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider
"""

import hashlib
import json
import shutil
import sys
from pathlib import Path

import pytest
import shapely
from shapely.geometry import LineString, Point

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))

import build_scenario  # noqa: E402
import map_extras  # noqa: E402

METRIC = "EPSG:32635"
RECIPES = ROOT / "dimitar" / "data" / "recipes"
SCENARIOS = ROOT / "dimitar" / "scenarios"

# sha256 of map.json as it was before this step, its line ends written as "\n" (29 Nov 2026).
BEFORE = {
    "evros-2026": "fddf6417b8254370b76efead22fdc06643f843d0205b96a73c1b87bc0d2db252",
    "gabrovo-hypothetical": "2918a2fc6bc168a2a67fba37b477fea645d4ef6d791e634ffee8e478ce22bebd",
    "tsarevo-2023": "ab4ce9d334e69068fee026987cf47addb210249138dbe3a1d2a908f35162a6d1",
}
NAMES = sorted(BEFORE)


def stored(name):
    """map.json of a stored folder, or a skip when the folder or the new keys are not there."""
    path = SCENARIOS / name / "map.json"
    if not path.exists():
        pytest.skip(f"dimitar/scenarios/{name} is not built on this machine")
    map_file = json.loads(path.read_text(encoding="utf-8"))
    if "road_classes" not in map_file:
        pytest.skip(f"dimitar/scenarios/{name}/map.json has not got the new keys yet")
    return map_file


def need_raw(name):
    """Skip when a saved answer that the recipe names is not on this computer."""
    missing = [p.name for p in map_extras.raw_files_of(RECIPES / f"{name}.json") if not p.exists()]
    if missing:
        pytest.skip(f"saved answers of OpenStreetMap are not on this machine: {missing}")


def metres(line_or_point):
    to_metric, _ = map_extras.movers(METRIC)
    return shapely.transform(line_or_point, to_metric)


# ---------------------------------------------------------------- the code, on hand-made cases

def small_folder(folder):
    """A folder with a map of four sections, written as build_scenario.py writes it."""
    folder.mkdir(parents=True, exist_ok=True)
    pieces = [
        {"id": "a", "length_m": 8200.0, "road_type": "trunk", "bridge": False, "name": None, "ref": "ΕΟ51"},
        {"id": "b", "length_m": 8200.0, "road_type": "trunk", "bridge": True, "name": None, "ref": "Α21;ΕΟ51"},
        {"id": "c", "length_m": 300.0, "road_type": "tertiary", "bridge": False, "name": None, "ref": "ΕΠ14"},
        {"id": "d", "length_m": 500.0, "road_type": "residential", "bridge": False, "name": None, "ref": None},
        {"id": "not-drawn", "length_m": 50.0, "road_type": "service", "bridge": True, "name": None, "ref": "9"},
    ]
    map_file = {
        "label": "Observed", "source": "hand-made",
        "sections": {"a": [[26.0, 41.0], [26.1, 41.0]], "b": [[26.1, 41.0], [26.2, 41.0]],
                     "c": [[26.1, 41.0], [26.1, 41.003]], "d": [[26.0, 41.0], [26.0, 41.005]]},
        "water": {"d1": {"deep": [], "shallow": []}},
        "places": {"p1": [26.05, 41.001], "p2": [26.15, 41.002]},
        "mapped_area": [[[26.0, 40.99], [26.2, 40.99], [26.2, 41.01], [26.0, 40.99]]],
    }
    places = [{"id": "p1", "name": "Soufli", "name_local": "Σουφλί", "kind": "town"},
              {"id": "p2", "name": "Lavara", "name_local": None, "kind": "village"},
              {"id": "p3", "name": "Elsewhere", "name_local": None, "kind": "hamlet"}]
    build_scenario.write(folder, "map.json", map_file, 2, per_key={"water": 3})
    build_scenario.write(folder, "network.json", {"pieces": pieces}, 2)
    build_scenario.write(folder, "places.json", places, 1)
    return map_file


def small_recipe(folder, rivers=None, border=None):
    recipe = {
        "metric_crs": METRIC,
        "map": {"line_simplify_m": 10, "decimals": 5},
        "map_extras": {"ref_prefixes_dropped": {"ΕΟ": "national road"}, "label_every_km": 10, "label_min_km": 1,
                       "rivers": rivers or [], "border": border,
                       "backdrop_note": "Hand-made. (c) OpenStreetMap contributors, ODbL."},
    }
    path = folder / "recipe.json"
    path.write_text(json.dumps(recipe, ensure_ascii=False), encoding="utf-8")
    return path


def water_answer(path):
    """A saved answer with a river of two ways, half of it outside the box, a stream and a road."""
    spots = {1: (25.9, 41.0), 2: (26.05, 41.0), 3: (26.1, 41.004), 4: (26.3, 41.004), 5: (26.05, 41.009), 6: (26.0, 40.5)}
    elements = [{"type": "node", "id": i, "lon": lon, "lat": lat} for i, (lon, lat) in spots.items()]
    elements += [
        {"type": "way", "id": 10, "nodes": [1, 2], "tags": {"waterway": "river", "name": "Река"}},
        {"type": "way", "id": 11, "nodes": [2, 3, 4], "tags": {"waterway": "river", "name": "Река", "name:en": "Reka",
                                                              "boundary": "administrative", "admin_level": "2"}},
        {"type": "way", "id": 12, "nodes": [2, 5], "tags": {"waterway": "stream"}},
        {"type": "way", "id": 13, "nodes": [1, 6], "tags": {"waterway": "stream", "name": "Far away"}},
        {"type": "way", "id": 14, "nodes": [2, 5], "tags": {"highway": "track"}},
    ]
    path.write_text(json.dumps({"elements": elements}, ensure_ascii=False), encoding="utf-8")
    return path


def outline_answer(path, ring):
    """A saved answer of the place search with the outline of one country."""
    path.write_text(json.dumps([{"name": "Land", "geojson": {"type": "Polygon", "coordinates": [ring]}}]), encoding="utf-8")
    return path


def test_the_copied_text_function_is_the_one_of_the_builder():
    value = {"label": "x", "sections": {"a": [[1.5, 2.25], [3.0, 4.0]]}, "water": {"d": {"deep": [], "shallow": [[[1, 2]]]}},
             "list": [{"a": None}, [1, 2]], "empty": {}, "text": "Янтра"}
    for levels in (0, 1, 2, 3):
        assert map_extras.pretty(value, levels, per_key={"water": 3}) == build_scenario.pretty(value, levels, per_key={"water": 3})


def test_a_road_number_is_written_in_latin_letters():
    assert map_extras.latin_ref("ΕΟ51", ["ΕΟ"]) == "51"
    assert map_extras.latin_ref("Α21", ["ΕΟ"]) == "A21"
    assert map_extras.latin_ref("ΕΠ14", ["ΕΟ"]) == "EP14"
    assert map_extras.latin_ref("ΕΟ51") == "EO51"           # the prefix goes only when the recipe names it
    assert map_extras.latin_ref("9901", ["ΕΟ"]) == "9901"
    assert map_extras.latin_ref(" GAB1027 ", ["ΕΟ"]) == "GAB1027"
    assert all(map_extras.latin_ref(r, ["ΕΟ"]).isascii() for r in ("ΕΟ51", "Α21", "ΕΠ14"))


def test_the_keys_of_a_small_folder(tmp_path):
    folder = tmp_path / "small"
    small_folder(folder)
    extras = map_extras.extras_for(folder, small_recipe(tmp_path))
    assert list(extras) == list(map_extras.EXTRA_KEYS)
    assert extras["road_classes"] == {"trunk": ["a", "b"], "tertiary": ["c"], "residential": ["d"]}
    assert extras["road_refs"] == {"51": ["a", "b"], "A21": ["b"], "EP14": ["c"]}     # "A;B" goes under both
    assert extras["road_refs_original"] == {"51": "ΕΟ51", "A21": "Α21", "EP14": "ΕΠ14"}
    assert extras["bridges"] == ["b"]                        # the bridge that is not drawn is not named
    assert extras["place_info"] == {"p1": {"name": "Soufli", "name_local": "Σουφλί", "kind": "town"},
                                    "p2": {"name": "Lavara", "name_local": None, "kind": "village"}}
    assert extras["rivers"] == [] and extras["border"] == []
    # 16.4 km of road 51: two points; 8.2 km of A21: one; 0.3 km of EP14: none.
    assert [r["text"] for r in extras["road_labels"]] == ["51", "51", "A21"]
    assert all(r["road_class"] == "trunk" for r in extras["road_labels"])
    for row in extras["road_labels"]:
        lines = [LineString(json.loads((folder / "map.json").read_text(encoding="utf-8"))["sections"][i])
                 for i in extras["road_refs"][row["text"]]]
        assert min(metres(line).distance(metres(Point(row["position"]))) for line in lines) < 2


def test_the_old_keys_keep_their_text_and_a_second_run_changes_nothing(tmp_path):
    folder = tmp_path / "small"
    small_folder(folder)
    recipe = small_recipe(tmp_path)
    before = {p.name: p.read_bytes() for p in folder.iterdir()}
    said = []
    map_extras.add_to_map(folder, recipe, say=said.append)
    first = (folder / "map.json").read_bytes()
    old = before["map.json"]
    ending = old[len(old.rstrip()) - 1:]                     # "}" and the line end of this machine
    assert first.startswith(old[:-len(ending)].rstrip() + b",")
    assert first != old and "old keys unchanged" in said[0]
    map_extras.add_to_map(folder, recipe, say=said.append)
    assert (folder / "map.json").read_bytes() == first
    assert {p.name: p.read_bytes() for p in folder.iterdir() if p.name != "map.json"} == \
           {k: v for k, v in before.items() if k != "map.json"}


def test_a_file_in_another_layout_is_not_written(tmp_path):
    folder = tmp_path / "small"
    map_file = small_folder(folder)
    (folder / "map.json").write_text(json.dumps(map_file), encoding="utf-8")     # one line: not the builder's layout
    before = (folder / "map.json").read_bytes()
    with pytest.raises(ValueError, match="not laid out"):
        map_extras.add_to_map(folder, small_recipe(tmp_path), say=lambda _text: None)
    assert (folder / "map.json").read_bytes() == before


def test_rivers_are_cut_to_the_box_and_grouped_by_name_and_kind(tmp_path):
    folder = tmp_path / "small"
    map_file = small_folder(folder)
    water_answer(tmp_path / "water.json")
    recipe = small_recipe(tmp_path, rivers=[{"answer": "water.json", "kinds": ["river", "stream"]}])
    found = map_extras.extras_for(folder, recipe)["rivers"]
    west, south, east, north = map_extras.box_of(map_file)
    assert (west, south, east, north) == (26.0, 40.99, 26.2, 41.01)
    assert [(r["name"], r["name_latin"], r["kind"], len(r["lines"])) for r in found] == \
           [("Река", "Reka", "river", 1), ("", "", "stream", 1)]          # the far stream is outside the box
    river = found[0]["lines"][0]
    assert river[0] == [26.0, 41.0] and river[-1] == [26.2, 41.004]       # two ways joined, cut at both sides
    for row in found:
        for line in row["lines"]:
            assert all(west <= lon <= east and south <= lat <= north for lon, lat in line)


def test_the_border_is_written_once_and_only_along_the_named_ways(tmp_path):
    folder = tmp_path / "small"
    map_file = small_folder(folder)
    water_answer(tmp_path / "water.json")
    # Two countries that share the line of latitude 41.004 between 26.1 and 26.3 (way 11 of the answer).
    outline_answer(tmp_path / "north.json", [[26.1, 41.004], [26.3, 41.004], [26.3, 41.5], [26.1, 41.5], [26.1, 41.004]])
    outline_answer(tmp_path / "south.json", [[26.1, 41.004], [26.3, 41.004], [26.3, 40.0], [26.1, 40.0], [26.1, 41.004]])
    both = small_recipe(tmp_path, border={"outlines": ["north.json", "south.json"]})
    lines = map_extras.extras_for(folder, both)["border"]
    west, south, east, north = map_extras.box_of(map_file)
    assert all(west <= lon <= east and south <= lat <= north for line in lines for lon, lat in line)
    length = sum(metres(LineString(line)).length for line in lines)
    shared = metres(LineString([[26.1, 41.004], [26.2, 41.004]])).length
    upright = metres(LineString([[26.1, 40.99], [26.1, 41.01]])).length
    assert length == pytest.approx(shared + upright, rel=0.01)            # the shared stretch is there once
    along = small_recipe(tmp_path, border={"outlines": ["north.json", "south.json"], "only_along": {
        "answer": "water.json", "tags": {"boundary": "administrative", "admin_level": "2"}, "within_m": 5}})
    kept = map_extras.extras_for(folder, along)["border"]
    assert sum(metres(LineString(line)).length for line in kept) == pytest.approx(shared, abs=30)
    assert map_extras.extras_for(folder, small_recipe(tmp_path))["border"] == []


def test_a_missing_saved_answer_stops_the_step(tmp_path):
    folder = tmp_path / "small"
    small_folder(folder)
    recipe = small_recipe(tmp_path, rivers=[{"answer": "not-there.json", "kinds": ["river"]}])
    with pytest.raises(FileNotFoundError, match="asks no server"):
        map_extras.extras_for(folder, recipe)


# ---------------------------------------------------------------- the three stored folders

@pytest.mark.parametrize("name", NAMES)
def test_the_old_keys_of_the_stored_map_are_unchanged(name):
    map_file = stored(name)
    base = {k: v for k, v in map_file.items() if k not in map_extras.EXTRA_KEYS}
    assert list(base) == ["label", "source", "sections", "water", "places", "mapped_area"]
    # The file without the new keys, written as the builder writes it, is the file of before the step.
    text = build_scenario.pretty(build_scenario.plain(base), 2, per_key={"water": 3}) + "\n"
    assert hashlib.sha256(text.encode("utf-8")).hexdigest() == BEFORE[name]
    # And that text stands at the start of the stored file, byte for byte.
    raw = (SCENARIOS / name / "map.json").read_bytes().decode("utf-8").replace("\r\n", "\n")
    assert raw.startswith(text[:-len("\n}\n")] + ",\n")
    assert list(map_file) == list(base) + list(map_extras.EXTRA_KEYS)


@pytest.mark.parametrize("name", NAMES)
def test_every_id_is_a_drawn_section_and_every_section_has_one_class(name):
    map_file = stored(name)
    drawn = set(map_file["sections"])
    pieces = {p["id"]: p for p in json.loads((SCENARIOS / name / "network.json").read_text(encoding="utf-8"))["pieces"]}
    in_classes = [i for ids in map_file["road_classes"].values() for i in ids]
    assert sorted(in_classes) == sorted(drawn)                             # each drawn section exactly once
    for road_class, ids in map_file["road_classes"].items():
        assert all(pieces[i]["road_type"] == road_class for i in ids)
    for number, ids in map_file["road_refs"].items():
        assert number.isascii() and number and len(ids) == len(set(ids)) and set(ids) <= drawn
        prefixes = list(json.loads((RECIPES / f"{name}.json").read_text(encoding="utf-8"))["map_extras"]["ref_prefixes_dropped"])
        for i in ids:
            assert number in [map_extras.latin_ref(part, prefixes) for part in pieces[i]["ref"].split(";")]
    with_number = {i for i in drawn if pieces[i]["ref"]}
    assert {i for ids in map_file["road_refs"].values() for i in ids} == with_number
    assert set(map_file["road_refs_original"]) <= set(map_file["road_refs"])
    assert set(map_file["bridges"]) == {i for i in drawn if pieces[i]["bridge"] is True}
    assert len(map_file["bridges"]) == len(set(map_file["bridges"]))


@pytest.mark.parametrize("name", NAMES)
def test_every_place_of_the_map_has_its_name_and_kind(name):
    map_file = stored(name)
    places = {p["id"]: p for p in json.loads((SCENARIOS / name / "places.json").read_text(encoding="utf-8"))}
    assert set(map_file["place_info"]) == set(map_file["places"])
    for place_id, info in map_file["place_info"].items():
        assert list(info) == ["name", "name_local", "kind"]
        assert info["name"] == places[place_id]["name"] and info["name"]
        assert info["name_local"] == places[place_id]["name_local"]
        assert info["kind"] == places[place_id]["kind"] and info["kind"] in ("city", "town", "village", "hamlet")


@pytest.mark.parametrize("name", NAMES)
def test_every_label_point_lies_on_a_drawn_section_of_its_number(name):
    map_file = stored(name)
    recipe = json.loads((RECIPES / f"{name}.json").read_text(encoding="utf-8"))
    pieces = {p["id"]: p for p in json.loads((SCENARIOS / name / "network.json").read_text(encoding="utf-8"))["pieces"]}
    labelled = set()
    for row in map_file["road_labels"]:
        assert list(row) == ["text", "position", "road_class"]
        ids = map_file["road_refs"][row["text"]]
        spot = metres(Point(row["position"]))
        near = {i: metres(LineString(map_file["sections"][i])).distance(spot) for i in ids}
        assert min(near.values()) <= 30, (row, min(near.values()))
        assert row["road_class"] in {pieces[i]["road_type"] for i, d in near.items() if d <= 30}
        labelled.add(row["text"])
    spec = recipe["map_extras"]
    for number, ids in map_file["road_refs"].items():
        km = sum(pieces[i]["length_m"] for i in ids) / 1000
        assert (number in labelled) == (km >= spec["label_min_km"]), (number, km)
        if number in labelled:
            count = sum(1 for row in map_file["road_labels"] if row["text"] == number)
            assert count == max(1, round(km / spec["label_every_km"]))


@pytest.mark.parametrize("name", NAMES)
def test_rivers_and_border_lie_inside_the_box(name):
    map_file = stored(name)
    west, south, east, north = map_extras.box_of(map_file)
    for row in map_file["rivers"]:
        assert list(row) == ["name", "name_latin", "kind", "lines"]
        assert row["kind"] in ("river", "stream") and row["lines"]
        assert isinstance(row["name"], str) and isinstance(row["name_latin"], str) and row["name_latin"].isascii()
    assert len({(r["name"], r["kind"]) for r in map_file["rivers"]}) == len(map_file["rivers"])
    lines = [line for row in map_file["rivers"] for line in row["lines"]] + map_file["border"]
    for line in lines:
        assert len(line) >= 2
        for lon, lat in line:
            assert west <= lon <= east and south <= lat <= north
            assert round(lon, 5) == lon and round(lat, 5) == lat
    note = map_file["backdrop_note"]
    assert "OpenStreetMap contributors" in note and "ODbL" in note and "not" in note


def test_what_each_stored_map_draws():
    evros = stored("evros-2026")
    assert evros["rivers"] == [] and evros["border"]                       # no river on disk: the border only
    assert set(evros["road_refs"]) == {"51", "A21", "EP14"}
    assert evros["road_refs_original"] == {"51": "ΕΟ51", "A21": "Α21", "EP14": "ΕΠ14"}
    assert "No river" in evros["backdrop_note"]
    gabrovo = stored("gabrovo-hypothetical")
    assert [(r["name"], r["name_latin"], r["kind"]) for r in gabrovo["rivers"]] == [("Янтра", "Yantra", "river")]
    assert gabrovo["border"] == [] and gabrovo["road_refs_original"] == {}
    assert "only the river Yantra" in gabrovo["backdrop_note"]
    tsarevo = stored("tsarevo-2023")
    names = {(r["name"], r["kind"]) for r in tsarevo["rivers"]}
    assert {("Велека", "river"), ("Изгревско дере", "river"), ("", "stream")} <= names
    assert tsarevo["border"] and set(tsarevo["road_refs"]) == {"99", "907", "992", "9009", "9901"}
    # The border of this map is only where it runs in the Rezovska river.
    river = shapely.union_all([metres(LineString(line)) for r in tsarevo["rivers"]
                               if r["name"].startswith("Резовска") for line in r["lines"]])
    for line in tsarevo["border"]:
        assert all(river.distance(metres(Point(spot))) <= 25 for spot in line)


@pytest.mark.parametrize("name", NAMES)
def test_the_step_gives_the_stored_file_again_and_touches_nothing_else(name, tmp_path):
    stored(name)
    need_raw(name)
    folder = tmp_path / name                    # the same name: the step finds the recipe by it
    folder.mkdir()
    for file_name in ("map.json", "network.json", "places.json"):
        shutil.copyfile(SCENARIOS / name / file_name, folder / file_name)
    before = {p.name: p.read_bytes() for p in folder.iterdir()}
    assert map_extras.extras_for(folder) == {k: json.loads(before["map.json"])[k] for k in map_extras.EXTRA_KEYS}
    map_extras.add_to_map(folder, say=lambda _text: None)
    assert {p.name: p.read_bytes() for p in folder.iterdir()} == before


@pytest.mark.parametrize("name", NAMES)
def test_no_file_of_the_folder_is_over_5_mb(name):
    stored(name)
    sizes = {p.name: p.stat().st_size for p in (SCENARIOS / name).iterdir() if p.is_file()}
    assert max(sizes.values()) < 5_000_000, sizes
