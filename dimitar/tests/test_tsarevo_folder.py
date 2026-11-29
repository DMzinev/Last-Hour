"""The Tsarevo 2023 scenario folder as it was built: a scenario from written closure records.

These tests read dimitar/scenarios/tsarevo-2023/ and two files next to the
build: the recipe (tsarevo-2023.json) and the file of closure records
(tsarevo-2023.closure-records.json). They need no internet and no raw
download. Where the folder is absent (it was not built on this machine), each
test is skipped and says so.

The rule they guard: NOTHING IS ASSUMED ABOUT THE EVENT. A number of days, a
date, a status or a place is in the folder only if the file of closure
records holds it; where that file has an empty value, the folder has one too.

What they prove:
- requirement D4: at least three closures with a source are in the folder;
- no number of days, and no "N days" in any text, that the records file does not hold;
- every word of a record (its events, its hours, a plan that did not happen)
  is the file's, and an entry has no key of its own invention;
- no date, hour or number of the event is typed into the recipe or the
  folder that the records file or the facts file does not hold;
- every record stands on a bridge piece, at most 60 m from its stated point,
  and the nearest other bridge of any road is named;
- records.json holds only records that hold on every date (a reader of the
  agreed form lays every record on every date); the others are kept beside
  it in scenario.json;
- the state of each date says which places lose their route;
- the three options are the three of the records file; the announced metal
  bridge has no number of days and says "compute": false;
- there are no flood rows and no traffic counts, and the folder says so;
- every source names a fact id or a dataset;
- the folder has the agreed form (the check of step 1).

Run from the repository folder:  python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider
"""

import heapq
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest
from pyproj import Transformer
from shapely.geometry import LineString, Point

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))

from check_folder import check  # noqa: E402

FOLDER = ROOT / "dimitar" / "scenarios" / "tsarevo-2023"
RECIPE = ROOT / "dimitar" / "data" / "recipes" / "tsarevo-2023.json"
RECORDS_FILE = ROOT / "dimitar" / "data" / "recipes" / "tsarevo-2023.closure-records.json"
FACTS_FILE = ROOT / "dimitar" / "data" / "recipes" / "tsarevo-2023.facts.json"
MONTHS = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10,
          "Nov": 11, "Dec": 12}
# What the build adds to a record of the file; every other key of an entry is a key of the file.
ADDED_TO_A_RECORD = {"section", "lat", "lon", "source", "time", "holds_on", "position_error_m", "interference",
                     "satellite_systems", "galileo_satellites", "placed_how", "placed_m_from_point", "place_label"}
FILES =["scenario.json", "network.json", "places.json", "flood.json", "options.json", "records.json",
         "counts.json", "map.json", "traffic.json", "sources.json"]
# Keys of the agreed form that speak of a day without being a number of days of a closure.
AGREED_DAY_KEYS = {"days", "output_per_person_per_day_eur", "days_per_year", "vehicles_per_day"}
DATASETS = ["OpenStreetMap", "tsarevo-2023.closure-records.json", "tsarevo-2023.facts.json", "Eurostat",
            "docs/spec/2026-11-28-final-idea.md"]
LABELS = {"Observed", "Derived", "Modelled", "Fitted", "Assumed"}
NEAR_M = 60          # a record may stand at most so far from its stated point (the task's rule)

pytestmark = pytest.mark.skipif(not (FOLDER / "scenario.json").exists(),
                                reason="dimitar/scenarios/tsarevo-2023 is not built on this machine")


@pytest.fixture(scope="module")
def data():
    out = {name.split(".")[0]: json.loads((FOLDER / name).read_text(encoding="utf-8")) for name in FILES}
    out["recipe"] = json.loads(RECIPE.read_text(encoding="utf-8"))
    out["listed"] = json.loads(RECORDS_FILE.read_text(encoding="utf-8"))
    out["listed_text"] = RECORDS_FILE.read_text(encoding="utf-8")
    out["facts_text"] = FACTS_FILE.read_text(encoding="utf-8")
    out["fact_ids"] = {f["id"] for f in json.loads(out["facts_text"])["facts"]}
    out["piece"] = {p["id"]: p for p in out["network"]["pieces"]}
    out["in_file"] = {r["id"]: r for r in out["listed"]["records"]}
    # Every placed record: those of records.json (they hold on every date) and those kept beside it.
    out["placed"] = out["records"] + out["scenario"]["records_on_some_dates"]
    out["to_metres"] = Transformer.from_crs("EPSG:4326", out["recipe"]["metric_crs"], always_xy=True)
    return out


def walk(value, key=None, parent=None):
    """Every value of a nested structure with its key and the dict it stands in."""
    yield key, value, parent
    if isinstance(value, dict):
        for k, v in value.items():
            yield from walk(v, k, value)
    elif isinstance(value, list):
        for v in value:
            yield from walk(v, key, parent)


def numbers_of_days(value):
    """Every number that stands under a key named "days", directly or inside its block."""
    found = []
    for key, v, _ in walk(value):
        if key == "days" and isinstance(v, (int, float)) and not isinstance(v, bool):
            found.append(v)
        elif key == "days" and isinstance(v, dict):
            found.extend(x for x in v.values() if isinstance(x, (int, float)) and not isinstance(x, bool))
    return found


def metres_between(data, lat, lon, section):
    """The distance in metres between a point and the line of a section as map.json draws it."""
    to_metres = data["to_metres"]
    line = LineString([to_metres.transform(x, y) for x, y in data["map"]["sections"][section]])
    return line.distance(Point(to_metres.transform(lon, lat)))


def test_the_tsarevo_folder_passes_the_check():
    problems = check(FOLDER)
    for level, message in problems:
        print(f"{level}: {message}")
    assert [m for level, m in problems if level == "ERROR"] == []


def test_the_scenario_file_says_what_it_is(data):
    sc = data["scenario"]
    assert (sc["id"], sc["name"], sc["kind"], sc["banner"], sc["country"]) == \
        ("tsarevo-2023", "Tsarevo 2023", "real", "Real event", "BG")
    town = next(p for p in data["places"] if p["id"] == sc["main_town"])
    assert town["name"] == "Tsarevo"
    assert sc["contract_version"] == 4, "fields were added to the agreed form: the version must say so"
    assert any("contract_version is 4" in n and "holds_on" in n for n in sc["notes"])


def test_the_named_places_are_in_the_area(data):
    names = {p["name"] for p in data["places"]}
    expected = data["recipe"]["checks"]["places_expected"]
    assert len(expected) == 13 and [n for n in expected if n not in names] == []
    written = next(c for c in data["scenario"]["checks"] if "missing" in c)
    assert written["missing"] == [], "a missing place is reported in the folder, never invented"


def test_no_number_of_days_is_in_the_folder_that_the_records_file_does_not_hold(data):
    held = set(numbers_of_days(data["listed"]))
    assert held, "the records file holds numbers of days"
    # 1. Every number under a key "days", in every file of the folder.
    for name in FILES:
        for number in numbers_of_days(data[name.split(".")[0]]):
            assert number in held, f"{name}: {number} days is not in the records file"
    # 2. The days of each record are the block of the file, the empty values included.
    for entry in data["placed"]:
        assert entry["days"] == data["in_file"][entry["id"]]["days"], entry["id"]
    # 2b. No number of days hides under another name: a key that speaks of days is the key "days".
    for name in FILES:
        for key, _, _ in walk(data[name.split(".")[0]]):
            if name not in ("network.json", "map.json", "places.json") and isinstance(key, str):
                assert "day" not in key.lower() or key in AGREED_DAY_KEYS, f"{name}: the key '{key}' is not in the agreed form"
    # 3. Every "N days" written in any text of the folder is a number of the file or its own words.
    for name in FILES:
        text = (FOLDER / name).read_text(encoding="utf-8")
        for match in re.finditer(r"\b(\d+)\s+days?\b", text):
            assert int(match.group(1)) in held or match.group(0) in data["listed_text"], \
                f"{name}: '{match.group(0)}' is not in the records file"
    # 4. No date of an event in the folder that the file does not hold for that record.
    for entry in data["placed"]:
        stated = [e["date"] for e in data["in_file"][entry["id"]]["events"]]
        assert [e["date"] for e in entry["events"]] == stated
        assert entry["time"] in stated, "the time of a record is one of its stated dates, without an hour"


def test_every_record_stands_on_a_bridge_piece_near_its_stated_point(data):
    assert len(data["placed"]) >= 3, "requirement D4: at least 3 closures with a source are in the folder"
    assert all(entry["source"] for entry in data["placed"])
    for entry in data["placed"]:
        in_file = data["in_file"][entry["id"]]
        piece = data["piece"][entry["section"]]
        assert piece["bridge"] is True, f"{entry['id']} stands on a piece that is not a bridge"
        assert entry["place_label"] == "Derived; to confirm by a person"
        assert in_file["placement"]["label"] != "not placed"
        stated = in_file["placement"]
        rule = data["recipe"]["records"]["place"][entry["id"]]
        if stated["lat"] is not None:
            assert (entry["lat"], entry["lon"]) == (stated["lat"], stated["lon"]), "the stated point is not moved"
            apart = metres_between(data, stated["lat"], stated["lon"], entry["section"])
            print(f"{entry['id']}: {apart:.1f} m from its stated point (written: {entry['placed_m_from_point']})")
            assert apart <= NEAR_M and entry["placed_m_from_point"] <= NEAR_M
            assert entry["placed_m_from_point"] == pytest.approx(apart, abs=5)
        else:
            # No point in the file: the place comes from a rule, so no distance is written,
            # and the position is on the piece itself.
            assert entry["placed_m_from_point"] is None
            assert metres_between(data, entry["lat"], entry["lon"], entry["section"]) <= 5
            assert "between" in rule and "states a rule, not a point" in entry["placed_how"]
            look = rule.get("second_look")
            if look:
                apart = metres_between(data, look["lat"], look["lon"], entry["section"])
                print(f"{entry['id']}: {apart:.1f} m from the point of the second look")
                assert apart <= NEAR_M
        if "ref" in rule["where"]:
            assert rule["where"]["ref"] in (piece["ref"] or "").split(";"), "the piece is of the named road"
    # The same distances are handed over inside the folder.
    written = {c["record"]: c for c in data["scenario"]["checks"] if "record" in c}
    assert set(written) == {e["id"] for e in data["placed"]}


def test_the_checks_name_the_next_bridge_of_any_road_not_only_of_the_same_road(data):
    # Requirement O5 speaks of the nearest other crossing, whatever its road. Recomputed here from map.json.
    bridges = [p["id"] for p in data["network"]["pieces"] if p["bridge"]]
    written = {c["record"]: c for c in data["scenario"]["checks"] if "record" in c}
    for entry in data["placed"]:
        check = written[entry["id"]]
        others = sorted((metres_between(data, entry["lat"], entry["lon"], b), b) for b in bridges
                        if b != entry["section"])
        assert check["next_nearest_bridge_piece_of_any_road_m"] == pytest.approx(others[0][0], abs=5)
        assert check["next_nearest_bridge_piece_of_any_road"] == others[0][1]
        same = check["next_nearest_bridge_piece_of_the_same_road_m"]
        assert same is None or same >= check["next_nearest_bridge_piece_of_any_road_m"]
        assert check["next_nearest_bridge_piece_of_any_road"] in entry["placed_how"]
        assert "next_nearest_bridge_piece_m" not in check, "the old name did not say which bridges it counted"


def test_records_json_holds_only_records_that_hold_on_every_date(data):
    # The agreed form of records.json has no field for the date: a reader of that form lays every
    # record on every date. So until the engine's author agrees to holds_on, only records that hold on
    # every date are in records.json; the others are in records_on_some_dates of scenario.json.
    dates = {d["id"] for d in data["scenario"]["dates"]}
    assert data["recipe"]["records"]["in_records_file"] == "holds_on_every_date"
    assert data["records"], "at least the destroyed state bridge holds on every date"
    for entry in data["records"]:
        assert set(entry["holds_on"]) == dates, f"{entry['id']} would be closed on a date the pages do not support"
    for entry in data["scenario"]["records_on_some_dates"]:
        assert set(entry["holds_on"]) < dates, f"{entry['id']} holds on every date: it belongs in records.json"
    ids = [e["id"] for e in data["placed"]]
    assert len(ids) == len(set(ids)), "a record is in one of the two lists, not in both"
    assert any("TO AGREE BEFORE THE ENGINE READS records.json" in n and "records_on_some_dates" in n
               for n in data["scenario"]["notes"])


def test_every_record_of_the_file_is_placed_or_named_as_not_placed(data):
    placed = {e["id"] for e in data["placed"]}
    notes = [n for n in data["scenario"]["notes"] if n.startswith("Not placed")]
    for record_id, in_file in data["in_file"].items():
        named = [n for n in notes if f"'{record_id}'" in n]
        if record_id in placed:
            assert named == []
        else:
            assert len(named) == 1, f"{record_id} is neither in records.json nor named as not placed"
        if in_file["placement"]["label"] == "not placed":
            assert record_id not in placed, "a record that the file marks 'not placed' stays out"
            assert in_file["placement"]["how"] in named[0], "with the reason that the file gives"


def test_records_are_written_records_with_the_status_of_the_file(data):
    for entry in data["placed"]:
        in_file = data["in_file"][entry["id"]]
        assert (entry["status"], entry["kind"]) == (in_file["status"], in_file["kind"])
        assert entry["kind"] == "replay_of_record"
        for field in ("position_error_m", "interference", "satellite_systems", "galileo_satellites"):
            assert entry[field] is None, "a written record has no measurement of a phone (requirement H3)"
        assert entry["what"] == in_file["what"] and entry["reliability"] == in_file["reliability"]
        # Everything the file says about the record is in the entry word for word (the events with their
        # hours and speeds, a plan that did not happen), and the entry has no key of its own invention.
        assert entry["events"] == in_file["events"], f"{entry['id']}: the events are not those of the file"
        for key, value in in_file.items():
            if key != "placement":
                assert entry[key] == value, f"{entry['id']}: '{key}' is not what the file holds"
        assert set(entry) == (set(in_file) - {"placement"}) | ADDED_TO_A_RECORD, \
            f"{entry['id']}: keys that neither the file nor the agreed form has: {set(entry) - set(in_file) - ADDED_TO_A_RECORD}"
        assert entry["place_label"] == data["recipe"]["records"]["place_label"]


def test_a_record_holds_only_on_dates_that_the_file_supports(data):
    dates = [d["id"] for d in data["scenario"]["dates"]]
    assert dates[0] == data["listed"]["flood_date"], "the first date is the day of the flood"
    for entry in data["placed"]:
        in_file = data["in_file"][entry["id"]]
        first = min(e["date"] for e in in_file["events"] if e["date"])
        days = [v for v in in_file["days"].values() if isinstance(v, int)]
        for day in entry["holds_on"]:
            assert day in dates
            assert first <= day, f"{entry['id']} holds on {day}, before its first stated date"
            lasts = [n for n in days if date.fromisoformat(first) + timedelta(days=n) > date.fromisoformat(day)]
            assert lasts, f"{entry['id']} holds on {day}, but no number of days of the file reaches that date"
    hold = {d["id"]: set(d["records_that_hold"]) for d in data["scenario"]["dates"]}
    for entry in data["placed"]:
        assert {d for d in dates if entry["id"] in hold[d]} == set(entry["holds_on"])
    # Closures reported for a date that are not on the network are named, not dropped without a word.
    placed = {e["id"] for e in data["placed"]}
    for d in data["scenario"]["dates"]:
        assert not set(d["closed_but_not_placed"]) & placed
        assert set(d["closed_but_not_placed"]) <= set(data["in_file"])
        assert not set(d.get("state_not_stated", [])) & (hold[d["id"]] | set(d["closed_but_not_placed"])), \
            "a record is either reported closed on a date or its state is not stated, not both"
    # A record that the file has destroyed on the day of the flood and rebuilt months later is closed in
    # between: it is named as a closure that the state lacks, not as 'not stated'.
    for record_id, in_file in data["in_file"].items():
        stated = sorted(e["date"] for e in in_file["events"] if e["date"])
        if "destroyed" in in_file["events"][0]["event"] and len(stated) > 1 and stated[1] > dates[-1]:
            for d in data["scenario"]["dates"]:
                assert record_id in hold[d["id"]] | set(d["closed_but_not_placed"]), \
                    f"{record_id} is destroyed on {stated[0]} and next heard of on {stated[1]}: closed on {d['id']}"
    # A day that no page states is not given an order: the campsite bridge, whose later closure has no
    # day, is 'not stated' for the period, never 'open' or 'closed after it'.
    for d in data["scenario"]["dates"]:
        assert "after this period" not in d.get("state_not_stated_note", "")


def test_the_three_options_are_those_of_the_records_file(data):
    listed = data["listed"]["options_to_compare"]["options"]
    assert [o["id"] for o in data["options"]] == [o["id"] for o in listed] and len(listed) == 3
    sets = data["recipe"]["options"]["set"]
    adds = data["recipe"]["options"]["source_adds"]
    placed = {e["id"]: e["section"] for e in data["placed"]}
    for option, in_file in zip(data["options"], listed):
        assert option["name"] == in_file["name"]
        assert len(option["steps"]) == len(in_file["steps"])
        assert set(option) <= {"id", "name", "compute", "not_computed_because", "steps_start_from", "steps"}
        # What a step does not set is said in data, not only in a note: every section is open and no
        # record is laid on the steps (to agree with the engine's author; see the notes).
        assert option["steps_start_from"] == "all_open"
        added = adds.get(option["id"]) or [None] * len(in_file["steps"])
        for step, theirs, rules, add in zip(option["steps"], in_file["steps"], sets[option["id"]], added):
            assert set(step) == {"name", "set", "days", "label", "source"}
            assert step["name"] == theirs["what"]
            assert step["days"] == theirs["days"] and step["label"] == theirs["label"]
            # The source is the text of the file, or that text and exactly the one sentence of the recipe.
            expected = theirs["source"] if add is None else \
                theirs["source"] + (" " if theirs["source"].endswith(".") else ". ") + add
            assert step["source"] == expected, "the source text of the file is kept; nothing else is put after it"
            assert step["set"] == {placed[r["record"]]: r["status"] for r in rules}
            assert set(step["set"].values()) <= {"open", "slow", "closed"}
            for section in step["set"]:
                assert data["piece"][section]["bridge"], "a step sets the bridge piece of a record"
    slow = [s for o in data["options"] for s in o["steps"] if "slow" in s["set"].values()]
    assert len(slow) == 1 and "20 km/h" in slow[0]["source"] and "Observed" in slow[0]["source"]


def test_the_announced_metal_bridge_has_no_days(data):
    option = next(o for o in data["options"] if o["id"] == "metal-bridge-as-announced")
    in_file = next(o for o in data["listed"]["options_to_compare"]["options"] if o["id"] == option["id"])
    assert len(option["steps"]) == 1
    step = option["steps"][0]
    assert step["days"] is None, "the announced bridge was a plan: no page gives a number of days for it"
    assert step["label"] is None and step["source"] == in_file["steps"][0]["source"]
    assert "F06" in step["source"]
    # A program must be able to tell "unknown" from the Evros meaning of empty days ("compare per date"):
    # the option says so itself, with the file's own words as the reason.
    assert option["compute"] is False
    assert option["not_computed_because"] == in_file["steps"][0]["source"]
    for other in data["options"]:
        known = all(s["days"] is not None for s in other["steps"])
        assert other["compute"] is known, f"{other['id']}: 'compute' must say whether every step has its days"
        assert ("not_computed_because" in other) is (not known)
    assert any("TO AGREE BEFORE THE ENGINE READS options.json" in n and "compute" in n
               for n in data["scenario"]["notes"])
    # The other two options have the numbers of the file, and only those.
    assert [[s["days"] for s in o["steps"]] for o in data["options"]] == \
        [[s["days"] for s in o["steps"]] for o in data["listed"]["options_to_compare"]["options"]]


def test_there_are_no_flood_rows_and_no_counts(data):
    flood = data["flood"]
    assert flood["rows"] == []
    assert flood["depth_limit_m"] == 0.3, "the limit of requirement P3, as in the Evros folder"
    assert flood["label"] in LABELS and "no flood map" in flood["source"]
    assert data["counts"] == []
    assert data["listed"]["traffic"]["vehicles_per_day"] is None, "the records file holds no count either"
    assert any("No traffic count" in n and "Assumed" in n for n in data["scenario"]["notes"])
    # The map file keeps the key for water, with nothing in it, for each date.
    dates = [d["id"] for d in data["scenario"]["dates"]]
    assert data["map"]["water"] == {d: {"deep": [], "shallow": []} for d in dates}
    assert data["map"]["mapped_area"] == []


def test_every_source_names_a_fact_id_or_a_dataset(data):
    known_facts = re.search(r"ids (F\d\d) to (F\d\d)", data["listed"]["what"])
    assert known_facts is not None, "the records file no longer says which fact ids it holds ('ids Fnn to Fnn')"
    first, last = int(known_facts.group(1)[1:]), int(known_facts.group(2)[1:])
    seen = 0
    for name in FILES:
        for key, value, parent in walk(data[name.split(".")[0]]):
            if key != "source" or not isinstance(value, str):
                continue
            if isinstance(parent, dict) and ("flood" in parent or "package" in parent):
                continue        # an entry of a date's "water" list: its "source" names the reader (SPEC 4.3)
            seen += 1
            assert value.strip(), f"{name}: an empty source"
            for fact in re.findall(r"\bF(\d\d)\b", value):
                assert first <= int(fact) <= last, f"{name}: F{fact} is not a fact of the facts file"
                assert f"F{fact}" in data["fact_ids"], f"{name}: F{fact} is not in the facts file"
            if isinstance(parent, dict) and "label" in parent and parent["label"] is None:
                continue        # the text beside an empty value says why it is empty; it has nothing to source
            assert re.search(r"\bF\d\d\b", value) or any(d in value for d in DATASETS), \
                f"{name}: this source names no fact id and no dataset: {value[:120]}"
    assert seen > 30
    # Every entry with a source carries one of the five labels, or an empty one beside an empty value.
    # (The "label" of a date is its name on the screen, not a label of this kind: a date has no source.)
    for name in FILES:
        for key, value, parent in walk(data[name.split(".")[0]]):
            # A key comes only from a dict, so its parent is always that dict; the check says so to the reader.
            if key == "label" and value is not None and isinstance(parent, dict) and "source" in parent:
                assert value in LABELS, f"{name}: '{value}' is not a label"


def fastest(pieces, start, end, without=()):
    """The fastest route between two junctions, written again here so that the build is checked by other code."""
    near = {}
    for p in pieces:
        if p["section"] in without:
            continue
        minutes = p["length_m"] / 1000 / p["speed_kmh"] * 60
        near.setdefault(p["from"], []).append((p["to"], minutes, p["length_m"]))
        near.setdefault(p["to"], []).append((p["from"], minutes, p["length_m"]))
    best, heap = {start: (0.0, 0.0)}, [(0.0, 0.0, start)]
    while heap:
        minutes, metres, here = heapq.heappop(heap)
        if here == end:
            return minutes, metres / 1000
        if minutes > best[here][0]:
            continue
        for nxt, more, length in near.get(here, ()):
            if nxt not in best or minutes + more < best[nxt][0]:
                best[nxt] = (minutes + more, metres + length)
                heapq.heappush(heap, (minutes + more, metres + length, nxt))
    return None


def test_ahtopol_is_reachable_without_the_state_bridge_and_the_check_says_how(data):
    junction = {p["name"]: p["junction"] for p in data["places"]}
    bridge = next(e["section"] for e in data["placed"] if e["id"] == data["recipe"]["checks"]["routes_without"]["record"])
    written = [c for c in data["scenario"]["checks"] if "section_removed" in c]
    assert len(written) == len(data["recipe"]["checks"]["routes_without"]["pairs"])
    assert (written[0]["from"], written[0]["to"]) == ("Tsarevo", "Ahtopol")
    for entry in written:
        assert entry["section_removed"] == bridge
        with_bridge = fastest(data["network"]["pieces"], junction[entry["from"]], junction[entry["to"]])
        without = fastest(data["network"]["pieces"], junction[entry["from"]], junction[entry["to"]], {bridge})
        assert with_bridge is not None and without is not None and entry["route_without_the_piece"] is True
        print(f"{entry['from']} - {entry['to']}: {with_bridge[1]:.2f} km, {with_bridge[0]:.1f} min with the bridge; "
              f"{without[1]:.2f} km, {without[0]:.1f} min without")
        assert entry["minutes_with"] == pytest.approx(with_bridge[0], abs=0.06)
        assert entry["minutes_without"] == pytest.approx(without[0], abs=0.06)
        assert entry["extra_minutes"] == pytest.approx(without[0] - with_bridge[0], abs=0.11)
        assert entry["extra_minutes"] >= 0, "a route cannot get faster when a piece is taken away"
        assert entry["label"] == "Assumed", "the speeds on the routes are mostly assumed: the weakest input decides"
        assert "may differ from the streets of September 2023" in entry["source"] and "12 t" in entry["source"]


def parts(pieces, without=()):
    """Which junctions have a route to each other, written here again so that the build is checked by other code."""
    near = {}
    for p in pieces:
        near.setdefault(p["from"], [])
        near.setdefault(p["to"], [])
        if p["section"] not in without:
            near[p["from"]].append(p["to"])
            near[p["to"]].append(p["from"])
    part = {}
    for start in near:
        if start not in part:
            part[start], todo = start, [start]
            while todo:
                for nxt in near[todo.pop()]:
                    if nxt not in part:
                        part[nxt] = start
                        todo.append(nxt)
    return part


def test_the_state_of_each_date_says_which_places_lose_their_route(data):
    # The route check above takes away the state bridge alone. The state of a date is every record
    # that holds on it, taken away together: that can cut places off, and the folder must say so.
    pieces, places = data["network"]["pieces"], data["places"]
    section = {e["id"]: e["section"] for e in data["placed"]}
    town = next(p["junction"] for p in places if p["id"] == data["scenario"]["main_town"])
    written = {c["date"]: c for c in data["scenario"]["checks"] if "sections_removed" in c}
    assert set(written) == {d["id"] for d in data["scenario"]["dates"] if d["records_that_hold"]}
    before = parts(pieces)
    for d in data["scenario"]["dates"]:
        entry = written[d["id"]]
        removed = {section[r] for r in d["records_that_hold"]}
        assert set(entry["sections_removed"]) == removed and entry["records"] == d["records_that_hold"]
        after = parts(pieces, removed)
        pairs = [(a, b) for i, a in enumerate(places) for b in places[i + 1:]
                 if before[a["junction"]] == before[b["junction"]]]
        lost = [(a, b) for a, b in pairs if after[a["junction"]] != after[b["junction"]]]
        cut = [p for p in places if after[p["junction"]] != after[town] and before[p["junction"]] == before[town]]
        print(f"{d['id']}: {len(lost)} of {len(pairs)} pairs lose their route; cut off from the main town: "
              f"{[p['name'] for p in cut]} ({sum(p['people'] for p in cut)} people)")
        assert entry["pairs_of_places_with_a_route_before"] == len(pairs)
        assert entry["pairs_of_places_that_lose_their_route"] == len(lost)
        assert entry["places_without_a_route_to_the_main_town"] == [p["name"] for p in cut]
        assert entry["people_of_those_places"] == (sum(p["people"] for p in cut) if cut else None)
        assert entry["label"] == ("Assumed" if any(p["label"] == "Assumed" for p in cut) else "Derived")
        assert "closed_but_not_placed" in entry["source"]
    note = next(n for n in data["scenario"]["notes"] if n.startswith("STATE OF EACH DATE"))
    for entry in written.values():
        assert f"{entry['pairs_of_places_that_lose_their_route']} of the " \
               f"{entry['pairs_of_places_with_a_route_before']} pairs" in note
        for name in entry["places_without_a_route_to_the_main_town"]:
            assert name in note


def prose(value):
    """Every text of a nested value that is written for a reader (it has a space in it)."""
    if isinstance(value, str):
        if " " in value:
            yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from prose(v)
    elif isinstance(value, list):
        for v in value:
            yield from prose(v)


def numbers_held(value):
    """Every number that a nested value holds as a number, not inside a text."""
    if isinstance(value, bool):
        return
    if isinstance(value, (int, float)):
        yield float(value)
    elif isinstance(value, dict):
        for v in value.values():
            yield from numbers_held(v)
    elif isinstance(value, list):
        for v in value:
            yield from numbers_held(v)


def not_held(text, held, own_numbers):
    """The dates, hours and numbers of a text that are not in `held` (the two input files, as text).

    A date such as "7 Sep 2023" is looked for as written or as 2023-09-07; an hour as written; any
    other number as a whole number of the files, or as a number that the recipe holds as a value
    (the corners of the area, a limit in metres). Ids of sections and words such as F06 or D7 are
    not numbers of the event and are skipped.
    """
    missing = []
    months = "|".join(MONTHS)
    for day, month, year in re.findall(rf"(?<![\d:.])(\d{{1,2}}) ({months})[a-z]*(?: (\d{{4}}))?", text):
        iso = f"{year}-{MONTHS[month]:02d}-{int(day):02d}" if year else f"-{MONTHS[month]:02d}-{int(day):02d}"
        written = f"{day} {month} {year}" if year else f"{day} {month}"
        if not re.search(rf"(?<!\d){re.escape(written)}(?!\d)", held) and not re.search(rf"{iso}(?!\d)", held):
            missing.append(written)
    rest = re.sub(rf"(?<![\d:.])\d{{1,2}} ({months})[a-z]*( \d{{4}})?", " ", text)
    for day in re.findall(r"(?<![\d-])(?:19|20)\d\d-\d\d-\d\d(?![\d-])", rest):     # a date written as 2023-09-05
        if not re.search(rf"(?<![\d-]){day}(?![\d-])", held):
            missing.append(day)
    rest = re.sub(r"\d+-\d+-\d+", " ", rest)                        # ids of sections, and the dates just read
    for hour in re.findall(r"(?<![\d:.])\d{1,2}:\d{2}(?![\d:])", rest):
        if not re.search(rf"(?<![\d:]){hour}(?![\d:])", held):
            missing.append(hour)
    rest = re.sub(r"(?<![\d:.])\d{1,2}:\d{2}(?![\d:])", " ", rest)
    for number in re.findall(r"(?<![A-Za-z\d.])\d+(?:\.\d+)?", rest):
        if float(number) in own_numbers:
            continue
        if not re.search(rf"(?<![\d.]){re.escape(number)}(?![\d]|\.\d)", held):
            missing.append(number)
    return missing


def test_the_helper_that_compares_texts_with_the_files_finds_what_is_not_held():
    held = 'On 5 Sep 2023 at 10:48; "date": "2023-09-27"; 12 t; km 1+653; 226 days'
    assert not_held("From 5 Sep 2023 until 27 Sep 2023, at 10:48, 12 t, 226 days (F06, D7)", held, set()) == []
    assert not_held("Until 30 Nov 2023", held, set()) == ["30 Nov 2023"]
    assert not_held("At 11:48 and 30 km/h over 250 m", held, set()) == ["11:48", "30", "250"]
    assert not_held("The box from 27.60 east; section 123-456-0", held, {27.6}) == []
    assert not_held("15 Sep 2023", held, set()) == ["15 Sep 2023"], "5 Sep 2023 inside it does not count"
    assert not_held("The dates '2023-09-27' and '2023-09-28'", held, set()) == ["2023-09-28"]


def test_no_date_hour_or_number_of_the_event_is_typed_that_the_two_files_do_not_hold(data):
    # The recipe repeats dates, hours and numbers of the event in its notes, its dates and its sources.
    # The file of records can change; a text typed by hand would then keep the old value without a word.
    held = data["listed_text"] + data["facts_text"]
    own = set(numbers_held(data["recipe"]))
    for text in prose(data["recipe"]):
        assert not_held(text, held, own) == [], f"the recipe says something the two files do not hold: {text[:150]}"
    # The folder carries those texts unchanged, so a text changed in the folder by hand is found too.
    sc, recipe = data["scenario"], data["recipe"]
    assert sc["sources"] == recipe["sources"]
    assert sc["notes"][:len(recipe["notes"])] == recipe["notes"]
    for written, typed in zip(sc["dates"], recipe["dates"]):
        for key, value in typed.items():
            if key != "closed":
                assert written[key] == value, f"the date {typed['id']}: '{key}' is not the text of the recipe"
        assert not_held(written["label"], held, own) == []
    # The notes that the build copies from blocks of the file of records are in the folder word for word.
    notes = " ".join(sc["notes"])
    listed = data["listed"]
    copied = listed["corrections_to_earlier_notes"] + [r["what"] for r in listed["restricted_not_closed"]] \
        + [listed["traffic"]["note"], listed["options_to_compare"]["not_in_the_options"]]
    for text in copied:
        assert text in notes, f"a block of the file of records is not in the notes as written: {text[:80]}"
    # Every fact id in any text of the folder is a fact of the facts file.
    for name in FILES:
        for fact in set(re.findall(r"\bF\d\d\b", (FOLDER / name).read_text(encoding="utf-8"))):
            assert fact in data["fact_ids"], f"{name}: {fact} is not in the facts file"


def test_the_notes_say_what_was_corrected_and_what_is_not_modelled(data):
    notes = " ".join(data["scenario"]["notes"])
    for words in ("III-9901, not II-99", "Izgrevsko dere", "12 t", "6 Sep 2023", "23 Nov 2023",
                  "not the roads of September 2023", "TO AGREE BEFORE THE ENGINE READS records.json",
                  "DATES, our choice"):
        assert words in notes, f"the notes do not say: {words}"


def test_no_zero_stands_for_unknown(data):
    assert all(p["people"] is None or p["people"] > 0 for p in data["places"])
    assert all(p["length_m"] > 0 and p["speed_kmh"] > 0 for p in data["network"]["pieces"])
    for entry in data["placed"]:
        assert all(v != 0 for v in numbers_of_days(entry))


def test_one_piece_is_one_section_and_every_piece_is_drawn(data):
    assert all(p["section"] == p["id"] for p in data["network"]["pieces"])
    assert set(data["map"]["sections"]) == set(data["piece"]), "the municipal streets carried the detour: all are drawn"
    assert set(data["map"]["places"]) == {p["id"] for p in data["places"]}


def test_the_folder_is_small_and_holds_no_raw_download(data):
    assert sorted(p.name for p in FOLDER.iterdir()) == sorted(FILES)
    for name in FILES:
        assert (FOLDER / name).stat().st_size < 5_000_000, name
