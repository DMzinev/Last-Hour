"""What the Galileo satellites added to the position of a field report, in plain words (requirement X7).

Purpose:  a jury asks "what did Galileo do here?". This module answers from the report's own satellite table,
          small as the answer is: how many of the satellites used were Galileo, and how much weaker the spread
          of the satellites across the sky (the horizontal dilution of precision, HDOP) would have been without
          them. It never changes a verdict or a status; it only writes two sentences.
Data in:  one record of records.json (docs/SPEC.md section 4.3). Only a record with a "sky" is described:
          {"time": text, "complete": bool, "satellites": [{"system", "id", "used", "elevation_deg",
          "azimuth_deg", "frequency"}], "receiver_hdop": number or None, "label", "source"}.
Data out: galileo_fields: {"galileo_sentence": text or None, "galileo_limits": text or None}, always both or
          neither; report_fields: the figures and the heading of the page's card (docs/SPEC.md section 4.4).

The figures are Derived from an Observed table: computed here from angles the phone shows in whole degrees, in
the single-clock form of ivan/sources/galileo_fix.hdop (one clock unknown for all systems; read its header).
They are not the phone's own HDOP, which the sentence names beside them when the table gives it. On the real
record of 28 Nov 2026 the computed figure is about 0.1 above the phone's (0.49 against 0.4): the comparison with
and without Galileo is what is meant, and both sides use the same form.

Only the standard library is needed, so that the engine's core can import this module.
"""
import math

from ivan.sources.galileo_fix import hdop

GALILEO = "Galileo"


def hdop_pair(satellites):
    """(HDOP of the used satellites, HDOP of the used satellites that are not Galileo); None where it cannot be
    computed (fewer than four satellites, or a geometry with no solution)."""
    used = [s for s in satellites if s["used"]]
    rest = [s for s in used if s["system"] != GALILEO]
    return hdop(_angles(used)), hdop(_angles(rest))


def galileo_fields(record):
    """The two sentences of one field report: what Galileo added, and what that figure does not show.

    In:  one record (see the header). A replayed closure record has no phone fix, so it gets None for both;
         so does a record without a sky, and a table from which fewer than four used satellites remain without
         Galileo (no figure can be computed then, and "no fix without Galileo" would claim more than a
         screenshot shows).
    Out: {"galileo_sentence": text or None, "galileo_limits": text or None}
    """
    nothing = {"galileo_sentence": None, "galileo_limits": None}
    sky = record.get("sky")
    if record.get("kind") == "replay_of_record" or not sky:
        return nothing
    used = [s for s in sky["satellites"] if s["used"]]
    galileo = [s for s in used if s["system"] == GALILEO]
    with_galileo, without_galileo = hdop_pair(sky["satellites"])
    if with_galileo is None or without_galileo is None:
        return nothing

    if not galileo:
        sentence = (f"None of the {len(used)} satellites the phone used at {sky['time']} were Galileo, so Galileo "
                    "added nothing to this fix's geometry.")
    else:
        figures = f"horizontal dilution of precision {without_galileo:.2f} against {with_galileo:.2f}"
        if sky.get("receiver_hdop") is not None:
            figures += f"; the phone itself showed {sky['receiver_hdop']}"
        # Figures that look the same at the two decimals shown get no percentage: a percentage of a difference
        # the reader cannot see would make a negligible effect sound like a result.
        if f"{without_galileo:.2f}" == f"{with_galileo:.2f}":
            change = "would be about the same"
        else:
            change = f"would be about {_two_figures(100 * (without_galileo / with_galileo - 1))} % weaker"
        verb = "was" if len(galileo) == 1 else "were"
        sentence = (f"{len(galileo)} of the {len(used)} satellites the phone used at {sky['time']} {verb} Galileo. "
                    f"Without them the spread of the satellites across the sky {change} ({figures}).")
    return {"galileo_sentence": sentence, "galileo_limits": _limits(record, sky, galileo)}


def _other_count_sentence(record, sky, galileo_used):
    """The sentence that says why the record's own number of Galileo satellites differs from this table's, or "".

    The record's number was read off the screen of the fix; the sky is the complete table nearest in time when the
    two moments differ (the same convention as _limits). Only that case gets the reason; any other difference
    is stated without one, because the folder says nothing more. It goes into the limits, not the sentence, to
    keep the sentence short."""
    stated = record.get("galileo_satellites")
    if stated is None or stated == galileo_used:
        return ""
    fix_clock = (record.get("time") or "").rpartition(" ")[2]
    if sky["complete"] and fix_clock and fix_clock != sky["time"]:
        return (f"The record's {stated} Galileo satellites were counted on the screen of the fix at {fix_clock}, "
                f"whose table is cut off; the {galileo_used} counted here are from the complete table of "
                f"{sky['time']}.")
    return (f"The record says {stated} Galileo satellites; the {galileo_used} counted here are from the table of "
            f"{sky['time']}.")


def report_fields(record, section_name):
    """What the page's card of one report shows beside the two sentences, so that the page counts nothing.

    In:  one record (see the header); section_name: the network's name of its section, or None
    Out: {"place": the heading, "hdop_used", "hdop_without_galileo": two decimals or None,
          "counts": {"used", "galileo_used", "in_view", "galileo_in_view"} or None without a sky}
    The place is the section's name; without one, the record's own "what" up to its first ": " (the part that
    says where; the rest says what was seen), so that a footbridge with no road section is not headed "An unnamed
    road section". No name is made up: without either it is None.
    """
    what = record.get("what")
    place = section_name or (what.partition(": ")[0] if what else None)
    sky = record.get("sky")
    if not sky:
        return {"place": place, "hdop_used": None, "hdop_without_galileo": None, "counts": None}
    satellites = sky["satellites"]
    with_galileo, without_galileo = hdop_pair(satellites)
    return {
        "place": place,
        "hdop_used": None if with_galileo is None else round(with_galileo, 2),
        "hdop_without_galileo": None if without_galileo is None else round(without_galileo, 2),
        "counts": {
            "used": sum(1 for s in satellites if s["used"]),
            "galileo_used": sum(1 for s in satellites if s["used"] and s["system"] == GALILEO),
            "in_view": len(satellites),
            "galileo_in_view": sum(1 for s in satellites if s["system"] == GALILEO),
        },
    }


def _limits(record, sky, galileo):
    """What the figure does not show: always geometry, not metres; the frequencies; what was not checked; and
    whether the table is the fix's own."""
    parts = ["This is geometry, not accuracy in metres."]
    # The sentence of a fix with no Galileo satellite gives no dilution figure, so only the other form says how
    # the figures were computed.
    if galileo:
        parts.append("The dilution figures are computed here from whole-degree angles.")
    frequencies = sorted({s["frequency"] for s in galileo if s.get("frequency")})
    if len(frequencies) == 1:
        parts.append(f"All Galileo signals were on one frequency ({frequencies[0]}).")
    elif frequencies:
        parts.append(f"The Galileo signals were on {len(frequencies)} frequencies ({', '.join(frequencies)}).")
    # The phone's screen shows neither: Galileo's message authentication is not exposed, and the high-accuracy
    # service was not used (docs/SPEC.md, requirement H3).
    parts.append("Nothing here checks that a signal was genuine, and the high-accuracy service was not used.")
    if not sky["complete"]:
        parts.append("The satellite table on the screen was cut off: it does not show every satellite the phone "
                     "used.")
    fix_clock = (record.get("time") or "").rpartition(" ")[2]
    if sky["complete"] and fix_clock and fix_clock != sky["time"]:
        parts.append(f"The table is the complete one nearest in time ({sky['time']}), not the instant of the fix "
                     f"({fix_clock}).")
    if galileo:
        parts.append(_other_count_sentence(record, sky, len(galileo)))
    return " ".join(p for p in parts if p)


def _angles(satellites):
    """[(azimuth, elevation)] in degrees, the form galileo_fix.hdop reads."""
    return [(s["azimuth_deg"], s["elevation_deg"]) for s in satellites]


def _two_figures(value):
    """A positive number rounded to two significant figures, as text: 14.3 -> "14", 4.21 -> "4.2". From 100 up
    it is rounded to a whole number (143.4 -> "143"): no figure is written as 1.4e+02."""
    digits = 1 - math.floor(math.log10(abs(value)))
    rounded = round(value, max(digits, 0))
    return f"{rounded:.{max(digits, 0)}f}"
