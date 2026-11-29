"""Tests of ivan/engine/field_report.py (what the Galileo satellites added to a phone fix) and of the verdict's
reason when interference was not reported (ivan/engine/run.py, _Run.verdict).

Data in:  the hand-made skies below are MADE-UP TEST DATA: satellites placed where the dilution of precision can
          be worked out on paper. None of it is a measurement. The class RealRecord reads the committed
          dimitar/scenarios/gabrovo-hypothetical/records.json and dimitar/data/recipes/gabrovo-measurement.json,
          the one real measurement (28 Nov 2026).
Run:      python3 -m unittest ivan/tests/test_engine_field_report.py     (from the repository root)

Hand values (single-clock form, see the header of ivan/sources/galileo_fix.py):
  four satellites, one at the zenith and three on the horizon at azimuth 0, 120, 240:
      east and north sums of squares 1.5 each, no cross terms, so HDOP = sqrt(2/3 + 2/3) = sqrt(4/3) = 1.1547
  the same four plus three Galileo on the horizon at azimuth 60, 180, 300 (a zenith and six on the horizon):
      east and north sums of squares 3 each, so HDOP = sqrt(1/3 + 1/3) = sqrt(2/3) = 0.8165
  without Galileo the figure is sqrt(2) = 1.414 times higher: about 41 % weaker.
Only the standard library is needed.
"""
import json
import math
import unittest
from pathlib import Path
from types import SimpleNamespace

from ivan.engine.field_report import galileo_fields, hdop_pair, report_fields
from ivan.engine.run import _Run

ROOT = Path(__file__).resolve().parents[2]
RECORDS = ROOT / "dimitar" / "scenarios" / "gabrovo-hypothetical" / "records.json"
MEASUREMENT = ROOT / "dimitar" / "data" / "recipes" / "gabrovo-measurement.json"


def satellite(system, number, elevation, azimuth, used=True, frequency=None):
    if frequency is None:
        frequency = "E1" if system == "Galileo" else "L1"
    return {"system": system, "id": number, "used": used, "elevation_deg": elevation, "azimuth_deg": azimuth,
            "frequency": frequency}


BASE_FOUR = [satellite("GPS", 1, 90, 0), satellite("GPS", 2, 0, 0), satellite("GLONASS", 3, 0, 120),
             satellite("BeiDou", 4, 0, 240)]
THREE_GALILEO = [satellite("Galileo", 11, 0, 60), satellite("Galileo", 12, 0, 180), satellite("Galileo", 13, 0, 300)]


def report(satellites, time="12:00", complete=True, receiver_hdop=0.8, record_time="2026-01-01 12:00"):
    sky = {"time": time, "complete": complete, "satellites": satellites, "receiver_hdop": receiver_hdop,
           "label": "Observed", "source": "made-up test sky"}
    return {"kind": "measured", "time": record_time, "sky": sky}


class HandMadeSky(unittest.TestCase):

    def test_the_sentence_gives_the_galileo_count_and_both_figures(self):
        # An unused satellite is in the table too: it must not count.
        fields = galileo_fields(report(BASE_FOUR + THREE_GALILEO + [satellite("GPS", 9, 45, 45, used=False)]))
        self.assertEqual(fields["galileo_sentence"],
                         "3 of the 7 satellites the phone used at 12:00 were Galileo. Without them the spread of "
                         "the satellites across the sky would be about 41 % weaker (horizontal dilution of "
                         "precision 1.15 against 0.82; the phone itself showed 0.8).")

    def test_removing_galileo_raises_the_figure(self):
        with_galileo, without_galileo = hdop_pair(BASE_FOUR + THREE_GALILEO)
        self.assertAlmostEqual(with_galileo, math.sqrt(2 / 3), places=9)
        self.assertAlmostEqual(without_galileo, math.sqrt(4 / 3), places=9)
        self.assertGreater(without_galileo, with_galileo)

    def test_only_the_two_sentences_go_into_a_field_report(self):
        self.assertEqual(set(galileo_fields(report(BASE_FOUR + THREE_GALILEO))), {"galileo_sentence", "galileo_limits"})

    def test_the_limits_sentence_names_the_one_frequency_and_what_is_not_checked(self):
        fields = galileo_fields(report(BASE_FOUR + THREE_GALILEO))
        self.assertEqual(fields["galileo_limits"],
                         "This is geometry, not accuracy in metres. The dilution figures are computed here from "
                         "whole-degree angles. All Galileo signals were on one frequency "
                         "(E1). Nothing here checks that a signal was genuine, and the high-accuracy service was "
                         "not used.")

    def test_a_second_galileo_frequency_is_named(self):
        sky = BASE_FOUR + THREE_GALILEO[:2] + [satellite("Galileo", 13, 0, 300, frequency="E5a")]
        self.assertIn("The Galileo signals were on 2 frequencies (E1, E5a).", galileo_fields(report(sky))["galileo_limits"])

    def test_without_the_phone_figure_the_sentence_says_nothing_of_it(self):
        sentence = galileo_fields(report(BASE_FOUR + THREE_GALILEO, receiver_hdop=None))["galileo_sentence"]
        self.assertTrue(sentence.endswith("precision 1.15 against 0.82)."), sentence)

    def test_a_cut_off_table_says_so_in_the_limits(self):
        limits = galileo_fields(report(BASE_FOUR + THREE_GALILEO, complete=False))["galileo_limits"]
        self.assertIn("The satellite table on the screen was cut off: it does not show every satellite the "
                      "phone used.", limits)

    def test_a_table_of_another_moment_than_the_fix_says_so_in_the_limits(self):
        limits = galileo_fields(report(BASE_FOUR + THREE_GALILEO, time="14:07",
                                       record_time="2026-11-28 14:07:01"))["galileo_limits"]
        self.assertIn("The table is the complete one nearest in time (14:07), not the instant of the fix "
                      "(14:07:01).", limits)

    def test_no_galileo_used_says_galileo_added_nothing(self):
        fields = galileo_fields(report(BASE_FOUR + [satellite("Galileo", 11, 0, 60, used=False)]))
        self.assertEqual(fields["galileo_sentence"],
                         "None of the 4 satellites the phone used at 12:00 were Galileo, so Galileo added nothing "
                         "to this fix's geometry.")
        self.assertIsNotNone(fields["galileo_limits"])

    def test_a_change_below_the_shown_resolution_reads_as_about_the_same(self):
        # A Galileo satellite at the zenith adds nothing east or north to BASE_FOUR (its row is 0, 0, 1, 1 and the
        # east and north columns are already apart from the up and clock ones): HDOP is sqrt(4/3) either way, so
        # no percentage is given.
        fields = galileo_fields(report(BASE_FOUR + [satellite("Galileo", 11, 90, 0)]))
        self.assertEqual(fields["galileo_sentence"],
                         "1 of the 5 satellites the phone used at 12:00 was Galileo. Without them the spread of "
                         "the satellites across the sky would be about the same (horizontal dilution of precision "
                         "1.15 against 1.15; the phone itself showed 0.8).")


class ReportFields(unittest.TestCase):
    """The figures and the heading that the page's card shows beside the two sentences."""

    def test_counts_and_both_figures_at_two_decimals(self):
        fields = report_fields(report(BASE_FOUR + THREE_GALILEO + [satellite("GPS", 9, 45, 45, used=False),
                                                                    satellite("Galileo", 19, 45, 90, used=False)]),
                               None)
        self.assertEqual(fields["counts"], {"used": 7, "galileo_used": 3, "in_view": 9, "galileo_in_view": 4})
        self.assertEqual((fields["hdop_used"], fields["hdop_without_galileo"]), (0.82, 1.15))

    def test_no_sky_gives_no_figures(self):
        fields = report_fields({"kind": "measured", "time": "x", "what": "A bridge: passable"}, None)
        self.assertEqual((fields["counts"], fields["hdop_used"], fields["hdop_without_galileo"]), (None, None, None))

    def test_a_figure_that_cannot_be_computed_is_none_and_the_counts_stay(self):
        fields = report_fields(report(BASE_FOUR[:3] + THREE_GALILEO), None)
        self.assertIsNone(fields["hdop_without_galileo"])
        self.assertEqual(fields["counts"]["galileo_used"], 3)

    def test_the_place_is_the_section_name_when_the_network_has_one(self):
        self.assertEqual(report_fields({"what": "The bridge: closed"}, "Main street")["place"], "Main street")

    def test_without_a_name_the_place_is_what_the_record_says_before_its_colon(self):
        self.assertEqual(report_fields({"what": "The footbridge over the river: it was passable"}, None)["place"],
                         "The footbridge over the river")
        self.assertEqual(report_fields({"what": "The bridge at km 1+653"}, None)["place"], "The bridge at km 1+653")

    def test_without_name_or_what_there_is_no_place(self):
        self.assertIsNone(report_fields({"kind": "measured"}, None)["place"])

    def test_a_record_count_equal_to_the_table_gets_no_extra_clause(self):
        record = report(BASE_FOUR + THREE_GALILEO)
        record["galileo_satellites"] = 3
        self.assertTrue(galileo_fields(record)["galileo_sentence"].startswith(
            "3 of the 7 satellites the phone used at 12:00 were Galileo. Without"))

    def test_a_record_count_from_another_screen_is_explained(self):
        record = report(BASE_FOUR + THREE_GALILEO, time="14:07", record_time="2026-11-28 14:07:01")
        record["galileo_satellites"] = 2
        fields = galileo_fields(record)
        self.assertIn("were Galileo. Without", fields["galileo_sentence"])
        self.assertTrue(fields["galileo_limits"].endswith(
            "The record's 2 Galileo satellites were counted on the screen of the fix at 14:07:01, whose table is cut "
            "off; the 3 counted here are from the complete table of 14:07."), fields["galileo_limits"])

    def test_a_differing_count_without_a_complete_table_of_another_moment_claims_no_reason(self):
        record = report(BASE_FOUR + THREE_GALILEO, complete=False)
        record["galileo_satellites"] = 2
        fields = galileo_fields(record)
        self.assertIn("were Galileo. Without", fields["galileo_sentence"])
        self.assertTrue(fields["galileo_limits"].endswith(
            "The record says 2 Galileo satellites; the 3 counted here are from the table of 12:00."),
            fields["galileo_limits"])


class NullCases(unittest.TestCase):

    def assert_both_null(self, fields):
        self.assertEqual((fields["galileo_sentence"], fields["galileo_limits"]), (None, None))

    def test_no_sky_gives_null(self):
        self.assert_both_null(galileo_fields({"kind": "measured", "time": "2026-01-01 12:00:00"}))
        self.assert_both_null(galileo_fields({"kind": "measured", "time": "2026-01-01 12:00:00", "sky": None}))

    def test_a_replayed_closure_record_gives_null(self):
        record = report(BASE_FOUR + THREE_GALILEO)
        record["kind"] = "replay_of_record"
        self.assert_both_null(galileo_fields(record))

    def test_fewer_than_four_left_without_galileo_gives_null(self):
        # Chosen: null, not a sentence. With fewer than four satellites no fix and no figure can be computed, and
        # a sentence about "no fix without Galileo" would claim more than a screenshot shows.
        self.assert_both_null(galileo_fields(report(BASE_FOUR[:3] + THREE_GALILEO)))

    def test_the_limits_sentence_always_accompanies_the_sentence(self):
        cases = [report(BASE_FOUR + THREE_GALILEO), report(BASE_FOUR[:3] + THREE_GALILEO),
                 report(BASE_FOUR), {"kind": "measured", "time": "x"}, report(BASE_FOUR, complete=False)]
        for record in cases:
            fields = galileo_fields(record)
            self.assertEqual(fields["galileo_sentence"] is None, fields["galileo_limits"] is None, record)


class RealRecord(unittest.TestCase):
    """The committed record of the footbridge in Gabrovo: the figures computed this morning from the agreed
    transcription (complete table of 14:07: 29 used, 6 Galileo; HDOP 0.49 with, 0.56 without; the phone 0.4)."""

    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORDS.read_text(encoding="utf-8"))[0]
        cls.fields = galileo_fields(cls.record)

    def test_the_real_record_gives_the_figures_of_the_transcription(self):
        with_galileo, without_galileo = hdop_pair(self.record["sky"]["satellites"])
        self.assertEqual((round(with_galileo, 2), round(without_galileo, 2)), (0.49, 0.56))
        # The record says 5 Galileo satellites (the screen of the fix, 14:07:01); the sentence counts the complete
        # table of 14:07 and says why the two differ, so that the card does not show 5 beside an unexplained 6.
        self.assertEqual(self.fields["galileo_sentence"],
                         "6 of the 29 satellites the phone used at 14:07 were Galileo. Without them the spread of "
                         "the satellites across the sky would be about 14 % weaker (horizontal dilution of "
                         "precision 0.56 against 0.49; the phone itself showed 0.4).")
        for left_out in ("whole-degree", "cut off"):
            self.assertNotIn(left_out, self.fields["galileo_sentence"])
        limits = self.fields["galileo_limits"]
        self.assertIn("This is geometry, not accuracy in metres. The dilution figures are computed here from "
                      "whole-degree angles. ", limits)
        self.assertTrue(limits.endswith(
            "The record's 5 Galileo satellites were counted on the screen of the fix at 14:07:01, whose table is "
            "cut off; the 6 counted here are from the complete table of 14:07."), limits)

    def test_the_real_record_gets_its_counts_figures_and_place(self):
        fields = report_fields(self.record, None)
        self.assertEqual(fields["counts"], {"used": 29, "galileo_used": 6, "in_view": 32, "galileo_in_view": 7})
        self.assertEqual((fields["hdop_used"], fields["hdop_without_galileo"]), (0.49, 0.56))
        # The footbridge is no road section of the network: the heading is the record's own words.
        self.assertEqual(fields["place"], "A field report from 'Къдравият мост', a bridge for people on foot over "
                                          "the Yantra in Gabrovo")
        self.assertIn("not the instant of the fix (14:07:01)", self.fields["galileo_limits"])

    def test_the_record_sky_is_copied_from_the_measurement_file(self):
        """Invent nothing: every satellite of the record's sky is a row of the screen of that time in the recipe."""
        sky = self.record["sky"]
        recipe = json.loads(MEASUREMENT.read_text(encoding="utf-8"))
        screen = next(s for s in recipe["satellite_tables"]["screens"] if s["phone_clock"] == sky["time"]
                      and s["table_complete"] == sky["complete"])
        expected = [{"system": row["system"], "id": row["id"], "used": "U" in row["flags"],
                     "elevation_deg": row["elevation_deg"], "azimuth_deg": row["azimuth_deg"],
                     "frequency": row["frequency"]} for row in screen["rows"]]
        self.assertEqual(sky["satellites"], expected)
        self.assertEqual(sky["receiver_hdop"], screen["receiver_hdop"])
        self.assertEqual(sky["label"], "Observed")


def verdict_of(record):
    """The real _Run.verdict on a run with no other candidate crossing (no flood rows, records or options)."""
    engine = SimpleNamespace(flood_rows=[], records={}, set_by_an_option=set(),
                             network={"pieces": [], "junctions": []})
    return _Run.verdict(engine, record)


class VerdictInterference(unittest.TestCase):
    MEASURED = {"kind": "measured", "section": "X1", "lat": 42.0, "lon": 25.0, "position_error_m": 3.6}

    def test_interference_not_reported_is_said_and_the_verdict_stays(self):
        result = verdict_of({**self.MEASURED, "interference": None})
        self.assertEqual(result["verdict"], "accepted")
        self.assertEqual(result["verdict_reason"], "No other candidate crossing; interference not reported")

    def test_no_interference_reported_as_such_keeps_the_reason(self):
        result = verdict_of({**self.MEASURED, "interference": False})
        self.assertEqual(result, {"verdict": "accepted", "verdict_reason": "No other candidate crossing"})

    def test_interference_asks_for_a_second_report(self):
        self.assertEqual(verdict_of({**self.MEASURED, "interference": True})["verdict"], "second report needed")

    def test_an_unknown_position_error_with_interference_not_reported_says_both(self):
        result = verdict_of({**self.MEASURED, "interference": None, "position_error_m": None})
        self.assertEqual(result, {"verdict": "second report needed",
                                  "verdict_reason": "The position error is unknown; interference not reported"})

    def test_a_replayed_closure_record_is_unchanged(self):
        result = verdict_of({"kind": "replay_of_record", "section": "X1", "interference": None})
        self.assertEqual(result, {"verdict": "accepted", "verdict_reason": "A closure record; it names its section"})


if __name__ == "__main__":
    unittest.main()
