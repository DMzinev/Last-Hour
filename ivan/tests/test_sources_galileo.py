"""Tests of ivan/sources/galileo_fix.py: reading a phone's own satellite log into position fixes.

Data in:  MADE-UP TEST DATA ONLY. Every log snippet below was written by hand for these tests, with satellites
          placed where the dilution of precision can be worked out on paper. None of it is a measurement and
          none of it may be shown as one. The one exception is the textbook GGA sentence in
          ChecksumTest, the example printed in many NMEA references, used only to check the checksum.
Run:      python3 -m unittest ivan/tests/test_sources_galileo.py     (from the repository root)

Hand values used below (satellites at elevation el, azimuth az, single-clock form, see the reader's header):
  four satellites, one at the zenith and three on the horizon at az 0, 120, 240:
      GtG = diag(1.5, 1.5) for east and north, so HDOP = sqrt(2/3 + 2/3) = sqrt(4/3) = 1.1547
  the same four plus one on the horizon at az 90:
      the east, up, clock block is [[2.5,0,1],[0,1,1],[1,1,5]], determinant 9, cofactor 4,
      so Q_east = 4/9, Q_north = 2/3 and HDOP = sqrt(10/9) = 1.0541
Only the standard library is needed.
"""
import math
import os
import tempfile
import unittest
from functools import reduce

from ivan.sources import galileo_fix

SQRT_4_3 = math.sqrt(4 / 3)
SQRT_10_9 = math.sqrt(10 / 9)


def nmea(body):
    """A sentence with its checksum (8-bit XOR of the characters between '$' and '*'), for made-up logs."""
    checksum = reduce(lambda acc, ch: acc ^ ord(ch), body, 0)
    return f"${body}*{checksum:02X}"


# MADE-UP TEST DATA: one epoch, 4 GPS satellites and 1 Galileo satellite used, NMEA 4.10 style
# (a system id at the end of each GSA, a signal id at the end of each GSV).
EPOCH = [
    nmea("GNRMC,120701.00,A,4252.60114,N,02519.11398,E,0.0,,281126,,,A,V"),
    nmea("GNGGA,120701.00,4252.60114,N,02519.11398,E,1,05,1.1,500.0,M,36.0,M,,"),
    nmea("GNGSA,A,3,01,02,03,04,,,,,,,,,1.8,1.1,1.4,1"),
    nmea("GNGSA,A,3,05,,,,,,,,,,,,1.8,1.1,1.4,3"),
    nmea("GPGSV,1,1,04,01,90,000,45,02,00,000,40,03,00,120,40,04,00,240,40,1"),
    nmea("GAGSV,1,1,01,05,00,090,42,7"),
    nmea("GNGST,120701.00,1.2,2.0,1.5,45.0,1.5,2.0,3.0"),
]

# MADE-UP TEST DATA: a GnssLogger text log, columns as LOGGING_FORMAT.md lists them.
FIX_HEADER = ("# Fix,Provider,LatitudeDegrees,LongitudeDegrees,AltitudeMeters,SpeedMps,AccuracyMeters,"
              "BearingDegrees,UnixTimeMillis,SpeedAccuracyMps,BearingAccuracyDegrees,elapsedRealtimeNanos,"
              "VerticalAccuracyMeters,MockLocation")
STATUS_HEADER = ("# Status,UnixTimeMillis,SignalCount,SignalIndex,ConstellationType,Svid,CarrierFrequencyHz,"
                 "Cn0DbHz,AzimuthDegrees,ElevationDegrees,UsedInFix,HasAlmanacData,HasEphemerisData,"
                 "BasebandCn0DbHz")
T = 1795867621000  # 2026-11-28 12:07:01 UTC in milliseconds since 1970 (made-up time)


def status_rows(rows, t=T):
    """Status lines in the documented column order. rows: (constellation, svid, freq_hz, az, el, used)."""
    out = []
    for i, (constellation, svid, freq, az, el, used) in enumerate(rows):
        out.append(f"Status,{t},{len(rows)},{i},{constellation},{svid},{freq},40.0,{az},{el},{used},1,1,38.0")
    return out


L1, E5A = 1575420000.0, 1176450000.0
SKY = [(1, 1, L1, 0.0, 90.0, 1), (1, 2, L1, 0.0, 0.0, 1), (1, 3, L1, 120.0, 0.0, 1),
       (1, 4, L1, 240.0, 0.0, 1), (6, 5, L1, 90.0, 0.0, 1), (3, 7, 1602000000.0, 30.0, 10.0, 0)]


def fix_row(accuracy="3.6", t=T, provider="GPS"):
    return f"Fix,{provider},42.8766856,25.3185663,500.0,0.0,{accuracy},0.0,{t},0.1,1.0,123,5.0,0"


class _Files(unittest.TestCase):
    """Writes made-up logs to a temporary folder."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def write(self, name, lines):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")
        return path


class HdopTest(unittest.TestCase):
    def test_four_satellites_at_hand_positions_give_the_hand_value(self):
        sky = [(0.0, 90.0), (0.0, 0.0), (120.0, 0.0), (240.0, 0.0)]
        value = galileo_fix.hdop(sky)
        assert value is not None
        self.assertAlmostEqual(value, SQRT_4_3, places=9)

    def test_a_fifth_satellite_gives_the_hand_value(self):
        sky = [(0.0, 90.0), (0.0, 0.0), (120.0, 0.0), (240.0, 0.0), (90.0, 0.0)]
        value = galileo_fix.hdop(sky)
        assert value is not None
        self.assertAlmostEqual(value, SQRT_10_9, places=9)

    def test_fewer_than_four_satellites_give_none(self):
        self.assertIsNone(galileo_fix.hdop([(0.0, 90.0), (0.0, 0.0), (120.0, 0.0)]))

    def test_geometry_that_cannot_be_solved_gives_none(self):
        # Four satellites all at the same place: the matrix is singular.
        self.assertIsNone(galileo_fix.hdop([(10.0, 45.0)] * 4))


class ChecksumTest(unittest.TestCase):
    def test_the_textbook_gga_sentence_passes(self):
        self.assertTrue(galileo_fix.checksum_ok(
            "$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47"))

    def test_one_changed_character_fails(self):
        self.assertFalse(galileo_fix.checksum_ok(
            "$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.5,M,46.9,M,,*47"))

    def test_a_sentence_without_checksum_fails(self):
        self.assertFalse(galileo_fix.checksum_ok("$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,"))


class NmeaTest(_Files):
    def read(self, lines):
        return galileo_fix.read_nmea(self.write("made-up.nmea", lines))

    def test_counts_per_system(self):
        fix = self.read(EPOCH)[0]
        self.assertEqual(fix["satellites_used"], {"GPS": 4, "Galileo": 1})
        self.assertEqual(fix["satellites_in_view"], {"GPS": 4, "Galileo": 1})
        self.assertEqual(fix["galileo_used_ids"], [5])

    def test_position_and_time(self):
        fix = self.read(EPOCH)[0]
        self.assertAlmostEqual(fix["lat"], 42 + 52.60114 / 60, places=9)
        self.assertAlmostEqual(fix["lon"], 25 + 19.11398 / 60, places=9)
        self.assertEqual(fix["time"], "2026-11-28 12:07:01.00 UTC")

    def test_hdop_with_and_without_galileo(self):
        fix = self.read(EPOCH)[0]
        self.assertAlmostEqual(fix["hdop_all"], SQRT_10_9, places=9)
        self.assertAlmostEqual(fix["hdop_without_galileo"], SQRT_4_3, places=9)
        self.assertGreater(fix["hdop_without_galileo"], fix["hdop_all"])
        self.assertEqual(fix["hdop_logged"], 1.1)

    def test_error_estimate_from_gst(self):
        # sqrt(1.5^2 + 2.0^2) = 2.5, from the latitude and longitude standard deviations the receiver wrote.
        self.assertAlmostEqual(self.read(EPOCH)[0]["error_horizontal_m"], 2.5, places=9)

    def test_missing_gst_leaves_the_error_unknown(self):
        fix = self.read([line for line in EPOCH if "GST" not in line])[0]
        self.assertIsNone(fix["error_horizontal_m"])

    def test_what_nmea_does_not_state_stays_unknown(self):
        fix = self.read(EPOCH)[0]
        self.assertIsNone(fix["interference"])
        self.assertIsNone(fix["galileo_two_frequencies"])

    def test_fewer_than_four_left_without_galileo_gives_none(self):
        lines = [nmea("GNGGA,120701.00,4252.60114,N,02519.11398,E,1,04,1.1,500.0,M,36.0,M,,"),
                 nmea("GNGSA,A,3,01,02,03,,,,,,,,,,1.8,1.1,1.4,1"),
                 nmea("GNGSA,A,3,05,,,,,,,,,,,,1.8,1.1,1.4,3"),
                 nmea("GPGSV,1,1,03,01,90,000,45,02,00,000,40,03,00,120,40,1"),
                 nmea("GAGSV,1,1,01,05,00,240,42,7")]
        fix = self.read(lines)[0]
        self.assertAlmostEqual(fix["hdop_all"], SQRT_4_3, places=9)
        self.assertIsNone(fix["hdop_without_galileo"])

    def test_bad_checksum_is_skipped_and_counted(self):
        broken = EPOCH[6][:-2] + "00"  # the GST sentence with a wrong checksum
        fixes = self.read(EPOCH[:6] + [broken])
        self.assertEqual(fixes.bad_checksums, 1)
        self.assertIsNone(fixes[0]["error_horizontal_m"])

    def test_galileo_numbered_301_without_system_id(self):
        # Older GN style: no system id; Galileo numbered 301-336 (the 2018 numbering in NMEA Revealed).
        lines = [nmea("GNGGA,120701.00,4252.60114,N,02519.11398,E,1,05,1.1,500.0,M,36.0,M,,"),
                 nmea("GNGSA,A,3,01,02,03,04,305,,,,,,,,1.8,1.1,1.4"),
                 nmea("GPGSV,1,1,04,01,90,000,45,02,00,000,40,03,00,120,40,04,00,240,40"),
                 nmea("GAGSV,1,1,01,05,00,090,42")]
        fix = self.read(lines)[0]
        self.assertEqual(fix["satellites_used"], {"GPS": 4, "Galileo": 1})
        self.assertEqual(fix["galileo_used_ids"], [305])
        self.assertAlmostEqual(fix["hdop_all"], SQRT_10_9, places=9)

    def test_source_names_the_file_and_lines(self):
        fix = self.read(EPOCH)[0]
        self.assertIn("made-up.nmea", fix["source"])
        self.assertIn("lines 1-7", fix["source"])

    def test_a_system_named_with_no_satellites_counts_zero(self):
        # MADE-UP: a BeiDou GSA (system id 4) with empty slots and a BeiDou GSV with 0 in view. The log names
        # BeiDou and states that none was used or seen: 0 is what it says, not unknown.
        lines = EPOCH[:4] + [nmea("GNGSA,A,3,,,,,,,,,,,,,1.8,1.1,1.4,4")] + EPOCH[4:6] \
            + [nmea("GBGSV,1,1,00,1")] + EPOCH[6:]
        fix = self.read(lines)[0]
        self.assertEqual(fix["satellites_used"], {"GPS": 4, "Galileo": 1, "BeiDou": 0})
        self.assertEqual(fix["satellites_in_view"], {"GPS": 4, "Galileo": 1, "BeiDou": 0})
        self.assertAlmostEqual(fix["hdop_all"], SQRT_10_9, places=9)

    def test_a_corrupt_gsa_makes_the_used_set_unknown(self):
        # The Galileo GSA with a wrong checksum: which satellites it listed is unknown, so the used counts, the
        # Galileo ids and both computed HDOPs are unknown too, never "no Galileo used" (found by comparing with
        # an independently written made-up log, fix 5 of gabrovo-like.nmea).
        broken = EPOCH[3][:-2] + "00"
        fixes = self.read(EPOCH[:3] + [broken] + EPOCH[4:])
        fix = fixes[0]
        self.assertEqual(fixes.bad_checksums, 1)
        for key in ("satellites_used", "galileo_used_ids", "hdop_all", "hdop_without_galileo"):
            self.assertIsNone(fix[key], key)
        self.assertEqual(fix["satellites_in_view"], {"GPS": 4, "Galileo": 1})
        self.assertEqual(fix["hdop_logged"], 1.1)
        self.assertAlmostEqual(fix["error_horizontal_m"], 2.5, places=9)
        self.assertIn("lines 1-7", fix["source"])

    def test_a_corrupt_gsv_makes_the_view_unknown(self):
        broken = EPOCH[5][:-2] + "00"  # the Galileo GSV
        fix = self.read(EPOCH[:5] + [broken] + EPOCH[6:])[0]
        self.assertIsNone(fix["satellites_in_view"])
        self.assertEqual(fix["satellites_used"], {"GPS": 4, "Galileo": 1})
        self.assertIsNone(fix["hdop_all"])  # the used Galileo satellite's geometry was in the lost sentence

    def test_a_corrupt_first_line_does_not_change_the_epoch_order(self):
        # MADE-UP: two epochs in position-first order without GST, so each epoch's GSA and GSV sit between its
        # GGA and the next epoch's RMC. The first RMC is corrupt; the order must still be judged position-first.
        second = [nmea("GNRMC,120702.00,A,4252.60114,N,02519.11398,E,0.0,,281126,,,A,V"),
                  nmea("GNGGA,120702.00,4252.60114,N,02519.11398,E,1,04,1.1,500.0,M,36.0,M,,"),
                  nmea("GNGSA,A,3,01,02,03,04,,,,,,,,,1.8,1.1,1.4,1"),
                  EPOCH[4]]
        fixes = self.read([EPOCH[0][:-2] + "00"] + EPOCH[1:6] + second)
        self.assertEqual(fixes[0]["galileo_used_ids"], [5])
        self.assertEqual(fixes[1]["satellites_used"], {"GPS": 4})

    def test_an_unreadable_sentence_type_makes_both_sets_unknown(self):
        fix = self.read(EPOCH + ["$GN#SA,A,3,05*00"])[0]
        self.assertIsNone(fix["satellites_used"])
        self.assertIsNone(fix["satellites_in_view"])
        self.assertIsNotNone(fix["lat"])


class GnssLoggerTest(_Files):
    def log(self, fix_lines, status, fix_header=FIX_HEADER, status_header=STATUS_HEADER):
        lines = ["# Header Description:", "#", "# Version: v3.0.0.1 (made-up test data)", "#",
                 fix_header, "#", status_header, "#"]
        return self.write("gnss_log_made_up.txt", lines + status + fix_lines)

    def test_counts_position_and_accuracy(self):
        fix = galileo_fix.read_gnsslogger(self.log([fix_row()], status_rows(SKY)))[0]
        # GLONASS 0: its one row says UsedInFix 0, so the log states that no GLONASS satellite was used.
        self.assertEqual(fix["satellites_used"], {"GPS": 4, "Galileo": 1, "GLONASS": 0})
        self.assertEqual(fix["satellites_in_view"], {"GPS": 4, "Galileo": 1, "GLONASS": 1})
        self.assertEqual(fix["galileo_used_ids"], [5])
        self.assertEqual(fix["error_horizontal_m"], 3.6)
        self.assertEqual(fix["lat"], 42.8766856)
        self.assertEqual(fix["time"], "2026-11-28 12:07:01.000 UTC")

    def test_hdop_with_and_without_galileo(self):
        fix = galileo_fix.read_gnsslogger(self.log([fix_row()], status_rows(SKY)))[0]
        self.assertAlmostEqual(fix["hdop_all"], SQRT_10_9, places=9)
        self.assertAlmostEqual(fix["hdop_without_galileo"], SQRT_4_3, places=9)
        self.assertIsNone(fix["hdop_logged"])
        self.assertIsNone(fix["interference"])

    def test_missing_accuracy_stays_none(self):
        fix = galileo_fix.read_gnsslogger(self.log([fix_row(accuracy="")], status_rows(SKY)))[0]
        self.assertIsNone(fix["error_horizontal_m"])

    def test_columns_in_another_order_still_read_right(self):
        fix_header = ("# Fix,UnixTimeMillis,AccuracyMeters,Provider,LongitudeDegrees,LatitudeDegrees")
        status_header = ("# Status,Svid,ConstellationType,UsedInFix,ElevationDegrees,AzimuthDegrees,"
                         "CarrierFrequencyHz,SignalIndex,SignalCount,UnixTimeMillis")
        status = [f"Status,{s},{c},{u},{el},{az},{f},{i},{len(SKY)},{T}"
                  for i, (c, s, f, az, el, u) in enumerate(SKY)]
        path = self.log([f"Fix,{T},4.1,GPS,25.3185663,42.8766856"], status, fix_header, status_header)
        fix = galileo_fix.read_gnsslogger(path)[0]
        self.assertEqual(fix["lat"], 42.8766856)
        self.assertEqual(fix["lon"], 25.3185663)
        self.assertEqual(fix["error_horizontal_m"], 4.1)
        self.assertEqual(fix["satellites_used"], {"GPS": 4, "Galileo": 1, "GLONASS": 0})
        self.assertAlmostEqual(fix["hdop_all"], SQRT_10_9, places=9)

    def test_galileo_on_a_second_frequency(self):
        sky = SKY + [(6, 5, E5A, 90.0, 0.0, 1)]
        fix = galileo_fix.read_gnsslogger(self.log([fix_row()], status_rows(sky)))[0]
        self.assertTrue(fix["galileo_two_frequencies"])
        self.assertEqual(fix["satellites_used"]["Galileo"], 1)  # one satellite, two signals

    def test_galileo_on_e1_only(self):
        fix = galileo_fix.read_gnsslogger(self.log([fix_row()], status_rows(SKY)))[0]
        self.assertIs(fix["galileo_two_frequencies"], False)

    def test_galileo_frequency_not_logged_stays_none(self):
        sky = [(c, s, "" if c == 6 else f, az, el, u) for c, s, f, az, el, u in SKY]
        fix = galileo_fix.read_gnsslogger(self.log([fix_row()], status_rows(sky)))[0]
        self.assertIsNone(fix["galileo_two_frequencies"])

    def test_status_for_another_fix_is_not_used(self):
        fix = galileo_fix.read_gnsslogger(self.log([fix_row()], status_rows(SKY, t=T - 1000)))[0]
        self.assertIsNone(fix["satellites_used"])
        self.assertIsNone(fix["hdop_all"])

    def test_fused_fixes_are_skipped_and_counted(self):
        fixes = galileo_fix.read_gnsslogger(self.log([fix_row(provider="FLP"), fix_row()], status_rows(SKY)))
        self.assertEqual(len(fixes), 1)
        self.assertEqual(fixes.skipped, {"provider FLP": 1})


class ReadTest(_Files):
    def test_read_tells_the_formats_apart(self):
        nmea_path = self.write("a.nmea", EPOCH)
        logger_path = self.write("b.txt", ["# Version: made-up", FIX_HEADER, STATUS_HEADER]
                                 + status_rows(SKY) + [fix_row()])
        self.assertEqual(galileo_fix.read(nmea_path)[0]["error_horizontal_m"], 2.5)
        self.assertEqual(galileo_fix.read(logger_path)[0]["error_horizontal_m"], 3.6)


if __name__ == "__main__":
    unittest.main()
