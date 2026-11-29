"""Tests of two fields the page reads from a date (ivan/engine/in_doubt.py): who is cut off only because unclear
road sections count as closed ("lead_in_doubt", on the totals of a date's own state), and where to find a road
section that has no name ("locator", on a row of `sections`).

Data in:  the small networks below are MADE-UP TEST DATA, drawn so that the answer can be read off by hand:
          a main town T, and places behind road sections that are closed or unclear. The place name "Sevlievo" and
          its 22,676 people are borrowed from the Gabrovo folder only so that the sentence reads like the real one;
          nothing here is a measurement. The class WorkedExample runs contracts/worked-example/.
Run:      python3 -m unittest ivan/tests/test_engine_page_fields_b.py     (from the repository root)
Only the standard library is needed.
"""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from ivan.engine.in_doubt import TRY_ONE_BY_ONE_AT_MOST, lead_in_doubt, locators
from ivan.engine.run import run
from ivan.tests.test_engine_run import CONTRACTS, folder_in_todays_form, read

DATE = "d1"


def piece(section, start, end, bridge=False, name=None, ref=None, road_type="secondary"):
    return {"id": section, "from": start, "to": end, "length_m": 1000, "speed_kmh": 60, "section": section,
            "bridge": bridge, "name": name, "ref": ref, "road_type": road_type}


def place(place_id, name, people, junction=None):
    return {"id": place_id, "name": name, "people": people, "junction": junction or place_id,
            "label": "Assumed", "source": "made-up test place"}


def engine_for(pieces, places, junctions=None):
    """A stand-in for ivan.engine.run._Run with only what in_doubt reads."""
    ids = {p["from"] for p in pieces} | {p["to"] for p in pieces}
    junctions = junctions or [{"id": j, "lat": 42.0, "lon": 25.0} for j in sorted(ids)]
    return SimpleNamespace(
        network={"junctions": junctions, "pieces": pieces}, places=places, scenario={"main_town": "T"},
        likely={"slow_speed_kmh": 20}, bridges={p["section"] for p in pieces if p["bridge"]})


# Sevlievo (S) hangs on two parallel bridges b1 and b2; the village V hangs on the road c.
PARALLEL = [piece("b1", "T", "S", bridge=True), piece("b2", "T", "S", bridge=True), piece("c", "T", "V")]
PARALLEL_PLACES = [place("T", "Town", None), place("S", "Sevlievo", 22676), place("V", "Village V", 100)]


def split(statuses, people, pieces=PARALLEL, places=PARALLEL_PLACES, label="Modelled"):
    """`people` is the date's people cut off as its state counts them, worked out by hand for each case."""
    engine = engine_for(pieces, places)
    return lead_in_doubt(engine, DATE, statuses, people, label)


class LeadInDoubt(unittest.TestCase):

    def test_a_town_behind_two_unclear_bridges_is_in_doubt_and_the_rest_firm(self):
        lead = split({"b1": "unclear", "b2": "unclear", "c": "closed"}, people=22776)
        self.assertEqual(lead["people_firm"], 100)
        self.assertEqual(lead["people_in_doubt"], 22676)
        self.assertEqual(lead["places"], [{"name": "Sevlievo", "people": 22676}])
        self.assertEqual(lead["more_places"], 0)
        self.assertEqual(lead["unclear_sections"], 2)
        self.assertEqual(lead["reason"], "Sevlievo is cut off only while 2 bridges stay unchecked.")

    def test_the_two_parts_add_up_to_the_people_cut_off(self):
        lead = split({"b1": "unclear", "b2": "unclear", "c": "closed"}, people=22776)
        self.assertEqual(lead["people_firm"] + lead["people_in_doubt"], 22776)

    def test_closed_sections_alone_make_the_town_firm(self):
        lead = split({"b1": "closed", "b2": "closed", "c": "unclear"}, people=22776)
        self.assertEqual((lead["people_firm"], lead["people_in_doubt"]), (22676, 100))
        self.assertEqual(lead["places"], [{"name": "Village V", "people": 100}])
        # c is not a bridge: a road section.
        self.assertEqual(lead["reason"], "Village V is cut off only while 1 road section stays unchecked.")

    def test_label_and_source(self):
        lead = split({"b1": "unclear", "b2": "unclear"}, people=22676, label="Modelled")
        self.assertEqual(lead["label"], "Modelled")
        self.assertIn("unclear", lead["source"])
        self.assertEqual(split({"b1": "unclear", "b2": "unclear"}, people=22676, label="Observed")["label"],
                         "Derived")

    def test_absent_without_an_unclear_section(self):
        self.assertIsNone(split({"b1": "closed", "b2": "closed"}, people=22676))

    def test_absent_when_nobody_is_in_doubt(self):
        # b1 is unclear, but b2 beside it is open, so Sevlievo has a route either way: only V (behind the
        # closed c) is cut off, and opening b1 changes nobody.
        self.assertIsNone(split({"b1": "unclear", "b2": "open", "c": "closed"}, people=100))

    def test_absent_when_the_people_cut_off_are_unknown(self):
        places = [place("T", "Town", None), place("S", "Sevlievo", None), place("V", "Village V", 100)]
        self.assertIsNone(split({"b1": "unclear", "b2": "unclear"}, places=places, people=None))

    def test_two_unclear_sections_in_a_row_give_no_count(self):
        # S is behind u1 then u2: opening either alone returns nobody, so no count of sections can be claimed.
        pieces = [piece("u1", "T", "M"), piece("u2", "M", "S"), piece("c", "T", "V")]
        lead = split({"u1": "unclear", "u2": "unclear"}, pieces=pieces, people=22676)
        self.assertEqual(lead["people_in_doubt"], 22676)
        self.assertEqual(lead["reason"], "Sevlievo is cut off only while unchecked road sections count as closed.")

    def test_several_places_are_listed_largest_first_five_at_most(self):
        pieces = [piece(f"u{n}", "T", f"P{n}") for n in range(7)]
        places = [place("T", "Town", None)] + [place(f"P{n}", f"Place {n}", 10 * (n + 1)) for n in range(7)]
        statuses = {f"u{n}": "unclear" for n in range(7)}
        lead = split(statuses, pieces=pieces, places=places, people=280)
        self.assertEqual([row["name"] for row in lead["places"]], ["Place 6", "Place 5", "Place 4", "Place 3",
                                                                   "Place 2"])
        self.assertEqual(lead["more_places"], 2)
        self.assertEqual(lead["reason"], "280 of these people are cut off only while 7 road sections stay unchecked.")

    def test_many_unclear_sections_are_not_tried_one_by_one(self):
        count = TRY_ONE_BY_ONE_AT_MOST + 1
        pieces = [piece(f"u{n}", "T", f"P{n}") for n in range(count)]
        places = [place("T", "Town", None)] + [place(f"P{n}", f"Place {n}", 1000) for n in range(count)]
        lead = split({f"u{n}": "unclear" for n in range(count)}, pieces=pieces, places=places, people=1000 * count)
        self.assertEqual(lead["unclear_sections"], count)
        self.assertEqual(lead["reason"], f"{1000 * count:,} of these people are cut off only while unchecked road "
                                         "sections count as closed.")

    def test_the_reason_is_at_most_110_characters(self):
        places = [place("T", "Town", None), place("S", "A place with a very long name " * 3, 22676),
                  place("V", "Village V", 100)]
        lead = split({"b1": "unclear", "b2": "unclear"}, places=places, people=22676)
        self.assertLessEqual(len(lead["reason"]), 110)
        self.assertEqual(lead["reason"], "22,676 of these people are cut off only while 2 bridges stay unchecked.")


class Locator(unittest.TestCase):
    # Two junctions 0.01 degrees of latitude apart (about 1.1 km); Lavara at the first, Far 0.2 degrees away.
    JUNCTIONS = [{"id": "A", "lat": 41.0, "lon": 26.0}, {"id": "B", "lat": 41.01, "lon": 26.0},
                 {"id": "F", "lat": 41.2, "lon": 26.0}, {"id": "G", "lat": 41.3, "lon": 26.0}]
    PLACES = [place("L", "Lavara", 753, junction="A"), place("F", "Far", 10, junction="F")]

    def find(self, pieces, sections):
        return locators({"junctions": self.JUNCTIONS, "pieces": pieces}, self.PLACES, sections)

    def test_an_unnamed_section_with_a_number_is_near_a_place_on_that_road(self):
        self.assertEqual(self.find([piece("s1", "A", "B", ref="51")], ["s1"]), {"s1": "near Lavara, road 51"})

    def test_without_a_number_the_class_is_named(self):
        self.assertEqual(self.find([piece("s1", "A", "B", road_type="trunk_link")], ["s1"]),
                         {"s1": "near Lavara, trunk link road"})

    def test_without_number_or_class_only_the_place(self):
        self.assertEqual(self.find([piece("s1", "A", "B", road_type=None)], ["s1"]), {"s1": "near Lavara"})

    def test_a_named_section_has_none(self):
        self.assertEqual(self.find([piece("s1", "A", "B", name="Main street")], ["s1"]), {"s1": None})

    def test_no_place_within_10_km_gives_none(self):
        # A section whose only piece lies at G: Far is 0.1 degrees (about 11 km) away, Lavara further.
        pieces = [piece("s1", "G", "G")]
        self.assertEqual(self.find(pieces, ["s1"]), {"s1": None})


class WorkedExample(unittest.TestCase):
    """contracts/worked-example/: X1 is confirmed closed, the bridge of X2 unclear; Village B (400) and Village C
    (300) are cut off, and with X2 open both have a route again."""

    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        folder = folder_in_todays_form(Path(temporary.name))
        cls.result = run(folder, read(CONTRACTS / "worked-example.settings.json"))

    def test_the_state_of_the_date_carries_lead_in_doubt(self):
        date = self.result["scenario"]["dates"][0]
        state = next(s for s in self.result["states"] if s["id"] == date["state"])
        lead = state["totals"]["lead_in_doubt"]
        self.assertEqual((lead["people_firm"], lead["people_in_doubt"]), (0, 700))
        self.assertEqual(lead["places"], [{"name": "Village B", "people": 400}, {"name": "Village C", "people": 300}])
        self.assertEqual(lead["reason"], "700 of these people are cut off only while 1 bridge stays unchecked.")

    def test_no_other_state_carries_it(self):
        own = {date["state"] for date in self.result["scenario"]["dates"]}
        for state in self.result["states"]:
            if state["id"] not in own:
                self.assertNotIn("lead_in_doubt", state["totals"], state["id"])

    def test_named_rows_have_no_locator(self):
        self.assertEqual({row["locator"] for row in self.result["sections"]}, {None})


if __name__ == "__main__":
    unittest.main()
