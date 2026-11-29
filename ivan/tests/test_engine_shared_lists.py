"""Tests of the shared-list form of a results file (ivan/engine/shared_lists.py).

Data in:  small results typed here by hand, and a few dozen random small results built from a fixed seed. None of
          them is a real scenario; the values are placeholders that only need to be equal or different.
Run:      python3 -m unittest ivan/tests/test_engine_shared_lists.py     (from the repository root)

What is checked: a value that stands in two or more states is stored once under "shared" and both states point to
it; a value that stands once stays where it is; "modelled" inside "totals" is shared the same way; expand(share(x))
gives back x, compared as JSON text so that key order counts; expand refuses an id that "shared" does not hold;
share refuses a file that is already shared; the command line writes one line and expands back to the engine's bytes.
"""
import copy
import json
import random
import tempfile
import unittest
from pathlib import Path

from ivan.engine import shared_lists
from ivan.engine.shared_lists import expand, share


def as_text(value):
    """JSON text with key order kept: Python's == on dicts ignores key order, the form does not."""
    return json.dumps(value, ensure_ascii=False)


def section(segment, label="Assumed"):
    return {"segment": segment, "label": label, "flooded": True}


class ShareTest(unittest.TestCase):
    def test_a_list_in_two_states_is_stored_once_and_both_states_point_to_it(self):
        sections = [section("s1"), section("s2")]
        results = {"scenario": {"id": "x"}, "states": [
            {"id": "S0", "sections": copy.deepcopy(sections)},
            {"id": "S1", "sections": copy.deepcopy(sections)},
        ]}
        shared = share(results)
        self.assertEqual(list(shared["shared"]), ["b1"])
        self.assertEqual(as_text(shared["shared"]["b1"]), as_text(sections))
        self.assertEqual(shared["states"][0]["sections"], {"$shared": "b1"})
        self.assertEqual(shared["states"][1]["sections"], {"$shared": "b1"})

    def test_a_list_that_stands_once_stays_where_it_is(self):
        results = {"states": [
            {"id": "S0", "places": [{"place": "A"}]},
            {"id": "S1", "places": [{"place": "B"}]},
        ]}
        shared = share(results)
        self.assertNotIn("shared", shared)
        self.assertEqual(as_text(shared), as_text(results))

    def test_modelled_inside_totals_is_shared_the_same_way(self):
        modelled = {"eur_per_day": None, "label": "Modelled", "source": "Engine"}
        results = {"states": [
            {"id": "S0", "totals": {"measured": 1, "modelled": dict(modelled)}},
            {"id": "S1", "totals": {"measured": 2, "modelled": dict(modelled)}},
        ]}
        shared = share(results)
        self.assertEqual(shared["states"][0]["totals"], {"measured": 1, "modelled": {"$shared": "b1"}})
        self.assertEqual(shared["states"][1]["totals"]["modelled"], {"$shared": "b1"})
        self.assertEqual(as_text(shared["shared"]["b1"]), as_text(modelled))

    def test_other_keys_of_a_state_are_never_shared(self):
        same = [{"note": "same"}]
        results = {"states": [{"id": "S0", "other": copy.deepcopy(same)}, {"id": "S1", "other": copy.deepcopy(same)}]}
        self.assertEqual(as_text(share(results)), as_text(results))

    def test_values_that_differ_only_in_key_order_are_not_merged(self):
        results = {"states": [
            {"id": "S0", "corridors": [{"a": 1, "b": 2}]},
            {"id": "S1", "corridors": [{"b": 2, "a": 1}]},
        ]}
        shared = share(results)
        self.assertNotIn("shared", shared)
        self.assertEqual(as_text(expand(shared)), as_text(results))

    def test_ids_follow_the_order_of_first_appearance(self):
        results = {"states": [
            {"id": "S0", "places": [1], "corridors": [2]},
            {"id": "S1", "places": [1], "corridors": [2]},
        ]}
        shared = share(results)
        self.assertEqual(shared["states"][0], {"id": "S0", "places": {"$shared": "b1"}, "corridors": {"$shared": "b2"}})

    def test_the_input_is_not_changed(self):
        results = {"states": [{"id": "S0", "places": [1]}, {"id": "S1", "places": [1]}]}
        before = as_text(results)
        share(results)
        self.assertEqual(as_text(results), before)

    def test_null_is_left_in_place(self):
        # Decision: only lists and objects are shared; a reference to null is longer than null itself.
        results = {"states": [{"id": "S0", "places": None}, {"id": "S1", "places": None}]}
        shared = share(results)
        self.assertNotIn("shared", shared)
        self.assertEqual(as_text(expand(shared)), as_text(results))

    def test_an_already_shared_file_is_refused(self):
        results = {"states": [{"id": "S0", "places": [1]}, {"id": "S1", "places": [1]}]}
        with self.assertRaisesRegex(ValueError, "already"):
            share(share(results))

    def test_a_state_value_that_looks_like_a_reference_is_refused(self):
        results = {"states": [{"id": "S0", "places": {"$shared": "b1"}}]}
        with self.assertRaisesRegex(ValueError, "already"):
            share(results)


class ExpandTest(unittest.TestCase):
    def test_a_file_without_shared_comes_back_equal(self):
        results = {"scenario": {"id": "x"}, "states": [{"id": "S0", "places": [1]}]}
        self.assertEqual(as_text(expand(results)), as_text(results))

    def test_an_unknown_id_is_an_error_that_names_it(self):
        results = {"shared": {"b1": [1]}, "states": [{"id": "S0", "places": {"$shared": "b7"}}]}
        with self.assertRaisesRegex(ValueError, "b7"):
            expand(results)

    def test_a_reference_without_shared_is_an_error_that_names_it(self):
        results = {"states": [{"id": "S0", "totals": {"modelled": {"$shared": "b2"}}}]}
        with self.assertRaisesRegex(ValueError, "b2"):
            expand(results)

    def test_the_input_is_not_changed(self):
        results = share({"states": [{"id": "S0", "places": [1]}, {"id": "S1", "places": [1]}]})
        before = as_text(results)
        expand(results)
        self.assertEqual(as_text(results), before)

    def test_expanded_states_do_not_alias_one_another(self):
        expanded = expand(share({"states": [{"id": "S0", "places": [1]}, {"id": "S1", "places": [1]}]}))
        expanded["states"][0]["places"].append(2)
        self.assertEqual(expanded["states"][1]["places"], [1])


class RoundTripTest(unittest.TestCase):
    CASES = [
        {},
        {"scenario": {"id": "x"}},
        {"states": []},
        {"states": [{"id": "S0"}]},
        {"states": [{"id": "S0", "places": [1]}, {"id": "S1"}]},
        {"states": [{"id": "S0", "totals": {"modelled": None}}, {"id": "S1", "totals": {"modelled": None}}]},
        {"states": [{"id": "S0", "totals": {}}, {"id": "S1", "totals": {"measured": 1}}]},
        {"states": [{"id": "S0", "sections": []}, {"id": "S1", "sections": []}]},
        {"states": [{"id": "S0", "sections": [1.0]}, {"id": "S1", "sections": [1]}]},
        {"states": [{"id": "S0", "places": [True]}, {"id": "S1", "places": [1]}]},
        {"states": [{"id": "S0", "places": ["é"]}, {"id": "S1", "places": ["é"]}], "tail": "after"},
    ]

    def test_expand_of_share_gives_back_each_hand_made_case(self):
        for case in self.CASES:
            with self.subTest(case=case):
                self.assertEqual(as_text(expand(share(case))), as_text(case))

    def test_one_and_one_point_zero_stay_different(self):
        shared = share(self.CASES[8])
        self.assertNotIn("shared", shared)

    def test_expand_of_share_gives_back_random_small_results(self):
        generator = random.Random(20261129)
        pool = [[], [1], [1, 2], [{"a": 1, "b": None}], [{"b": None, "a": 1}], {"x": [1]}, None, "text", 0, 1.5]
        for number in range(48):
            states = []
            for index in range(generator.randint(0, 6)):
                state = {"id": f"S{index}"}
                for key in ("sections", "places", "corridors"):
                    if generator.random() < 0.8:
                        state[key] = copy.deepcopy(generator.choice(pool))
                if generator.random() < 0.8:
                    state["totals"] = {"measured": generator.randint(0, 3)}
                    if generator.random() < 0.8:
                        state["totals"]["modelled"] = copy.deepcopy(generator.choice(pool))
                states.append(state)
            results = {"scenario": {"id": f"r{number}"}, "states": states, "options": [1]}
            with self.subTest(number=number):
                self.assertEqual(as_text(expand(share(results))), as_text(results))


class CommandLineTest(unittest.TestCase):
    def test_share_writes_one_line_and_expand_gives_back_the_engine_bytes(self):
        results = {"scenario": {"id": "x", "name": "Габрово"}, "states": [
            {"id": "S0", "sections": [section("s1")], "totals": {"modelled": {"eur": 1.25}}},
            {"id": "S1", "sections": [section("s1")], "totals": {"modelled": {"eur": 1.25}}},
        ]}
        with tempfile.TemporaryDirectory() as folder:
            original = Path(folder) / "original.json"
            with open(original, "w", encoding="utf-8") as file:  # exactly as ivan/engine/run.py's main writes
                json.dump(results, file, indent=1, ensure_ascii=False)
                file.write("\n")
            shared_file = Path(folder) / "shared.json"
            back = Path(folder) / "back.json"
            shared_lists.main([str(original), "--out", str(shared_file)])
            text = shared_file.read_text(encoding="utf-8")
            self.assertEqual(text.count("\n"), 1)
            self.assertTrue(text.endswith("\n"))
            self.assertIn('"shared"', text)
            shared_lists.main([str(shared_file), "--expand", "--out", str(back)])
            self.assertEqual(back.read_bytes(), original.read_bytes())


if __name__ == "__main__":
    unittest.main()
