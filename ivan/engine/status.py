"""The status of a road section: rule P1 of docs/SPEC.md.

Purpose:  decide in one place whether a section is open, slow, closed or unclear.
Data in:  one row of flood.json for the section and date (agreement A, docs/SPEC.md section 4.3), the kind of
          the scenario, and a field report or closure record if there is one.
Data out: one of "open", "slow", "closed", "unclear", "confirmed_open", "confirmed_closed".

The data work reports what was measured (metres under water). Only this function turns that into a status, so
that the rule lives in one place.
"""

# A section counts as touched by the water when at least this many metres of it lie under water.
# Assumed: from the base plan, decision 009. Not a measured value.
TOUCHED_FROM_M = 20


def section_status(flood_row, kind, report=None):
    """Return the status of one section on one date.

    In:
      flood_row  None if the section has no row (no water was mapped on it), else a dict with
                 under_water_m      metres of the section under any water; None if unknown
                 deep_m             metres under water 0.3 m deep or more; None where no depth is known
                 depth_known_m      optional: metres of the water whose depth is known; the other
                                    under_water_m - depth_known_m metres are of unknown depth, not shallow
                 evidence           "observed" (seen by the satellite) or "modelled"
                 bridge_over_water  True if a bridge of the section lies over the water
      kind       "real" or "hypothetical", from scenario.json
      report     None, "open" or "closed": a field report or a closure record for this section
    Out: the status.

    The order is the order of rule P1:
      1. A report or a record decides.
      2. A bridge over the water is unclear, because the map does not show whether a bridge still stands.
         Water that only a model shows is unclear in a real event. In a hypothetical scenario all water is
         modelled, so there it follows the depth rule.
      3. At least 20 m under deep water, or under water of unknown depth: closed. A metre of unknown depth may be
         deep, so it counts with the deep metres and is never read as shallow.
      4. At least 20 m under shallow water only: slow. Otherwise open.
    Unknown metres give "unclear", never "open": a missing value is not a dry road.
    A section with no row is open: "no evidence of water", which is not the same as "judged dry". Road that no
    product could judge gets no row (owner's decision 3, 29 Nov 2026); the date's sentences say how much there is.
    """
    if report == "open":
        return "confirmed_open"
    if report == "closed":
        return "confirmed_closed"
    if flood_row is None:
        return "open"

    under_water = flood_row.get("under_water_m")
    if flood_row.get("bridge_over_water") or under_water is None:
        return "unclear"
    if under_water < TOUCHED_FROM_M:
        return "open"
    if flood_row.get("evidence") == "modelled" and kind == "real":
        return "unclear"

    deep = flood_row.get("deep_m")
    if deep is None:
        return "closed"
    # A row without depth_known_m (the worked example's) is read as if the depth of all its water were known.
    known = flood_row.get("depth_known_m")
    unknown_depth = under_water - known if known is not None else 0
    if deep + unknown_depth >= TOUCHED_FROM_M:
        return "closed"
    return "slow"
