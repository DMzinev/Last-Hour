"""The water of a what-if river rise, computed from elevation.json: requirement P4 of docs/SPEC.md.

Purpose:  turn the heights of elevation.json (agreement A, docs/SPEC.md section 4.3) and a stated river rise into
          the same figures that a row of flood.json holds, so that rule P1 (ivan/engine/status.py) and everything
          after it work on a what-if date exactly as on a date with a flood map.
Data in:  elevation.json: per road piece, one step of about step_m metres after another, each
          [length_m, height_above_river_m, reached_at_rise_m]; a river rise R in metres (a premise, Assumed);
          the depth limit of flood.json; network.json for the section and bridge flag of each piece.
Data out: flood rows {date, section, under_water_m, deep_m, depth_known_m, evidence, bridge_over_water}.

The heights come from a surface model (Copernicus DEM GLO-30, 30 m cells, with buildings, trees and bridge decks),
so every figure here is Modelled, and the rise itself is a premise. No figure is a measurement of a real flood.
Standard library only, like the rest of the engine.
"""
import math
from typing import TypeGuard

# Rule P1, step 2 (ivan/engine/status.py) knows two kinds of water: "observed" (seen by a satellite) and
# "modelled" (only a model shows it). Water computed from heights and a stated rise is the second kind.
EVIDENCE = "modelled"

# The flood files round metres to one decimal (dimitar/data/water.py); these rows do the same.
DECIMALS = 1


def is_number(value: object) -> TypeGuard[int | float]:
    """A finite int or float. bool is an int in Python, and true must not pass as 1 metre.

    A TypeGuard, not a TypeIs: False does not mean "not a float", since inf, nan and True are refused too."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _step_problems(piece, steps):
    """What does not fit in the step list of one piece; an empty list if it fits. Never reads a gap as 0."""
    where = f"elevation.json, piece {piece!r}"
    if not isinstance(steps, list) or not steps:
        # The form leaves out a piece that no rise up to max_rise_m reaches, so a listed piece has a step.
        return [f"{where} has no list of steps"]
    problems = []
    for number, step in enumerate(steps):
        if not isinstance(step, list) or len(step) != 3 or not all(is_number(value) for value in step):
            problems.append(f"{where}, step {number}: {step!r} is not three known numbers "
                            "[length_m, height_above_river_m, reached_at_rise_m]")
            continue
        length, height, reached = step
        if length <= 0:
            problems.append(f"{where}, step {number}: the length {length!r} is not above 0")
        if reached < height:
            problems.append(f"{where}, step {number}: reached_at_rise_m {reached!r} is below "
                            f"height_above_river_m {height!r}; water cannot reach a step below its own height")
    return problems


def piece_figures(pieces, rise_m, depth_limit_m):
    """The figures of a flood row for every piece that a river rise reaches.

    In:  pieces         the "pieces" of elevation.json: {piece id: [[length_m, height_above_river_m,
                        reached_at_rise_m], ...]}
         rise_m         the river rise R, in metres
         depth_limit_m  the depth from which a metre counts as deep (flood.json's depth_limit_m)
    Out: {piece id: {"under_water_m", "deep_m", "depth_known_m"}}, rounded to one decimal; a piece with no
         water (under 0.05 m once rounded) has no entry, as a piece of flood.json with no water has no row.
    Raises ValueError, naming the piece, for a step that is not three known numbers.

    A step is under water when reached_at_rise_m < R: a step reached at exactly R is still dry. Its depth is
    R - height_above_river_m, which is above R where the ground lies below the river level. The method gives a
    depth wherever it gives water, so depth_known_m equals under_water_m.
    """
    figures = {}
    for piece, steps in pieces.items():
        problems = _step_problems(piece, steps)
        if problems:
            raise ValueError("; ".join(problems))
        under = deep = 0.0
        for length, height, reached in steps:
            if not reached < rise_m:
                continue
            under += length
            # Rounded to 6 places before the comparison, so that float noise (2.3 - 2.0 = 0.2999999999999998)
            # does not make a depth of exactly the limit shallow.
            if round(rise_m - height, 6) >= depth_limit_m:
                deep += length
        under = round(under, DECIMALS)
        if under > 0:
            figures[piece] = {"under_water_m": under, "deep_m": round(deep, DECIMALS), "depth_known_m": under}
    return figures


def file_problems(elevation, piece_ids):
    """What does not fit in elevation.json; an empty list if it fits.

    In:  elevation  the content of elevation.json; piece_ids  the ids of the pieces of network.json
    Out: one sentence per problem. The label is checked by the caller against the engine's list of labels.
    """
    problems = []
    for key in ("source", "what"):
        if not isinstance(elevation.get(key), str) or not elevation[key].strip():
            problems.append(f"elevation.json has no text in {key!r}")
    for key in ("step_m", "max_rise_m"):
        if not is_number(elevation.get(key)) or elevation[key] <= 0:
            problems.append(f"elevation.json has {key} {elevation.get(key)!r}; it must be a number above 0")
    pieces = elevation.get("pieces")
    if not isinstance(pieces, dict):
        return problems + ["elevation.json has no object 'pieces'"]
    for piece, steps in pieces.items():
        if piece not in piece_ids:
            problems.append(f"elevation.json names the unknown piece {piece!r}")
        problems += _step_problems(piece, steps)
    return problems


def flood_rows(elevation, date_id, rise_m, depth_limit_m, network):
    """The flood rows of one what-if date, one per section that the rise reaches, in the order of network.json.

    In:  elevation  elevation.json, already checked with file_problems; date_id  the date of scenario.json;
         rise_m     its river_rise_m, above 0 and at most max_rise_m; depth_limit_m  flood.json's;
         network    network.json
    Out: rows in the form of flood.json's rows. A section of several pieces sums their metres.
         bridge_over_water is true when the water reaches a piece of the section that is a bridge: in a 30 m
         surface model the deck of a bridge cannot be told from the water under it, so the engine treats it as
         any bridge over water whose state is not known (rule P1: unclear).
    """
    figures = piece_figures(elevation["pieces"], rise_m, depth_limit_m)
    sums = {}
    for piece in network["pieces"]:
        if piece["id"] not in figures:
            continue
        row = sums.setdefault(piece["section"], {"under_water_m": 0.0, "deep_m": 0.0, "bridge_over_water": False})
        row["under_water_m"] += figures[piece["id"]]["under_water_m"]
        row["deep_m"] += figures[piece["id"]]["deep_m"]
        row["bridge_over_water"] = row["bridge_over_water"] or bool(piece["bridge"])
    rows = []
    for section, row in sums.items():
        under = round(row["under_water_m"], DECIMALS)
        rows.append({"date": date_id, "section": section, "under_water_m": under,
                     "deep_m": round(row["deep_m"], DECIMALS), "depth_known_m": under,
                     "evidence": EVIDENCE, "bridge_over_water": row["bridge_over_water"]})
    return rows
