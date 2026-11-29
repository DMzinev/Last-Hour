"""Facts the page shows beside the figures, stated by the engine because the page may not compare numbers.

Purpose:  the page computes nothing (our requirements, section 4.5): it may not subtract, compare or read a number
          out of a sentence. So the engine states (1) which kind of what-if a date is, (2) whether a bridge's only
          water is the river in its channel ("over_channel") and (3) which option costs exactly what an earlier
          one costs ("same_as"), and the page only reads these fields.
Data in:  a date's what_if block (scenario.json); the flood rows of one date (flood.json, with the river_cell_m of
          the Gabrovo rows); the option rows of one ranked list (ivan/engine/run.py, _Run.options).
Data out: a kind; {section: true or false} or None; "same_as" written into each option row.
"""
from ivan.engine.elevation import is_number

# "river-rise": the water is computed from elevation.json and the rise (requirement P4); the default, as before
# the field existed. "flood-map": the water is flood.json's rows for the date, a published map of a flood that
# has not happened (a return period); the block only states the premise.
RIVER_RISE, FLOOD_MAP = "river-rise", "flood-map"
WHAT_IF_KINDS = (RIVER_RISE, FLOOD_MAP)

# The places at which the results file writes every decimal (run._tidy). Two figures equal at these places are
# the same figure for a reader of the file; float noise below them is not a difference.
PLACES = 6

# The figures of an option that must all be equal for it to be "the same as" another (lane brief, 29 Nov 2026).
# The three money figures are compared on likely, p10 and p90: the range the page shows.
MONEY = ("detour_cost_eur", "lost_time_eur", "extra_km_eur")
COUNTS = ("vehicle_days_with_no_route", "person_days_cut_off", "output_exposed_eur", "days")


def what_if_kind(what_if):
    """The kind of a what_if block; a block without "kind" is a river rise, as every block was before it."""
    return what_if.get("kind", RIVER_RISE)


def over_channel(rows, sections):
    """Whether each section listed on a date is a bridge whose ONLY water is the river in its channel.

    In:  rows      {section: its flood row on the date}; sections  the ids listed on the date
    Out: {section: True when its row says bridge_over_water, under_water_m 0 and river_cell_m above 0; False
         otherwise, a section without a row included}; None when no row of the date has river_cell_m, so that the
         field is absent where the data cannot tell (every scenario but Gabrovo's flood-map dates today).
    An unknown under_water_m (null) is not 0: such a bridge is not called over the channel.
    """
    if not any("river_cell_m" in row for row in rows.values()):
        return None
    flags = {}
    for section in sections:
        row = rows.get(section)
        flags[section] = bool(
            row
            and row.get("bridge_over_water") is True
            and is_number(row.get("under_water_m")) and row["under_water_m"] == 0
            and is_number(row.get("river_cell_m")) and row["river_cell_m"] > 0
        )
    return flags


def _figures(row):
    """The compared figures of one option row as the file writes them: rounded to PLACES, an unknown one None."""
    values = []
    for field in MONEY:
        money = row[field]
        values += [None] * 3 if money is None else [money["likely"], money["p10"], money["p90"]]
    values += [row[field] for field in COUNTS]
    return tuple(None if value is None else round(value, PLACES) for value in values)


def mark_same_as(rows):
    """Write "same_as" into each option row of one list (one date; the date's options or one answer of "check
    first"), in the order given, which is the engine's order after ranking.

    "same_as" is the id of the first earlier row whose every figure of MONEY and COUNTS is written the same in the
    file, or None: equal to none, or itself the first of its kind. A figure unknown (null) in both rows is written
    the same and shown the same ("not computed"), so it does not keep them apart; unknown in one row only does.
    Gabrovo's flood dates need this: their vehicle-days with no route are unknown for every option.
    """
    first = {}
    for row in rows:
        figures = _figures(row)
        row["same_as"] = first.get(figures)
        first.setdefault(figures, row["id"])
