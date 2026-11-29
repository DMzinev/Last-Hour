"""The general steps for a scenario built from written closure records, on hand-made cases.

A scenario without a flood map takes its closures from a file of records.
These tests build a tiny road network by hand (a main road with one bridge,
a side street with its own bridge 30 m away, and a long way around), so that
the right answer is known without a computer. No test here needs the
internet, a download or a real scenario folder.

What they prove:
- a record goes on the nearest bridge piece of the NAMED road, and is left
  out, with its reason, when that piece is too far or cannot be found;
- a number of days, a date or a label that the file leaves empty stays empty;
- the options are copied from the file, and a step sets the section of a record;
- the fastest route, and what "no route" gives (an empty value, never zero).

Run from the repository folder:  python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider
"""

import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import LineString, Point

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))

import build_scenario  # noqa: E402

METRIC = "EPSG:32635"
X0, Y0 = 450_000.0, 4_580_000.0     # a corner in the metric coordinate system


def network(rows):
    """A table of road pieces as roads.py gives it.

    rows: (id, from, to, [(x, y), ...] in metres from the corner, speed in km/h, bridge, name, road number).
    """
    lines = [LineString([(X0 + x, Y0 + y) for x, y in r[3]]) for r in rows]
    return gpd.GeoDataFrame({
        "id": [r[0] for r in rows], "from": [r[1] for r in rows], "to": [r[2] for r in rows],
        "length_m": [round(line.length, 1) for line in lines], "speed_kmh": [float(r[4]) for r in rows],
        "speed_label": ["Observed" if r[0] != "around" else "Assumed" for r in rows],
        "section": [r[0] for r in rows], "road_type": ["tertiary"] * len(rows), "bridge": [r[5] for r in rows],
        "name": [r[6] for r in rows], "names": [(r[6],) if r[6] else () for r in rows],
        "refs": [(r[7],) if r[7] else () for r in rows],
    }, geometry=lines, crs=METRIC)


def main_road_and_side_street(second_bridge=False):
    """Road 9 runs west to east with a bridge in the middle; a side street has its own bridge 30 m to the north.

        A ---ab--- B ==bc== C ---cd--- D        (road 9; bc is the bridge, 100 m)
                   |        |
                   B2 =side= C2                  (side street, a bridge too)
        A ------------- around ------------ D   (5 km, without a number)
    """
    return network([
        ("ab", "A", "B", [(0, 0), (1000, 0)], 50, False, None, "9"),
        ("bc", "B", "C", [(1000, 0), (1100, 0)], 50, True, None, "9"),
        ("cd", "C", "D", [(1100, 0), (2100, 0)], 50, second_bridge, None, "9"),
        ("b-b2", "B", "B2", [(1000, 0), (1000, 30)], 50, False, "Side street", None),
        ("side", "B2", "C2", [(1000, 30), (1100, 30)], 50, True, "Side street", None),
        ("c-c2", "C", "C2", [(1100, 0), (1100, 30)], 50, False, "Side street", None),
        ("around", "A", "D", [(0, 0), (1050, -2000), (2100, 0)], 50, False, None, None),
    ])


def two_places():
    return pd.DataFrame({"id": ["node-1", "node-2"], "name": ["West", "East"], "name_local": ["Запад", "Изток"],
                         "people": [500, 300], "junction": ["A", "D"]})


def lat_lon(x, y):
    """The latitude and longitude of a point given in metres from the corner."""
    p = gpd.GeoSeries([Point(X0 + x, Y0 + y)], crs=METRIC).to_crs("EPSG:4326").iloc[0]
    return p.y, p.x


FACTS = {
    "F1": {"id": "F1", "sources": [{"name": "Road agency, news item", "published": "2023-09-05 16:52"},
                                    {"name": "Local radio", "published": "2023-09-05"}]},
    "F2": {"id": "F2", "sources": [{"name": "Encyclopedia page", "published": None}]},
}
SPEC = {"from_file": "the-records.json", "facts_file": "the-facts.json", "max_m_from_point": 60,
        "place_label": "Derived; to confirm by a person",
        "place": {"bridge-of-road-9": {"where": {"ref": "9"}}}}
DATES = [{"id": "day-1", "label": "The day of the flood", "closed": ["bridge-of-road-9"]},
         {"id": "day-3", "label": "Two days later", "closed": []}]


def a_record(lat=None, lon=None, record_id="bridge-of-road-9", **changes):
    record = {
        "id": record_id, "what": "The bridge of road 9", "status": "closed", "kind": "replay_of_record",
        "reliability": "official",
        "events": [{"date": "2023-09-05", "event": "Collapsed. Hour not found", "facts": ["F1"]},
                   {"date": None, "event": "Reopened; the day is not stated", "facts": ["F2"]}],
        "days": {"closed": None, "label": None, "source": "The day of reopening was not found"},
        "placement": {"lat": lat, "lon": lon, "how": "The bridge of road 9 over the river",
                      "label": "Derived; to confirm by a person"},
    }
    record.update(changes)
    return record


# ---------------------------------------------------------------- choosing pieces

def test_pieces_without_a_road_number_and_bridge_pieces_can_be_chosen():
    pieces = main_road_and_side_street()
    assert build_scenario.pieces_where(pieces, {"no_ref": True}) == ["b-b2", "side", "c-c2", "around"]
    assert build_scenario.pieces_where(pieces, {"bridge": True}) == ["bc", "side"]
    assert build_scenario.pieces_where(pieces, {"bridge": True, "ref": "9"}) == ["bc"]
    assert build_scenario.pieces_where(pieces, {"name": "Side street", "bridge": True}) == ["side"]


def test_a_choice_of_pieces_is_said_in_words():
    assert build_scenario.where_text({"ref": "9"}) == "with the road number '9'"
    assert build_scenario.where_text({"name": "Side street"}) == "named 'Side street'"
    assert build_scenario.where_text({"no_ref": True}) == "without a road number"
    assert build_scenario.where_text({}) == "of any road"


# ---------------------------------------------------------------- routes

def test_the_fastest_route_is_found_and_measured_along_itself():
    pieces = main_road_and_side_street()
    route = build_scenario.fastest_route(pieces, "A", "D")
    assert route is not None
    assert route["pieces"] == ["ab", "bc", "cd"]
    assert route["km"] == pytest.approx(2.1) and route["minutes"] == pytest.approx(2.1 / 50 * 60)
    # A faster and longer road: the route follows the time, and its kilometres are those of that road.
    pieces.loc[pieces["id"] == "around", "speed_kmh"] = 130.0
    faster = build_scenario.fastest_route(pieces, "A", "D")
    assert faster is not None
    assert faster["pieces"] == ["around"] and faster["km"] > 4.5


def test_a_route_without_a_piece_goes_around_it_or_does_not_exist():
    pieces = main_road_and_side_street()
    around_the_bridge = build_scenario.fastest_route(pieces, "A", "D", without={"bc"})
    assert around_the_bridge is not None
    assert around_the_bridge["pieces"] == ["ab", "b-b2", "side", "c-c2", "cd"]
    assert around_the_bridge["km"] == pytest.approx(2.16)
    assert build_scenario.fastest_route(pieces, "A", "D", without={"ab", "around"}) is None
    assert build_scenario.fastest_route(pieces, "A", "A") == {"pieces": [], "km": 0.0, "minutes": 0.0}


def test_a_place_is_found_by_either_of_its_names():
    places = two_places()
    assert build_scenario.junction_of(places, "West") == "A"
    assert build_scenario.junction_of(places, "Изток") == "D"
    with pytest.raises(ValueError):
        build_scenario.junction_of(places, "Nowhere")


# ---------------------------------------------------------------- placing records

def test_a_record_goes_on_the_nearest_bridge_of_the_named_road_not_on_a_nearer_bridge():
    pieces = main_road_and_side_street()
    lat, lon = lat_lon(1050, 20)          # 20 m from the bridge of road 9, 10 m from the bridge of the side street
    entries, not_placed, placed, checks = build_scenario.place_records(
        SPEC, [a_record(lat, lon)], FACTS, pieces, two_places(), DATES)
    assert not_placed == [] and placed == {"bridge-of-road-9": "bc"}
    entry = entries[0]
    assert entry["section"] == "bc", "never the side street, although its bridge is nearer"
    assert entry["placed_m_from_point"] == pytest.approx(20, abs=0.2)
    assert (entry["lat"], entry["lon"]) == (lat, lon), "the position written is the stated point"
    assert entry["place_label"] == "Derived; to confirm by a person"
    assert checks[0]["placed_m_from_point"] == entry["placed_m_from_point"] and checks[0]["allowed_m"] == 60
    assert checks[0]["next_nearest_bridge_piece_of_the_same_road_m"] is None, "road 9 has one bridge piece only"
    # The bridge of the side street is the nearest other crossing, whatever its road: it is named too.
    assert checks[0]["next_nearest_bridge_piece_of_any_road_m"] == pytest.approx(10, abs=0.2)
    assert checks[0]["next_nearest_bridge_piece_of_any_road"] == "side"
    assert "does not exist; the next nearest bridge piece of any road is" in entry["placed_how"]
    assert "(side)" in entry["placed_how"]
    # With a second bridge on road 9 both distances are written, each under its own name.
    two = main_road_and_side_street(second_bridge=True)
    _, _, _, checks = build_scenario.place_records(SPEC, [a_record(lat, lon)], FACTS, two, two_places(), DATES)
    assert checks[0]["next_nearest_bridge_piece_of_the_same_road_m"] == pytest.approx((50 ** 2 + 20 ** 2) ** 0.5, abs=0.2)
    assert checks[0]["next_nearest_bridge_piece_of_any_road"] == "side"


def test_a_record_too_far_from_any_bridge_of_its_road_is_left_out_not_forced():
    pieces = main_road_and_side_street()
    lat, lon = lat_lon(1050, 90)          # 90 m from the bridge of road 9
    entries, not_placed, placed, checks = build_scenario.place_records(
        SPEC, [a_record(lat, lon)], FACTS, pieces, two_places(), DATES)
    assert entries == [] and placed == {} and checks == []
    assert not_placed[0]["id"] == "bridge-of-road-9"
    assert "more than the 60 m allowed" in not_placed[0]["reason"]
    # A road without any bridge piece: the same, with its own reason.
    spec = dict(SPEC, place={"bridge-of-road-9": {"where": {"ref": "77"}}})
    _, not_placed, _, _ = build_scenario.place_records(spec, [a_record(lat, lon)], FACTS, pieces, two_places(), DATES)
    assert "No bridge piece with the road number '77'" in not_placed[0]["reason"]


def test_a_record_with_a_rule_goes_on_the_only_bridge_of_the_road_between_two_places():
    pieces = main_road_and_side_street()
    spec = dict(SPEC, place={"bridge-of-road-9": {
        "where": {"ref": "9"}, "between": ["West", "East"],
        "second_look": {"lat": lat_lon(1050, 3)[0], "lon": lat_lon(1050, 3)[1], "from": "another list of bridges"}}})
    entries, not_placed, placed, checks = build_scenario.place_records(
        spec, [a_record()], FACTS, pieces, two_places(), DATES)
    assert not_placed == [] and placed == {"bridge-of-road-9": "bc"}
    middle = lat_lon(1050, 0)
    assert entries[0]["lat"] == pytest.approx(middle[0], abs=1e-6) and entries[0]["lon"] == pytest.approx(middle[1], abs=1e-6)
    assert entries[0]["placed_m_from_point"] is None, "no point was stated, so no distance is written"
    assert checks[0]["stated_point"] is None and checks[0]["second_look_m"] == pytest.approx(3, abs=0.2)
    assert "the only bridge piece with the road number '9'" in entries[0]["placed_how"]
    # Without a stated point the next bridges are measured from the middle of the piece.
    assert checks[0]["next_nearest_bridge_piece_of_the_same_road_m"] is None
    assert checks[0]["next_nearest_bridge_piece_of_any_road_m"] == pytest.approx(30, abs=0.2)
    assert "the next nearest bridge piece of any road is" in entries[0]["placed_how"]


def test_a_rule_that_gives_no_bridge_or_two_bridges_places_nothing():
    spec = dict(SPEC, place={"bridge-of-road-9": {"where": {"ref": "9"}, "between": ["West", "East"],
                                                  "note": "Looked at by hand."}})
    two = main_road_and_side_street(second_bridge=True)
    entries, not_placed, placed, _ = build_scenario.place_records(spec, [a_record()], FACTS, two, two_places(), DATES)
    assert entries == [] and placed == {}
    assert "2 bridge pieces with the road number '9'" in not_placed[0]["reason"]
    assert "exactly one is needed" in not_placed[0]["reason"] and not_placed[0]["reason"].endswith("Looked at by hand.")
    none = dict(spec, place={"bridge-of-road-9": {"where": {"name": "No such street"}, "between": ["West", "East"]}})
    _, not_placed, _, _ = build_scenario.place_records(
        none, [a_record()], FACTS, main_road_and_side_street(), two_places(), DATES)
    assert "0 bridge pieces named 'No such street'" in not_placed[0]["reason"]
    # A record without a point and without a rule that can be carried out.
    bare = dict(spec, place={"bridge-of-road-9": {"where": {"ref": "9"}}})
    _, not_placed, _, _ = build_scenario.place_records(
        bare, [a_record()], FACTS, main_road_and_side_street(), two_places(), DATES)
    assert "no rule that can be carried out" in not_placed[0]["reason"]


def test_a_record_that_the_file_marks_not_placed_stays_out():
    record = a_record(*lat_lon(1050, 0))
    record["placement"] = {"lat": None, "lon": None, "how": "The place is not stated", "label": "not placed"}
    entries, not_placed, placed, _ = build_scenario.place_records(
        SPEC, [record], FACTS, main_road_and_side_street(), two_places(), DATES)
    assert entries == [] and placed == {}
    assert not_placed == [{"id": "bridge-of-road-9", "what": "The bridge of road 9",
                           "reason": "The file of records marks it 'not placed': The place is not stated."}]


def test_what_the_file_leaves_empty_stays_empty_and_nothing_is_added():
    record = a_record(*lat_lon(1050, 0))
    entries, _, _, _ = build_scenario.place_records(
        SPEC, [record], FACTS, main_road_and_side_street(), two_places(), DATES)
    entry = entries[0]
    assert entry["days"] == {"closed": None, "label": None, "source": "The day of reopening was not found"}
    assert entry["events"] == record["events"], "the events are copied, the empty date included"
    assert entry["status"] == "closed" and entry["kind"] == "replay_of_record"
    assert entry["time"] == "2023-09-05", "the first stated date; no hour is made up"
    for field in ("position_error_m", "interference", "satellite_systems", "galileo_satellites"):
        assert entry[field] is None, "a written record is not a field report"
    assert entry["holds_on"] == ["day-1"], "only the dates on which the recipe says the file reports it closed"
    # A record with no stated date at all has no time.
    undated = a_record(*lat_lon(1050, 0), events=[{"date": None, "event": "Reported closed", "facts": ["F1"]}])
    entries, _, _, _ = build_scenario.place_records(
        SPEC, [undated], FACTS, main_road_and_side_street(), two_places(), [])
    assert entries[0]["time"] is None and entries[0]["holds_on"] == []


def test_the_status_the_kind_and_every_other_word_of_a_record_are_the_files_not_the_builds():
    # A record that says 'open' and 'simulated' must come out so: the build writes no status of its own.
    record = a_record(*lat_lon(1050, 0), status="open", kind="simulated", reliability="one news site",
                      what="A crossing that a page reports open",
                      planned="A second lane was announced; no page says it was built",
                      weight_limit={"tonnes": None, "source": "Not stated"})
    entries, _, _, _ = build_scenario.place_records(
        SPEC, [record], FACTS, main_road_and_side_street(), two_places(), DATES)
    entry = entries[0]
    assert (entry["status"], entry["kind"]) == ("open", "simulated")
    assert entry["reliability"] == "one news site" and entry["what"] == "A crossing that a page reports open"
    # Whatever else the file says about a record is copied under its own key; only "placement" is not.
    assert entry["planned"] == "A second lane was announced; no page says it was built"
    assert entry["weight_limit"] == {"tonnes": None, "source": "Not stated"}
    assert "placement" not in entry
    for key, value in record.items():
        if key != "placement":
            assert entry[key] == value


def test_only_records_that_hold_on_every_date_go_into_the_records_file():
    # The agreed form of records.json has no date: its reader lays every record on every date.
    entries = [{"id": "always", "holds_on": ["day-1", "day-3"]}, {"id": "first-day", "holds_on": ["day-1"]},
               {"id": "never", "holds_on": []}]
    inside, beside = build_scenario.records_for_the_engine(entries, DATES, "holds_on_every_date")
    assert [e["id"] for e in inside] == ["always"] and [e["id"] for e in beside] == ["first-day", "never"]
    inside, beside = build_scenario.records_for_the_engine(entries, DATES, "all")
    assert [e["id"] for e in inside] == ["always", "first-day", "never"] and beside == []
    with pytest.raises(ValueError, match="in_records_file"):
        build_scenario.records_for_the_engine(entries, DATES, "some")


def test_notes_are_copied_from_blocks_of_the_file_word_for_word():
    listed = {"corrections": ["The road is road 9, not road 7.", "The bridge opened on 18 Apr"],
              "restricted": [{"what": "Road 9 at km 3: 20 cm of water", "facts": ["F1", "F2"]}],
              "traffic": {"vehicles_per_day": None, "note": "No count was found", "facts": ["F2"]},
              "options": {"left_out": "The weight limit is not counted."}}
    spec = [{"lead": "CORRECTIONS:", "key": ["corrections"]}, {"lead": "RESTRICTED:", "key": ["restricted"]},
            {"lead": "TRAFFIC:", "key": ["traffic"]}, {"lead": "LEFT OUT:", "key": ["options", "left_out"]}]
    assert build_scenario.notes_from_listed(spec, listed) == [
        "CORRECTIONS: (1) The road is road 9, not road 7. (2) The bridge opened on 18 Apr.",
        "RESTRICTED: Road 9 at km 3: 20 cm of water (F1, F2).",
        "TRAFFIC: No count was found (F2).",
        "LEFT OUT: The weight limit is not counted.",
    ]
    assert build_scenario.notes_from_listed([], listed) == []
    with pytest.raises(KeyError):
        build_scenario.notes_from_listed([{"lead": "x", "key": ["no such block"]}], listed)


def test_a_fact_id_that_the_facts_file_does_not_hold_is_found_in_any_text():
    value = {"source": "Closed on 5 Sep (F1, F2)", "steps": [{"source": "A plan (F7)"}], "note": "see F12 and DF3"}
    assert build_scenario.unknown_fact_ids(value, FACTS) == ["F7"], "F12 and DF3 are not of the form of an id"
    assert build_scenario.unknown_fact_ids({"source": "F1; F2."}, FACTS) == []


def test_the_source_of_a_record_names_its_pages_their_dates_and_the_fact_ids():
    text = build_scenario.record_source(a_record(), FACTS, "the-records.json", "the-facts.json")
    assert "F1: Road agency, news item, 2023-09-05 16:52; Local radio, 2023-09-05." in text
    assert "F2: Encyclopedia page." in text, "a page without a date gets none"
    assert "the-records.json" in text and "who speaks: official" in text
    with pytest.raises(ValueError):
        build_scenario.record_source(a_record(events=[{"date": None, "event": "x", "facts": ["F9"]}]), FACTS, "a", "b")


def test_a_recipe_that_names_an_unknown_record_or_forgets_one_stops_the_run():
    pieces, places = main_road_and_side_street(), two_places()
    with pytest.raises(ValueError, match="does not hold"):
        build_scenario.place_records(SPEC, [a_record(*lat_lon(1050, 0))], FACTS, pieces, places,
                                     [{"id": "day-1", "closed": ["another-record"]}])
    with pytest.raises(ValueError, match="no placing rule"):
        build_scenario.place_records(SPEC, [a_record(*lat_lon(1050, 0), record_id="forgotten")], FACTS, pieces,
                                     places, [])


def test_the_dates_say_which_records_hold_and_which_closures_they_lack():
    dates = [{"id": "day-1", "label": "The day of the flood", "what": "All closures of the day",
              "closed": ["on-the-map", "nowhere"]},
             {"id": "day-3", "label": "Two days later", "closed": [], "state_not_stated": ["nowhere"]}]
    out = build_scenario.dates_of_records(dates, placed={"on-the-map": "bc"})
    assert out[0] == {"id": "day-1", "label": "The day of the flood", "what": "All closures of the day",
                      "records_that_hold": ["on-the-map"], "closed_but_not_placed": ["nowhere"]}
    assert out[1]["records_that_hold"] == [] and out[1]["state_not_stated"] == ["nowhere"]


# ---------------------------------------------------------------- options

LISTED = [
    {"id": "as-it-happened", "name": "A ford first, then the new bridge", "steps": [
        {"what": "The bridge is closed", "days": 22, "label": "Derived", "source": "5 Sep to 27 Sep (F1)"},
        {"what": "The ford is in use", "days": 204, "label": "Derived", "source": "27 Sep to 18 Apr (F1)."}]},
    {"id": "announced", "name": "The bridge that was announced", "steps": [
        {"what": "The bridge is closed until the structure stands", "days": None, "label": None,
         "source": "A plan; no page says it opened (F2)"}]},
]
SETS = {"as-it-happened": [[{"status": "closed", "record": "bridge-of-road-9"}],
                           [{"status": "slow", "record": "bridge-of-road-9"}]],
        "announced": [[{"status": "closed", "record": "bridge-of-road-9"}]]}


def test_options_are_copied_from_the_file_and_an_empty_number_of_days_stays_empty():
    spec = {"set": SETS, "source_adds": {"as-it-happened": [None, "The 20 km/h is from the bulletins."]}}
    options = build_scenario.options_from_listed(spec, LISTED)
    out = build_scenario.options_file(options, main_road_and_side_street(), wet_ids=set(),
                                      placed={"bridge-of-road-9": "bc"})
    assert [o["id"] for o in out] == ["as-it-happened", "announced"]
    first, second = out[0]["steps"]
    assert (first["name"], first["days"], first["label"], first["source"], first["set"]) == \
        ("The bridge is closed", 22, "Derived", "5 Sep to 27 Sep (F1)", {"bc": "closed"})
    assert second["set"] == {"bc": "slow"} and second["days"] == 204
    assert second["source"] == "27 Sep to 18 Apr (F1). The 20 km/h is from the bulletins."
    announced = out[1]["steps"][0]
    assert announced["days"] is None and announced["label"] is None, "nothing is put where the file has nothing"
    assert announced["source"] == "A plan; no page says it opened (F2)"
    # An option with a step without days cannot be counted: it says so itself, with the file's reason.
    assert out[0]["compute"] is True and "not_computed_because" not in out[0]
    assert out[1]["compute"] is False and out[1]["not_computed_because"] == "A plan; no page says it opened (F2)"
    assert "steps_start_from" not in out[0], "said only when the recipe says it"
    started = build_scenario.options_from_listed(dict(spec, steps_start_from="all_open"), LISTED)
    out = build_scenario.options_file(started, main_road_and_side_street(), wet_ids=set(),
                                      placed={"bridge-of-road-9": "bc"})
    assert [o["steps_start_from"] for o in out] == ["all_open", "all_open"]
    assert list(out[1]) == ["id", "name", "compute", "not_computed_because", "steps_start_from", "steps"]


def test_a_ready_list_of_options_gets_no_added_field():
    # A recipe with its options written out (the flood-map scenarios): the file keeps the agreed keys only.
    ready = [{"id": "wait", "name": "Wait", "steps": [
        {"name": "No action", "set": [], "days": None, "label": "Assumed", "source": "Our own option"}]}]
    out = build_scenario.options_file(ready, main_road_and_side_street(), wet_ids=set())
    assert out == [{"id": "wait", "name": "Wait", "steps": [
        {"name": "No action", "set": {}, "days": None, "label": "Assumed", "source": "Our own option"}]}]


def test_options_that_do_not_match_the_file_stop_the_run():
    with pytest.raises(ValueError, match="does not list"):
        build_scenario.options_from_listed({"set": dict(SETS, invented=[[]])}, LISTED)
    with pytest.raises(ValueError, match="each of the 2 steps"):
        build_scenario.options_from_listed({"set": dict(SETS, **{"as-it-happened": [[]]})}, LISTED)
    with pytest.raises(ValueError, match="each of the 1 steps"):
        build_scenario.options_from_listed({"set": {"as-it-happened": SETS["as-it-happened"]}}, LISTED)


def test_an_option_cannot_set_a_record_that_is_not_on_the_network():
    options = build_scenario.options_from_listed({"set": SETS}, LISTED)
    with pytest.raises(ValueError, match="not placed on the network"):
        build_scenario.options_file(options, main_road_and_side_street(), wet_ids=set(), placed={})


# ---------------------------------------------------------------- checks written into the folder

def test_the_route_check_gives_the_extra_way_and_never_a_zero_for_no_route():
    pieces, places = main_road_and_side_street(), two_places()
    spec = {"record": "bridge-of-road-9", "pairs": [["West", "East"]], "source": "Today's map."}
    entry = build_scenario.route_checks(spec, pieces, places, {"bridge-of-road-9": "bc"})[0]
    assert entry["route_with_the_piece"] and entry["route_without_the_piece"]
    assert (entry["km_with"], entry["km_without"], entry["extra_km"]) == (2.1, 2.16, 0.06)
    assert entry["extra_minutes"] == pytest.approx(0.06 / 50 * 60, abs=0.05)
    assert entry["fastest_route_uses_the_piece"] is True
    assert entry["label"] == "Derived" and entry["source"].endswith("Today's map.")
    # Without the side street and the way around there is no other route: unknown, not zero.
    cut = pieces.loc[~pieces["id"].isin(["side", "around"])]
    entry = build_scenario.route_checks(spec, cut, places, {"bridge-of-road-9": "bc"})[0]
    assert entry["route_with_the_piece"] is True and entry["route_without_the_piece"] is False
    assert entry["km_without"] is None and entry["extra_km"] is None and entry["extra_minutes"] is None
    # A route over a piece with an assumed speed carries the weaker label.
    slow = pieces.copy()
    slow.loc[slow["id"].isin(["ab", "bc", "cd"]), "speed_kmh"] = 5.0
    entry = build_scenario.route_checks(spec, slow, places, {"bridge-of-road-9": "bc"})[0]
    assert entry["fastest_route_uses_the_piece"] is False and entry["extra_km"] == 0.0
    assert entry["label"] == "Assumed" and entry["of_which_with_an_assumed_speed"] == 2
    # A record that is not placed gives no entry.
    assert build_scenario.route_checks(spec, pieces, places, {}) == []


def test_the_route_check_is_summed_up_in_one_sentence_for_the_notes():
    pieces, places = main_road_and_side_street(), two_places()
    spec = {"record": "bridge-of-road-9", "pairs": [["West", "East"], ["East", "West"]], "source": "Today's map."}
    entries = build_scenario.route_checks(spec, pieces, places, {"bridge-of-road-9": "bc"})
    note = build_scenario.routes_note(entries)
    assert note is not None
    assert "without the section bc, 0 of the 2 checked pairs of places have no route" in note
    assert "longer by 0.06 to 0.06 km and by 0.1 to 0.1 minutes" in note
    assert "the fastest route of 0 of them does not cross the section" in note and "is Derived" in note
    # No other way: the sentence says that the pair is cut off, and gives no kilometres.
    cut = pieces.loc[~pieces["id"].isin(["side", "around"])]
    note = build_scenario.routes_note(build_scenario.route_checks(spec, cut, places, {"bridge-of-road-9": "bc"}))
    assert note is not None
    assert "2 of the 2 checked pairs of places have no route" in note and "km" not in note
    assert build_scenario.routes_note([]) is None


def test_the_state_of_a_date_says_which_places_are_cut_off():
    pieces = main_road_and_side_street()
    places = pd.DataFrame({"id": ["node-1", "node-2", "node-3"], "name": ["West", "East", None],
                           "name_local": ["Запад", "Изток", "Мост"], "people": [500, 300, 40],
                           "label": ["Observed", "Observed", "Assumed"], "junction": ["A", "D", "C2"]})
    spec = {"source": "Today's map."}
    dates = [{"id": "day-1", "records_that_hold": ["west-road", "way-around"]},
             {"id": "day-2", "records_that_hold": ["bridge"]},
             {"id": "day-3", "records_that_hold": []}]
    placed = {"west-road": "ab", "way-around": "around", "bridge": "bc"}
    first, second = build_scenario.date_state_checks(spec, dates, placed, pieces, places, "node-1")
    # Day 1: West loses both of its roads. The other two places still reach each other.
    assert first["date"] == "day-1" and first["sections_removed"] == ["ab", "around"]
    assert first["pairs_of_places_with_a_route_before"] == 3 and first["pairs_of_places_that_lose_their_route"] == 2
    assert first["places_without_a_route_to_the_main_town"] == ["East", "Мост"], "a place without a name in English"
    assert first["people_of_those_places"] == 340
    assert first["label"] == "Assumed", "one of the places has an assumed number of people"
    assert first["source"].endswith("Today's map.")
    # Day 2: the bridge alone cuts nobody off (the side street and the way around remain).
    assert second["pairs_of_places_that_lose_their_route"] == 0
    assert second["places_without_a_route_to_the_main_town"] == [] and second["people_of_those_places"] is None
    assert second["label"] == "Derived"
    # A date without a record gives no entry; the sentence for the notes names what the entries hold.
    note = build_scenario.date_states_note([first, second])
    assert note is not None
    assert "on 'day-1', with the 2 sections of its records taken away together, 2 of the 3 pairs" in note
    assert "East, Мост (340 people) cannot reach the main town" in note
    assert "on 'day-2', with the 1 section of its records taken away together, 0 of the 3 pairs" in note
    assert build_scenario.date_states_note([]) is None
    parts = build_scenario.parts_of_the_network(pieces, {"ab", "around"})
    assert parts["A"] != parts["D"] and parts["B"] == parts["D"] == parts["C2"]


def test_a_place_that_is_expected_and_missing_is_reported():
    check = build_scenario.places_expected_check(["West", "Изток", "Nowhere"], two_places())
    assert check["missing"] == ["Nowhere"] and check["expected"] == ["West", "Изток", "Nowhere"]


def test_a_scenario_without_a_flood_map_gets_the_agreed_keys_and_no_rows():
    head = {"depth_limit_m": 0.3, "label": "Assumed", "source": "There is no flood map"}
    assert build_scenario.flood_file({}, head) == {"depth_limit_m": 0.3, "label": "Assumed",
                                                   "source": "There is no flood map", "fields": {}, "rows": []}
