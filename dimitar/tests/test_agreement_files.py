"""The three things agreement A gained (traffic.json, sources.json, the region), on hand-made cases.

Each case is small enough for the right answer to be known without a computer.
No test here needs the internet, a raw download or a real scenario folder.

Run from the repository folder:  python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider
"""

import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))

import agreement_files  # noqa: E402

PLACES = [
    {"id": "p1", "name": "Town A", "junction": "1", "people": 100, "label": "Observed", "source": "made up"},
    {"id": "p2", "name": "Village B", "junction": "2", "people": None, "label": "Assumed", "source": "made up"},
    {"id": "p3", "name": "Village B", "junction": "3", "people": 5, "label": "Observed", "source": "made up"},
    {"id": "p4", "name": "Village C", "junction": "4", "people": 7, "label": "Observed", "source": "made up"},
]


def corridor(**changes):
    row = {
        "id": "a-c", "from": "Town A", "to": "Village C",
        "vehicles_per_day": {"value": 1000, "low": 900, "high": 1200},
        "year": 2016, "month": "February", "kind": "count", "provider": "A road operator",
        "label": "Observed", "ends_label": "Observed", "ends_note": "The count names both places",
        "source": "made up",
    }
    row.update(changes)
    return row


# ---------------------------------------------------------------- region

def test_region_is_added_value_over_people_over_365_days():
    """1,825.03 million euros / 144.79 thousand people / 365 days = 34.53 euros (by calculator)."""
    block = agreement_files.region_block({
        "code": "EL511", "name": "Evros", "year": 2023, "gross_value_added_million_eur": 1825.03,
        "population_thousand": 144.79, "label": "Derived", "source": "made up",
    })
    assert block["output_per_person_per_day_eur"] == 34.53
    assert (block["gross_value_added_million_eur"], block["population_thousand"]) == (1825.03, 144.79)
    assert block["days_per_year"] == 365 and block["label"] == "Derived"


def test_region_without_a_figure_is_empty_not_zero():
    block = agreement_files.region_block({
        "code": "XX000", "gross_value_added_million_eur": None, "population_thousand": 10,
        "label": "Derived", "source": "made up",
    })
    assert block["output_per_person_per_day_eur"] is None


# ---------------------------------------------------------------- traffic

def test_traffic_row_names_its_ends_by_place_id():
    row = agreement_files.traffic_rows([corridor()], PLACES)[0]
    assert (row["from"], row["to"]) == ("p1", "p4")
    assert (row["from_name"], row["to_name"]) == ("Town A", "Village C")
    assert row["vehicles_per_day"] == {"value": 1000, "low": 900, "high": 1200}
    assert row["label"] == "Observed"


def test_a_corridor_whose_ends_or_traffic_we_chose_ourselves_is_refused():
    """Decision 024: the two ends come from the source of the count, never from us."""
    with pytest.raises(ValueError, match="labelled Assumed"):
        agreement_files.traffic_rows([corridor(ends_label="Assumed")], PLACES)
    with pytest.raises(ValueError, match="labelled Assumed"):
        agreement_files.traffic_rows([corridor(label="Assumed")], PLACES)


def test_a_place_id_is_accepted_where_a_name_is_not_unique():
    with pytest.raises(ValueError, match="2 places are named 'Village B'"):
        agreement_files.traffic_rows([corridor(to="Village B")], PLACES)
    row = agreement_files.traffic_rows([corridor(to="p3")], PLACES)[0]
    assert row["to"] == "p3"


def test_an_unknown_place_is_refused():
    with pytest.raises(ValueError, match="0 places are named 'Nowhere'"):
        agreement_files.traffic_rows([corridor(to="Nowhere")], PLACES)


EMPTY = {"value": None, "low": None, "high": None}


def test_unknown_traffic_stays_empty():
    row = agreement_files.traffic_rows([corridor(vehicles_per_day=EMPTY, kind="unknown", provider=None)], PLACES)[0]
    assert row["vehicles_per_day"] == EMPTY and row["upper_limit"] is None and row["provider"] is None


def test_a_count_on_the_next_stretch_is_an_upper_limit_and_says_why():
    """The engine prices such a row and marks its figures "at most" (it reads kind == "upper_limit")."""
    why = "The busier of the two counts that bracket this stretch"
    row = agreement_files.traffic_rows([corridor(kind="upper_limit", upper_limit=why)], PLACES)[0]
    assert row["kind"] == "upper_limit" and row["upper_limit"] == why
    assert row["vehicles_per_day"]["value"] == 1000, "the neighbouring count is the value"
    with pytest.raises(ValueError, match="only with it"):
        agreement_files.traffic_rows([corridor(upper_limit=why)], PLACES)
    with pytest.raises(ValueError, match="only with it"):
        agreement_files.traffic_rows([corridor(kind="upper_limit")], PLACES)
    with pytest.raises(ValueError, match="a sentence that says why"):
        agreement_files.traffic_rows([corridor(kind="upper_limit", upper_limit={"low": 1, "high": 2})], PLACES)
    with pytest.raises(ValueError, match="does not fit a value"):
        agreement_files.traffic_rows([corridor(kind="upper_limit", upper_limit=why, vehicles_per_day=EMPTY)], PLACES)
    with pytest.raises(ValueError, match="does not fit a value"):
        agreement_files.traffic_rows([corridor(kind="unknown")], PLACES)
    with pytest.raises(ValueError, match="does not fit a value"):
        agreement_files.traffic_rows([corridor(vehicles_per_day=EMPTY)], PLACES)


def test_the_label_of_a_row_is_the_weaker_of_the_count_and_its_ends():
    row = agreement_files.traffic_rows([corridor(label="Observed", ends_label="Derived")], PLACES)[0]
    assert row["label"] == "Derived"
    row = agreement_files.traffic_rows([corridor(label="Modelled", ends_label="Observed")], PLACES)[0]
    assert row["label"] == "Modelled"


@pytest.mark.parametrize("vehicles, complaint", [
    ({"value": 0, "low": None, "high": None}, "never as 0"),
    ({"value": 1000, "low": 1100, "high": 1200}, "outside its range"),
    ({"value": 1000, "low": 900, "high": None}, "both ends of the range"),
])
def test_a_wrong_traffic_value_is_refused(vehicles, complaint):
    with pytest.raises(ValueError, match=complaint):
        agreement_files.traffic_rows([corridor(vehicles_per_day=vehicles)], PLACES)


def test_two_corridors_cannot_share_an_id_and_a_kind_must_be_known():
    with pytest.raises(ValueError, match="an id of its own"):
        agreement_files.traffic_rows([corridor(), corridor()], PLACES)
    with pytest.raises(ValueError, match="kind 'guess'"):
        agreement_files.traffic_rows([corridor(kind="guess")], PLACES)


# ---------------------------------------------------------------- sources

def raw_input(**changes):
    row = {"what": "A raw file", "provider": "Someone", "address": "https://example.org/file",
           "licence": "Open", "downloaded": "2026-11-28"}
    row.update(changes)
    return row


def test_the_checksum_is_computed_from_the_file(tmp_path):
    (tmp_path / "raw.zip").write_bytes(b"abc")
    row = agreement_files.sources_rows([raw_input(file="raw.zip")], tmp_path)[0]
    assert row["checksum"] == hashlib.sha256(b"abc").hexdigest()
    assert row["checksum"] == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert row["checksum_kind"] == "SHA-256" and row["checksum_of"] == "raw.zip"


def test_a_file_that_is_not_there_gets_no_checksum(tmp_path):
    row = agreement_files.sources_rows([raw_input(file="gone.zip")], tmp_path)[0]
    assert row["checksum"] is None and "no checksum" in row["note"]
    row = agreement_files.sources_rows([raw_input()], tmp_path)[0]
    assert row["checksum"] is None and "not in our hands" in row["note"]


def test_a_folder_of_answers_gets_one_checksum_that_changes_with_any_file(tmp_path):
    (tmp_path / "cache").mkdir()
    (tmp_path / "cache" / "b.json").write_text("two", encoding="utf-8")
    (tmp_path / "cache" / "a.json").write_text("one", encoding="utf-8")
    first = agreement_files.sources_rows([raw_input(folder="cache")], tmp_path)[0]
    assert first["checksum"] and first["checksum_of"].startswith("2 downloaded answers")
    (tmp_path / "cache" / "a.json").write_text("one!", encoding="utf-8")
    second = agreement_files.sources_rows([raw_input(folder="cache")], tmp_path)[0]
    assert second["checksum"] != first["checksum"]


def test_a_checksum_other_than_the_recorded_one_is_refused(tmp_path):
    (tmp_path / "raw.zip").write_bytes(b"abc")
    with pytest.raises(ValueError, match="is not the one"):
        agreement_files.sources_rows([raw_input(file="raw.zip", expected_checksum="0" * 64)], tmp_path)


def test_a_raw_input_without_a_licence_is_refused(tmp_path):
    with pytest.raises(ValueError, match="no 'licence'"):
        agreement_files.sources_rows([raw_input(licence="")], tmp_path)


# ---------------------------------------------------------------- the folder

def test_only_the_two_files_and_the_region_are_added(tmp_path):
    folder = tmp_path / "in"
    folder.mkdir()
    scenario = {"id": "toy", "name": "Toy", "main_town": "p1"}
    (folder / "scenario.json").write_text(json.dumps(scenario), encoding="utf-8")
    (folder / "places.json").write_text(json.dumps(PLACES), encoding="utf-8")
    (folder / "network.json").write_text('{"kept": "as it is"}', encoding="utf-8")
    recipe = {
        "scenario": "toy",
        "region": {"code": "XX000", "gross_value_added_million_eur": 365.0, "population_thousand": 100,
                   "label": "Derived", "source": "made up"},
        "traffic": [corridor()],
        "raw_inputs": [raw_input()],
    }
    out = agreement_files.add_to_folder(recipe, folder, tmp_path, tmp_path / "out")
    assert sorted(path.name for path in out.iterdir()) == [
        "network.json", "places.json", "scenario.json", "sources.json", "traffic.json"]
    assert (out / "network.json").read_text(encoding="utf-8") == '{"kept": "as it is"}'
    written = json.loads((out / "scenario.json").read_text(encoding="utf-8"))
    # 365 million euros / 100 thousand people / 365 days = 10 euros per person per day.
    assert written["region"]["output_per_person_per_day_eur"] == 10.0
    assert {key: written[key] for key in scenario} == scenario
    assert not (folder / "traffic.json").exists()

    with pytest.raises(ValueError, match="The recipe is for 'other'"):
        agreement_files.add_to_folder(dict(recipe, scenario="other"), folder, tmp_path, tmp_path / "out2")
