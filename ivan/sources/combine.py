"""One or more product layers turned into the flood rows of one date.

Purpose:  give, from layers read natively from the Copernicus products, the rows that the data build
          (dimitar/data/water.py, measure()) gives, so that rule P1 and the costs see the same form.
Data in:  the steps of the pieces (steps.piece_steps) and one or more layers (the form is in __init__.py).
Data out: the rows of flood.json for one date, and per piece the metres that each layer could not judge.

The rules, each with the line of dimitar/data/water.py it comes from:
  R1 Walking a piece: max(1, ceil(length / 5 m)) equal steps, the middle of each is its sample, lengths
     scaled to the piece's length_m (lines 277, 292-294). Done in steps.py. Unlike water.py, which measures
     under_water_m and observed_water_m as the exact length of the line inside the water outline (lines 279,
     288), here every figure is counted by steps: a step is wet or dry as a whole, so a figure can differ from
     the data build's by up to one step at each edge of the water.
  R2 A piece has a row only with at least 0.1 m in water, rounded to 0.1 m (lines 280-282). Every metre
     figure is rounded to 0.1 m and never more than under_water_m (line 311); under_water_m is never more
     than the piece's length (line 280; length_m is itself rounded to 0.1 m by roads.py).
  R3 under_water_m: the metres of the wet steps. A step is wet when any layer says water there (water.py:
     seen or modelled water, line 177).
  R4 observed_water_m: the metres of the wet steps that a satellite saw (line 288). None (unknown, not 0)
     when any step of the piece, wet or dry, lies outside every satellite image ("looked" False in every
     layer that has a verdict): water.py's "not wholly inside the image outline" (line 284).
  R5 deep_m and depth_known_m count only wet steps (line 299: a depth pixel spills over the water's edge).
     A step's depth is known when a layer gives an exact depth there, or a lower bound at or above the limit
     (a depth class that starts below the limit says nothing sure, line 201). It is deep when any exact depth
     or any lower bound is at or above the limit (lines 303-307, comparison ">="). Where two sources disagree
     (one below the limit, the other at or above it) the step counts as deep: the rule of water.py for its
     depth picture and depth classes (lines 13-14, 316), applied to any two layers. deep_m is None and
     depth_known_m 0.0 when no wet step has a known depth (lines 290, 313-317).
  R6 evidence: "observed" when observed_water_m is known and at least observed_min_m (20 m), else
     "modelled" (lines 327-328). No other threshold.
  R7 bridge_over_water: the piece is a bridge (network.json "bridge") and has a row (line 329): any of it
     in water. Whether the water reaches the deck is not known.
  R8 (new, not in water.py) A reading with "cannot_judge" True gives no verdict on water: it never removes
     water that another layer shows, and alone it leaves the step unknown. Its metres are counted per layer
     as cannot_judge_m. A step on which no layer gives a verdict is unknown, never dry: its metres are
     water_unknown_m. water.py had no such case (outside the mapped area it read no water as dry).

Extra fields of a row, beyond the form of flood.json (run.py reads rows by key and ignores other fields):
  water_unknown_m  (Derived) metres of the piece on which no layer says water or no water.
  cannot_judge_m   (Derived) {layer name: metres on which that layer said it cannot tell}.
"""
import math

# From how many seen metres a row says "observed": the recipes' observed_min_m (water.py, line 234).
OBSERVED_MIN_M = 20.0

# The smallest wet length that gives a row (water.py, line 281).
ROW_FROM_M = 0.1

FIELDS = {
    "water_unknown_m": {
        "label": "Derived",
        "what": "Metres of the piece on which no product says water or no water: unknown, not dry"},
    "cannot_judge_m": {
        "label": "Derived",
        "what": "Per product layer, the metres of the piece on which that product says it cannot tell "
                "(for example the exclusion layer of the Global Flood Monitoring)"},
}


def _verdict(reading):
    """True / False / None: what one reading says about water; None when it says nothing or cannot judge."""
    if reading is None or reading.get("cannot_judge"):
        return None
    return reading.get("water")


def _looked(reading):
    """Whether a satellite image covers the step of this reading (its seen water is known)."""
    if _verdict(reading) is None:
        return False
    return bool(reading.get("looked", reading.get("seen")))


def _readings(layers, piece_id, count):
    """The readings of every layer for one piece: {layer name: list of count readings, None where absent}."""
    out = {}
    for name, layer in layers.items():
        readings = layer.get(piece_id)
        if readings is None:
            readings = [None] * count
        elif len(readings) != count:
            raise ValueError(f"Layer '{name}' has {len(readings)} readings for piece '{piece_id}', "
                             f"which has {count} steps: the layer was not made from these steps")
        out[name] = readings
    return out


def _depth(readings, depth_limit_m):
    """(known, deep) for one wet step, from the depths of all its readings (rule R5)."""
    known = deep = False
    for reading in readings:
        if reading is None or reading.get("cannot_judge"):
            continue
        depth = reading.get("depth_m")
        if depth is None or (isinstance(depth, float) and math.isnan(depth)):
            continue
        at_least = depth >= depth_limit_m
        if reading.get("depth_at_least"):
            known |= at_least
        else:
            known = True
        deep |= at_least
    return known, deep


def flood_rows(date_id, steps, layers, depth_limit_m, bridges, observed_min_m=OBSERVED_MIN_M):
    """The flood rows of one date, from one or more layers.

    Input: date_id = the date's id in scenario.json; steps = steps.piece_steps(...) {piece id: [(length_m,
      longitude, latitude), ...]}; layers = {layer name: layer} (form in __init__.py), every layer made
      from these same steps; depth_limit_m = from which depth a metre is deep (flood.json depth_limit_m);
      bridges = the ids of the bridge pieces; observed_min_m = from how many seen metres a row says
      "observed".
    Output: (rows, cannot_judge_m). rows: a list, in the order of `steps`, of {"date", "section",
      "under_water_m", "observed_water_m", "deep_m", "depth_known_m", "evidence", "bridge_over_water",
      "water_unknown_m", "cannot_judge_m"}; a piece with less than 0.1 m of wet steps (dry, or wholly
      unknown) has no row. cannot_judge_m: {piece id: {layer name: metres}} for every piece (with a row or
      not) on which a layer could not judge some step.
    Assumptions: rules R1-R8 of the header.
    """
    rows, judged = [], {}
    for piece_id, piece in steps.items():
        if not piece:
            continue
        lengths = [s[0] for s in piece]
        by_layer = _readings(layers, piece_id, len(piece))
        per_step = list(zip(*by_layer.values())) if by_layer else [()] * len(piece)

        cannot = {}
        for name, readings in by_layer.items():
            # Not named `metres`: the helper metres(mask) below has that name in this same function.
            cannot_m = sum(l for l, x in zip(lengths, readings) if x is not None and x.get("cannot_judge"))
            if cannot_m > 0:
                cannot[name] = round(cannot_m, 1)
        if cannot:
            judged[piece_id] = cannot

        verdicts = [[_verdict(x) for x in readings] for readings in per_step]
        wet = [any(v is True for v in vs) for vs in verdicts]
        unknown = [all(v is None for v in vs) for vs in verdicts]
        cap = round(sum(lengths), 1)
        under_water_m = min(round(sum(l for l, w in zip(lengths, wet) if w), 1), cap)
        if under_water_m < ROW_FROM_M:
            continue

        def metres(mask):
            """The metres of the steps of a mask, rounded, never more than the wet length (water.py, line 311)."""
            return min(round(sum(l for l, m in zip(lengths, mask) if m), 1), under_water_m)

        if all(any(_looked(x) for x in readings) for readings in per_step):
            seen = [w and any(_verdict(x) is True and x.get("seen") for x in readings)
                    for w, readings in zip(wet, per_step)]
            observed_water_m = metres(seen)
        else:
            observed_water_m = None

        depth = [_depth(readings, depth_limit_m) if w else (False, False) for w, readings in zip(wet, per_step)]
        known = [k for k, _ in depth]
        deep_m, depth_known_m = None, 0.0
        if any(known):
            deep_m = metres([d for _, d in depth])
            depth_known_m = metres(known)

        rows.append({
            "date": date_id,
            "section": piece_id,
            "under_water_m": under_water_m,
            "observed_water_m": observed_water_m,
            "deep_m": deep_m,
            "depth_known_m": depth_known_m,
            "evidence": ("observed" if observed_water_m is not None and observed_water_m >= observed_min_m
                         else "modelled"),
            "bridge_over_water": piece_id in bridges,
            "water_unknown_m": round(sum(l for l, u in zip(lengths, unknown) if u), 1),
            "cannot_judge_m": cannot,
        })
    return rows, judged
