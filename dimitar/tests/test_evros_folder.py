"""Steps 3, 4 and 6 of the plan of slice D1: the Evros 2026 scenario folder as it was built.

These tests read dimitar/scenarios/evros-2026/ and its recipe. They need no
internet and no raw download: everything they compare is in the folder. Where
the folder is absent (it was not built on this machine), each test is skipped
and says so.

What they prove:
- requirement D3: our flooded kilometres of 19 Feb against the figures that
  the Copernicus emergency service prints on its own map;
- requirement D6: the people of our places against the service's estimate;
- requirement D7: both traffic counts stand on road 51, the Soufli count on
  the bypass, and counts of different months are not marked for one fit;
- requirement D8: no zero stands for "unknown";
- deep water by the package's depth classes is not handed over as shallow,
  and the disagreement of the two depth sources is written into the folder;
- parallel pieces are said in the notes; no untagged road type is faster
  than the type it is like;
- the folder has the agreed form (the check of step 1).

Run from the repository folder:  python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider
(add -s to see the printed comparisons)
"""

import json
import sys
from pathlib import Path

import pytest
import shapely

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))

from check_folder import check  # noqa: E402

FOLDER = ROOT / "dimitar" / "scenarios" / "evros-2026"
RECIPE = ROOT / "dimitar" / "data" / "recipes" / "evros-2026.json"
FILES = ["scenario.json", "network.json", "places.json", "flood.json", "options.json", "records.json",
         "counts.json", "map.json"]

pytestmark = pytest.mark.skipif(not (FOLDER / "scenario.json").exists(),
                                reason="dimitar/scenarios/evros-2026 is not built on this machine")


@pytest.fixture(scope="module")
def data():
    out = {name.split(".")[0]: json.loads((FOLDER / name).read_text(encoding="utf-8")) for name in FILES}
    out["recipe"] = json.loads(RECIPE.read_text(encoding="utf-8"))
    out["agreement"] = json.loads(RECIPE.with_name("evros-2026.agreement.json").read_text(encoding="utf-8"))
    out["piece"] = {p["id"]: p for p in out["network"]["pieces"]}
    return out


def test_the_evros_folder_passes_the_check():
    problems = check(FOLDER)
    for level, message in problems:
        print(f"{level}: {message}")
    assert [m for level, m in problems if level == "ERROR"] == []


def test_flooded_km_against_the_service_figures(data):
    spec = data["recipe"]["checks"]["flooded_km"]
    rows = [r for r in data["flood"]["rows"] if r["date"] == spec["date"]]
    assert rows, "no flood rows for the date of the comparison"
    for group in spec["groups"]:
        ours = sum(r["under_water_m"] for r in rows
                   if data["piece"][r["section"]]["road_type"] in group["road_types"]) / 1000
        difference = ours - group["service_km"]
        print(f"{spec['date']} {group['name']}: ours {ours:.2f} km, the service {group['service_km']} km, "
              f"difference {difference:+.2f} km")
        assert abs(difference) <= spec["tolerance_km"], group["name"]
    # The same comparison is handed over inside the folder, for the person who reads it.
    written = [c for c in data["scenario"]["checks"] if "ours_km" in c]
    assert len(written) == len(spec["groups"]) and all(c["within_tolerance"] for c in written)


def test_people_against_the_service_estimate(data):
    spec = data["recipe"]["checks"]["people_in_mapped_area"]
    mapped = shapely.union_all([shapely.Polygon(ring) for ring in data["map"]["mapped_area"]])
    inside = [p for p in data["places"] if mapped.contains(shapely.Point(data["map"]["places"][p["id"]]))]
    known = [p for p in inside if p["people"] is not None]
    ours = sum(p["people"] for p in known)
    difference = ours - spec["service_estimate"]
    print(f"People inside the mapped area: ours {ours} in {len(known)} places with a number "
          f"({len(inside) - len(known)} places have none), the service about {spec['service_estimate']}, "
          f"difference {difference:+d} ({difference / spec['service_estimate']:+.1%})")
    # Our figure counts only the places with a population tag, so it is a lower bound of the people there.
    assert abs(difference) <= spec["tolerance_share"] * spec["service_estimate"]
    written = next(c for c in data["scenario"]["checks"] if "service_estimate" in c)
    assert (written["ours"], written["places_counted"]) == (ours, len(known))
    assert written["places_without_a_number"] == len(inside) - len(known)


def test_no_number_of_people_is_made_up(data):
    """Task T2c, decision 024: a number of people is a population tag or the population grid, never a default."""
    assert not [p["name"] for p in data["places"] if p["label"] == "Assumed"]
    tagged = [p for p in data["places"] if p["label"] == "Observed"]
    gridded = [p for p in data["places"] if p["label"] == "Modelled"]
    assert len(tagged) + len(gridded) == len(data["places"]) and tagged and gridded
    assert all(p["source"] == "OpenStreetMap population tag" and p["people"] > 0 for p in tagged)
    for p in gridded:
        assert p["people"] > 0 and "GHS-POP R2023A" in p["source"] and "No population tag" in p["source"]
        assert "nearer to this place than to any other" in p["source"], "the rule that shares the grid is said"
    # The summary of the build: what the grid holds for the area, next to the tags.
    written = next(c for c in data["scenario"]["checks"] if "grid_people_in_study_area" in c)
    assert written["places_filled_from_the_grid"] == len(gridded)
    assert written["people_filled_from_the_grid"] == sum(p["people"] for p in gridded)
    assert written["their_people_by_tag"] == sum(p["people"] for p in tagged)
    assert written["places_still_without_a_number"] == sum(p["people"] is None for p in data["places"])
    print(f"The population grid holds {written['grid_people_in_study_area']} people in the study area; "
          f"{len(gridded)} places take {written['people_filled_from_the_grid']} of them; the {len(tagged)} "
          f"tagged places have {written['their_people_by_tag']} by tag and {written['their_people_by_grid']} "
          f"by the grid")


def test_both_counts_stand_on_road_51(data):
    counts = data["counts"]
    assert len(counts) == 2
    by_station = {c["station"]: c for c in counts}
    for spec in data["recipe"]["counts"]:
        count = by_station[spec["station"]]
        piece = data["piece"][count["section"]]
        assert spec["road"] in (piece["ref"] or "").split(";"), f"station {spec['station']} is not on {spec['road']}"
        if "road_types" in spec:
            assert piece["road_type"] in spec["road_types"], f"station {spec['station']} is on a {piece['road_type']}"
            assert piece["length_m"] >= spec["min_length_m"]
        assert count["vehicles_per_day"] == spec["vehicles_per_day"] and count["use"] == spec["use"]
        assert count["label"] == "Observed" and count["source"] and count["use_note"]
        assert (count["year"], count["month"]) == (spec["year"], spec["month"])
        assert "to verify" in count["place_label"] and count["place_label"].startswith("Derived")
    assert by_station["32"]["vehicles_per_day"] == 2137 and by_station["33"]["vehicles_per_day"] == 4954
    assert "no February figure" in by_station["33"]["source"]


def test_the_counts_are_not_fitted_to_a_ratio_of_two_different_months(data):
    # Decision 018, points 7 and 11: the ratio of the two stations comes from months that both report.
    # Until those figures are read, only one count may be marked for fitting (requirement C4: the trip rate only).
    by_station = {c["station"]: c for c in data["counts"]}
    fitted = [c for c in data["counts"] if c["use"] == "fit"]
    assert len({(c["year"], c["month"]) for c in fitted}) <= 1, "counts of different months are marked 'fit' together"
    assert [c["station"] for c in fitted] == ["32"] and (fitted[0]["year"], fitted[0]["month"]) == (2016, "February")
    assert by_station["33"]["use"] == "check_range"
    assert by_station["33"]["range_vehicles_per_day"] == [4954, 5889]


def test_the_soufli_count_stands_on_the_bypass_not_on_a_town_street(data):
    count = next(c for c in data["counts"] if c["station"] == "32")
    piece = data["piece"][count["section"]]
    assert "bypass" in count["where"]
    assert piece["road_type"] == "trunk" and piece["length_m"] >= 100, "the road through the town is type secondary"
    assert "trunk" in count["placed"]


def test_one_piece_is_one_section_and_a_bridge_is_its_own_piece(data):
    pieces = data["network"]["pieces"]
    assert all(p["section"] == p["id"] for p in pieces)
    bridges = [p for p in pieces if p["bridge"]]
    assert bridges, "no bridge at all: were roads cut at the ends of bridges?"
    assert max(p["length_m"] for p in bridges) < 1000
    assert all(p["speed_label"] in ("Observed", "Assumed") for p in pieces)


def test_flood_rows_are_measurements_not_decisions(data):
    dates = {d["id"] for d in data["scenario"]["dates"]}
    assert dates == {"2026-02-19", "2026-02-24", "2026-02-26", "2026-02-27"}
    for r in data["flood"]["rows"]:
        assert set(r) == {"date", "section", "under_water_m", "observed_water_m", "deep_m", "depth_known_m",
                          "evidence", "bridge_over_water"}, "no status and no cost in the data"
        assert r["under_water_m"] >= 0.1, "only pieces that touch water get a row"
        assert r["observed_water_m"] is None or 0 <= r["observed_water_m"] <= r["under_water_m"]
        assert r["deep_m"] is None or 0 <= r["deep_m"] <= r["depth_known_m"] <= r["under_water_m"]
        assert (r["deep_m"] is None) == (r["depth_known_m"] == 0), "no depth value means unknown, not zero deep metres"
        assert r["evidence"] == ("observed" if (r["observed_water_m"] or 0) >= 20 else "modelled")
        assert r["bridge_over_water"] == data["piece"][r["section"]]["bridge"]
    for date in dates:
        assert any(r["date"] == date for r in data["flood"]["rows"]), f"no rows for {date}"
    assert set(data["flood"]["fields"]) >= {"observed_water_m", "depth_known_m", "deep_m"}, "each field is explained"


def test_deep_water_by_the_depth_classes_is_not_handed_over_as_shallow(data):
    # The package gives the depth twice: a picture and areas of classes. On 24 and 27 Feb they disagree.
    # A metre is deep when either says so, and the disagreement is written into the folder.
    checks = {c["what"].split(":")[0].replace("Depth sources on ", ""): c
              for c in data["scenario"]["checks"] if "sources_disagree_km" in c}
    assert set(checks) == {d["id"] for d in data["scenario"]["dates"]}
    for date, c in checks.items():
        rows = [r for r in data["flood"]["rows"] if r["date"] == date]
        assert c["deep_km"] == pytest.approx(sum(r["deep_m"] or 0 for r in rows) / 1000, abs=0.006)
        assert c["deep_km"] >= max(c["deep_by_picture_km"], c["deep_by_class_km"]) - 0.006
        assert c["label"] == "Modelled" and "to verify" in c["source"]
        print(f"{date}: deep {c['deep_km']} km (picture {c['deep_by_picture_km']}, classes {c['deep_by_class_km']}), "
              f"the sources disagree on {c['sources_disagree_km']} km")
    assert checks["2026-02-19"]["sources_disagree_km"] == 0 and checks["2026-02-24"]["sources_disagree_km"] > 0
    # The main road south of Didymoteicho on 24 Feb: 619.9 m under water, most of it in a class of 0.50 m or more.
    row = next(r for r in data["flood"]["rows"]
               if r["date"] == "2026-02-24" and r["section"] == "1306678093-1306678259-0")
    assert row["deep_m"] >= 20, "the depth picture alone gave 0.0 deep metres here"
    assert any("TO VERIFY, depth" in note for note in data["scenario"]["notes"])


def test_no_zero_stands_for_unknown(data):
    assert all(p["people"] is None or p["people"] > 0 for p in data["places"])
    assert all(p["label"] in ("Observed", "Modelled") and p["source"] for p in data["places"])
    assert all(p["length_m"] > 0 and p["speed_kmh"] > 0 for p in data["network"]["pieces"])
    assert all(c["vehicles_per_day"] > 0 and c["by_class"] is None for c in data["counts"])
    # The options are compared per day of a date: each step is costed for one day, and its text says that
    # this is the unit of the comparison, not how long the water stays.
    for step in (step for o in data["options"] for step in o["steps"]):
        assert step["days"] == 1 and "one day of the date" in step["source"] and "not a statement" in step["source"]


def test_the_three_options_name_their_pieces(data):
    options = {o["id"]: o for o in data["options"]}
    assert list(options) == ["wait", "keep-bypass", "reopen-main-road"]
    wet = {r["section"] for r in data["flood"]["rows"]}
    assert options["wait"]["steps"][0]["set"] == {}
    for option_id, field, wanted in [("keep-bypass", "name", "Αγίας Παρασκευής"), ("reopen-main-road", "ref", "ΕΟ51")]:
        chosen = options[option_id]["steps"][0]["set"]
        assert chosen and set(chosen.values()) == {"open"}
        assert set(chosen) <= wet, "an option names only pieces that touch water on some date"
        assert all(wanted in (data["piece"][s][field] or "").split(";") for s in chosen)
        every = {s for s in wet if wanted in (data["piece"][s][field] or "").split(";")}
        assert set(chosen) == every, "every flooded piece of the road is named"
    assert any(data["piece"][s]["bridge"] for s in options["reopen-main-road"]["steps"][0]["set"]), \
        "the bridges of the main road are included"
    assert all(step["label"] == "Assumed" and step["source"] for o in data["options"] for step in o["steps"])


def test_the_bypass_street_is_dry_in_seen_water_on_24_feb(data):
    rows = [r for r in data["flood"]["rows"]
            if r["date"] == "2026-02-24" and data["piece"][r["section"]]["name"] == "Αγίας Παρασκευής"]
    print("Bypass street on 24 Feb:", [(r["section"], r["under_water_m"], r["observed_water_m"]) for r in rows])
    assert all(r["observed_water_m"] == 0 for r in rows), "the satellite saw water on the bypass street on 24 Feb"


def test_the_map_file_draws_main_roads_and_every_flooded_piece(data):
    drawn = data["map"]["sections"]
    wet = {r["section"] for r in data["flood"]["rows"]}
    main = {p["id"] for p in data["network"]["pieces"] if p["road_type"] in data["recipe"]["map"]["road_types"]}
    assert set(drawn) == wet | main
    assert all(len(line) >= 2 for line in drawn.values())
    assert set(data["map"]["water"]) == {d["id"] for d in data["scenario"]["dates"]}
    for areas in data["map"]["water"].values():
        assert set(areas) == {"deep", "shallow"} and areas["shallow"]
        assert all(ring[0] == ring[-1] and len(ring) >= 4 for kind in areas.values() for ring in kind)
    assert set(data["map"]["places"]) == {p["id"] for p in data["places"]}


def test_the_folder_is_small_and_holds_no_raw_download(data):
    for path in FOLDER.iterdir():
        assert path.suffix == ".json", f"{path.name} does not belong in a scenario folder"
        assert path.stat().st_size < 5 * 1024 * 1024, f"{path.name} is over 5 MB"


def test_the_scenario_file_says_what_it_is(data):
    sc = data["scenario"]
    assert (sc["id"], sc["name"], sc["kind"], sc["banner"], sc["country"], sc["contract_version"]) == \
        ("evros-2026", "Evros 2026", "real", "Real event", "GR", 4)
    assert any("contract_version is 4" in note for note in sc["notes"]), "the added fields are said in the notes"
    for date, satellite in zip(sc["dates"], ["Sentinel-1", "Sentinel-1", "TerraSAR-X", "ICEYE"]):
        assert satellite in date["label"]
    # The main town is the one that the recipe names; here it is also the place with the most people.
    place = {p["id"]: p for p in data["places"]}
    assert place[sc["main_town"]]["name"] == data["recipe"]["scenario"]["main_town"] == "Orestiada"
    assert place[sc["main_town"]]["people"] == max(p["people"] for p in data["places"] if p["people"] is not None)
    assert any("named in the recipe" in note for note in sc["notes"])
    assert data["records"] == []


def test_parallel_pieces_are_said_in_the_notes(data):
    # Two junctions can be joined by two roads. An engine that keys its graph by the two junctions loses one.
    pieces = data["network"]["pieces"]
    loops = sum(1 for p in pieces if p["from"] == p["to"])
    seen, shared = {}, set()
    for p in pieces:
        if p["from"] != p["to"]:
            key = frozenset((p["from"], p["to"]))
            if key in seen:
                shared.add(key)
            seen[key] = p["id"]
    note = next(n for n in data["scenario"]["notes"] if "never by its two junctions" in n)
    assert f"{len(shared)} pairs of junctions" in note and f"{loops} pieces start and end" in note


def test_no_untagged_road_type_is_faster_than_the_type_it_is_like(data):
    # A type with no tagged speed in the area takes the assumed speed of the similar type named in the recipe.
    like = data["recipe"]["roads"]["speed_like"]
    assumed = {}
    for p in data["network"]["pieces"]:
        if p["speed_label"] == "Assumed":
            assumed.setdefault(p["road_type"], set()).add(p["speed_kmh"])
    tagged = {p["road_type"] for p in data["network"]["pieces"] if p["speed_label"] == "Observed"}
    assert all(len(values) == 1 for values in assumed.values()), "one assumed speed for each road type"
    for kind, similar in like.items():
        if kind in assumed and kind not in tagged and similar in assumed:
            assert assumed[kind] == assumed[similar], f"{kind} does not have the speed of {similar}"
    assert assumed["living_street"] == assumed["residential"]


# ---------------------------------------------------------------- the form of specification version 5 and later

def read_file(name):
    return json.loads((FOLDER / name).read_text(encoding="utf-8"))


def test_traffic_has_the_counted_corridor_and_one_upper_limit(data):
    """Task T2d, requirement D7 and C4, decision 024: a count on its own stretch, and one stretch priced
    "at most" from the count of its neighbour."""
    rows = read_file("traffic.json")
    traffic = {row["id"]: row for row in rows}
    name = {p["id"]: p["name"] for p in data["places"]}
    assert list(traffic) == ["road-51-didymoteicho-thourio", "road-51-soufli-didymoteicho"]
    # The stretch that was not counted: Ivan's row of 28 Nov 2026. The engine reads kind == "upper_limit".
    limit = traffic["road-51-soufli-didymoteicho"]
    assert {name[limit["from"]], name[limit["to"]]} == {"Soufli", "Didymoteicho"}
    assert limit["kind"] == "upper_limit" and "Station 33" in limit["upper_limit"] and "at most" in limit["upper_limit"]
    assert limit["vehicles_per_day"] == {"value": 4954, "low": 4954, "high": 5889}, "station 33's count, as a ceiling"
    assert limit["station"] is None and limit["counted_at"] is None, "no counting station stands on this stretch"
    assert (limit["ends_label"], limit["label"]) == ("Derived", "Derived"), "the weaker of the count and the ends"
    assert all("Assumed" not in (row["label"], row["ends_label"]) for row in rows)
    # Station 33 is "between Didymoteicho and Thourio" in the operator's own wording.
    north = traffic["road-51-didymoteicho-thourio"]
    assert north["station"] == "33" and north["upper_limit"] is None
    assert {name[north["from"]], name[north["to"]]} == {"Didymoteicho", "Thourio"}
    assert north["vehicles_per_day"] == {"value": 4954, "low": 4954, "high": 5889}
    assert (north["year"], north["month"]) == (2015, "December")
    assert (north["ends_label"], north["label"]) == ("Observed", "Observed")
    assert north["road"] == "51" and north["kind"] == "count" and north["provider"] and north["source"]
    # Station 32 names only the Soufli bypass: no corridor, and the recipe says why.
    left_out = data["agreement"]["not_included"]
    assert any("station 32" in entry["what"] and "decision 024" in entry["why"] for entry in left_out)
    # The corridor says on which road piece its counting station was placed: the piece of counts.json.
    placed = {c["station"]: c["section"] for c in data["counts"]}
    assert north["counted_at"]["section"] == placed["33"]


def test_every_raw_file_in_our_hands_has_a_checksum():
    """Requirement V1: provider, address, licence, date of download and a checksum."""
    sources = read_file("sources.json")
    assert all(s["provider"] and s["address"] and s["licence"] for s in sources)
    packages = [s for s in sources if "EMSR868" in s["address"]]
    assert len(packages) == 4, "one flood map package per date"
    grid = [s for s in sources if "GHS_POP" in s["address"]]
    assert len(grid) == 1 and len(grid[0]["checksum"]) == 64 and "source is acknowledged" in grid[0]["licence"]
    for s in packages:
        assert len(s["checksum"]) == 64 and s["checksum_kind"] == "SHA-256" and s["downloaded"] == "2026-11-28"
    without = [s for s in sources if s["checksum"] is None]
    assert [s["provider"] for s in without] == ["Egnatia Odos SA, observatory"]
    assert "not in our hands" in without[0]["note"]


def test_the_region_is_recomputed_from_its_two_figures(data):
    """Requirement D10: gross value added / population / 365 days."""
    region = read_file("scenario.json")["region"]
    assert (region["code"], region["year"], region["label"]) == ("EL511", 2023, "Derived")
    by_hand = region["gross_value_added_million_eur"] * 1e6 / (region["population_thousand"] * 1e3) / 365
    assert region["output_per_person_per_day_eur"] == round(by_hand, 2) == 34.53


@pytest.mark.skipif(not (ROOT / "ivan" / "engine" / "run.py").exists(), reason="the engine is not in this checkout")
def test_the_engine_finds_every_id_it_needs_in_the_folder():
    """The engine's own reading step: it refuses a folder whose files do not name each other's ids."""
    sys.path.insert(0, str(ROOT))
    from ivan.engine.run import read_folder
    folder = read_folder(FOLDER)
    # 10: the nine raw inputs of the build and the Global Flood Monitoring row, which is evidence only.
    assert len(folder["traffic"]) == 2 and len(folder["sources"]) == 10
