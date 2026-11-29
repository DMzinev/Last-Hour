"""The repair cost of flooded roads: requirement C13 of docs/SPEC.md, the block road_repair of agreement B.

Purpose:  a ceiling for the direct damage to the roads under water on each date, with the published tables of
          van Ginkel, K. C. H., Dottori, F., Alfieri, L., Feyen, L., Koks, E. E. (2021), "Flood risk assessment of
          the European road network", Natural Hazards and Earth System Sciences 21, 1011-1027,
          doi 10.5194/nhess-21-1011-2021 (CC BY 4.0), and its supplement. Shown apart; never added to the detour
          cost.
Data in:  network.json (the road type and the bridge flag of each piece) and flood.json (per date and section:
          under_water_m, deep_m, the optional depth_known_m, depth_limit_m) of a scenario folder (agreement A).
Data out: one entry per date: per road type the flooded metres by depth class, the cost per km and the euros at
          most, at the article's high-flow and low-flow curves; what was left out and why.

Why a ceiling and not an estimate: flood.json holds three depth classes (below the depth limit, at or above it,
unknown), not a depth per metre. A damage curve does not fall with depth, so the share at the first tabulated
depth at or above the limit bounds the shallow metres, and the share at the deepest tabulated depth bounds the
rest. No value is interpolated between tabulated points: the article does not say how.

Why the high-flow curve is the headline: the article takes river floods to be slow and spans that slow velocity
with two curves, a low-flow and a high-flow one (paper.txt lines 314-320 and 360); its deterministic figure is their
average (line 393). The low-flow curve is only the bottom of that span, so only the high-flow curve bounds it.
"""

# Supplement, Table S3, p. 4 (si.txt lines 149-163): the OpenStreetMap "highway" values of each road type of the
# article. "track" and "none" get no damage (si.txt line 147), and so does every value not listed ("all other
# unknown tags" are "none"). turning_circle is listed under both "Other" and "None" (lines 158 and 162): it is
# left out of both, so it falls to "none", the reading that prices nothing the table does not price for sure.
KIND = {
    "motorway": "motorway", "motorway_link": "motorway", "motorway_junction": "motorway",
    "trunk": "trunk", "trunk_link": "trunk",
    "primary": "primary", "primary_link": "primary",
    "secondary": "secondary", "secondary_link": "secondary",
    "tertiary": "tertiary", "tertiary_link": "tertiary",
    **dict.fromkeys(("unclassified", "residential", "living_street", "service", "pedestrian", "bus_guideway",
                     "escape", "raceway", "road", "cycleway", "construction", "bus_stop", "crossing",
                     "mini_roundabout", "passing_place", "rest_area", "traffic_island", "yes", "emergency_bay"),
                    "other"),
    **dict.fromkeys(("track", "unsurfaced", "corridor", "trail", "footway", "path"), "track"),
    **dict.fromkeys(("none", "bridleway", "steps", "proposed", "elevator", "emergency_access_point", "give_way",
                     "speed_camera", "street_lamp", "services", "stop", "traffic_signals", "toll_gantry",
                     "disused", "dummy", "planned", "razed", "abandoned"), "none"),
}

# The road types that the article prices, in the order of its tables.
PRICED = ("motorway", "trunk", "primary", "secondary", "tertiary", "other")

# Supplement, Table S11, p. 12 (si.txt lines 470-480): the minimum and maximum construction cost, in 2015 euros per
# km of OpenStreetMap line, average price level of the former EU-28, for the default number of lanes (motorway and
# trunk 1x2 per line, as a 2x2 road is two lines; primary to tertiary 2x1; other 1x1).
CONSTRUCTION_COST_EUR_PER_KM = {
    "motorway": (1_750_000, 17_500_000),
    "trunk": (1_250_000, 3_750_000),
    "primary": (1_000_000, 3_000_000),
    "secondary": (500_000, 1_500_000),
    "tertiary": (200_000, 600_000),
    "other": (100_000, 300_000),
}

# Article, Table 2, p. 1018 (paper.txt lines 421-434), in per cent there; supplement, Table S13, p. 12 (si.txt lines
# 498-511), as fractions: the damage as a share of the construction cost at tabulated depths (cm, share).
CURVES = {
    "C1": ((0, 0), (50, 0.01), (100, 0.03), (150, 0.075), (200, 0.10), (600, 0.20)),
    "C2": ((0, 0), (50, 0.02), (100, 0.06), (150, 0.10), (200, 0.12), (600, 0.22)),
    "C3": ((0, 0), (50, 0.002), (100, 0.004), (150, 0.025), (200, 0.03), (600, 0.04)),
    "C4": ((0, 0), (50, 0.015), (100, 0.04), (150, 0.20), (200, 0.25), (600, 0.35)),
    "C5": ((0, 0), (50, 0.015), (100, 0.025), (200, 0.035), (600, 0.05)),
    "C6": ((0, 0), (50, 0.12), (100, 0.20), (200, 0.28), (600, 0.35)),
}

# Per road type, its designs: (low-flow curve, high-flow curve, the part of the construction cost range that the
# design goes with, as fractions of the way from the minimum to the maximum). Article, Table 1 note c, p. 1016
# (paper.txt line 308), and the footnote of Table S13 (si.txt lines 512-513): motorway and trunk with accessories
# (C1, C2) take 50 %-100 % of the range, without (C3, C4) 0 %-50 %. Other roads (C5, C6) take the whole range
# (Table 1, paper.txt lines 302-305). Our network does not say whether a road has lighting, so both designs of
# motorway and trunk are kept and the larger ceiling counts.
ROAD_DESIGNS = {
    "motorway": (("C1", "C2", 0.5, 1.0), ("C3", "C4", 0.0, 0.5)),
    "trunk": (("C1", "C2", 0.5, 1.0), ("C3", "C4", 0.0, 0.5)),
    **dict.fromkeys(("primary", "secondary", "tertiary", "other"), (("C5", "C6", 0.0, 1.0),)),
}

SOURCE = ("Engine: flooded metres of flood.json by road type of network.json x the tables of van Ginkel et al. "
          "(2021), doi 10.5194/nhess-21-1011-2021 (CC BY 4.0): construction cost per km (supplement, Table S11), "
          "damage curves (Table 2; supplement, Table S13), road types (supplement, Table S3)")

NOTES = [
    "A ceiling, not an estimate: flood.json holds the metres below the depth limit, at or above it and of unknown "
    "depth, not the depth of each metre, so shallow metres take the share at the first tabulated depth at or above "
    "the limit and the others the share at the deepest tabulated depth (600 cm). No value is interpolated.",
    "For river floods the article takes the damage to lie between its low-flow and high-flow curves, and its "
    "central figure is their average. eur_at_most uses the high-flow curve, the ceiling for a river flood; "
    "eur_at_most_low_flow uses the low-flow curve, the bottom of that range, and is a ceiling only if the water "
    "barely moved.",
    "Flash floods in small steep catchments can move faster than the article's high-flow curve allows, and then "
    "the damage can pass eur_at_most (the article, section 4).",
    "Prices are 2015 euros at the average level of the former EU-28. The article's scaling to a country by its real "
    "GDP per head is not applied.",
    "The default number of lanes of each road type is assumed, because the network holds no lane count. More lanes "
    "cost more: 25 % per lane in the article.",
    "For motorway and trunk the larger of the two road designs (with and without accessories such as lighting) is "
    "taken, because the network does not say whether a road has lighting.",
    "Bridges are left out, as in the article. A section that holds a bridge is left out whole, its road metres "
    "too, because flood.json gives the metres of a section and not of each piece.",
    "Direct damage to the road only, never added to the detour cost.",
]


def _ceiling_share(curve, depth_limit_cm):
    """The largest share that metres of each class can reach on one curve.

    Out: (shallow, deep_or_unknown). Shallow metres lie below the limit, so below the first tabulated depth at or
         above it; the other metres may be at any depth, so at most the deepest tabulated point. Both rest on the
         curve not falling with depth (ivan/tests/test_engine_repair.py checks it).
    """
    points = CURVES[curve]
    shallow = next((share for depth, share in points if depth >= depth_limit_cm), points[-1][1])
    return shallow, points[-1][1]


def _ceilings_per_km(kind, depth_limit_m):
    """Euros of damage per km of line at most, on the low-flow and on the high-flow curves: over the designs of the
    road type, the largest of (the share ceiling x the top of the design's cost range)."""
    low, high = CONSTRUCTION_COST_EUR_PER_KM[kind]
    result = {}
    for flow, position in (("low_flow", 0), ("high_flow", 1)):
        shallow, deep = 0, 0
        for design in ROAD_DESIGNS[kind]:
            top = low + design[3] * (high - low)
            share_shallow, share_deep = _ceiling_share(design[position], depth_limit_m * 100)
            shallow, deep = max(shallow, share_shallow * top), max(deep, share_deep * top)
        result[flow] = {"shallow": shallow, "deep_or_unknown": deep}
    return result


def _depth_classes(row):
    """The metres of a flood row by depth class: (shallow, deep, of unknown depth).

    deep_m None means no depth is known at all. Without the field depth_known_m (older folders such as the
    worked example) the depth of all the water is known unless deep_m is None. A negative class is a data error.
    """
    under, deep = row["under_water_m"], row["deep_m"]
    if under is None:
        raise ValueError(f"flood.json, section {row['section']!r} on {row['date']}: under_water_m is unknown, so its "
                         "repair cost cannot be bounded")
    deep = 0 if deep is None else deep
    if "depth_known_m" in row:
        known = row["depth_known_m"]
    else:
        known = 0 if row["deep_m"] is None else under
    classes = (known - deep, deep, under - known)
    # Rounded as the results file rounds (run._tidy), so that float noise of 0.1 m figures is not an error.
    if any(round(metres, 6) < 0 for metres in classes):
        raise ValueError(f"flood.json, section {row['section']!r} on {row['date']}: under_water_m {under}, deep_m "
                         f"{row['deep_m']}, depth_known_m {row.get('depth_known_m')} give a negative depth class")
    return classes


def road_repair(network, flood, dates, label):
    """The block road_repair of agreement B.

    In:  network  network.json; flood  flood.json; dates  the date ids of the scenario, in order;
         label    the label of the block (run.py: the weakest of flood.json's and "Modelled")
    Out: None when flood.json has no rows; else one entry per date.
    """
    if not flood["rows"]:
        return None
    pieces = {}
    for piece in network["pieces"]:
        pieces.setdefault(piece["section"], []).append(piece)
    ceilings = {kind: _ceilings_per_km(kind, flood["depth_limit_m"]) for kind in PRICED}

    entries = []
    for date in dates:
        left_out = {"bridge_sections": 0, "bridge_m": 0, "no_damage_type_sections": 0, "no_damage_type_m": 0,
                    "mixed_type_sections": 0}
        by_kind = {}
        for row in flood["rows"]:
            if row["date"] != date:
                continue
            shallow, deep, unknown = _depth_classes(row)
            section_pieces = pieces[row["section"]]
            types = {piece["road_type"] for piece in section_pieces}
            if any(piece["bridge"] for piece in section_pieces):
                left_out["bridge_sections"] += 1
                left_out["bridge_m"] += row["under_water_m"]
            elif len(types) > 1:
                # Which metres lie on which type is not in flood.json; not guessed.
                left_out["mixed_type_sections"] += 1
            elif KIND.get(next(iter(types))) not in PRICED:
                left_out["no_damage_type_sections"] += 1
                left_out["no_damage_type_m"] += row["under_water_m"]
            else:
                kind = KIND[next(iter(types))]
                totals = by_kind.setdefault(kind, {"sections": 0, "shallow": 0, "deep": 0, "depth_unknown": 0})
                totals["sections"] += 1
                totals["shallow"] += shallow
                totals["deep"] += deep
                totals["depth_unknown"] += unknown

        rows = []
        for kind in PRICED:
            if kind not in by_kind:
                continue
            totals, ceiling = by_kind[kind], ceilings[kind]
            euros = {}
            for flow in ("low_flow", "high_flow"):
                euros[flow] = (totals["shallow"] / 1000 * ceiling[flow]["shallow"]
                               + (totals["deep"] + totals["depth_unknown"]) / 1000 * ceiling[flow]["deep_or_unknown"])
            low, high = CONSTRUCTION_COST_EUR_PER_KM[kind]
            rows.append({
                "road_type": kind,
                "sections": totals["sections"],
                "flooded_m": {key: totals[key] for key in ("shallow", "deep", "depth_unknown")},
                "construction_cost_eur_per_km": {"low": low, "high": high},
                "damage_at_most_eur_per_km": ceiling,
                "curves": [curve for design in ROAD_DESIGNS[kind] for curve in design[:2]],
                "eur_at_most": euros["high_flow"],
                "eur_at_most_low_flow": euros["low_flow"],
            })
        entries.append({
            "date": date,
            "rows": rows,
            "total_eur_at_most": sum(row["eur_at_most"] for row in rows),
            "total_eur_at_most_low_flow": sum(row["eur_at_most_low_flow"] for row in rows),
            "left_out": left_out,
            "at_most": True,
            "label": label,
            "source": SOURCE,
            "notes": NOTES,
        })
    return entries
