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

# A section counts as wholly under water when no more than this many metres of it are dry (rounding of the
# lengths, which are drawn lines). Assumed.
WHOLE_SECTION_TOLERANCE_M = 0.5


def section_status(flood_row, kind, report=None, length_m=None):
    """Return the status of one section on one date.

    In:
      flood_row  None if the section has no row (no water was mapped on it), else a dict with
                 under_water_m      metres of the section under any water; None if unknown
                 deep_m             metres under water 0.3 m deep or more; None where no depth is known
                 evidence           "observed" (seen by the satellite) or "modelled"
                 bridge_over_water  True if a bridge of the section lies over the water
      kind       "real" or "hypothetical", from scenario.json
      report     None, "open" or "closed": a field report or a closure record for this section
      length_m   the length of the section, if known: it tells a bridge that lies wholly in the water from one
                 that only touches it at an end
    Out: the status.

    The order is the order of rule P1:
      1. A report or a record decides.
      2. A bridge over the water is unclear, because the map does not show whether a bridge still stands:
         when 20 m or more of it lie under water, or when the whole section is under water. A bridge that
         touches the water for a few metres at one end follows the 20 m rule below, as any other road does
         (code audit of 29 Nov 2026, finding 5).
         Water that only a model shows is unclear in a real event. In a hypothetical scenario all water is
         modelled, so there it follows the depth rule.
      3. At least 20 m under deep water, or 20 m or more of water of unknown depth: closed.
      4. At least 20 m under shallow water only: slow. Otherwise open.
    Unknown metres give "unclear", never "open": a missing value is not a dry road.
    """
    if report == "open":
        return "confirmed_open"
    if report == "closed":
        return "confirmed_closed"
    if flood_row is None:
        return "open"

    under_water = flood_row.get("under_water_m")
    if under_water is None:
        return "unclear"
    if flood_row.get("bridge_over_water"):
        whole_section = length_m is not None and under_water >= length_m - WHOLE_SECTION_TOLERANCE_M
        # Without a known length the old, careful rule stays: a bridge over water is unclear.
        if under_water >= TOUCHED_FROM_M or whole_section or length_m is None:
            return "unclear"
    if under_water < TOUCHED_FROM_M:
        return "open"
    if flood_row.get("evidence") == "modelled" and kind == "real":
        return "unclear"

    deep = flood_row.get("deep_m")
    if deep is None or deep >= TOUCHED_FROM_M:
        return "closed"
    # Water of unknown depth closes (finding 19): 20 m or more of the water have no known depth.
    depth_known = flood_row.get("depth_known_m")
    if depth_known is not None and under_water - depth_known >= TOUCHED_FROM_M:
        return "closed"
    return "slow"
