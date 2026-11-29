"""Steps 2, 3 and 6 of the plan of slice D1: the three measuring steps, on hand-made cases.

Each test builds a tiny case by hand, so that the right answer is known
without a computer: a road of three parts with a bridge in the middle, a
100 m road through a 40 m wide square of water, two places of which one has
no number of people. No test here needs the internet or the real Evros folder.

Run from the repository folder:  python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider
"""

import sys
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
import osmnx as ox
import pandas as pd
import pytest
import rasterio
import shapely
from rasterio.transform import from_origin
from shapely.geometry import LineString, Point, box
from shapely.geometry.base import BaseGeometry

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))

import build_scenario  # noqa: E402
import people  # noqa: E402
import roads  # noqa: E402
import water  # noqa: E402

METRIC = "EPSG:32635"
# A corner in the metric coordinate system, so that the hand-made shapes lie in a real place.
X0, Y0 = 450_000.0, 4_580_000.0


# ---------------------------------------------------------------- roads

def hand_made_road():
    """One straight road of seven points: two stretches of road, two of bridge, two of road.

    Output: a road graph as the road library gives it before roads are cut:
    every point is a node, and each stretch is drawn in both directions.
    """
    g = nx.MultiDiGraph(crs="epsg:4326")
    for i in range(7):
        g.add_node(i + 1, x=26.5000 + 0.0012 * i, y=41.3500)       # about 100 m apart
    for a in range(1, 7):
        tags = {"osmid": 100 if a <= 2 else 200 if a <= 4 else 300, "highway": "secondary",
                "maxspeed": "50", "name": "Hand-made road", "oneway": False}
        if a in (3, 4):
            tags["bridge"] = "yes"
        g.add_edge(a, a + 1, 0, reversed=False, **tags)
        g.add_edge(a + 1, a, 0, reversed=True, **tags)
    return ox.distance.add_edge_lengths(g)


def test_a_bridge_becomes_its_own_piece():
    junctions, pieces = roads.cut_into_pieces(hand_made_road(), METRIC)
    assert len(pieces) == 3, "a road with a bridge in it must be cut into road, bridge, road"
    assert list(pieces["bridge"]).count(True) == 1
    bridge = pieces.loc[pieces["bridge"]].iloc[0]
    assert {bridge["from"], bridge["to"]} == {"3", "5"}, "the bridge piece runs between the two ends of the bridge"
    assert bridge["length_m"] == pytest.approx(200, abs=3)
    assert set(junctions["id"]) == {"1", "3", "5", "7"}, "the bends inside a stretch are not junctions"
    assert list(pieces["section"]) == list(pieces["id"]), "one piece is one section"


def test_pieces_have_length_speed_and_two_junctions():
    junctions, pieces = roads.cut_into_pieces(hand_made_road(), METRIC)
    known = set(junctions["id"])
    for p in pieces.to_dict("records"):
        assert p["length_m"] > 0
        assert p["speed_kmh"] == 50.0 and p["speed_label"] == "Observed"
        assert p["from"] in known and p["to"] in known
        assert p["road_type"] == "secondary" and p["name"] == "Hand-made road"
    assert pieces["id"].is_unique
    assert junctions[["lon", "lat", "x", "y"]].notna().all().all()


def test_a_speed_without_a_tag_is_labelled_assumed():
    g = hand_made_road()
    for _, _, tags in g.edges(data=True):
        if tags["osmid"] == 300:
            del tags["maxspeed"]
    _, pieces = roads.cut_into_pieces(g, METRIC)
    untagged = pieces.loc[pieces["speed_label"] == "Assumed"]
    assert len(untagged) == 1
    assert untagged.iloc[0]["speed_kmh"] > 0, "the library fills in a speed; it is never zero"


def road_with_a_living_street():
    """The hand-made road with three types: residential tagged 30 and untagged, secondary tagged 90,
    and a living street without any tagged speed. A junction is added so that each type is its own piece."""
    g = hand_made_road()
    for a, b, tags in g.edges(data=True):
        low = min(a, b)
        tags["highway"] = "residential" if low <= 2 else "secondary" if low <= 4 else "living_street"
        tags["maxspeed"] = "30" if low == 1 else "90"
        if low == 2 or low >= 5:
            del tags["maxspeed"]
    return g


def test_a_road_type_without_any_tagged_speed_takes_the_speed_of_a_similar_type():
    # Without help the library gives the living street the mean of the means of the other types:
    # (30 + 90) / 2 = 60 km/h, twice the 30 km/h of the residential street next to it.
    g = ox.routing.add_edge_speeds(road_with_a_living_street())
    living = [t["speed_kph"] for _, _, t in g.edges(data=True) if t["highway"] == "living_street"]
    assert set(living) == {60.0}
    given = roads.borrow_speeds(g, {"living_street": "residential", "secondary_link": "secondary"})
    assert given == {"living_street": 30.0}, "only a type that is in the graph and has no tagged speed"
    living = [t["speed_kph"] for _, _, t in g.edges(data=True) if t["highway"] == "living_street"]
    assert set(living) == {30.0}, "the assumed speed of a residential street"
    # A type that has a tagged speed of its own is left alone.
    assert roads.borrow_speeds(g, {"secondary": "residential"}) == {}
    # The same through the whole step; the borrowed speed is labelled Assumed.
    _, pieces = roads.cut_into_pieces(road_with_a_living_street(), METRIC, speed_like={"living_street": "residential"})
    assert (pieces["speed_kmh"] <= 90).all()
    slowest = pieces.loc[pieces["speed_kmh"] == 30.0]
    assert len(slowest) >= 1 and set(pieces["speed_label"]) == {"Observed", "Assumed"}


def test_a_piece_of_several_road_types_takes_the_most_important():
    # The same every run: "the first of the list" would change with the order of the list.
    assert roads.one_road_type(["residential", "tertiary"]) == "tertiary"
    assert roads.one_road_type(["tertiary", "residential"]) == "tertiary"
    assert roads.one_road_type(["trunk_link", "trunk"]) == "trunk"
    assert roads.one_road_type("secondary") == "secondary"
    assert roads.all_texts(["B street", "A street;C street"]) == ("A street", "B street", "C street")
    g = hand_made_road()
    for a, b, tags in g.edges(data=True):
        if {a, b} == {1, 2}:
            tags["highway"] = "tertiary"            # the type changes at point 2, which is no junction
    _, pieces = roads.cut_into_pieces(g, METRIC)
    assert sorted(pieces["road_type"]) == ["secondary", "secondary", "secondary"]


# ---------------------------------------------------------------- water

def one_road(length=100.0, bridge=False):
    """A table with one straight west-east road piece of the given length."""
    return gpd.GeoDataFrame({"id": ["road"], "length_m": [length], "bridge": [bridge]},
                            geometry=[LineString([(X0, Y0), (X0 + length, Y0)])], crs=METRIC)


def square_of_water(seen=True, depth=None, image=None):
    """Water 40 m wide across the road (from 30 m to 70 m along it)."""
    square = box(X0 + 30, Y0 - 20, X0 + 70, Y0 + 20)
    return water.Water(seen=square if seen else shapely.Polygon(), any_water=square,
                       image=image if image is not None else box(X0 - 1000, Y0 - 1000, X0 + 1000, Y0 + 1000),
                       mapped_area=None, depth=depth, crs=METRIC)


def depth_picture(values):
    """A depth picture of one row of 30 m pixels along the road, starting at its west end."""
    return water.DepthGrid(np.array([values], dtype="float32"), from_origin(X0, Y0 + 15, 30, 30), METRIC,
                           nodata=-9999.0)


def test_metres_under_water_on_a_hand_made_case():
    rows, _ = water.measure(one_road(), square_of_water())
    assert len(rows) == 1
    row = rows.iloc[0]
    assert row["under_water_m"] == 40.0
    assert row["observed_water_m"] == 40.0
    assert row["evidence"] == "observed"
    assert bool(row["bridge_over_water"]) is False


def test_a_piece_that_touches_no_water_has_no_row():
    far = gpd.GeoDataFrame({"id": ["dry"], "length_m": [100.0], "bridge": [False]},
                           geometry=[LineString([(X0, Y0 + 500), (X0 + 100, Y0 + 500)])], crs=METRIC)
    rows, _ = water.measure(far, square_of_water())
    assert len(rows) == 0


def test_depth_counts_only_inside_the_water_outline():
    # Pixels: 0-30 m dry, 30-60 m deep, 60-90 m deep, 90-120 m dry. The water ends at 70 m,
    # so the third pixel spills 20 m over the edge of the water. Those 20 m must add nothing.
    rows, samples = water.measure(one_road(120.0), square_of_water(depth=depth_picture([-9999, 1.0, 1.0, -9999])))
    row = rows.iloc[0]
    assert row["under_water_m"] == 40.0
    assert row["deep_m"] == 40.0, "60 m of pixels are deep, but only 40 m of them lie in the water"
    assert row["depth_known_m"] == 40.0
    assert len(samples) == 8, "one sample every 5 m, only inside the water"


def test_shallow_water_is_not_deep():
    rows, _ = water.measure(one_road(120.0), square_of_water(depth=depth_picture([-9999, 0.15, 0.5, -9999])))
    row = rows.iloc[0]
    assert row["deep_m"] == 10.0, "only the 10 m from 60 to 70 m are at least 0.3 m deep"
    assert row["depth_known_m"] == 40.0


def test_no_depth_gives_unknown_not_zero():
    # A depth picture that has no value where the water is.
    rows, samples = water.measure(one_road(120.0), square_of_water(depth=depth_picture([-9999] * 4)))
    assert rows.iloc[0]["deep_m"] is None, "no depth value must be written as unknown, never as 0"
    assert rows.iloc[0]["depth_known_m"] == 0.0
    assert len(samples) == 0
    # No depth picture at all.
    rows, _ = water.measure(one_road(), square_of_water(depth=None))
    assert rows.iloc[0]["deep_m"] is None
    # In the file the unknown value is an empty value (null).
    written = build_scenario.plain(build_scenario.flood_file({"day": rows}, {"depth_limit_m": 0.3, "label": "Modelled",
                                                                            "source": "a test"}))
    # plain() keeps the shape: a dict stays a dict and a list a list.
    assert isinstance(written, dict) and isinstance(written["rows"], list)
    first = written["rows"][0]
    assert isinstance(first, dict)
    assert first["deep_m"] is None


def test_depth_for_a_part_of_the_water_is_said():
    # The depth picture has a value for the first 30 m of the water only.
    rows, _ = water.measure(one_road(120.0), square_of_water(depth=depth_picture([-9999, 0.1, -9999, -9999])))
    row = rows.iloc[0]
    assert row["deep_m"] == 0.0 and row["depth_known_m"] == 30.0 and row["under_water_m"] == 40.0


def test_a_depth_class_of_half_a_metre_or_more_counts_as_deep():
    # The water runs from 30 to 70 m. The depth picture says 0.15 m from 30 to 60 m and nothing after that.
    # The areas of depth classes say "0.50 to 1.00" from 50 to 70 m and "Below 0.50" before that.
    # Typed as Water.depth_classes is: any shape, not only a box.
    classes: list[tuple[float, BaseGeometry]] = [(0.0, box(X0 + 30, Y0 - 20, X0 + 50, Y0 + 20)),
                                                 (0.5, box(X0 + 50, Y0 - 20, X0 + 70, Y0 + 20))]
    w = square_of_water(depth=depth_picture([-9999, 0.15, -9999, -9999]))
    w.depth_classes = classes
    row = water.measure(one_road(120.0), w)[0].iloc[0]
    assert row["deep_m"] == 20.0, "the 20 m in the class of 0.50 m or more are deep, whatever the picture says"
    assert row["depth_known_m"] == 40.0, "30 m by the picture, and 10 m more by the class"
    assert row["deep_by_picture_m"] == 0.0 and row["deep_by_class_m"] == 20.0
    assert row["sources_disagree_m"] == 10.0, "from 50 to 60 m the picture says 0.15 m and the class 0.50 m or more"
    # A class that starts below the limit says nothing sure: where the picture has no value, the depth stays unknown.
    w = square_of_water(depth=depth_picture([-9999] * 4))
    w.depth_classes = [(0.0, box(X0 + 30, Y0 - 20, X0 + 70, Y0 + 20))]
    row = water.measure(one_road(120.0), w)[0].iloc[0]
    assert row["deep_m"] is None and row["depth_known_m"] == 0.0
    # The classes alone, without any depth picture.
    w = square_of_water(depth=None)
    w.depth_classes = classes
    row = water.measure(one_road(120.0), w)[0].iloc[0]
    assert row["deep_m"] == 20.0 and row["depth_known_m"] == 20.0
    # The map draws the same: deep where a class says so.
    drawn = water.outlines(w, depth_limit_m=0.3, simplify_m=0.5, min_area_m2=10.0)
    deep_area = sum(gpd.GeoSeries([shapely.Polygon(r) for r in drawn["deep"]], crs="EPSG:4326").to_crs(METRIC).area)
    assert deep_area == pytest.approx(20 * 40, rel=0.02)


def test_a_depth_class_without_an_explanation_stops_the_run():
    table = gpd.GeoDataFrame({"value": ["Below 0.50", "0.50 to 1.00", "Deep enough"]},
                             geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1), box(2, 0, 3, 1)], crs=METRIC)
    known = {"Below 0.50": 0.0, "0.50 to 1.00": 0.5}
    with pytest.raises(ValueError, match="Deep enough"):
        water.classes_table(table, "value", known)
    classes = water.classes_table(table.iloc[:2], "value", known)
    assert sorted(at_least for at_least, _ in classes) == [0.0, 0.5]


def test_the_image_outline_is_the_one_the_seen_water_names():
    before, flood = box(X0, Y0, X0 + 5000, Y0 + 5000), box(X0, Y0, X0 + 1000, Y0 + 1000)
    outlines = gpd.GeoDataFrame({"or_src_id": [1, 4]}, geometry=[before, flood], crs=METRIC)
    seen = gpd.GeoDataFrame({"dmg_src_id": [4, 4]}, geometry=[box(X0, Y0, X0 + 10, Y0 + 10)] * 2, crs=METRIC)
    assert water.image_of_the_flood(outlines, seen).equals(flood), "not the larger image of before the flood"
    # No outline has the number of the seen water: stop, do not take both images.
    stranger = seen.assign(dmg_src_id=7)
    with pytest.raises(ValueError, match="No image outline"):
        water.image_of_the_flood(outlines, stranger)
    with pytest.raises(ValueError, match="several image outlines"):
        water.image_of_the_flood(outlines.drop(columns="or_src_id"), seen)
    # A package with one outline needs no choice.
    assert water.image_of_the_flood(outlines.iloc[[1]].drop(columns="or_src_id"), seen).equals(flood)


def test_seen_water_outside_the_satellite_image_is_unknown_not_zero():
    elsewhere = box(X0 + 5000, Y0, X0 + 6000, Y0 + 1000)
    rows, _ = water.measure(one_road(), square_of_water(seen=False, image=elsewhere))
    row = rows.iloc[0]
    assert row["under_water_m"] == 40.0
    assert row["observed_water_m"] is None, "the satellite did not look here: unknown, not 0"
    assert row["evidence"] == "modelled"
    # Inside the image, water that only the model shows gives a measured zero.
    rows, _ = water.measure(one_road(), square_of_water(seen=False))
    assert rows.iloc[0]["observed_water_m"] == 0.0 and rows.iloc[0]["evidence"] == "modelled"


def test_a_bridge_in_water_is_reported():
    rows, _ = water.measure(one_road(bridge=True), square_of_water())
    assert bool(rows.iloc[0]["bridge_over_water"]) is True


def test_water_outlines_are_closed_and_have_no_dry_island():
    lake = box(X0, Y0, X0 + 400, Y0 + 400).difference(box(X0 + 150, Y0 + 150, X0 + 250, Y0 + 250))
    w = water.Water(seen=lake, any_water=lake, image=None, mapped_area=None,
                    depth=water.DepthGrid(np.full((1, 1), 1.0, dtype="float32"), from_origin(X0, Y0 + 100, 100, 100),
                                          METRIC, nodata=-9999.0), crs=METRIC)
    drawn = water.outlines(w, depth_limit_m=0.3, simplify_m=1.0, min_area_m2=100.0)
    assert drawn["deep"] and drawn["shallow"]
    for ring in drawn["deep"] + drawn["shallow"]:
        assert ring[0] == ring[-1] and len(ring) >= 4
        assert all(26 < lon < 27 and 41 < lat < 42 for lon, lat in ring), "positions are [longitude, latitude]"
    # The outlines together cover the lake and not the island: the areas agree.
    area = sum(gpd.GeoSeries([shapely.Polygon(r) for r in drawn["deep"] + drawn["shallow"]], crs="EPSG:4326")
               .to_crs(METRIC).area)
    assert area == pytest.approx(lake.area, rel=0.01)
    assert len(drawn["deep"]) + len(drawn["shallow"]) > 2, "the lake with an island is cut into parts"


# ---------------------------------------------------------------- places

def hand_made_places(rows):
    """A table of places as OpenStreetMap gives it. rows: (element, id, tags, lon, lat)."""
    index = pd.MultiIndex.from_tuples([(r[0], r[1]) for r in rows], names=["element", "id"])
    return gpd.GeoDataFrame([r[2] for r in rows], index=index,
                            geometry=[Point(r[3], r[4]) for r in rows], crs="EPSG:4326")


TYPES = ["city", "town", "village", "hamlet"]


def test_a_place_without_a_number_stays_unknown_and_gets_no_default():
    """Decision 024 (no made-up data): no default by type of place; unknown is empty, never zero."""
    feats = hand_made_places([
        ("node", 1, {"place": "town", "name": "Counted town", "population": "1 234"}, 26.50, 41.35),
        ("node", 2, {"place": "village", "name": "Village without a number", "population": None}, 26.52, 41.36),
        ("node", 3, {"place": "hamlet", "name": "Hamlet with a zero", "population": "0"}, 26.54, 41.37),
    ])
    table = people.places_table(feats, TYPES, METRIC).set_index("id")
    assert table.at["node-1", "people"] == 1234 and table.at["node-1", "label"] == "Observed"
    assert table.at["node-1", "source"] == "OpenStreetMap population tag"
    assert pd.isna(table.at["node-2", "people"]), "no tag: unknown, not 300"
    assert "unknown" in table.at["node-2", "source"] and "no default" in table.at["node-2", "source"]
    assert pd.isna(table.at["node-3", "people"]), "a zero is no number, and no default takes its place"
    assert "Assumed" not in set(table["label"]), "nothing here is assumed: a number is from the tag or is missing"
    assert (table["people"].dropna() > 0).all()
    # In the file an unknown number is an empty value, never zero and never a text.
    tied = table.reset_index().assign(junction=["a", "b", "c"])
    assert [p["people"] for p in build_scenario.places_file(tied)] == [1234, None, None]


def test_a_population_tag_that_is_not_a_plain_number_is_not_read():
    # Joining the digits of such a tag would give a wrong number with the label Observed.
    # "15.000" is fifteen thousand in Greek and Bulgarian writing: it must not be read as 15.
    for tag in ["4258 (2021)", "500-600", "12e3", "1.234", "about 300", "", None, float("nan"), "0", "1,23",
                "15.000", "2.000", "1234.00"]:
        assert people.people_from_tag(tag) is None, tag
    for tag, number in [("1234", 1234), ("1 234", 1234), ("1,234", 1234), ("12,345,678", 12345678), (1234, 1234),
                        (1234.0, 1234), ("1234.0", 1234)]:
        assert people.people_from_tag(tag) == number, tag
    feats = hand_made_places([("node", 1, {"place": "village", "name": "Dated", "population": "4258 (2021)"}, 26.5, 41.35)])
    row = people.places_table(feats, TYPES, METRIC).iloc[0]
    assert pd.isna(row["people"]), "not 42,582,021 people, and no default either: unknown"


def test_a_place_drawn_twice_is_counted_once():
    feats = hand_made_places([
        ("node", 1, {"place": "village", "name": "Twice", "population": None}, 26.5000, 41.3500),
        ("way", 2, {"place": "village", "name": "Twice", "population": "552"}, 26.5010, 41.3505),
        ("way", 3, {"place": "hamlet", "name": None, "population": None}, 26.6000, 41.4000),
        ("node", 4, {"place": "hamlet", "name": "Named hamlet", "population": None}, 26.6010, 41.4005),
    ])
    table = people.places_table(feats, TYPES, METRIC)
    assert list(table["id"]) == ["node-4", "way-2"], "the entry with a number wins, then the entry with a name"


def test_a_place_gets_its_nearest_junction():
    feats = hand_made_places([("node", 1, {"place": "village", "name": "V", "population": "10"}, 26.5000, 41.3500)])
    table = people.places_table(feats, TYPES, METRIC)
    here = table.iloc[0]
    junctions = pd.DataFrame({"id": ["near", "far"], "x": [here["x"] + 30, here["x"] + 900],
                              "y": [here["y"] + 40, here["y"]]})
    tied = people.tie_to_junctions(table, junctions)
    assert tied.iloc[0]["junction"] == "near" and tied.iloc[0]["junction_m"] == 50.0


# ---------------------------------------------------------------- the population grid

def hand_made_grid(folder):
    """A grid of 2 rows and 4 columns of 100 m cells, in the metric coordinate system itself.

    Row at the top:    10  20  30  40
    Row at the bottom:  1   2   -   4      ("-" is a cell with no data)
    Output: (the path of the file; the two places; the study area in longitude and latitude).
    West stands in the middle of the first column, East in the middle of the last, Far 5 km to the north.
    The study area covers the first three columns: the last column (40 and 4) lies outside it.
    """
    path = folder / "grid.tif"
    values = np.array([[10, 20, 30, 40], [1, 2, -200, 4]], dtype="float32")
    with rasterio.open(path, "w", driver="GTiff", height=2, width=4, count=1, dtype="float32", crs=METRIC,
                       transform=from_origin(X0, Y0 + 200, 100, 100), nodata=-200) as out:
        out.write(values, 1)
    places = pd.DataFrame({
        "id": ["west", "east", "far"], "x": [X0 + 50, X0 + 350, X0 + 150], "y": [Y0 + 100, Y0 + 100, Y0 + 5100],
        "people": [np.nan, 500.0, np.nan], "label": ["Observed"] * 3,
        "source": ["no tag", "OpenStreetMap population tag", "no tag"]})
    area = gpd.GeoSeries([box(X0, Y0, X0 + 300, Y0 + 200)], crs=METRIC).to_crs("EPSG:4326").iloc[0]
    return path, places, area


def test_each_grid_cell_goes_to_its_nearest_place_and_only_inside_the_area(tmp_path):
    path, places, area = hand_made_grid(tmp_path)
    share, total, cells = people.grid_people_by_place(places, str(path), area, METRIC)
    # Columns 1 and 2 are nearer to West (10 + 1 + 20 + 2); column 3 is nearer to East (30; its other cell
    # has no data). Column 4 is outside the study area. Far is nearest to no cell.
    assert list(share) == [33.0, 30.0, 0.0]
    assert (total, cells) == (63.0, 5), "the cell without data and the cells outside the area are not counted"


def test_only_a_place_without_a_tag_takes_the_grid_and_an_empty_share_stays_unknown(tmp_path):
    path, places, area = hand_made_grid(tmp_path)
    share, _, _ = people.grid_people_by_place(places, str(path), area, METRIC)
    spec = {"name": "A hand-made grid", "label": "Modelled", "source": "Made up for this test"}
    table, summary = people.fill_from_grid(places, share, spec)
    table = table.set_index("id")
    assert table.at["west", "people"] == 33 and table.at["west", "label"] == "Modelled"
    assert "nearer to this place than to any other" in table.at["west", "source"]
    assert table.at["east", "people"] == 500 and table.at["east", "label"] == "Observed", "a tag is kept"
    assert pd.isna(table.at["far", "people"]), "no people in its cells: unknown, never zero"
    assert "has no people in the cells nearest" in table.at["far", "source"]
    assert summary["grid_people_in_study_area"] == 63 and summary["label"] == "Modelled"
    assert (summary["places_filled_from_the_grid"], summary["people_filled_from_the_grid"]) == (1, 33)
    assert summary["places_still_without_a_number"] == 1
    assert (summary["their_people_by_tag"], summary["their_people_by_grid"]) == (500, 30)
    assert pd.isna(places.loc[0, "people"]), "the table handed in is not changed"


# ---------------------------------------------------------------- the files

def test_an_option_names_only_pieces_that_touch_water():
    pieces = pd.DataFrame({"id": ["a", "b", "c"], "names": [("Bypass street",), ("Bypass street",), ()],
                           "refs": [(), (), ("51",)]})
    options = [
        {"id": "wait", "name": "Wait", "steps": [{"name": "No action", "set": [], "days": None,
                                                 "label": "Assumed", "source": "a test"}]},
        {"id": "bypass", "name": "Bypass", "steps": [{"name": "Open", "days": None, "label": "Assumed",
                                                     "source": "a test",
                                                     "set": [{"status": "open", "where": {"name": "Bypass street"}}]}]},
    ]
    out = build_scenario.options_file(options, pieces, wet_ids={"a", "c"})
    assert out[0]["steps"][0]["set"] == {}
    assert out[1]["steps"][0]["set"] == {"a": "open"}, "piece b has the name but touches no water"


def test_a_count_is_put_on_the_nearest_piece_of_its_road():
    pieces = gpd.GeoDataFrame({
        "id": ["51-south", "51-north", "other"], "section": ["51-south", "51-north", "other"],
        "road_type": ["trunk", "trunk", "tertiary"], "name": [None, None, "Side road"],
        "names": [(), (), ("Side road",)], "refs": [("51",), ("51", "E85"), ()]},
        geometry=[LineString([(X0, Y0), (X0, Y0 + 1000)]), LineString([(X0, Y0 + 1000), (X0, Y0 + 9000)]),
                  LineString([(X0 + 10, Y0 + 4700), (X0 + 500, Y0 + 4700)])], crs=METRIC)
    places = pd.DataFrame({"name": ["South town", "North village"], "name_local": ["Южен град", "Северно село"],
                           "people": [5000, 300], "x": [X0 + 200, X0 + 200], "y": [Y0 + 400, Y0 + 9000]})
    counts = [{"station": "1", "where": "At the south town", "road": "51", "near": {"place": "Южен град"},
               "vehicles_per_day": 2000, "by_class": None, "year": 2016, "month": "February", "label": "Observed",
               "source": "a test", "use": "fit"},
              {"station": "2", "where": "Between the two", "road": "51", "near": {"between": ["South town", "North village"]},
               "vehicles_per_day": 5000, "by_class": None, "year": 2015, "month": "December", "label": "Observed",
               "source": "a test", "use": "fit"}]
    out = build_scenario.counts_file(counts, "Derived; to verify", pieces, places)
    assert [c["section"] for c in out] == ["51-south", "51-north"], "never the side road, although it is nearer"
    assert all(c["place_label"] == "Derived; to verify" and c["label"] == "Observed" for c in out)
    with pytest.raises(ValueError):
        build_scenario.counts_file([dict(counts[0], near={"place": "Nowhere"})], "x", pieces, places)


def test_a_count_at_a_bypass_is_not_put_on_the_street_through_the_town():
    # Road 51 is both the street through the town (secondary) and the bypass 1 km to the west (trunk).
    # The town's centre lies on the street, so "the nearest piece of road 51" alone picks the street.
    pieces = gpd.GeoDataFrame({
        "id": ["town-street", "bypass-stub", "bypass"], "section": ["town-street", "bypass-stub", "bypass"],
        "road_type": ["secondary", "trunk", "trunk"], "name": ["Main street", None, None],
        "length_m": [900.0, 4.0, 1500.0], "names": [("Main street",), (), ()],
        "refs": [("51",), ("51", "A21"), ("51", "A21")]},
        geometry=[LineString([(X0, Y0), (X0, Y0 + 900)]), LineString([(X0 - 1000, Y0 + 400), (X0 - 1000, Y0 + 404)]),
                  LineString([(X0 - 1000, Y0 + 404), (X0 - 1000, Y0 + 1904)])], crs=METRIC)
    places = pd.DataFrame({"name": ["Town"], "name_local": ["Град"], "people": [4000], "x": [X0 + 50], "y": [Y0 + 400]})
    count = {"station": "32", "where": "Road 51 at the town bypass", "road": "51", "near": {"place": "Town"},
             "vehicles_per_day": 2137, "by_class": None, "year": 2016, "month": "February", "label": "Observed",
             "source": "a test", "use": "fit"}
    assert build_scenario.counts_file([count], "Derived; to verify", pieces, places)[0]["section"] == "town-street"
    on_trunk = dict(count, road_types=["trunk"])
    assert build_scenario.counts_file([on_trunk], "Derived; to verify", pieces, places)[0]["section"] == "bypass-stub"
    out = build_scenario.counts_file([dict(on_trunk, min_length_m=100, use_note="why",
                                           range_vehicles_per_day=[2000, 3600])], "Derived; to verify", pieces, places)[0]
    assert out["section"] == "bypass", "not the stub of 4 m at the junction"
    assert "of road type trunk" in out["placed"] and "at least 100 m long" in out["placed"]
    assert out["use_note"] == "why" and out["range_vehicles_per_day"] == [2000, 3600]
    with pytest.raises(ValueError, match="road type motorway"):
        build_scenario.counts_file([dict(count, road_types=["motorway"])], "x", pieces, places)


def test_the_main_town_is_the_one_the_recipe_names():
    places = pd.DataFrame({"id": ["node-1", "node-2", "node-3"], "name": ["Big city", "Real town", "Real town"],
                           "name_local": ["Голям град", "Истински град", "Истински град"],
                           "people": [20000, 15246, 40], "label": ["Assumed", "Observed", "Assumed"]})
    town, note = build_scenario.main_town_of(places, "Real town")
    assert town == "node-2" and "named in the recipe" in note, "of two places with one name, the larger"
    assert build_scenario.main_town_of(places, "Истински град")[0] == "node-2"
    # Without a name the largest place is taken, and the note says that an assumed number decided.
    town, note = build_scenario.main_town_of(places)
    assert town == "node-1" and "not named in the recipe" in note and "Assumed" in note
    with pytest.raises(ValueError):
        build_scenario.main_town_of(places, "Nowhere")


def test_parallel_pieces_and_loops_are_counted_for_the_notes():
    pieces = pd.DataFrame({"from": ["a", "b", "a", "c", "c"], "to": ["b", "a", "c", "c", "d"]})
    note = build_scenario.parallel_note(pieces)
    assert note is not None
    assert "1 pairs of junctions are joined by more than one piece (2 pieces" in note
    assert "1 pieces start and end at the same junction" in note
    assert build_scenario.parallel_note(pd.DataFrame({"from": ["a", "b"], "to": ["b", "c"]})) is None


def test_an_unknown_value_is_written_as_empty():
    assert build_scenario.plain({"a": float("nan"), "b": np.float32(1.5), "c": (np.int64(2), None)}) == \
        {"a": None, "b": 1.5, "c": [2, None]}
    text = build_scenario.pretty({"rows": [{"deep_m": None}]}, 2)
    assert '"deep_m": null' in text

# ---- The window of the population grid (29 Nov 2026) ----

def test_the_window_of_the_grid_covers_the_last_column_and_row():
    """A window in decimal cells is widened to whole cells on every side: the
    start goes down and the END goes up. Rounding the start and the length
    separately lost one column of the Gabrovo area (its cells held no people)."""
    from rasterio.windows import Window

    covered = people.covering_window(Window(10.7, 20.3, 5.4, 7.6))
    assert (covered.col_off, covered.row_off) == (10, 20)
    # The window ends at column 16.1 and row 27.9: the cells 16 and 27 are touched.
    assert covered.col_off + covered.width == 17
    assert covered.row_off + covered.height == 28
    # A window that already lies on whole cells stays as it is.
    whole = people.covering_window(Window(3, 4, 5, 6))
    assert (whole.col_off, whole.row_off, whole.width, whole.height) == (3, 4, 5, 6)
    # The case that was lost: the start rounds down, the length alone would round to the nearest.
    lost = people.covering_window(Window(1088.8426, 8732.6526, 409.0955, 390.8136))
    assert lost.col_off + lost.width - 1 == 1497
    assert lost.row_off + lost.height - 1 == 9123
