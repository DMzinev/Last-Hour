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


def test_a_step_without_days_may_have_no_label_but_needs_a_source(tmp_path):
    # An option that no stated date gives a number for: nothing to label, but the reason must be said.
    def not_computed(d):
        d[0]["steps"][0].update({"days": None, "label": None, "source": "A plan; no page says it happened"})
        d[0].update({"compute": False, "not_computed_because": "A plan; no page says it happened"})
    assert errors(spoiled(tmp_path, "options.json", not_computed)) == []

    def no_reason(d):
        not_computed(d)
        d[0]["steps"][0]["source"] = ""
    assert any("still needs a source" in m for m in errors(spoiled(tmp_path / "second", "options.json", no_reason)))

    def a_number_without_a_label(d):
        d[0]["steps"][0]["label"] = None                # the step keeps its 3 days
    assert any("needs a label and a source" in m
               for m in errors(spoiled(tmp_path / "third", "options.json", a_number_without_a_label)))


def test_an_option_with_unknown_days_must_say_that_it_is_not_computed(tmp_path):
    # Empty days with a label mean "compare per date" (the Evros folder). Empty days without a label
    # mean "unknown". A program can tell them apart only by the marker 'compute': false.
    def unknown_and_unmarked(d):
        d[0]["steps"][0].update({"days": None, "label": None, "source": "A plan; no page says it happened"})
    assert any("must say 'compute': false" in m for m in errors(spoiled(tmp_path, "options.json", unknown_and_unmarked)))

    def marked_true(d):
        unknown_and_unmarked(d)
        d[0]["compute"] = True
    assert any("must say 'compute': false" in m
               for m in errors(spoiled(tmp_path / "second", "options.json", marked_true)))

    def marked_without_a_reason(d):
        unknown_and_unmarked(d)
        d[0]["compute"] = False
    assert any("must say why in 'not_computed_because'" in m
               for m in errors(spoiled(tmp_path / "third", "options.json", marked_without_a_reason)))

    def per_date(d):                                    # as in the Evros folder: no days, a label, no marker
        d[0]["steps"][0].update({"days": None})
    assert errors(spoiled(tmp_path / "fourth", "options.json", per_date)) == []

    def start_known(d):
        d[0]["steps_start_from"] = "all_open"
    assert errors(spoiled(tmp_path / "fifth", "options.json", start_known)) == []

    def start_unknown(d):
        d[0]["steps_start_from"] = "as the engine likes"
    assert any("'steps_start_from' must be one of" in m
               for m in errors(spoiled(tmp_path / "sixth", "options.json", start_unknown)))


def test_a_record_may_hold_only_on_dates_of_the_scenario(tmp_path):
    def on_a_date(d):
        d[0]["holds_on"] = ["day-0"]
    folder = spoiled(tmp_path, "records.json", on_a_date)
    assert errors(folder) == [] and warnings(folder) == [], "it holds on every date: nothing to say"

    def on_no_date(d):
        d[0]["holds_on"] = []
    folder = spoiled(tmp_path / "second", "records.json", on_no_date)
    assert errors(folder) == []
    # A reader of the agreed form would lay such a record on every date: a person must read this.
    assert any("do not hold on every date" in m and "1 records" in m for m in warnings(folder))

    def on_an_unknown_date(d):
        d[0]["holds_on"] = ["day-0", "day-9"]
    assert any("'holds_on' must be a list of dates of the scenario" in m
               for m in errors(spoiled(tmp_path / "third", "records.json", on_an_unknown_date)))


def test_records_kept_beside_the_records_file_are_checked_like_records(tmp_path):
    record = json.loads((EXAMPLE / "records.json").read_text(encoding="utf-8"))[0]

    def beside(d):
        d["records_on_some_dates"] = [dict(record, holds_on=[])]
    folder = spoiled(tmp_path, "scenario.json", beside)
    assert errors(folder) == [] and warnings(folder) == []

    def off_the_network(d):
        d["records_on_some_dates"] = [dict(record, holds_on=[], section="X9")]
    assert any("records_on_some_dates, entry 1: its section is not in network.json" in m
               for m in errors(spoiled(tmp_path / "second", "scenario.json", off_the_network)))

    def without_dates(d):
        d["records_on_some_dates"] = [{k: v for k, v in record.items() if k != "holds_on"}]
    assert any("needs 'holds_on'" in m for m in errors(spoiled(tmp_path / "third", "scenario.json", without_dates)))

    def unknown_date(d):
        d["records_on_some_dates"] = [dict(record, holds_on=["day-9"])]
    assert any("'holds_on' must be a list of dates of the scenario" in m
               for m in errors(spoiled(tmp_path / "fourth", "scenario.json", unknown_date)))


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


# ---------------------------------------------------------------- traffic.json, sources.json (version 5 and later)

def test_the_two_lists_of_traffic_kinds_are_one_list():
    import agreement_files
    import check_folder
    assert check_folder.TRAFFIC_KINDS == agreement_files.KINDS
    assert check_folder.LABELS == set(agreement_files.LABELS), "the five labels of the specification"


def test_a_traffic_row_that_the_engine_would_misread_is_an_error(tmp_path):
    def with_row(change):
        def spoil(rows):
            change(rows[0])
        return spoil

    cases = [
        (lambda r: r.update(kind="guess"), "'kind' must be one of"),
        (lambda r: r.update(kind="unknown"), "does not fit its value"),
        (lambda r: r.update(kind="upper_limit"), "an upper limit needs the sentence"),
        (lambda r: r.update(upper_limit="a ceiling"), "only an upper limit has it"),
        (lambda r: r["vehicles_per_day"].update(value=None, low=None, high=None), "does not fit its value"),
        (lambda r: r["vehicles_per_day"].update(low=0), "the value must be above zero and lie inside its range"),
        (lambda r: r["vehicles_per_day"].update(value=0, low=0, high=0), "unknown is empty, never zero"),
        (lambda r: r.update(to=r["from"]), "two different places"),
        (lambda r: r.update(label="Fitted"), "needs a label and a source"),
        (lambda r: r.pop("id"), "needs an id of its own"),
    ]
    for number, (change, complaint) in enumerate(cases):
        found = errors(spoiled(tmp_path / str(number), "traffic.json", with_row(change)))
        assert any(complaint in m for m in found), f"case {number}: {complaint!r} is not among {found}"


def test_a_made_up_number_is_an_error_outside_the_worked_example(tmp_path):
    """Decision 024: the engine refuses such a folder, so the folder check must say so first."""
    def real(scenario):
        scenario["id"] = "some-real-place"
    # The worked example is a test fixture of toy values: its Assumed numbers pass under its own name ...
    assert errors(EXAMPLE) == []
    # ... and the same folder under another name is refused, for its people and for its traffic.
    found = errors(spoiled(tmp_path, "scenario.json", real))
    assert any("number of people labelled Assumed" in m for m in found), found
    assert any("its traffic or its two ends are labelled Assumed" in m for m in found), found


def test_a_raw_input_needs_provider_address_and_licence(tmp_path):
    def no_licence(rows):
        rows[0]["licence"] = ""
    assert any("needs a provider, an address and a licence" in m
               for m in errors(spoiled(tmp_path / "a", "sources.json", no_licence)))

    def downloaded_without_checksum(rows):
        rows[0].update(downloaded="2026-11-28", checksum=None)
    assert any("downloaded, but no checksum" in m
               for m in warnings(spoiled(tmp_path / "b", "sources.json", downloaded_without_checksum)))
