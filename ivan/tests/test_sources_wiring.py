"""Tests of the wiring: a date of scenario.json names its Copernicus products, and the engine reads them itself.

Data in:  contracts/worked-example/ (toy values, Assumed), copied and changed in a temporary folder; a fake
          reader registered for the test in ivan.engine.products.READERS, so no big file and no library is needed.
Data out: none (assertions only).
Run:      python3 -m unittest ivan/tests/test_sources_wiring.py     (from the repository root)

What is checked: a date whose water comes from products gives the same results as a folder whose flood.json
holds the same rows (every number; only source texts may differ, since they name the products); the refusals of
our requirements section 4.3 ("water" of a date); the source text names the product and what it could not judge;
the core imports without the readers' libraries.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ivan.engine import products
from ivan.engine.run import main, read_folder, run
from ivan.sources import combine, steps as steps_module
from ivan.tests.test_engine_run import CONTRACTS, folder_in_todays_form, read, write

ROOT = Path(__file__).resolve().parents[2]
SETTINGS = read(CONTRACTS / "worked-example.settings.json")

# The fake product's water: the first 200 m of X1-road wet and seen, of which the first 150 m deeper than the
# limit; the rest of X1-road and all of BC-road judged dry. Toy values, like the example's.
WET_M, DEEP_M = 200.0, 150.0


def fake_layer(steps):
    """A layer in the form of ivan/sources/__init__.py, built from the steps it is given (toy values)."""
    layer = {}
    for piece, piece_steps in steps.items():
        readings, walked = [], 0.0
        for length, _, _ in piece_steps:
            middle = walked + length / 2
            walked += length
            wet = piece == "X1-road" and middle < WET_M
            readings.append({"water": wet, "seen": wet, "looked": True, "cannot_judge": False,
                             "depth_m": (1.0 if middle < DEEP_M else 0.1) if wet else None})
        layer[piece] = readings
    return layer


FAKE = products.Reader(
    label="Assumed",
    libraries=(),
    files=lambda entry: list(entry.get("files", [])),
    form_problems=lambda entry: [],
    describe=lambda entry: "the fake product of the wiring test",
    read=lambda entry, data_folder, steps: fake_layer(steps),
)


def without_sources(value):
    """The results with every "source" text and every date's "water" and "water_evidence" blocks left out, to
    compare numbers. "water_evidence" is text only: a date read from products states there the road that no product
    could judge (owner's decision 3 of 29 Nov 2026), which a folder of equal flood.json rows cannot know."""
    if isinstance(value, dict):
        return {k: without_sources(v) for k, v in value.items() if k not in ("source", "water", "water_evidence")}
    if isinstance(value, list):
        return [without_sources(v) for v in value]
    return value


class Wiring(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.tmp = Path(temporary.name)
        self.data = self.tmp / "data"
        self.data.mkdir()
        (self.data / "product.bin").write_bytes(b"toy")
        patch = mock.patch.dict(products.READERS, {"fake": FAKE})
        patch.start()
        self.addCleanup(patch.stop)

    def folder(self, name, rows=None, water=None, keep_x2_line=False):
        """A copy of the worked example. X2's line is taken out of map.json unless asked (its section has two
        pieces, which products cannot read apart); day-0's flood rows are `rows`; its "water" is `water`."""
        folder = folder_in_todays_form(self.tmp / name)
        drawing = read(folder / "map.json")
        if not keep_x2_line:
            del drawing["sections"]["X2"]
        write(folder / "map.json", drawing)
        flood = read(folder / "flood.json")
        flood["rows"] = rows or []
        write(folder / "flood.json", flood)
        if water is not None:
            scenario = read(folder / "scenario.json")
            scenario["dates"][0]["water"] = water
            write(folder / "scenario.json", scenario)
        return folder

    def native_rows(self, folder):
        """The rows combine.py gives from the fake layer: what flood.json must hold to be 'the same water'."""
        lengths, bridges = steps_module.piece_facts(folder)
        steps = steps_module.piece_steps(steps_module.piece_lines(folder), 5.0, lengths)
        rows, _ = combine.flood_rows("day-0", steps, {"fake": fake_layer(steps)}, 0.3, bridges)
        return [{**row, "section": "X1" if row["section"] == "X1-road" else row["section"]} for row in rows]

    def refused(self, folder, *phrases, data_folder=None):
        with self.assertRaises(ValueError) as caught:
            read_folder(folder, data_folder=self.data if data_folder is None else data_folder)
        message = str(caught.exception)
        self.assertIn("The scenario folder does not fit together", message)
        for phrase in phrases:
            self.assertIn(phrase, message)

    # --- products give the same results as equal rows ---------------------------------------------------------

    def test_products_give_the_same_results_as_equal_flood_rows(self):
        """Change that fails it: run.py not joining the product rows, or changing any number for such a date."""
        native = self.folder("native", water=[{"source": "fake", "files": ["product.bin"]}])
        rows = self.native_rows(native)
        self.assertEqual([row["section"] for row in rows], ["X1"])
        # About 200 m wet, counted by whole steps (combine.py R1): within one step of 5.3 m (12,000 m / 2,262 steps).
        self.assertAlmostEqual(rows[0]["under_water_m"], WET_M, delta=5.4)
        reference = self.folder("reference", rows=rows)
        from_products = run(native, SETTINGS, data_folder=self.data)
        from_rows = run(reference, SETTINGS)
        self.assertEqual(without_sources(from_products), without_sources(from_rows))
        # Not vacuous: the product's water reached the results (X1's status is decided by its record anyway).
        x1 = next(row for row in from_products["sections"] if row["id"] == "X1")
        self.assertEqual(x1["flooded_m"], rows[0]["under_water_m"])

    def test_the_source_text_names_the_product_and_what_it_judged(self):
        native = self.folder("native", water=[{"source": "fake", "files": ["product.bin"]}])
        results = run(native, SETTINGS, data_folder=self.data)
        x1 = next(row for row in results["sections"] if row["id"] == "X1")
        self.assertIn("the fake product of the wiring test", x1["source"])
        self.assertIn("read by the engine", x1["source"])
        self.assertIn("no water", x1["source"])
        self.assertEqual(x1["label"], "Assumed")
        self.assertIn("the fake product of the wiring test", results["states"][0]["totals"]["source"])

    def test_the_command_takes_the_data_folder(self):
        native = self.folder("native", water=[{"source": "fake", "files": ["product.bin"]}])
        out = self.tmp / "out.json"
        with mock.patch("builtins.print"):
            main([str(native), "--settings", str(CONTRACTS / "worked-example.settings.json"),
                  "--data", str(self.data), "--out", str(out)])
        self.assertEqual(read(out)["scenario"]["id"], "worked-example")

    def test_a_folder_without_water_needs_no_data_folder(self):
        reference = self.folder("reference", rows=read(CONTRACTS / "worked-example" / "flood.json")["rows"],
                                keep_x2_line=True)
        self.assertEqual(len(read_folder(reference)["flood"]["rows"]), 2)

    # --- refusals ---------------------------------------------------------------------------------------------

    def test_refuses_products_and_flood_rows_on_one_date(self):
        rows = [{"date": "day-0", "section": "X1", "under_water_m": 200, "deep_m": 150, "evidence": "observed",
                 "bridge_over_water": False}]
        folder = self.folder("both", rows=rows, water=[{"source": "fake", "files": ["product.bin"]}])
        self.refused(folder, "day-0", "flood.json has rows for the date too")

    def test_refuses_products_and_a_river_rise_on_one_date(self):
        folder = self.folder("what-if", water=[{"source": "fake", "files": ["product.bin"]}])
        scenario = read(folder / "scenario.json")
        scenario["dates"][0]["what_if"] = {"river_rise_m": 1.0, "label": "Assumed", "source": "test"}
        write(folder / "scenario.json", scenario)
        self.refused(folder, "names water products and states a what-if river rise")

    def test_refuses_a_file_outside_the_data_folder(self):
        folder = self.folder("outside", water=[{"source": "fake", "files": ["../outside.bin"]}])
        (self.tmp / "outside.bin").write_bytes(b"toy")
        self.refused(folder, "'../outside.bin'", "not under the data folder")

    def test_refuses_a_file_that_is_missing(self):
        folder = self.folder("missing", water=[{"source": "fake", "files": ["nothing-here.tif"]}])
        self.refused(folder, "'nothing-here.tif'", "not found")

    def test_refuses_an_unknown_source(self):
        folder = self.folder("unknown", water=[{"source": "a-product-nobody-reads"}])
        self.refused(folder, "unknown source 'a-product-nobody-reads'", "cems_rapid_mapping", "gfm")

    def test_refuses_products_without_a_data_folder(self):
        folder = self.folder("no-data", water=[{"source": "fake", "files": ["product.bin"]}])
        with self.assertRaises(ValueError) as caught:
            read_folder(folder)
        self.assertIn("--data", str(caught.exception))

    def test_refuses_products_when_a_library_is_missing(self):
        missing = FAKE._replace(libraries=("no_such_library_for_this_test",))
        folder = self.folder("library", water=[{"source": "fake", "files": ["product.bin"]}])
        with mock.patch.dict(products.READERS, {"fake": missing}):
            self.refused(folder, "no_such_library_for_this_test", "not installed",
                         "flood.json rows need none")

    def test_refuses_a_section_of_several_pieces_with_one_line(self):
        folder = self.folder("pieces", water=[{"source": "fake", "files": ["product.bin"]}], keep_x2_line=True)
        self.refused(folder, "section 'X2'", "2 pieces")

    def test_refuses_an_entry_of_the_wrong_form(self):
        folder = self.folder("form", water=[{"source": "gfm", "flood": "not-a-list.tif", "exclusion": []}])
        self.refused(folder, "gfm", "flood")

    # --- the real readers' entries ----------------------------------------------------------------------------

    def test_the_real_readers_name_their_files(self):
        self.assertEqual(products.READERS["cems_rapid_mapping"].files({"package": "a/pkg.zip"}), ["a/pkg.zip"])
        self.assertEqual(products.READERS["gfm"].files({"flood": ["f1.tif", "f2.tif"], "exclusion": ["e1.tif"]}),
                         ["f1.tif", "f2.tif", "e1.tif"])
        self.assertEqual(products.READERS["cems_rapid_mapping"].label, "Modelled")
        self.assertEqual(products.READERS["gfm"].label, "Observed")

    def test_the_core_imports_without_the_readers_libraries(self):
        """Importing the engine must not import numpy, rasterio, pyproj, shapely or geopandas."""
        code = ("import sys, ivan.engine.run; heavy = {'numpy', 'rasterio', 'pyproj', 'shapely', 'geopandas'}; "
                "print(sorted(heavy & set(sys.modules)))")
        out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertEqual(out.stdout.strip(), "[]")


if __name__ == "__main__":
    unittest.main()
