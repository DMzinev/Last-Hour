"""Tests of products used as evidence: shown beside the water of a date, never used as water.

Data in:  contracts/worked-example/ (toy values, Assumed), copied and changed in a temporary folder; fake readers
          registered for the test in ivan.engine.products.READERS, as ivan/tests/test_sources_wiring.py does, so
          no big file and no library is needed.
Data out: none (assertions only).
Run:      python3 -m unittest ivan/tests/test_engine_evidence.py     (from the repository root)

What is checked (owner's decisions 1 and 3 of 29 Nov 2026, our requirements sections 4.3 and 4.4): a product with
"use": "evidence" changes no status, no total and no option; its sentences go to the date's "water_evidence"
and its notes to the section rows' "evidence_note"; what it cannot judge is counted in kilometres and never
called dry; the same-image sentence appears only when the folder states it; a road without a name is "an
unnamed road section"; no id appears in a sentence; on a date whose water comes from products, the road that
no product could judge stays open and is stated in kilometres.
"""
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ivan.engine import products
from ivan.engine.run import read_folder, run
from ivan.tests.test_engine_run import CONTRACTS, folder_in_todays_form, read, write

SETTINGS = read(CONTRACTS / "worked-example.settings.json")

# The fake pass (toy values): the first 100 m of BC-road (a section the example counts as open) seen as water,
# the first 2,000 m of X1-road not judged (a mask), everything else judged dry.
BC_WET_M, X1_CANNOT_M = 100.0, 2000.0

PASS = "1 Jan 2026, 04:22 UTC"


def _walk(piece_steps):
    """The middle of each step along the piece, in metres from its start."""
    walked = 0.0
    for length, _, _ in piece_steps:
        yield walked + length / 2
        walked += length


def evidence_layer(steps):
    layer = {}
    for piece, piece_steps in steps.items():
        readings = []
        for middle in _walk(piece_steps):
            if piece == "X1-road" and middle < X1_CANNOT_M:
                readings.append({"water": None, "seen": False, "looked": True, "cannot_judge": True, "depth_m": None})
            else:
                wet = piece == "BC-road" and middle < BC_WET_M
                readings.append({"water": wet, "seen": wet, "looked": True, "cannot_judge": False, "depth_m": None})
        layer[piece] = readings
    return layer


def water_layer(steps):
    """A water product that says nothing about BC-road (outside its area) and judges X1-road dry."""
    return {piece: [{"water": None if piece == "BC-road" else False, "seen": False, "looked": piece != "BC-road",
                     "cannot_judge": False, "depth_m": None} for _ in piece_steps]
            for piece, piece_steps in steps.items()}


EVIDENCE = products.Reader(
    label="Observed", libraries=(), files=lambda entry: list(entry.get("files", [])),
    form_problems=lambda entry: [], describe=lambda entry: "the fake satellite pass of the evidence test",
    read=lambda entry, data_folder, steps: evidence_layer(steps), plain="fake satellite pass")
WATER = EVIDENCE._replace(label="Modelled", describe=lambda entry: "the fake water product of the evidence test",
                          read=lambda entry, data_folder, steps: water_layer(steps), plain="fake water product")

IDS = ("X1-road", "X2-road", "X2-bridge", "BC-road", "day-0")


def without_evidence(value):
    """The results without the fields that evidence adds, to compare everything else."""
    if isinstance(value, dict):
        return {k: without_evidence(v) for k, v in value.items()
                if k not in ("water_evidence", "evidence_note", "water")}
    if isinstance(value, list):
        return [without_evidence(v) for v in value]
    return value


class Evidence(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.tmp = Path(temporary.name)
        self.data = self.tmp / "data"
        self.data.mkdir()
        (self.data / "product.bin").write_bytes(b"toy")
        patch = mock.patch.dict(products.READERS, {"fake_evidence": EVIDENCE, "fake_water": WATER})
        patch.start()
        self.addCleanup(patch.stop)

    def folder(self, name, water=None, keep_rows=True, bc_name="Road B - C"):
        """The worked example; X2's line out of map.json (two pieces, one line); day-0's "water" is `water`."""
        folder = folder_in_todays_form(self.tmp / name)
        drawing = read(folder / "map.json")
        del drawing["sections"]["X2"]
        write(folder / "map.json", drawing)
        if not keep_rows:
            flood = read(folder / "flood.json")
            flood["rows"] = []
            write(folder / "flood.json", flood)
        network = read(folder / "network.json")
        for piece in network["pieces"]:
            if piece["id"] == "BC-road":
                piece["name"] = bc_name
        write(folder / "network.json", network)
        if water is not None:
            scenario = read(folder / "scenario.json")
            scenario["dates"][0]["water"] = water
            write(folder / "scenario.json", scenario)
        return folder

    def pass_entry(self, **more):
        return {"source": "fake_evidence", "use": "evidence", "files": ["product.bin"], "pass": PASS, **more}

    def both(self, **entry):
        """(results with the evidence pass, results of the same folder without it)."""
        self.runs = getattr(self, "runs", 0) + 1
        with_pass = run(self.folder(f"with-{self.runs}", water=[self.pass_entry(**entry)]), SETTINGS,
                        data_folder=self.data)
        without = run(self.folder(f"without-{self.runs}"), SETTINGS)
        return with_pass, without

    @staticmethod
    def block(results):
        return results["scenario"]["dates"][0].get("water_evidence")

    @staticmethod
    def row(rows, section):
        return next(row for row in rows if row["id"] == section)

    # --- it changes nothing -----------------------------------------------------------------------------------

    def test_an_evidence_pass_changes_no_status_total_or_option(self):
        """Change that fails it: products.py turning an evidence layer into flood rows."""
        with_pass, without = self.both()
        self.assertEqual(without_evidence(with_pass["options"]), without_evidence(without["options"]))
        self.assertEqual(without_evidence(with_pass["check_first"]), without_evidence(without["check_first"]))
        self.assertEqual([s["totals"] for s in with_pass["states"]], [s["totals"] for s in without["states"]])
        statuses = {row["id"]: row["status"] for row in with_pass["states"][0]["sections"]}
        self.assertEqual(statuses.pop("BC"), "open")
        self.assertEqual(statuses, {row["id"]: row["status"] for row in without["states"][0]["sections"]})
        # The label and source of the date's sections are flood.json's, not the pass's.
        self.assertEqual(self.row(with_pass["sections"], "X1")["source"], self.row(without["sections"], "X1")["source"])
        self.assertEqual(self.row(with_pass["sections"], "X1")["label"], self.row(without["sections"], "X1")["label"])

    def test_a_folder_without_evidence_has_no_new_field(self):
        without = run(self.folder("without"), SETTINGS)
        self.assertIsNone(self.block(without))
        self.assertTrue(all("evidence_note" not in row for row in without["sections"]))

    # --- the sentences and the notes --------------------------------------------------------------------------

    def test_the_block_names_the_open_sections_it_saw_water_on(self):
        with_pass, _ = self.both()
        block = self.block(with_pass)
        self.assertEqual(block["sentences"][0],
                         f"The fake satellite pass of {PASS}, saw water on 1 road section that the calculation "
                         "counts as open (Road B - C). It is not in the figures: this pass is shown as evidence only.")
        self.assertIn(block["label"], ("Observed", "Derived"))
        self.assertIn("the fake satellite pass of the evidence test", block["source"])

    def test_cannot_judge_is_counted_in_kilometres_and_never_called_dry(self):
        with_pass, _ = self.both()
        sentence = next(s for s in self.block(with_pass)["sentences"] if "no verdict" in s)
        # 2,000 m not judged of X1-road (12,000 m) and BC-road (10,000 m); X2 has no line.
        self.assertEqual(sentence, "It gives no verdict on 2 km of the 22 km of road with a line on the map.")
        self.assertNotIn("dry", sentence)

    def test_a_pass_with_no_verdict_on_any_road_says_so_and_not_that_it_saw_no_water(self):
        """Change that fails it: evidence_block writing "saw water on no road section" for a pass that judged
        nothing (the real passes of Tsarevo, 29 Nov 2026: a reader would take it for "the roads were dry")."""
        from types import SimpleNamespace
        reader = SimpleNamespace(plain="fake satellite pass", label="Observed", describe=lambda entry: "a fake pass")
        one = {"entry": {"pass": PASS}, "reader": reader, "sections": {},
               "totals": {"dry": 0.0, "water": 0.0, "cannot": 0.0, "nothing": 714000.0}}
        block = products.evidence_block({"passes": [one], "lined_m": 714000.0}, None, {}, {})
        self.assertEqual(block["sentences"], [
            f"The fake satellite pass of {PASS} shows water on no road of the map and judges none of it dry, so it "
            "says nothing about the roads. It is shown as evidence only: it changes no figure."])

    def test_a_pass_that_judged_every_road_has_no_sentence_about_road_without_a_verdict(self):
        from types import SimpleNamespace
        reader = SimpleNamespace(plain="fake satellite pass", label="Observed", describe=lambda entry: "a fake pass")
        one = {"entry": {"pass": PASS}, "reader": reader, "sections": {},
               "totals": {"dry": 22000.0, "water": 0.0, "cannot": 0.0, "nothing": 0.0}}
        block = products.evidence_block({"passes": [one], "lined_m": 22000.0}, None, {}, {})
        self.assertFalse(any("no verdict" in sentence or "could not judge" in sentence for sentence in block["sentences"]))

    def test_the_note_of_a_section_row_says_what_the_pass_showed(self):
        with_pass, _ = self.both()
        note = self.row(with_pass["sections"], "X1")["evidence_note"]
        found = re.fullmatch(rf"The fake satellite pass of {PASS} judged ([\d,]+) m of this road section dry and "
                             r"could not judge ([\d,]+) m; it is shown as evidence and does not change the status\.",
                             note)
        self.assertIsNotNone(found, note)
        # Counted by whole steps (combine.py R1): within one step of 5.3 m (12,000 m / 2,262 steps).
        dry, cannot = (int(group.replace(",", "")) for group in found.groups())
        self.assertAlmostEqual(dry, 12000 - X1_CANNOT_M, delta=5.4)
        self.assertAlmostEqual(cannot, X1_CANNOT_M, delta=5.4)
        state_row = self.row(with_pass["states"][0]["sections"], "X1")
        self.assertEqual(state_row["evidence_note"], note)
        bc = self.row(with_pass["sections"], "BC")
        # About 100 m (BC_WET_M), counted by whole steps of about 5 m.
        self.assertRegex(bc["evidence_note"], r"saw water on (9[5-9]|10[0-5]) m of this road section and judged")
        # X2 has no line in map.json: the pass has nothing to say about it.
        self.assertIsNone(self.row(with_pass["sections"], "X2")["evidence_note"])

    def test_the_same_image_sentence_only_when_the_folder_states_it(self):
        with_pass, _ = self.both()
        self.assertFalse(any("same satellite image" in s for s in self.block(with_pass)["sentences"]))
        stated, _ = self.both(same_image_as="the fake rapid-mapping product of this date")
        self.assertIn("It is the same satellite image that the fake rapid-mapping product of this date was made "
                      "from: a second reading of one image, not a second observation.", self.block(stated)["sentences"])

    def test_a_road_without_a_name_is_an_unnamed_road_section(self):
        results = run(self.folder("unnamed", water=[self.pass_entry()], bc_name=None), SETTINGS,
                      data_folder=self.data)
        self.assertIn("(1 unnamed road section)", self.block(results)["sentences"][0])

    def test_no_id_appears_in_any_sentence(self):
        stated, _ = self.both(same_image_as="the fake rapid-mapping product of this date")
        texts = self.block(stated)["sentences"] + [row["evidence_note"] for row in stated["sections"]
                                                   if row["evidence_note"]]
        for text in texts:
            for an_id in IDS:
                self.assertNotIn(an_id, text)
            self.assertIsNone(re.search(r"\b(X1|X2|BC)\b", text), text)

    def test_without_a_pass_name_the_pass_is_of_this_date(self):
        entry = self.pass_entry()
        del entry["pass"]
        results = run(self.folder("no-pass", water=[entry]), SETTINGS, data_folder=self.data)
        self.assertTrue(self.block(results)["sentences"][0].startswith("The fake satellite pass of this date saw"))

    # --- road that no product could judge (decision 3) --------------------------------------------------------

    def test_road_no_water_product_could_judge_stays_open_and_is_stated(self):
        """Change that fails it: products.py making closures (or rows) of the road no product could judge."""
        folder = self.folder("unjudged", water=[{"source": "fake_water", "files": ["product.bin"]}], keep_rows=False)
        results = run(folder, SETTINGS, data_folder=self.data)
        self.assertEqual(read_folder(folder, data_folder=self.data)["flood"]["rows"], [])
        self.assertNotIn("BC", {row["id"] for row in results["states"][0]["sections"] if row["status"] != "open"})
        block = self.block(results)
        # BC-road (10 km) is outside the product; X2's two pieces (15 km) have no line in map.json to read along.
        self.assertEqual(block["sentences"], ["No product could judge 10 km of road on this date, and 15 km of road "
                                              "has no line on the map to read a product along. They count as open "
                                              "because nothing shows water on them."])
        self.assertEqual(block["label"], "Derived")

    # --- what the folder may say ------------------------------------------------------------------------------

    def test_a_date_with_rows_and_an_evidence_pass_runs(self):
        data = read_folder(self.folder("rows", water=[self.pass_entry()]), data_folder=self.data)
        self.assertEqual(len(data["flood"]["rows"]), 2)

    def test_a_date_with_rows_and_a_water_product_is_still_refused(self):
        folder = self.folder("rows-water", water=[{"source": "fake_water", "use": "water", "files": ["product.bin"]}])
        with self.assertRaises(ValueError) as caught:
            read_folder(folder, data_folder=self.data)
        self.assertIn("flood.json has rows for the date too", str(caught.exception))

    def test_an_evidence_pass_on_a_what_if_date_is_refused(self):
        folder = self.folder("what-if", water=[self.pass_entry()], keep_rows=False)
        scenario = read(folder / "scenario.json")
        scenario["dates"][0]["what_if"] = {"river_rise_m": 1.0, "label": "Assumed", "source": "test"}
        write(folder / "scenario.json", scenario)
        with self.assertRaises(ValueError) as caught:
            read_folder(folder, data_folder=self.data)
        self.assertIn("a what-if date is a premise, not an event", str(caught.exception))

    def test_without_a_data_folder_an_evidence_pass_is_not_read_and_the_run_says_so(self):
        """Evidence changes no figure, so its absence must not stop a run: a folder that names a pass can be run
        by anyone who has no copy of the satellite files (and by the tests of the real folders). Added 29 Nov
        2026, when naming the passes in the Tsarevo folder made four existing tests refuse the folder.
        Change that fails it: products.problems refusing an evidence entry for want of --data."""
        folder = self.folder("no-data", water=[self.pass_entry()])
        without_data = run(folder, SETTINGS)
        plain = run(self.folder("no-data-plain"), SETTINGS)
        self.assertEqual(without_evidence(without_data), without_evidence(plain))
        block = self.block(without_data)
        self.assertEqual(len(block["sentences"]), 1)
        self.assertIn("was not read in this run", block["sentences"][0])
        self.assertIn("no data folder", block["sentences"][0])
        # No pass was read, so no road section has anything said about it.
        self.assertTrue(all(row.get("evidence_note") is None for row in without_data["sections"]))

    def test_without_a_data_folder_a_water_product_is_still_refused(self):
        """A product used as water makes the figures: without its files the run cannot say anything true."""
        folder = self.folder("no-data-water", keep_rows=False,
                             water=[{"source": "fake_water", "use": "water", "files": ["product.bin"]}])
        with self.assertRaises(ValueError) as caught:
            read_folder(folder)
        self.assertIn("no data folder", str(caught.exception))

    def test_an_unknown_use_is_refused(self):
        folder = self.folder("use", water=[self.pass_entry(use="decoration")])
        with self.assertRaises(ValueError) as caught:
            read_folder(folder, data_folder=self.data)
        self.assertIn("'use' must be \"water\" or \"evidence\"", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
