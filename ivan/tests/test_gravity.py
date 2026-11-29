"""Tests of the gravity estimate (ivan/engine/gravity.py, requirement C4, decision 023).

A toy road: J1 - J2 - J3 - J4, sections s12, s23, s34 of 1 km each at 60 km/h. Places A at J1 (100 people),
B at J2 (100), C at J4 (200). The values are toy values for the tests, not data.
Run: python3 -m unittest ivan/tests/test_gravity.py
"""
import math
import unittest

from ivan.engine.gravity import fit_beta, gravity_corridors, mean_trip_km


def network():
    junctions = [{"id": f"J{n}"} for n in range(1, 5)]
    pieces = [
        {"from": f"J{n}", "to": f"J{n + 1}", "length_m": 1000, "speed_kmh": 60, "section": f"s{n}{n + 1}"}
        for n in range(1, 4)
    ]
    return {"junctions": junctions, "pieces": pieces}


def places(extra=()):
    rows = [
        {"id": "A", "junction": "J1", "people": 100},
        {"id": "B", "junction": "J2", "people": 100},
        {"id": "C", "junction": "J4", "people": 200},
    ]
    return rows + list(extra)


def settings(low=1.6, likely=1.8, high=2.0):
    return {
        "car_trips_per_resident_per_day": {"low": 0.5, "likely": 0.5, "high": 0.5},
        "mean_trip_km": {"low": low, "likely": likely, "high": high},
        "slow_speed_kmh": {"likely": 20},
    }


# Road km between the places of the toy road, for the fitting tests. With no fall-off the mean trip is
# 2.25 km; with every trip to the nearest place it is 1.5 km. A fit is possible only in between.
DISTANCES = {"A": {"B": 1.0, "C": 3.0}, "B": {"A": 1.0, "C": 2.0}, "C": {"A": 3.0, "B": 2.0}}
PEOPLE = {"A": 100, "B": 100, "C": 200}


class FitTest(unittest.TestCase):
    def test_the_fitted_parameter_gives_the_target_mean(self):
        beta, reached = fit_beta(DISTANCES, PEOPLE, 1.8)
        self.assertTrue(reached)
        self.assertGreater(beta, 0)
        self.assertAlmostEqual(mean_trip_km(DISTANCES, PEOPLE, beta), 1.8, places=6)

    def test_a_mean_shorter_than_the_nearest_place_is_refused(self):
        # No beta gives 1.2 km here; the old search "found" one by letting a place drop out of the mean.
        with self.assertRaises(ValueError):
            fit_beta(DISTANCES, PEOPLE, 1.2)

    def test_a_large_beta_keeps_every_place_in_the_mean(self):
        self.assertAlmostEqual(mean_trip_km(DISTANCES, PEOPLE, 2000), 1.5)

    def test_a_mean_longer_than_the_area_allows_gives_no_fall_off(self):
        # With no fall-off at all the mean is the longest this area can give; a longer target cannot be met.
        beta, reached = fit_beta(DISTANCES, PEOPLE, 100.0)
        self.assertEqual(beta, 0.0)
        self.assertFalse(reached)


class CorridorTest(unittest.TestCase):
    def build(self, touched=("s12", "s23", "s34"), extra_places=(), traffic=()):
        return gravity_corridors(network(), places(extra_places), settings(), set(touched), list(traffic))

    def test_every_place_sends_its_trip_rate(self):
        # The production constraint: the trips that leave A, over all its pairs, are 0.5 x 100.
        rows, about = self.build()
        beta = about["beta"]["likely"]
        weights = {j: PEOPLE[j] * math.exp(-beta * km) for j, km in DISTANCES["A"].items()}
        sent = sum(50 * weight / sum(weights.values()) for weight in weights.values())
        self.assertAlmostEqual(sent, 50.0)
        self.assertEqual(about["trips_per_day"], 0.5 * 400)
        total = sum(row["vehicles_per_day"]["value"] for row in rows)
        self.assertAlmostEqual(total, 0.5 * 400)  # every pair crosses a touched section here

    def test_a_place_with_unknown_people_is_left_out(self):
        rows, about = self.build(extra_places=[{"id": "D", "junction": "J3", "people": None}])
        self.assertEqual(about["places_left_out"], ["D"])
        self.assertFalse(any("D" in (row["from"], row["to"]) for row in rows))

    def test_only_pairs_whose_route_crosses_a_touched_section(self):
        rows, _ = self.build(touched=["s34"])
        self.assertEqual(sorted((row["from"], row["to"]) for row in rows), [("A", "C"), ("B", "C")])

    def test_each_row_is_modelled_with_a_range(self):
        rows, _ = self.build()
        for row in rows:
            vehicles = row["vehicles_per_day"]
            self.assertLessEqual(vehicles["low"], vehicles["value"])
            self.assertLessEqual(vehicles["value"], vehicles["high"])
            self.assertEqual(row["kind"], "gravity")
            self.assertEqual(row["label"], "Modelled")

    def test_the_flow_on_a_counted_corridor_is_written_as_a_check(self):
        counted = {"id": "count-ab", "from": "A", "to": "B", "vehicles_per_day": {"value": 70}}
        rows, about = self.build(traffic=[counted])
        both_ways = {(row["from"], row["to"]): row["vehicles_per_day"]["value"] for row in rows}
        # A - B is one section, s12; the pairs A - B and A - C drive over it.
        expected = both_ways[("A", "B")] + both_ways[("A", "C")]
        check = about["checks"][0]
        self.assertEqual(check["corridor"], "count-ab")
        self.assertAlmostEqual(check["modelled_vehicles_per_day"], expected)
        self.assertEqual(check["counted_vehicles_per_day"], 70)


if __name__ == "__main__":
    unittest.main()
