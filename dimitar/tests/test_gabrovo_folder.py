"""Task T6c: the Gabrovo (hypothetical) scenario folder, and the two pieces of code written for it.

The first tests are hand-made cases that need no folder and no download. The others read
dimitar/scenarios/gabrovo-hypothetical/ as it was built; where the folder is absent they are skipped.

What they prove:
- a way for people on foot is read from a saved answer of the map's query service and enters the
  network as one section that is joined to no road;
- an option may close sections named by their id, and a wrong id stops the build;
- requirement X7: the folder holds one field report of kind "measured" with Galileo satellites above
  zero, on a section of the network, and the engine accepts it;
- the what-if: each option closes the bridge pieces of one street (six of the centre, and Hemus on road I-5), nothing else;
- decision 024: no number of people, no traffic value and no end of a corridor is labelled Assumed;
- the seven dates: flood rows only on the three flood dates, none on a river-rise date, and
  elevation.json fits the engine's check.

Run from the repository folder:  python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider
"""

import json
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import LineString

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))

import build_scenario  # noqa: E402
import roads  # noqa: E402
from check_folder import check  # noqa: E402

METRIC = "EPSG:32635"
FOLDER = ROOT / "dimitar" / "scenarios" / "gabrovo-hypothetical"
RECIPE = ROOT / "dimitar" / "data" / "recipes" / "gabrovo-hypothetical.json"
FOOTBRIDGE = "footbridge-kadraviyat-most"
built = pytest.mark.skipif(not (FOLDER / "scenario.json").exists(),
                           reason="dimitar/scenarios/gabrovo-hypothetical is not built on this machine")


# ---------------------------------------------------------------- the code, on hand-made cases

def saved_answer(folder, with_geometry=False):
    """An answer of the map's query service with one way of three points, and a way that is not asked for."""
    way = {"type": "way", "id": 7, "nodes": [1, 2, 3], "tags": {"highway": "pedestrian", "bridge": "yes"}}
    if with_geometry:
        way = {"type": "way", "id": 7, "tags": way["tags"],
               "geometry": [{"lon": 25.0, "lat": 42.0}, {"lon": 25.001, "lat": 42.0}, {"lon": 25.002, "lat": 42.0}]}
    elements = [
        {"type": "node", "id": 1, "lon": 25.0, "lat": 42.0},
        {"type": "node", "id": 2, "lon": 25.001, "lat": 42.0},
        {"type": "node", "id": 3, "lon": 25.002, "lat": 42.0},
        way,
        {"type": "way", "id": 8, "nodes": [1, 2], "tags": {"highway": "residential"}},
    ]
    path = folder / "answer.json"
    path.write_text(json.dumps({"elements": elements}), encoding="utf-8")
    return path


@pytest.mark.parametrize("with_geometry", [False, True])
def test_a_way_is_read_from_a_saved_answer_without_asking_a_server(tmp_path, with_geometry):
    line, tags = roads.way_from_saved_answer(saved_answer(tmp_path, with_geometry), 7)
    assert list(line.coords) == [(25.0, 42.0), (25.001, 42.0), (25.002, 42.0)]
    assert tags == {"highway": "pedestrian", "bridge": "yes"}
    with pytest.raises(ValueError, match="holds 0 ways with the number 9"):
        roads.way_from_saved_answer(saved_answer(tmp_path, with_geometry), 9)


def test_a_way_on_foot_becomes_one_section_joined_to_no_road(tmp_path):
    line, tags = roads.way_from_saved_answer(saved_answer(tmp_path), 7)
    junctions = pd.DataFrame({"id": ["a", "b"], "lon": [25.0, 25.01], "lat": [42.0, 42.0], "x": [0.0, 800.0], "y": [0.0, 0.0]})
    pieces = gpd.GeoDataFrame({
        "id": ["a-b-0"], "from": ["a"], "to": ["b"], "length_m": [800.0], "speed_kmh": [50.0],
        "speed_label": ["Observed"], "section": ["a-b-0"], "road_type": ["residential"], "bridge": [False],
        "name": ["Road"], "names": [("Road",)], "refs": [()],
    }, geometry=[LineString([(0, 0), (800, 0)])], crs=METRIC)
    spec = {"id": "on-foot", "way": 7, "name": "The bridge", "speed_kmh": 5, "speed_label": "Assumed"}
    more_junctions, more_pieces, said = roads.add_section_on_foot(junctions, pieces, spec, line, tags, METRIC)
    assert list(more_pieces["id"]) == ["a-b-0", "on-foot"] and len(more_junctions) == 4
    added = more_pieces.iloc[1]
    assert (added["from"], added["to"], added["section"]) == ("on-foot-a", "on-foot-b", "on-foot")
    assert {added["from"], added["to"]}.isdisjoint({"a", "b"}), "it shares no junction with a road"
    assert added["road_type"] == "pedestrian" and bool(added["bridge"]) is True
    assert added["name"] == "The bridge", "the map gives the way no name: the name of the recipe is used"
    assert (added["speed_kmh"], added["speed_label"]) == (5.0, "Assumed")
    # Three points 0.001 degrees of longitude apart at 42 degrees north: about 166 m.
    assert 160 < added["length_m"] < 172
    assert said["way"] == 7 and said["name_in_openstreetmap"] is None
    assert len(junctions) == 2 and len(pieces) == 1, "the tables handed in are not changed"
    with pytest.raises(ValueError, match="already has a section"):
        roads.add_section_on_foot(more_junctions, more_pieces, spec, line, tags, METRIC)


def test_an_option_may_close_sections_named_by_id_and_a_wrong_id_stops_the_build():
    pieces = gpd.GeoDataFrame({
        "id": ["bridge-1", "road-1", "bridge-2"], "length_m": [30.0, 500.0, 25.0],
        "road_type": ["tertiary", "tertiary", "residential"], "bridge": [True, False, True],
        "names": [("Street A",), ("Street A",), ("Street B",)], "refs": [(), (), ()],
    }, geometry=[LineString([(0, 0), (30, 0)]), LineString([(30, 0), (530, 0)]), LineString([(0, 9), (25, 9)])], crs=METRIC)

    def option(sections, name="Street A"):
        return [{"id": "close-a", "name": "A closed", "steps": [{
            "name": "The bridge of street A is closed", "days": 1, "label": "Assumed", "source": "a what-if",
            "set": [{"status": "closed", "sections": sections, "expect": {"name": name, "bridge": True}}]}]}]

    # No water touches the bridge: a what-if names it by id all the same.
    written = build_scenario.options_file(option(["bridge-1"]), pieces, wet_ids=set())
    assert written[0]["steps"][0]["set"] == {"bridge-1": "closed"}
    for wrong, why in ((["road-1"], "a piece of that street that is not a bridge"),
                       (["bridge-2"], "a bridge of another street"), (["no-such-piece"], "an id that does not exist")):
        with pytest.raises(ValueError, match="is not a piece of the network named 'Street A' on a bridge"):
            build_scenario.options_file(option(wrong), pieces, wet_ids=set())


# ---------------------------------------------------------------- the folder as it was built

@pytest.fixture(scope="module")
def data():
    names = ["scenario", "network", "places", "flood", "options", "records", "traffic", "sources", "map"]
    out = {name: json.loads((FOLDER / f"{name}.json").read_text(encoding="utf-8")) for name in names}
    out["recipe"] = json.loads(RECIPE.read_text(encoding="utf-8"))
    out["piece"] = {p["id"]: p for p in out["network"]["pieces"]}
    return out


@built
def test_the_gabrovo_folder_passes_the_check_and_says_that_it_is_hypothetical(data):
    assert [m for level, m in check(FOLDER) if level == "ERROR"] == []
    scenario = data["scenario"]
    assert (scenario["id"], scenario["kind"], scenario["country"]) == ("gabrovo-hypothetical", "hypothetical", "BG")
    assert scenario["banner"].startswith("Hypothetical scenario")
    # Seven dates (29 Nov 2026): the baseline, three return periods of the published Copernicus EMS flood
    # hazard map, and three river rises that the engine computes from elevation.json.
    assert [date["id"] for date in scenario["dates"]] == [
        "what-if", "flood-10-year", "flood-100-year", "flood-500-year", "rise-1m", "rise-2m", "rise-3m"]
    assert {row["date"] for row in data["flood"]["rows"]} == {"flood-10-year", "flood-100-year", "flood-500-year"}, \
        "rows only on the three flood dates: the baseline has no water by premise, a river rise is computed"
    assert any("never 'the most fragile bridge'" in note for note in scenario["notes"])


@built
def test_a_river_rise_date_has_no_flood_rows_and_the_elevation_file_fits(data):
    """Requirement P4: the water of a river-rise date comes from elevation.json, never from flood.json."""
    rise_dates = {date["id"] for date in data["scenario"]["dates"]
                  if date.get("what_if", {}).get("kind") == "river-rise"}
    assert rise_dates == {"rise-1m", "rise-2m", "rise-3m"}
    assert not [row for row in data["flood"]["rows"] if row["date"] in rise_dates]
    sys.path.insert(0, str(ROOT))
    from ivan.engine.elevation import file_problems
    elevation = json.loads((FOLDER / "elevation.json").read_text(encoding="utf-8"))
    assert file_problems(elevation, set(data["piece"])) == []


@built
def test_x7_one_measured_report_with_galileo_satellites_on_a_section_of_the_network(data):
    assert len(data["records"]) == 1
    report = data["records"][0]
    assert report["kind"] == "measured" and report["galileo_satellites"] == 5
    assert "Galileo" in report["satellite_systems"] and report["position_error_m"] == 3.6
    assert report["status"] == "open" and report["holds_on"] == ["what-if"]
    assert report["interference"] is None, "the phone showed nothing about interference: unknown, not 'none'"
    # The numbers are those of the measurement file, the fix with the smallest error.
    measured = json.loads((RECIPE.parent / "gabrovo-measurement.json").read_text(encoding="utf-8"))
    best = min(measured["fixes"], key=lambda f: f["error_horizontal_m"])
    assert (report["lat"], report["lon"], report["position_error_m"], report["galileo_satellites"]) == \
        (best["lat"], best["lon"], best["error_horizontal_m"], best["galileo_used"])
    assert report["time"].endswith(best["time"])
    # Its section is the bridge for people on foot: in the network, and joined to no road.
    bridge = data["piece"][report["section"]]
    assert report["section"] == FOOTBRIDGE and bridge["road_type"] == "pedestrian" and bridge["bridge"] is True
    others = [p for p in data["network"]["pieces"] if p["id"] != FOOTBRIDGE]
    ends = {bridge["from"], bridge["to"]}
    assert not [p["id"] for p in others if p["from"] in ends or p["to"] in ends], "no car is routed over it"
    assert not [p["name"] for p in data["places"] if p["junction"] in ends], "no place is tied to it"
    assert FOOTBRIDGE in data["map"]["sections"], "the map can draw the section of the report"
    assert any("SECTION ON FOOT" in note and "question Q5" in note for note in data["scenario"]["notes"])


@built
def test_each_of_six_options_closes_the_bridge_pieces_of_one_street_and_nothing_else(data):
    options = {o["id"]: o for o in data["options"]}
    assert list(options)[0] == "every-bridge-open" and options["every-bridge-open"]["steps"][0]["set"] == {}
    streets = {"closed-otets-paisiy": "Отец Паисий", "closed-dr-nikola-vasiliadi": "Д-р Никола Василиади",
               "closed-yuriy-venelin": "Юрий Венелин", "closed-skobelevska": "Скобелевска",
               "closed-aprilovska": "Априловска", "closed-sazaklyatie": "Съзаклятие",
               # Added by Ivan's side on 28 Nov 2026: the bridge of road I-5 on the route of the priced corridor.
               "closed-hemus": "бул. Хемус"}
    assert set(options) == set(streets) | {"every-bridge-open"}
    closed_anywhere = []
    for option_id, street in streets.items():
        steps = options[option_id]["steps"]
        assert len(steps) == 1 and steps[0]["days"] == 1 and "not a statement of how long" in steps[0]["source"]
        chosen = steps[0]["set"]
        assert chosen and set(chosen.values()) == {"closed"}
        for section in chosen:
            piece = data["piece"][section]
            assert piece["bridge"] is True and piece["name"] == street, (option_id, section)
        closed_anywhere += list(chosen)
    assert len(closed_anywhere) == len(set(closed_anywhere)) == 8, "eight bridge pieces: one street has two"
    assert FOOTBRIDGE not in closed_anywhere, "the bridge of the report is not part of the what-if"
    assert set(closed_anywhere) <= set(data["map"]["sections"])


@built
def test_no_made_up_number_and_the_region_recomputes(data):
    assert not [p["name"] for p in data["places"] if p["label"] == "Assumed"]
    assert {p["label"] for p in data["places"]} == {"Observed", "Modelled"}
    assert len(data["traffic"]) == 1
    corridor = data["traffic"][0]
    names = {p["id"]: p["name"] for p in data["places"]}
    assert (names[corridor["from"]], names[corridor["to"]]) == ("Gabrovo", "Shipka")
    assert (corridor["kind"], corridor["label"], corridor["ends_label"]) == ("transport_study", "Modelled", "Observed")
    # Corrected by Ivan's side on 28 Nov 2026 (decision 032): the pass links of table 5.1, not the approach from the north.
    assert corridor["vehicles_per_day"] == {"value": 4379, "low": 4379, "high": 4723} and corridor["year"] == 2008
    region = data["scenario"]["region"]
    by_hand = region["gross_value_added_million_eur"] * 1e6 / (region["population_thousand"] * 1e3) / 365
    assert (region["code"], region["output_per_person_per_day_eur"]) == ("BG322", round(by_hand, 2)) == ("BG322", 29.84)
    grid = [s for s in data["sources"] if "GHS_POP" in s["address"]]
    assert len(grid) == 1 and len(grid[0]["checksum"]) == 64


@built
@pytest.mark.skipif(not (ROOT / "ivan" / "engine" / "run.py").exists(), reason="the engine is not in this checkout")
def test_the_engine_reads_the_folder_and_accepts_the_measured_report():
    sys.path.insert(0, str(ROOT))
    from ivan.engine.run import _Run, read_folder
    settings = json.loads((ROOT / "contracts" / "worked-example.settings.json").read_text(encoding="utf-8"))
    engine = _Run(read_folder(FOLDER), settings)      # the settings are toy values: only the reading is tested
    report = engine.field_reports[0]
    assert (report["kind"], report["galileo_satellites"], report["verdict"]) == ("measured", 5, "accepted")
    assert engine.statuses_of("what-if")[FOOTBRIDGE] == "confirmed_open"


@built
def test_the_date_lists_the_report_that_holds_on_it(data):
    """The page reads the list of the date: a report that names the date must be on it."""
    date = data["scenario"]["dates"][0]
    assert date["records_that_hold"] == ["galileo-report-kadraviyat-most"]
    assert date["closed_but_not_placed"] == []


# The page's buttons and groups of dates (design plan of 29 Nov 2026): the page draws them as the folder
# writes them, so the folder must give every date a short name and a group the scenario lists.
SHORT_AND_GROUP = {
    "what-if": ("All open", "baseline"),
    "flood-10-year": ("10-year", "flood-map"), "flood-100-year": ("100-year", "flood-map"),
    "flood-500-year": ("500-year", "flood-map"),
    "rise-1m": ("+1 m", "river-rise"), "rise-2m": ("+2 m", "river-rise"), "rise-3m": ("+3 m", "river-rise"),
}
LABELS = ("Observed", "Derived", "Modelled", "Declared", "Assumed")


@built
def test_every_date_has_a_short_name_and_a_group_the_scenario_lists(data):
    scenario = data["scenario"]
    groups = scenario["date_groups"]
    assert [g["id"] for g in groups] == ["baseline", "flood-map", "river-rise"]
    assert all(isinstance(g["name"], str) and g["name"].strip() for g in groups)
    assert [g.get("tag") for g in groups] == [None, None, "Illustration, not validated"]
    for date in scenario["dates"]:
        assert date["group"] in [g["id"] for g in groups], date["id"]
        assert isinstance(date["short"], str) and 0 < len(date["short"]) <= 10, date["id"]
    assert {d["id"]: (d["short"], d["group"]) for d in scenario["dates"]} == SHORT_AND_GROUP


@built
def test_every_what_if_says_its_kind_and_its_premise_in_one_short_sentence(data):
    flood_dates = {row["date"] for row in data["flood"]["rows"]}
    for date in data["scenario"]["dates"]:
        if date["group"] == "baseline":
            assert "what_if" not in date, "the baseline is no what-if of a flood or a rise"
            continue
        block = date["what_if"]
        premise = block["premise"]
        # In sight under the lead number: one sentence, at most 110 characters, saying what it is not.
        assert isinstance(premise, str) and len(premise) <= 110, (date["id"], len(premise))
        assert premise.startswith("Not a forecast") and premise.endswith(".") and premise.count(". ") == 0
        assert block["label"] in LABELS and isinstance(block["source"], str) and block["source"].strip()
        assert block["kind"] == date["group"]
        if block["kind"] == "flood-map":
            assert date["id"] in flood_dates
            assert block["return_period_years"] == int(date["id"].split("-")[1])
            assert f"{block['return_period_years']}-year" in premise and "not a flood that happened" in premise
            assert block["label"] == "Modelled" and "river_rise_m" not in block
            # The source names the published map as sources.json names it.
            hazard = [s for s in data["sources"] if "flood_hazard" in s["address"]]
            assert len(hazard) == 1
            assert "River flood hazard maps for Europe and the Mediterranean Basin region, version 3.1.1" in hazard[0]["what"]
            assert "River flood hazard maps for Europe and the Mediterranean Basin region, version 3.1.1" in block["source"]
        else:
            assert block["kind"] == "river-rise" and date["id"] not in flood_dates
            assert f"{block['river_rise_m']:g} m above" in premise and "illustration" in premise


@built
def test_a_flood_date_draws_the_river_channel_beside_the_water(data):
    water = data["map"]["water"]
    flood_dates = {row["date"] for row in data["flood"]["rows"]}
    for date_id, block in water.items():
        if date_id not in flood_dates:
            assert list(block) == ["deep", "shallow"], date_id
            continue
        assert list(block) == ["deep", "shallow", "channel"], date_id
        assert block["channel"], "the published map has river channel cells in the frame"
        for ring in block["channel"]:
            assert len(ring) >= 4 and ring[0] == ring[-1]
            assert all(round(lon, 5) == lon and round(lat, 5) == lat for lon, lat in ring)
    assert "permanent-water layer" in data["map"]["source"] and "channel" in data["map"]["source"]


@built
def test_every_source_has_a_short_credit_that_adds_no_licence_to_verify(data):
    for source in data["sources"]:
        credit = source["credit"]
        assert isinstance(credit, str) and credit.strip() and len(credit) <= 100, source["what"]
        if "to verify" in str(source["licence"]):
            # The licence or the attribution is not settled: the credit names the source and no more.
            assert not any(word in credit for word in ("©", "(c)", "CC BY", "ODbL", "licen", "rights")), credit
