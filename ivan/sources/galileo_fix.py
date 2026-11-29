"""Reader of a phone's own satellite log: the position of a field report and how far it can be trusted.

Purpose:  turn what the receiver itself wrote into position fixes, so that a field report's position, its
          error estimate and its Galileo figures come from the log and not from screenshots typed in by hand.
          Galileo's role here is the position of a report only; Galileo carries no road or flood data.
Data in:  one text file a team member records on an Android phone:
          1. NMEA 0183 sentences (a satellite app, or the "NMEA," lines of Google's GnssLogger);
          2. the text log of Google's GnssLogger app ("Fix," and "Status," lines under a commented header).
Data out: a FixList (a list) of dicts, one per position fix, with exactly these keys:
          time, lat, lon, error_horizontal_m, satellites_used, satellites_in_view, galileo_used_ids,
          galileo_two_frequencies, hdop_logged, hdop_all, hdop_without_galileo, interference, source.
          The list also carries `bad_checksums` (NMEA sentences dropped for a wrong or missing checksum) and
          `skipped` ({reason: count} for lines that were not used).

What this reader never claims (requirement H3 in our requirements): that a signal was checked as genuine (a phone's
log does not expose Galileo's message authentication) or that Galileo's high-accuracy service was used.
Anything the log does not state is None (unknown), never False and never 0. `interference` is None for both
formats: neither an NMEA log nor GnssLogger's Fix and Status lines state it. A system the log names with no
satellite in the set counts 0 (that is what the log states); a consumer that wants the systems used keeps the
counts above 0. An NMEA sentence lost to a bad checksum makes the set it may have fed unknown for its fix (see
_lost): a lost GSA never reads as "no Galileo satellite used".

The dilution of precision (HDOP). For each satellite USED in the fix, a row [cos(el)sin(az), cos(el)cos(az),
sin(el), 1]; Q = inverse of GtG; HDOP = sqrt(Q[0][0] + Q[1][1]). STATED SIMPLIFICATION: a fix that mixes
satellite systems strictly has one clock unknown per system; both hdop_all and hdop_without_galileo use the
single-clock form above, because the comparison with and without Galileo is what matters and both sides use the
same form. The figures are therefore not the receiver's own HDOP (that is hdop_logged) and may differ from it.
hdop_all is None when any used satellite has no logged elevation or azimuth (it would describe another set).

Sources of the formats (read on 29 Nov 2026):
- NMEA: E. S. Raymond, "NMEA Revealed", gpsd project, https://gpsd.gitlab.io/gpsd/NMEA.html : field layouts of
  GGA, RMC, GSA, GSV, GST; the checksum (8-bit XOR of the characters between '$' and '*', two hex digits);
  talker ids; the NMEA 4.11 system ids (1 GPS, 2 GLONASS, 3 Galileo, 4 BeiDou, 5 QZSS, 6 NavIC); signal ids
  (Galileo 7 = L1-BC, that is E1; 1 = E5a, 2 = E5b).
  Disagreements the page itself shows, and how they are handled:
  * Galileo numbering: the 4.11 table gives 1-36 under the GA talker, the 2018 usage table 301-336. Both are
    read as Galileo; galileo_used_ids keeps the numbers as the log writes them, and a GSA id 305 is matched to
    a GSV id 5 of the same system.
  * BeiDou numbering: 401-437 (NMEA) or 201-235 (u-blox); both are read as BeiDou under a GN talker.
  * The GSA system-id footnote lists signal names next to 1-4, but 1-4 mean GPS, GLONASS, Galileo, BeiDou in
    both the footnote and the 4.11 table, so the mapping used here is the same either way.
  * The version that adds the GSA system id and the GSV signal id is given as 4.1, 4.10 and 4.11 on the page:
    the reader detects the extra field by the field count, not by a version.
  * GLONASS under a GL talker is numbered 1-32 (add 64), under GN 65-96; both are matched.
- GnssLogger: google/gps-measurement-tools, LOGGING_FORMAT.md,
  https://raw.githubusercontent.com/google/gps-measurement-tools/master/LOGGING_FORMAT.md : the header lines
  "# Fix,Provider,LatitudeDegrees,...,AccuracyMeters,...,UnixTimeMillis,..." and "# Status,UnixTimeMillis,
  SignalCount,SignalIndex,ConstellationType,Svid,CarrierFrequencyHz,...,AzimuthDegrees,ElevationDegrees,
  UsedInFix,...". A Status row's UnixTimeMillis is "recorded from the most recent location update from the
  GPS_PROVIDER", which is how a Status row is tied to its Fix here. ConstellationType values from the Android
  GnssStatus reference (https://developer.android.com/reference/android/location/GnssStatus): 0 unknown, 1 GPS,
  2 SBAS, 3 GLONASS, 4 QZSS, 5 BeiDou, 6 Galileo, 7 IRNSS (named NavIC here).

Only the standard library is needed, so that the engine's core can import this module.
"""
import math
import os
import re
from datetime import datetime, timezone

SYSTEM_IDS = {"1": "GPS", "2": "GLONASS", "3": "Galileo", "4": "BeiDou", "5": "QZSS", "6": "NavIC"}
TALKERS = {"GP": "GPS", "GL": "GLONASS", "GA": "Galileo", "GB": "BeiDou", "BD": "BeiDou", "GQ": "QZSS",
           "GI": "NavIC"}
CONSTELLATIONS = {1: "GPS", 2: "SBAS", 3: "GLONASS", 4: "QZSS", 5: "BeiDou", 6: "Galileo", 7: "NavIC"}
GALILEO_E1_HZ = 1575.42e6  # Galileo E1 centre frequency; another carrier means a second frequency
FREQ_TOLERANCE_HZ = 1e6    # E1 and the nearest other Galileo carrier (E6, 1278.75 MHz) are far apart

_SENTENCE = re.compile(r"\$([^*$]*)\*([0-9A-Fa-f]{2})")
_TIMED = {"GGA": 0, "RMC": 0, "GST": 0, "ZDA": 0, "GLL": 4}  # sentence type: field index of the UTC time


class FixList(list):
    """A list of fixes that also tells what was left out: `bad_checksums` and `skipped` {reason: count}."""

    def __init__(self, fixes=()):
        super().__init__(fixes)
        self.bad_checksums = 0
        self.skipped = {}

    def skip(self, reason):
        self.skipped[reason] = self.skipped.get(reason, 0) + 1


# ---------------------------------------------------------------- the dilution of precision

def hdop(sky):
    """Horizontal dilution of precision of satellites at [(azimuth_deg, elevation_deg), ...], single-clock form.

    Out: a number, or None when fewer than four satellites are given or their geometry cannot be solved
    (a singular GtG). The 4 x 4 inverse is a Gauss-Jordan elimination with partial pivoting, by hand, so that
    no library is needed.
    """
    if len(sky) < 4:
        return None
    rows = []
    for az, el in sky:
        a, e = math.radians(az), math.radians(el)
        rows.append((math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e), 1.0))
    gtg = [[sum(r[i] * r[j] for r in rows) for j in range(4)] for i in range(4)]
    q = _inverse(gtg)
    if q is None or q[0][0] + q[1][1] <= 0:
        return None
    return math.sqrt(q[0][0] + q[1][1])


def _inverse(m):
    """Inverse of a small square matrix, or None if it is singular (a pivot below 1e-10; GtG entries are O(1))."""
    n = len(m)
    a = [list(row) + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(m)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < 1e-10:
            return None
        a[col], a[pivot] = a[pivot], a[col]
        p = a[col][col]
        a[col] = [x / p for x in a[col]]
        for r in range(n):
            if r != col and a[r][col] != 0.0:
                f = a[r][col]
                a[r] = [x - f * y for x, y in zip(a[r], a[col])]
    return [row[n:] for row in a]


def _hdops(used, geometry, galileo):
    """hdop_all and hdop_without_galileo for the used satellite keys; None for both if a used one lacks geometry."""
    if used is None or any(key not in geometry for key in used):
        return None, None
    all_sky = [geometry[key] for key in used]
    rest = [geometry[key] for key in used if key[0] != galileo]
    return hdop(all_sky), hdop(rest)


def _counts(keys, named=()):
    """{system: number of distinct satellites} for (system, number) keys, in order of appearance.

    `named`: systems the log names for this set even with no satellite in it (a BeiDou GSA with empty slots, a
    Status row of an unused satellite); they count 0, because 0 is what the log states, not unknown.
    """
    out = {}
    for system, _ in keys:
        out[system] = out.get(system, 0) + 1
    for system in named:
        out.setdefault(system, 0)
    return out


def _number(text):
    """A float from a log field, or None if the field is empty or not a number (unknown, never 0)."""
    try:
        value = float(text)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


# ---------------------------------------------------------------- NMEA 0183

def checksum_ok(sentence):
    """True if `sentence` is '$...*hh' and hh is the XOR of the characters between '$' and '*'."""
    match = _SENTENCE.fullmatch(sentence.strip())
    if not match:
        return False
    total = 0
    for ch in match.group(1):
        total ^= ord(ch)
    return total == int(match.group(2), 16)


def _system_by_number(n):
    """System of a satellite number under a GN talker without a system id (NMEA Revealed's numbering tables).

    Assumption: 1-32 is GPS here, as in the 2018 usage table; a mixed log without system ids cannot say more.
    """
    for low, high, system in ((1, 32, "GPS"), (33, 64, "SBAS"), (65, 96, "GLONASS"), (193, 200, "QZSS"),
                              (201, 263, "BeiDou"), (301, 336, "Galileo"), (401, 463, "BeiDou")):
        if low <= n <= high:
            return system
    return "unknown"


def _canonical(system, n):
    """The satellite's number within its system, so that GSA and GSV numbered in two styles still match."""
    if system == "Galileo" and 301 <= n <= 336:
        return n - 300
    if system == "BeiDou" and n > 400:
        return n - 400
    if system == "BeiDou" and n > 200:
        return n - 200
    if system == "GLONASS" and 65 <= n <= 96:
        return n - 64
    if system == "QZSS" and 193 <= n <= 202:
        return n - 192
    return n


def _system(talker, n, system_id=None):
    """System of satellite n: the system id if written, else the talker, else the number range."""
    if system_id in SYSTEM_IDS:
        system = SYSTEM_IDS[system_id]
    elif talker in TALKERS:
        system = TALKERS[talker]
    else:
        return _system_by_number(n)
    if system == "GPS" and 33 <= n <= 64:
        return "SBAS"  # SBAS satellites written under the GPS talker or system id (NMEA Revealed)
    return system


def _sentences(lines, fixes):
    """(line number, talker, type, fields) for every sentence with a good checksum; bad ones are counted."""
    out = []
    for number, line in enumerate(lines, start=1):
        if "$" not in line:
            if line.strip() and not line.lstrip().startswith("#"):
                fixes.skip("not an NMEA sentence")
            continue
        match = _SENTENCE.search(line)  # search: GnssLogger writes "NMEA,$...*hh,<time>"
        if not match or not checksum_ok(match.group(0)):
            fixes.bad_checksums += 1
            # Kept as a marker, not read: the epoch it falls in must know that one of its sentences was lost
            # (a lost GSA makes that fix's used set unknown). The type it names is only a hint (see _lost).
            body = match.group(1) if match else line.split("$", 1)[1]
            out.append((number, body[:2], "BAD", [body[2:5], body.startswith("P")]))
            continue
        body = match.group(1)
        if body.startswith("P") or len(body) < 5:
            fixes.skip("proprietary or short sentence")
            continue
        out.append((number, body[:2], body[2:5], body.split(",")[1:]))
    return out


def _time_key(text):
    value = _number(text)
    return None if value is None else round(value, 3)


def _epochs(sentences):
    """Group sentences into epochs: a new epoch at each change of the UTC time of the timed sentences.

    GSA and GSV carry no time. Between two timed sentences of the same time they belong to that epoch. Between
    two different times the order is the receiver's: ASSUMPTION, if the file's first sentence is untimed the
    receiver writes satellites before the position (as Android phones commonly do) and they go to the next
    epoch; otherwise (u-blox order) to the previous one. The `source` line range lets a reader check this.
    """
    index, last_time, current = [], None, -1
    for _, _, kind, fields in sentences:
        if kind in _TIMED and len(fields) > _TIMED[kind]:
            key = _time_key(fields[_TIMED[kind]])
            if key is not None and key != last_time:
                current, last_time = current + 1, key
            index.append(current if key is not None else None)
        else:
            index.append(None)
    # The order is judged from the first readable sentence: a corrupt first line (a BAD marker) says nothing.
    first = next((i for i, s in enumerate(sentences) if s[2] != "BAD"), None)
    forward = first is not None and index[first] is None
    epoch_of = {i: e for i, e in enumerate(index) if e is not None}  # timed sentence -> its epoch
    timed = list(epoch_of)
    if not timed:
        return []
    groups = [[] for _ in range(epoch_of[timed[-1]] + 1)]
    for i, sentence in enumerate(sentences):
        if i in epoch_of:
            groups[epoch_of[i]].append(sentence)
            continue
        # timed is not empty, so an untimed sentence has a timed one on at least one side.
        if i < timed[0]:
            epoch = epoch_of[timed[0]]
        elif i > timed[-1]:
            epoch = epoch_of[timed[-1]]
        else:
            before = max(t for t in timed if t < i)
            after = min(t for t in timed if t > i)
            if epoch_of[before] == epoch_of[after]:
                epoch = epoch_of[before]
            else:
                epoch = epoch_of[after] if forward else epoch_of[before]
        groups[epoch].append(sentence)
    return groups


def _latlon(value, hemisphere, degree_digits):
    """Degrees from NMEA's ddmm.mmmm / dddmm.mmmm and N/S or E/W; None if a field is empty."""
    if not value or hemisphere not in ("N", "S", "E", "W"):
        return None
    degrees, minutes = _number(value[:degree_digits]), _number(value[degree_digits:])
    if degrees is None or minutes is None:
        return None
    result = degrees + minutes / 60
    return -result if hemisphere in ("S", "W") else result


_KNOWN_TYPES = {"GGA", "RMC", "GSA", "GSV", "GST", "GLL", "VTG", "ZDA", "GNS", "GBS", "GRS", "DTM", "TXT"}


def _lost(group):
    """(used set lost, in-view set lost) for one epoch, from the sentences dropped for a bad checksum.

    ASSUMPTION: the sentence type a corrupt sentence names is trusted as a hint: a lost GSA makes the used set
    unknown, a lost GSV the in-view set; a type that is not a known one could have been either, so both are
    unknown. A proprietary sentence ($P...) never feeds either set. A corruption that turns one known type into
    another (GSA into GSV takes several changed bits) would go unseen; revisit if a real log shows it.
    """
    used_lost = view_lost = False
    for _, _, kind, f in group:
        if kind != "BAD" or f[1]:
            continue
        named = f[0]
        if named == "GSA" or named not in _KNOWN_TYPES:
            used_lost = True
        if named == "GSV" or named not in _KNOWN_TYPES:
            view_lost = True
    return used_lost, view_lost


def _clock(hhmmss):
    return f"{hhmmss[0:2]}:{hhmmss[2:4]}:{hhmmss[4:]}"


def _nmea_fix(group, name, fixes):
    """One fix from one epoch's sentences, or None if the epoch has no valid position."""
    gga = next((f for _, _, k, f in group if k == "GGA" and len(f) >= 9), None)
    rmc = next((f for _, _, k, f in group if k == "RMC" and len(f) >= 9), None)
    lat = lon = None
    if gga and gga[5] not in ("", "0"):
        lat, lon = _latlon(gga[1], gga[2], 2), _latlon(gga[3], gga[4], 3)
    elif rmc and rmc[1] == "A":
        lat, lon = _latlon(rmc[2], rmc[3], 2), _latlon(rmc[4], rmc[5], 3)
    # The time comes from the GGA when there is one, even if the position came from the RMC.
    timed_by = gga or rmc
    if lat is None or lon is None or timed_by is None:
        fixes.skip("epoch without a valid position")
        return None
    hhmmss = timed_by[0]
    time = f"{_clock(hhmmss)} UTC (no date in the log)"
    if rmc and len(rmc[8]) == 6 and rmc[0] == hhmmss:
        d = rmc[8]
        time = f"20{d[4:6]}-{d[2:4]}-{d[0:2]} {_clock(hhmmss)} UTC"

    used, galileo_ids, hdop_logged, saw_gsa, used_named = [], [], None, False, []
    for _, talker, kind, f in group:
        if kind != "GSA":
            continue
        if len(f) not in (17, 18):
            fixes.skip("GSA with an unknown field count")
            continue
        saw_gsa = True
        system_id = f[17] if len(f) == 18 else None
        named = SYSTEM_IDS.get(system_id) if system_id is not None else None
        named = named or TALKERS.get(talker)  # None for a GN GSA without a system id
        if named:
            used_named.append(named)
        if hdop_logged is None:
            hdop_logged = _number(f[15])
        for raw in f[2:14]:
            n = _number(raw)
            if n is None:
                continue
            system = _system(talker, int(n), system_id)
            key = (system, _canonical(system, int(n)))
            if key not in used:
                used.append(key)
                if system == "Galileo":
                    galileo_ids.append(int(n))
    if hdop_logged is None and gga:
        hdop_logged = _number(gga[7])

    in_view, geometry, saw_gsv, view_named = [], {}, False, []
    for _, talker, kind, f in group:
        if kind != "GSV":
            continue
        rest = f[3:]
        if len(rest) % 4 == 1:
            rest = rest[:-1]  # the signal id of NMEA 4.10 and later
        if len(rest) % 4:
            fixes.skip("GSV with an unknown field count")
            continue
        saw_gsv = True
        if talker in TALKERS:
            view_named.append(TALKERS[talker])
        for i in range(0, len(rest), 4):
            n = _number(rest[i])
            if n is None:
                continue
            system = _system(talker, int(n))
            key = (system, _canonical(system, int(n)))
            if key not in in_view:
                in_view.append(key)
            el, az = _number(rest[i + 1]), _number(rest[i + 2])
            if el is not None and az is not None:
                geometry[key] = (az, el)

    error = None
    gst = next((f for _, _, k, f in group if k == "GST" and len(f) >= 7), None)
    if gst:
        sd_lat, sd_lon = _number(gst[5]), _number(gst[6])
        if sd_lat is not None and sd_lon is not None:
            # The root of the receiver's own latitude and longitude standard deviations (one figure from its
            # two; about a 63-68 % radius). Never derived from HDOP or anything else.
            error = math.hypot(sd_lat, sd_lon)

    used_lost, view_lost = _lost(group)
    used_known = saw_gsa and not used_lost
    used_keys = used if used_known else None
    hdop_all, hdop_without = _hdops(used_keys, geometry, "Galileo")
    lines = [n for n, _, _, _ in group]
    return {
        "time": time, "lat": lat, "lon": lon,
        "error_horizontal_m": error,
        "satellites_used": _counts(used, used_named) if used_known else None,
        "satellites_in_view": _counts(in_view, view_named) if saw_gsv and not view_lost else None,
        "galileo_used_ids": galileo_ids if used_known else None,
        "galileo_two_frequencies": None,  # GSA does not say on which signal a satellite was used
        "hdop_logged": hdop_logged,
        "hdop_all": hdop_all, "hdop_without_galileo": hdop_without,
        "interference": None,
        "source": f"{name}, lines {min(lines)}-{max(lines)}",
    }


def read_nmea(path):
    """Fixes from an NMEA 0183 log (plain sentences, or GnssLogger's "NMEA," lines). Out: a FixList."""
    with open(path, encoding="utf-8", errors="replace") as handle:
        lines = handle.read().splitlines()
    fixes = FixList()
    name = os.path.basename(path)
    for group in _epochs(_sentences(lines, fixes)):
        fix = _nmea_fix(group, name, fixes)
        if fix is not None:
            fixes.append(fix)
    return fixes


# ---------------------------------------------------------------- GnssLogger

def _flag(text):
    """UsedInFix as written (0 or 1 per LOGGING_FORMAT.md; true or false also read); None if neither."""
    value = (text or "").strip().lower()
    return {"1": True, "true": True, "0": False, "false": False}.get(value)


def _logger_satellites(rows):
    """Satellite figures of one Status epoch: rows are (line number, {column: value})."""
    used, in_view, geometry, galileo_ids = [], [], {}, []
    galileo_freqs, used_unknown = [], False
    for _, row in rows:
        constellation, svid = _number(row.get("ConstellationType")), _number(row.get("Svid"))
        if constellation is None or svid is None:
            continue
        system = CONSTELLATIONS.get(int(constellation), "unknown")
        key = (system, int(svid))
        if key not in in_view:
            in_view.append(key)
        az, el = _number(row.get("AzimuthDegrees")), _number(row.get("ElevationDegrees"))
        if az is not None and el is not None:
            geometry[key] = (az, el)
        flag = _flag(row.get("UsedInFix"))
        if flag is None:
            used_unknown = True
        elif flag:
            if key not in used:
                used.append(key)
                if system == "Galileo":
                    galileo_ids.append(int(svid))
            if system == "Galileo":
                galileo_freqs.append(_number(row.get("CarrierFrequencyHz")))
    if any(f is not None and abs(f - GALILEO_E1_HZ) > FREQ_TOLERANCE_HZ for f in galileo_freqs):
        two = True
    elif galileo_freqs and all(f is not None for f in galileo_freqs):
        two = False  # every used Galileo signal is logged on E1
    else:
        two = None   # no Galileo used, or a used Galileo signal without a logged frequency
    if used_unknown:
        used = None
    return used, in_view, geometry, galileo_ids, two


def read_gnsslogger(path):
    """Fixes from a GnssLogger text log; columns are read from the file's own "# Fix," and "# Status," header.

    Only fixes of the GPS provider (the phone's satellite receiver) are read; fused (FLP) or network (NLP)
    fixes are skipped and counted, because their position may come from Wi-Fi or cells, not the satellites.
    A Fix is tied to the last complete Status epoch whose UnixTimeMillis equals the Fix's; with none, its
    satellite figures are None.
    Out: a FixList. Raises ValueError if a Fix row comes before its header or the header lacks a needed column.
    """
    columns = {}
    fix_rows, status_groups = [], []
    fixes = FixList()
    with open(path, encoding="utf-8", errors="replace") as handle:
        for number, line in enumerate(handle, start=1):
            line = line.strip()
            if line.startswith("#"):
                head = [c.strip() for c in line.lstrip("#").strip().split(",")]
                if head[0] in ("Fix", "Status"):
                    columns[head[0]] = head[1:]
                continue
            kind = line.split(",", 1)[0]
            if kind not in ("Fix", "Status"):
                if line:
                    fixes.skip(f"{kind} line")
                continue
            if kind not in columns:
                raise ValueError(f"{path}, line {number}: a {kind} row before its '# {kind},' header")
            row = dict(zip(columns[kind], line.split(",")[1:]))
            if kind == "Fix":
                fix_rows.append((number, row))
                continue
            index = _number(row.get("SignalIndex"))
            group = status_groups[-1] if status_groups else None
            if group is None or index == 0 or group["time"] != row.get("UnixTimeMillis"):
                group = {"time": row.get("UnixTimeMillis"), "rows": []}
                status_groups.append(group)
            group["rows"].append((number, row))

    for needed in ("Provider", "LatitudeDegrees", "LongitudeDegrees", "AccuracyMeters", "UnixTimeMillis"):
        if fix_rows and needed not in columns["Fix"]:
            raise ValueError(f"{path}: the Fix header has no {needed} column")
    latest = {}
    for group in status_groups:
        count = _number(group["rows"][0][1].get("SignalCount"))
        if count is None or len(group["rows"]) == int(count):
            latest[group["time"]] = group["rows"]  # later epochs replace earlier ones for the same fix

    name = os.path.basename(path)
    for number, row in fix_rows:
        provider = (row.get("Provider") or "").strip()
        if provider.upper() != "GPS":
            fixes.skip(f"provider {provider}")
            continue
        lat, lon, millis = _number(row["LatitudeDegrees"]), _number(row["LongitudeDegrees"]), _number(
            row["UnixTimeMillis"])
        if lat is None or lon is None or millis is None:
            fixes.skip("Fix row without a position or time")
            continue
        moment = datetime.fromtimestamp(int(millis) // 1000, timezone.utc)
        time = f"{moment:%Y-%m-%d %H:%M:%S}.{int(millis) % 1000:03d} UTC"
        rows = latest.get(row["UnixTimeMillis"])
        source = f"{name}, line {number} (Fix)"
        if rows is None:
            used = in_view = galileo_ids = two = None
            geometry = {}
        else:
            used, in_view, geometry, galileo_ids, two = _logger_satellites(rows)
            source += f", lines {rows[0][0]}-{rows[-1][0]} (Status)"
        hdop_all, hdop_without = _hdops(used, geometry, "Galileo")
        fixes.append({
            "time": time, "lat": lat, "lon": lon,
            "error_horizontal_m": _number(row["AccuracyMeters"]),  # Android's own estimate
            # A system with Status rows but none used counts 0: its rows say UsedInFix 0.
            # used and in_view are None together (no Status rows); both are checked so neither is assumed.
            "satellites_used": None if used is None or in_view is None
            else _counts(used, [system for system, _ in in_view]),
            "satellites_in_view": None if in_view is None else _counts(in_view),
            "galileo_used_ids": None if used is None else galileo_ids,
            "galileo_two_frequencies": two,
            "hdop_logged": None,  # Fix and Status rows hold no dilution figure
            "hdop_all": hdop_all, "hdop_without_galileo": hdop_without,
            "interference": None,
            "source": source,
        })
    return fixes


# ---------------------------------------------------------------- either

def read(path):
    """Fixes from either format: a file with "Fix," or "Status," rows is a GnssLogger log, else NMEA."""
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if line.startswith(("Fix,", "Status,", "# Fix,", "# Status,")):
                return read_gnsslogger(path)
    return read_nmea(path)
