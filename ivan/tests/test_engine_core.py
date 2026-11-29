"""Tests of the engine's core: the status of a section (rule P1) and the cost of one state (C1-C4, C12).

Data in:  the team's worked example (docs/spec/2026-11-28-technical-proposal-refined.md, section 6), typed
          here as a small network. All its numbers are illustrative and Assumed.
Run:      python3 -m unittest ivan/tests/test_engine_core.py     (from the repository root)

The expected figures are those of contracts/worked-example.results.json, worked out by hand:
  both crossings closed          500 vehicles a day with no route, 700 people cut off, 21,000 EUR exposed
  X1 open, X2 closed             A-C goes via B: +10 min, +7 km  ->  400 EUR lost time, 420 EUR extra km
  X1 closed, X2 open             A-B goes via C: +20 min, +13 km -> 1,200 and 1,170
  X1 slow (temporary), X2 closed A-B +15 min; A-C via B +25 min, +7 km -> 1,900 and 420
  X1 slow, X2 open               A-B +15 min -> 900 and 0
"""
import unittest

from ivan.engine.cost import state_cost
from ivan.engine.status import section_status

NETWORK = {
    "junctions": [{"id": "A"}, {"id": "B"}, {"id": "C"}],
    "pieces": [
        {"id": "ab", "from": "A", "to": "B", "length_m": 12000, "speed_kmh": 48, "section": "X1"},
        {"id": "ac", "from": "A", "to": "C", "length_m": 15000, "speed_kmh": 45, "section": "X2"},
        {"id": "bc", "from": "B", "to": "C", "length_m": 10000, "speed_kmh": 40, "section": "BC"},
    ],
}
PLACES = [
    {"id": "A", "name": "Town A", "junction": "A", "people": None},
    {"id": "B", "name": "Village B", "junction": "B", "people": 400},
    {"id": "C", "name": "Village C", "junction": "C", "people": 300},
]
TRAFFIC = [
    {"corridor": "AB", "from": "A", "to": "B", "vehicles_per_day": 300},
    {"corridor": "AC", "from": "A", "to": "C", "vehicles_per_day": 200},
    {"corridor": "BC", "from": "B", "to": "C", "vehicles_per_day": 50},
]
SETTINGS = {
    "value_of_time_eur_per_person_hour": 12,
    "cost_per_km_eur_per_car": 0.30,
    "people_per_car": 1,
    "slow_speed_kmh": 24,
    "output_per_person_per_day_eur": 30,
}


def cost(x1, x2):
    statuses = {"X1": x1, "X2": x2, "BC": "open"}
    return state_cost(NETWORK, statuses, TRAFFIC, PLACES, "A", SETTINGS)


def by_corridor(result):
    return {row["corridor"]: row for row in result["corridors"]}


class SectionStatus(unittest.TestCase):
    """Rule P1 of docs/SPEC.md, one test for each step."""

    def water(self, **changes):
        row = {"under_water_m": 0, "deep_m": 0, "evidence": "observed", "bridge_over_water": False}
        row.update(changes)
        return row

    def test_a_report_decides_before_anything_else(self):
        row = self.water(under_water_m=500, deep_m=500)
        self.assertEqual(section_status(row, "real", report="open"), "confirmed_open")
        self.assertEqual(section_status(self.water(), "real", report="closed"), "confirmed_closed")

    def test_a_bridge_over_the_water_is_unclear(self):
        self.assertEqual(section_status(self.water(under_water_m=500, deep_m=500, bridge_over_water=True), "real"), "unclear")

    # The bridge rule by length (code audit of 29 Nov 2026, finding 5, written first by gpenchev on the branch
    # finish-plan; taken by Ivan's word on 29 Nov). A bridge is unclear when 20 m or more of water are at it, or
    # when the water covers all of it; a bridge that only touches the water at one end follows the 20 m rule.
    def test_a_bridge_that_touches_the_water_at_one_end_follows_the_twenty_metre_rule(self):
        touching = self.water(under_water_m=6.8, deep_m=6.8, bridge_over_water=True)
        self.assertEqual(section_status(touching, "real", length_m=167.6), "open")

    def test_a_bridge_that_lies_wholly_in_the_water_is_unclear_even_when_it_is_short(self):
        wholly = self.water(under_water_m=12.1, deep_m=12.1, bridge_over_water=True)
        self.assertEqual(section_status(wholly, "real", length_m=12.2), "unclear")

    def test_a_bridge_with_twenty_metres_in_the_water_is_unclear(self):
        row = self.water(under_water_m=20, deep_m=20, bridge_over_water=True)
        self.assertEqual(section_status(row, "real", length_m=167.6), "unclear")

    def test_a_bridge_of_unknown_length_stays_unclear(self):
        touching = self.water(under_water_m=6.8, deep_m=6.8, bridge_over_water=True)
        self.assertEqual(section_status(touching, "real"), "unclear")

    def test_the_river_of_a_modelled_flood_under_a_bridge_counts_as_water_at_the_bridge(self):
        # A flood map gives the river in its channel apart from water on the road (river_cell_m). 73.4 m of an
        # 83.4 m bridge stand over that river: the map does not say whether the deck is clear.
        over_the_river = self.water(under_water_m=0.0, deep_m=0.0, river_cell_m=73.4, bridge_over_water=True, evidence="modelled")
        self.assertEqual(section_status(over_the_river, "hypothetical", length_m=83.4), "unclear")
        beside_it = self.water(under_water_m=0.0, deep_m=0.0, river_cell_m=5.0, bridge_over_water=True, evidence="modelled")
        self.assertEqual(section_status(beside_it, "hypothetical", length_m=83.4), "open")

    def test_water_that_only_the_model_shows_is_unclear_in_a_real_event(self):
        row = self.water(under_water_m=200, deep_m=200, evidence="modelled")
        self.assertEqual(section_status(row, "real"), "unclear")

    def test_modelled_water_follows_the_depth_rule_in_a_hypothetical_scenario(self):
        row = self.water(under_water_m=200, deep_m=200, evidence="modelled")
        self.assertEqual(section_status(row, "hypothetical"), "closed")

    def test_twenty_metres_of_deep_water_close_a_section(self):
        self.assertEqual(section_status(self.water(under_water_m=50, deep_m=20), "real"), "closed")

    def test_water_with_no_known_depth_closes_a_section(self):
        self.assertEqual(section_status(self.water(under_water_m=20, deep_m=None), "real"), "closed")

    def test_shallow_water_makes_a_section_slow(self):
        self.assertEqual(section_status(self.water(under_water_m=50, deep_m=19), "real"), "slow")

    def test_water_of_unknown_depth_is_never_read_as_shallow(self):
        """Rule P1, step 3: the under_water_m - depth_known_m metres have no known depth (flood.json of Evros,
        field depth_known_m); they count with the deep metres, never with the shallow ones."""
        def status(**changes):
            return section_status(self.water(**changes), "real")
        self.assertEqual(status(under_water_m=201.7, deep_m=0.0, depth_known_m=84.7), "closed")
        self.assertEqual(status(under_water_m=50, deep_m=0.0, depth_known_m=50), "slow")
        self.assertEqual(status(under_water_m=30, deep_m=10, depth_known_m=15), "closed")   # 10 deep + 15 unknown
        # A row without the field (the worked example's) keeps today's reading.
        self.assertEqual(status(under_water_m=201.7, deep_m=0.0), "slow")

    def test_less_than_twenty_metres_under_water_stays_open(self):
        self.assertEqual(section_status(self.water(under_water_m=19, deep_m=19), "real"), "open")
        self.assertEqual(section_status(None, "real"), "open")

    def test_unknown_metres_are_unclear_never_open(self):
        self.assertEqual(section_status(self.water(under_water_m=None, deep_m=None), "real"), "unclear")


class CostOfAState(unittest.TestCase):
    """The five states of the worked example."""

    def test_nothing_closed_costs_nothing(self):
        result = cost("open", "open")
        self.assertEqual(result["totals"]["detour_cost_eur"], 0)
        self.assertEqual(result["totals"]["vehicles_per_day_with_no_route"], 0)
        self.assertEqual(result["totals"]["people_cut_off"], 0)

    def test_both_closed_cuts_off_two_villages_and_prices_nothing(self):
        totals = cost("closed", "closed")["totals"]
        self.assertEqual(totals["vehicles_per_day_with_no_route"], 500)
        self.assertEqual(totals["people_cut_off"], 700)
        self.assertEqual(totals["output_exposed_eur_per_day"], 21000)
        self.assertEqual(totals["detour_cost_eur"], 0)

    def test_x2_closed_sends_a_to_c_through_b(self):
        result = cost("open", "closed")
        row = by_corridor(result)["AC"]
        self.assertAlmostEqual(row["extra_minutes"], 10)
        self.assertAlmostEqual(row["extra_km"], 7)
        self.assertAlmostEqual(row["lost_time_eur"], 400)
        self.assertAlmostEqual(row["extra_km_eur"], 420)
        self.assertAlmostEqual(result["totals"]["detour_cost_eur"], 820)

    def test_x1_closed_sends_a_to_b_through_c(self):
        totals = cost("closed", "open")["totals"]
        self.assertAlmostEqual(totals["lost_time_eur"], 1200)
        self.assertAlmostEqual(totals["extra_km_eur"], 1170)
        self.assertEqual(totals["people_cut_off"], 0)

    def test_a_slow_x1_with_x2_closed(self):
        totals = cost("slow", "closed")["totals"]
        self.assertAlmostEqual(totals["lost_time_eur"], 1900)
        self.assertAlmostEqual(totals["extra_km_eur"], 420)

    def test_a_slow_x1_with_x2_open(self):
        totals = cost("slow", "open")["totals"]
        self.assertAlmostEqual(totals["lost_time_eur"], 900)
        self.assertAlmostEqual(totals["extra_km_eur"], 0)

    def test_an_unclear_section_counts_as_closed_until_a_report_arrives(self):
        self.assertEqual(cost("unclear", "unclear")["totals"], cost("closed", "closed")["totals"])
        self.assertEqual(cost("confirmed_open", "confirmed_closed")["totals"], cost("open", "closed")["totals"])

    def test_the_two_parts_add_up_to_the_total(self):
        totals = cost("slow", "closed")["totals"]
        self.assertAlmostEqual(totals["lost_time_eur"] + totals["extra_km_eur"], totals["detour_cost_eur"])

    def test_one_more_closed_road_never_means_fewer_lost_hours_or_fewer_cut_vehicles(self):
        """Requirement C8, on the states of the example."""
        one = cost("open", "closed")["totals"]
        two = cost("closed", "closed")["totals"]
        none = cost("open", "open")["totals"]
        self.assertGreaterEqual(one["lost_time_eur"], none["lost_time_eur"])
        self.assertGreaterEqual(two["vehicles_per_day_with_no_route"], one["vehicles_per_day_with_no_route"])

    def test_a_corridor_with_unknown_traffic_gets_no_euros(self):
        traffic = [{"corridor": "AC", "from": "A", "to": "C", "vehicles_per_day": None}]
        result = state_cost(NETWORK, {"X1": "open", "X2": "closed", "BC": "open"}, traffic, PLACES, "A", SETTINGS)
        row = result["corridors"][0]
        self.assertAlmostEqual(row["extra_minutes"], 10)
        self.assertIsNone(row["lost_time_eur"])
        self.assertIsNone(result["totals"]["detour_cost_eur"])

    def test_a_cut_corridor_with_unknown_traffic_makes_the_vehicles_with_no_route_unknown(self):
        """Requirement D8: missing stays missing. 300 known vehicles are cut, plus an unknown number."""
        traffic = [dict(TRAFFIC[0]), {"corridor": "AC", "from": "A", "to": "C", "vehicles_per_day": None}]
        result = state_cost(NETWORK, {"X1": "closed", "X2": "closed", "BC": "open"}, traffic, PLACES, "A", SETTINGS)
        self.assertIsNone(result["totals"]["vehicles_per_day_with_no_route"])

    def test_people_cut_off_whom_no_counted_corridor_covers_leave_the_vehicles_unknown(self):
        """Both crossings closed cut off B and C, but the one counted corridor, B - C, still has its road: no
        count covers the trips of the people cut off, so the vehicles with no route are unknown, not 0. The
        gravity line keeps its own figure (the A - C model row is cut: 1,000)."""
        traffic = [dict(TRAFFIC[2]), {"corridor": "AC-model", "from": "A", "to": "C", "vehicles_per_day": 1000,
                                      "modelled": True}]
        both = state_cost(NETWORK, {"X1": "closed", "X2": "closed", "BC": "open"}, traffic, PLACES, "A", SETTINGS)
        self.assertEqual(both["totals"]["people_cut_off"], 700)
        self.assertIsNone(both["totals"]["vehicles_per_day_with_no_route"])
        self.assertEqual(both["totals"]["modelled"]["vehicles_per_day_with_no_route"], 1000)
        # With nobody cut off, no corridor cut still means 0.
        one = state_cost(NETWORK, {"X1": "closed", "X2": "open", "BC": "open"}, traffic[:1], PLACES, "A", SETTINGS)
        self.assertEqual(one["totals"]["people_cut_off"], 0)
        self.assertEqual(one["totals"]["vehicles_per_day_with_no_route"], 0)

    def test_a_modelled_corridor_has_its_own_line_and_never_enters_the_counted_one(self):
        """Requirement C4, decision 023: the gravity line stands apart."""
        statuses = {"X1": "open", "X2": "closed", "BC": "open"}
        counted = state_cost(NETWORK, statuses, TRAFFIC, PLACES, "A", SETTINGS)["totals"]
        modelled_row = {"corridor": "AC-model", "from": "A", "to": "C", "vehicles_per_day": 1000, "modelled": True}
        both = state_cost(NETWORK, statuses, TRAFFIC + [modelled_row], PLACES, "A", SETTINGS)["totals"]
        self.assertEqual(both["detour_cost_eur"], counted["detour_cost_eur"])
        self.assertIsNone(counted["modelled"])
        # A - C via B: +10 min, +7 km for 1,000 vehicles: 2,000 EUR lost time, 2,100 EUR extra km.
        self.assertAlmostEqual(both["modelled"]["lost_time_eur"], 2000)
        self.assertAlmostEqual(both["modelled"]["extra_km_eur"], 2100)
        self.assertEqual(both["modelled"]["vehicles_per_day_with_no_route"], 0)


if __name__ == "__main__":
    unittest.main()
