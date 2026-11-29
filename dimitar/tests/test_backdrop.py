"""The optional backdrop of the map (relief, rivers, lakes, woods), on hand-made cases.

No test here needs the internet or a raw download. The last test reads the file that
the step wrote for the page, if it is there.

Run from the repository folder:  python -I -X utf8 -m pytest dimitar/tests -q -p no:cacheprovider
"""

import json
import sys
from collections import namedtuple
from pathlib import Path

import pytest
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dimitar" / "data"))

import backdrop  # noqa: E402

Bounds = namedtuple("Bounds", "left bottom right top")


def way(points, **tags):
    return {"type": "way", "tags": tags, "geometry": [{"lon": x, "lat": y} for x, y in points]}


def test_the_area_is_the_drawn_roads_with_a_margin_cut_to_the_tile():
    map_file = {"sections": {"a": [[26.2, 41.2], [26.4, 41.5]]}}
    west, south, east, north = backdrop.area_of(map_file, Bounds(26.0, 41.0, 27.0, 42.0))
    assert (west, east) == pytest.approx((26.1, 26.5)) and (south, north) == pytest.approx((41.1, 41.6))
    # A tile that ends inside the margin cuts the box; a tile elsewhere is refused.
    assert backdrop.area_of(map_file, Bounds(26.15, 41.0, 27.0, 41.55))[0::3] == pytest.approx((26.15, 41.55))
    with pytest.raises(ValueError, match="does not cover"):
        backdrop.area_of(map_file, Bounds(30.0, 41.0, 31.0, 42.0))


def test_only_a_closed_way_is_an_area_and_a_relation_is_joined_from_its_outer_parts():
    square = [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]
    assert len(backdrop.rings_of(way(square))) == 1
    assert backdrop.rings_of(way(square[:-1])) == [], "an open line is no area"
    relation = {"type": "relation", "members": [
        {"role": "outer", "geometry": [{"lon": x, "lat": y} for x, y in square[:3]]},
        {"role": "outer", "geometry": [{"lon": x, "lat": y} for x, y in square[2:]]},
        {"role": "inner", "geometry": [{"lon": 5, "lat": 5}, {"lon": 6, "lat": 6}]},
    ]}
    joined = backdrop.rings_of(relation)
    assert len(joined) == 1 and joined[0].area == pytest.approx(1.0)


def test_a_small_area_is_left_out_and_numbers_are_rounded_to_about_a_metre():
    big = Polygon([(26.0, 41.0), (26.1234567, 41.0), (26.1234567, 41.1), (26.0, 41.1)])
    tiny = Polygon([(26.0, 41.0), (26.0001, 41.0), (26.0001, 41.0001), (26.0, 41.0001)])
    rings = backdrop.as_rings(big, backdrop.SMALLEST_WOOD_DEG2)
    assert len(rings) == 1 and [26.12346, 41.0] in rings[0]
    assert backdrop.as_rings(tiny, backdrop.SMALLEST_WOOD_DEG2) == []


def test_rivers_lakes_and_woods_are_sorted_by_their_tags_and_cut_to_the_box(tmp_path):
    lake = [(26.20, 41.20), (26.21, 41.20), (26.21, 41.21), (26.20, 41.21), (26.20, 41.20)]
    wood = [(26.30, 41.30), (26.34, 41.30), (26.34, 41.34), (26.30, 41.34), (26.30, 41.30)]
    answer = {"elements": [
        way([(26.0, 41.25), (26.9, 41.25)], waterway="river"),
        way([(26.0, 41.26), (26.9, 41.26)], waterway="stream"),
        way(lake, natural="water"),
        way(wood, landuse="forest"),
    ]}
    (tmp_path / "water.json").write_text(json.dumps(answer), encoding="utf-8")
    woods, waters, rivers = backdrop.land_and_water(tmp_path, (26.1, 41.1, 26.5, 41.6))
    assert len(woods) == 1 and len(waters) == 1
    assert rivers == [[[26.1, 41.25], [26.5, 41.25]]], "the river is cut to the box; a stream is not drawn"


def test_the_file_written_for_the_page_names_pictures_that_exist():
    file = backdrop.OUT_FILE
    if not file.exists():
        pytest.skip("the backdrop was not built here")
    everything = backdrop.read_existing()
    assert everything, "at least one scenario"
    for scenario, entry in everything.items():
        assert (backdrop.SCENARIOS / scenario / "map.json").exists(), scenario
        for look in ("light", "dark"):
            assert (backdrop.OUT_DIR.parent / entry["relief"][look]).exists(), entry["relief"][look]
        (south, west), (north, east) = entry["relief"]["bounds"]
        assert south < north and west < east
        assert "no number" in entry["note"] and "OpenStreetMap" in entry["credit"] and "Copernicus" in entry["credit"]
        assert file.stat().st_size < 2_000_000
