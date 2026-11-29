"""Task T1a: the worked example as a scenario folder (agreement A, our requirements, section 4.3).

Checks that contracts/worked-example/ has the agreed files, that its ids fit
together, that every value carries a label and a source, and that the folder
really holds the worked example: with the example's toy values it gives
30,360, 68,220 and 110,460 euros.

The small calculation at the end is only a check of the example. It is not
the engine (that is Ivan's part).

Run from the repository folder:  python -I -X utf8 -m pytest dimitar/tests -q
"""

import heapq
import json
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parents[2] / "contracts" / "worked-example"
FILES = ["scenario.json", "network.json", "places.json", "flood.json", "options.json",
         "trips.json", "records.json", "counts.json", "map.json"]
LABELS = {"Observed", "Derived", "Modelled", "Fitted", "Assumed"}
STATUSES = {"open", "slow", "closed"}

# The toy values of the worked example (the engine's settings file for the example will hold them).
EURO_PER_HOUR = 12.0
EURO_PER_KM = 0.30
HOURS_FOR_A_TRIP_THAT_CANNOT_BE_MADE = 3.0
SLOW_KMH = 24.0   # a temporary bypass runs at half the 48 km/h of X1


def load(name):
    return json.loads((FOLDER / name).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def data():
    return {name.split(".")[0]: load(name) for name in FILES}


def test_every_agreed_file_exists():
    missing = [f for f in FILES if not (FOLDER / f).exists()]
    assert missing == []


def test_scenario_has_the_agreed_fields(data):
    sc = data["scenario"]
    for field in ("id", "name", "kind", "banner", "country", "dates", "main_town", "sources"):
        assert field in sc, field
    assert sc["kind"] in ("real", "hypothetical")
    assert "hypothetical" in sc["banner"].lower()
    assert sc["main_town"] in {p["id"] for p in data["places"]}


def test_ids_fit_together(data):
    junctions = {j["id"] for j in data["network"]["junctions"]}
    pieces = data["network"]["pieces"]
    sections = {p["section"] for p in pieces}
    places = {p["id"] for p in data["places"]}
    dates = {d["id"] for d in data["scenario"]["dates"]}
    assert all(p["from"] in junctions and p["to"] in junctions for p in pieces)
    assert len({p["id"] for p in pieces}) == len(pieces)
    assert all(p["junction"] in junctions for p in data["places"])
    assert all(t["from"] in places and t["to"] in places for t in data["trips"])
    assert all(r["section"] in sections and r["date"] in dates for r in data["flood"]["rows"])
    assert all(r["section"] in sections for r in data["records"])
    for option in data["options"]:
        for step in option["steps"]:
            assert set(step["set"]) <= sections
            assert set(step["set"].values()) <= STATUSES
    assert set(data["map"]["sections"]) == sections
    assert set(data["map"]["places"]) == places
    assert set(data["map"]["water"]) <= dates


def test_the_example_holds_what_task_t1a_asks_for(data):
    assert {p["name"] for p in data["places"]} == {"Town A", "Village B", "Village C"}
    assert {"X1", "X2"} <= {p["section"] for p in data["network"]["pieces"]}
    flows = {(t["from"], t["to"]): t["trips_per_day"] for t in data["trips"]}
    assert flows == {("A", "B"): 300, ("A", "C"): 200, ("B", "C"): 50}


def test_every_value_has_a_label_and_a_source(data):
    labelled = (data["places"] + data["trips"] + [s for o in data["options"] for s in o["steps"]]
                + [data["network"], data["flood"], data["map"]] + data["scenario"]["sources"])
    for item in labelled:
        assert item.get("label") in LABELS, item
        assert item.get("source"), item
    assert all(r.get("source") and r.get("kind") in ("measured", "replay_of_record", "simulated")
               for r in data["records"])


def test_unknown_is_empty_and_never_zero(data):
    # Requirement D8. The example gives no number of people for Town A.
    town = next(p for p in data["places"] if p["id"] == "A")
    assert town["people"] is None
    assert all(r["under_water_m"] is not None for r in data["flood"]["rows"])


def test_a_bridge_piece_makes_its_section_unclear(data):
    # X2 has a bridge, and flood.json says the bridge lies over the water: rule P1 then gives "unclear".
    assert any(p["bridge"] and p["section"] == "X2" for p in data["network"]["pieces"])
    row = next(r for r in data["flood"]["rows"] if r["section"] == "X2")
    assert row["bridge_over_water"] is True


# ---- does the folder hold the worked example? a small independent calculation ----

def routes(pieces, status):
    """Fastest hours and the km of that same route, between all junctions, for one status of the sections."""
    graph = {}
    for p in pieces:
        state = status.get(p["section"], "open")
        if state == "closed":
            continue
        km = p["length_m"] / 1000.0
        hours = km / (min(p["speed_kmh"], SLOW_KMH) if state == "slow" else p["speed_kmh"])
        graph.setdefault(p["from"], []).append((p["to"], hours, km))
        graph.setdefault(p["to"], []).append((p["from"], hours, km))
    out = {}
    for start in graph:
        best = {start: (0.0, 0.0)}
        queue = [(0.0, 0.0, start)]
        while queue:
            hours, km, node = heapq.heappop(queue)
            if hours > best[node][0]:
                continue
            for nxt, h, k in graph[node]:
                if nxt not in best or hours + h < best[nxt][0]:
                    best[nxt] = (hours + h, km + k)
                    heapq.heappush(queue, (hours + h, km + k, nxt))
        for end, value in best.items():
            out[(start, end)] = value
    return out


def cost_per_day(data, status):
    """The three parts of the cost per day, in euros, for one status of the sections."""
    junction = {p["id"]: p["junction"] for p in data["places"]}
    before = routes(data["network"]["pieces"], {})
    now = routes(data["network"]["pieces"], status)
    time = km = cannot = 0.0
    for t in data["trips"]:
        pair = (junction[t["from"]], junction[t["to"]])
        if pair not in now:
            cannot += t["trips_per_day"] * HOURS_FOR_A_TRIP_THAT_CANNOT_BE_MADE * EURO_PER_HOUR
            continue
        time += t["trips_per_day"] * (now[pair][0] - before[pair][0]) * EURO_PER_HOUR
        km += t["trips_per_day"] * (now[pair][1] - before[pair][1]) * EURO_PER_KM
    return time, km, cannot


def option_total(data, option_id):
    option = next(o for o in data["options"] if o["id"] == option_id)
    parts = [0.0, 0.0, 0.0]
    for step in option["steps"]:
        for i, value in enumerate(cost_per_day(data, step["set"])):
            parts[i] += step["days"] * value
    return parts


@pytest.mark.parametrize("status, total", [
    ({"X1": "closed", "X2": "closed"}, 18000),
    ({"X1": "open", "X2": "closed"}, 820),
    ({"X1": "closed", "X2": "open"}, 2370),
    ({"X1": "slow", "X2": "closed"}, 2320),
    ({"X1": "slow", "X2": "open"}, 900),
])
def test_the_five_states_of_the_example(data, status, total):
    assert sum(cost_per_day(data, status)) == pytest.approx(total)


@pytest.mark.parametrize("option_id, parts", [
    ("O3", (11100, 1260, 18000)),     # 30,360 euros
    ("O1", (7200, 7020, 54000)),      # 68,220 euros
    ("O2", (1200, 1260, 108000)),     # 110,460 euros
])
def test_the_three_options_of_the_example(data, option_id, parts):
    got = option_total(data, option_id)
    assert got == pytest.approx(list(parts))
    assert sum(got) == pytest.approx(sum(parts))
