"""Step 1 of the plan of slice D1: the check of a scenario folder.

The check must accept a folder that is known to be right (the worked example)
and must name each kind of mistake that a data step is likely to make.
"""

import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))

from check_folder import check  # noqa: E402

EXAMPLE = ROOT / "contracts" / "worked-example"


def errors(folder):
    return [m for level, m in check(folder) if level == "ERROR"]


def warnings(folder):
    return [m for level, m in check(folder) if level == "WARNING"]


def spoiled(tmp_path, name, change):
    """A copy of the worked example with one file changed."""
    folder = tmp_path / "copy"
    shutil.copytree(EXAMPLE, folder)
    path = folder / name
    data = json.loads(path.read_text(encoding="utf-8"))
    result = change(data)
    path.write_text(json.dumps(data if result is None else result), encoding="utf-8")
    return folder


def test_the_worked_example_passes_the_check():
    assert errors(EXAMPLE) == []
    assert warnings(EXAMPLE) == []


def test_a_missing_file_is_named(tmp_path):
    folder = tmp_path / "copy"
    shutil.copytree(EXAMPLE, folder)
    (folder / "flood.json").unlink()
    assert any("flood.json" in m for m in errors(folder))


def kill_piece_end(d):
    d["pieces"][0]["to"] = "Nowhere"


def zero_people(d):
    d[1]["people"] = 0


def off_network(d):
    d[1]["junction"] = "Nowhere"


def too_much_water(d):
    d["rows"][0]["under_water_m"] = 99000


def more_deep_than_wet(d):
    d["rows"][0]["deep_m"] = 5000


def bridge_without_a_bridge(d):
    d["rows"][0]["bridge_over_water"] = True       # X1 has no bridge piece


def unknown_section_in_option(d):
    d[0]["steps"][0]["set"]["X9"] = "closed"


def record_with_phone_fields(d):
    d[0]["kind"] = "replay_of_record"              # it still carries Galileo satellites


def no_label(d):
    del d[0]["label"]


def not_hypothetical(d):
    d["banner"] = "Worked example"


def unknown_date_in_map(d):
    d["water"]["day-9"] = {"deep": [], "shallow": []}


@pytest.mark.parametrize("name, change, complaint", [
    ("network.json", kill_piece_end, "end at a junction that is not listed"),
    ("places.json", zero_people, "never zero"),
    ("places.json", off_network, "its junction is not in network.json"),
    ("flood.json", too_much_water, "more metres under water"),
    ("flood.json", more_deep_than_wet, "more deep metres than metres under water"),
    ("flood.json", bridge_without_a_bridge, "the section has no bridge piece"),
    ("options.json", unknown_section_in_option, "names a section that is not in network.json"),
    ("records.json", record_with_phone_fields, "must leave the position fields of the phone empty"),
    ("trips.json", no_label, "a label and a source"),
    ("scenario.json", not_hypothetical, "must say 'Hypothetical'"),
    ("map.json", unknown_date_in_map, "not a date of the scenario"),
])
def test_each_spoiled_folder_gets_its_complaint(tmp_path, name, change, complaint):
    found = errors(spoiled(tmp_path, name, change))
    assert any(complaint in m for m in found), found


def test_a_count_outside_the_area_is_an_error(tmp_path):
    def add_count(d):
        return [{"section": "road-51-at-soufli", "vehicles_per_day": 2137, "year": 2016, "month": "February",
                 "label": "Observed", "source": "a test", "use": "fit"}]
    found = errors(spoiled(tmp_path, "counts.json", add_count))
    assert any("Does the study area reach the station?" in m for m in found)


def test_a_number_of_deep_metres_beside_water_of_unknown_depth_is_a_warning(tmp_path):
    # The added field depth_known_m says for how many metres of the water the depth is known.
    # deep_m = 0 with 80 m of water of unknown depth must not pass as "not deep" without a word.
    def depth_for_a_part(d):
        d["rows"][0].update({"under_water_m": 100, "deep_m": 0.0, "depth_known_m": 20.0})
    folder = spoiled(tmp_path, "flood.json", depth_for_a_part)
    assert errors(folder) == []
    found = [m for m in warnings(folder) if "have no known depth" in m]
    assert len(found) == 1 and "1 rows" in found[0] and "depth known for 20.0 m" in found[0]

    def depth_for_all(d):
        d["rows"][0].update({"under_water_m": 100, "deep_m": 0.0, "depth_known_m": 95.0})
    assert warnings(spoiled(tmp_path / "second", "flood.json", depth_for_all)) == []


def test_two_pieces_between_the_same_two_junctions_are_a_warning(tmp_path):
    def second_road(d):
        twin = dict(d["pieces"][0], id="twin", section="twin")
        d["pieces"].append(twin)
    found = warnings(spoiled(tmp_path, "network.json", second_road))
    assert any("1 pairs of junctions are joined by more than one piece (2 pieces)" in m for m in found), found


def test_a_range_count_without_its_range_is_a_warning(tmp_path):
    def range_count(d):
        return [{"section": "X1", "vehicles_per_day": 4954, "year": 2015, "month": "December", "label": "Observed",
                 "source": "a test", "use": "check_range"}]
    assert any("gives no 'range_vehicles_per_day'" in m for m in warnings(spoiled(tmp_path, "counts.json", range_count)))

    def bad_range(d):
        return [dict(range_count(d)[0], range_vehicles_per_day=[5889, 4954])]
    assert any("[lowest, highest]" in m for m in errors(spoiled(tmp_path / "second", "counts.json", bad_range)))


def test_a_place_cut_off_before_the_flood_is_a_warning(tmp_path):
    def island(d):
        d["junctions"].append({"id": "I", "lon": 25.3, "lat": 42.2})
        d["junctions"].append({"id": "K", "lon": 25.4, "lat": 42.2})
        d["pieces"].append({"id": "island-road", "from": "I", "to": "K", "length_m": 3000, "speed_kmh": 40,
                            "section": "island", "road_type": "tertiary", "bridge": False, "name": "Island road"})
    folder = spoiled(tmp_path, "network.json", island)
    places = json.loads((folder / "places.json").read_text(encoding="utf-8"))
    places.append({"id": "I", "name": "Island village", "junction": "I", "people": 90, "label": "Assumed", "source": "a test"})
    (folder / "places.json").write_text(json.dumps(places), encoding="utf-8")
    lines = json.loads((folder / "map.json").read_text(encoding="utf-8"))
    lines["sections"]["island"] = [[25.3, 42.2], [25.4, 42.2]]
    lines["places"]["I"] = [25.3, 42.2]
    (folder / "map.json").write_text(json.dumps(lines), encoding="utf-8")
    assert errors(folder) == []
    assert any("no route to the main town even before the flood" in m for m in warnings(folder))
