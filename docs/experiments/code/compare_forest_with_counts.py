"""Rebuild the comparison table of docs/experiments/2026-11-28-forest-against-counts.md from the saved data.

Data in:  docs/experiments/data/forest-sections-2015.json (1,035 road sections of the ETH data set, 2015)
Data out: a table on the screen; nothing is written.
Run:      python3 docs/experiments/code/compare_forest_with_counts.py

The place coordinates below were typed from memory and are good to a kilometre or two. They are an assumption
of this check, not measured values. The counts are in the experiment note, with their sources.
"""
import json
import math
import pathlib

DATA = pathlib.Path(__file__).resolve().parent.parent / "data" / "forest-sections-2015.json"

# (longitude, latitude) of the places next to which a section is looked up. Assumed, see the note above.
PLACES = {
    "Soufli": (26.300, 41.193),
    "Didymoteicho": (26.496, 41.349),
    "Thourio": (26.56, 41.47),
    "Kastanies": (26.478, 41.645),
    "Gabrovo": (25.334, 42.874),
    "Shipka pass": (25.32, 42.75),
    "Dryanovo": (25.47, 42.98),
    "Primorsko": (27.757, 42.268),
    "Chernomorets": (27.639, 42.444),
    "Tsarevo": (27.845, 42.169),
}
MIN_LENGTH_M = 1500  # shorter pieces are junction fragments
MAX_DISTANCE_KM = 3.0


def distance_km(a, b):
    """Flat-earth distance between two (lon, lat) points; good enough over a few kilometres."""
    dx = (a[0] - b[0]) * 111.32 * math.cos(math.radians(a[1]))
    dy = (a[1] - b[1]) * 110.57
    return math.hypot(dx, dy)


def main():
    with open(DATA, encoding="utf-8") as handle:
        sections = json.load(handle)
    print(f"{len(sections)} sections read")
    print("place | road type | length km | 5 % | median | 95 % | from > to (lat, lon)")
    for name, point in PLACES.items():
        rows = []
        for section in sections.values():
            if (section["LEN"] or 0) < MIN_LENGTH_M:
                continue
            if min(distance_km(p, point) for p in section["pts"]) > MAX_DISTANCE_KM:
                continue
            start, end = section["pts"][0], section["pts"][-1]
            rows.append((int(section["GP_RTP"]), round(section["LEN"] / 1000, 1), round(section["q__0_05"]),
                         round(section["median"]), round(section["q__0_95"]),
                         f"{start[1]:.3f},{start[0]:.3f} > {end[1]:.3f},{end[0]:.3f}"))
        for row in sorted(rows, key=lambda r: (r[0], -r[1]))[:6]:
            print(name, "|", " | ".join(str(value) for value in row))


if __name__ == "__main__":
    main()
