"""A gravity estimate of the traffic between places, for roads that no count reaches (requirement C4).

Purpose:  decision 023. Most corridors of a case have no count; this gives them a Modelled figure, written as
          its own line and never added to the counted one.
Data in:  the road network and the places of a scenario folder (agreement A), two settings with published
          sources (car trips per resident per day; mean trip length), the sections that some date or option
          touches, and the counted corridors of traffic.json.
Data out: traffic rows of kind "gravity" (one per pair of places whose route can change), and a description
          of the fit with the check against every counted corridor.

The model is production-constrained:
    T_ij = rate x P_i x P_j x exp(-beta x d_ij) / sum_k (P_k x exp(-beta x d_ik))
Every place sends rate x its people trips a day, shared among the other places of the area by their people
and the road km between them. beta is fitted so that the mean trip of the area equals the published mean trip
length (Hyman's method). Said plainly: trips that leave the study area are kept inside it, and a small area
cannot reach a long mean trip at all; then beta is 0 and the results say so.
"""
import math

from ivan.engine.cost import _fastest_from, _graph

LABEL = "Modelled"


def _weights(row, people, beta):
    """The pull of each destination on one origin: people x exp(-beta x km).

    Shifted by the nearest destination's km, which changes no share but keeps the nearest weight at its
    people even for a large beta; unshifted, every weight can round to 0 and the origin would silently drop
    out of the mean.
    """
    nearest = min(row.values())
    return {place: people[place] * math.exp(-beta * (km - nearest)) for place, km in row.items()}


def mean_trip_km(distances, people, beta):
    """The mean road km of all trips for one beta.

    In:  distances {origin: {destination: km}}; people {place: number}; beta per km.
    The trip rate cancels out of the mean, so it is not needed here.
    """
    trips = km_total = 0.0
    for origin, row in distances.items():
        if not row:
            continue
        weights = _weights(row, people, beta)
        total = sum(weights.values())
        if total == 0 or people[origin] == 0:
            continue
        for place, weight in weights.items():
            share = people[origin] * weight / total
            trips += share
            km_total += share * row[place]
    return km_total / trips


def fit_beta(distances, people, target_km):
    """The beta whose mean trip equals target_km: (beta, reached).

    The mean falls as beta grows, from its longest at beta 0 (no fall-off) towards the mean with every trip
    to the nearest place. If even the beta-0 mean is not as long as the target, the area is too small for it:
    the result is (0.0, False), never a negative beta. A target at or below the nearest-place mean cannot be
    met by any beta, and the run is refused rather than given a figure that was not fitted.
    """
    longest = mean_trip_km(distances, people, 0.0)
    if target_km >= longest:
        return 0.0, math.isclose(target_km, longest)
    shortest = _nearest_mean_km(distances, people)
    if target_km <= shortest:
        raise ValueError(
            f"A mean trip of {target_km} km is not longer than {shortest:.2f} km, the mean with every trip to "
            "the nearest place: no distance parameter gives it. Check mean_trip_km in the settings."
        )
    high = 1.0
    while mean_trip_km(distances, people, high) > target_km:
        high *= 2
    low = 0.0
    for _ in range(60):  # halves the interval 60 times: past the precision of a float
        middle = (low + high) / 2
        if mean_trip_km(distances, people, middle) > target_km:
            low = middle
        else:
            high = middle
    return (low + high) / 2, True


def _nearest_mean_km(distances, people):
    """The limit of the mean trip for a very large beta: each place's people go to its nearest place(s)."""
    trips = km_total = 0.0
    for origin, row in distances.items():
        if not row or people[origin] == 0:
            continue
        nearest = min(row.values())
        if not any(people[place] for place, km in row.items() if km == nearest):
            continue  # nobody lives at the nearest places: the limit is set by the next ones; rare, not handled
        trips += people[origin]
        km_total += people[origin] * nearest
    return km_total / trips


def _trips(distances, people, rate, beta):
    """Directed trips a day: {(origin, destination): vehicles}, with the production constraint."""
    trips = {}
    for origin, row in distances.items():
        if not row:
            continue
        weights = _weights(row, people, beta)
        total = sum(weights.values())
        for place, weight in weights.items():
            trips[(origin, place)] = rate * people[origin] * weight / total if total else 0.0
    return trips


def _pieces_to(network, came_by, start, end):
    """The pieces of the route from start to end, read back from the search."""
    pieces, here = [], end
    while here != start:
        index = came_by[here]
        pieces.append(index)
        piece = network["pieces"][index]
        here = piece["from"] if piece["to"] == here else piece["to"]
    return pieces


def gravity_corridors(network, places, settings, touched, traffic):
    """The gravity corridors of a scenario and what the fit did.

    In:
      network, places  agreement A; a place with unknown people is left out (never counted as 0)
      settings         car_trips_per_resident_per_day and mean_trip_km, each with low / likely / high;
                       slow_speed_kmh (unused on the open network, but the graph builder asks for it)
      touched          the sections that some date or option makes other than open
      traffic          the rows of traffic.json; those with a count or a study get a check
    Out: (rows, about)
      rows   one traffic row per pair whose fastest open route crosses a touched section. Every other pair
             costs 0 in every state: closures only take roads away, so a route that avoids them stays fastest.
      about  rate, beta per mean trip length, the places left out, the check against each counted corridor
    Range per row (convention): the lowest and highest value over the three mean trip lengths and the low and
    high rate. The repeats draw each row on its own, so the range of a sum of many rows is narrower than it
    would be if the parameter were drawn once per repeat (Ivan's choice in chat, 28 Nov 2026).
    """
    known = [place for place in places if place["people"] is not None]
    left_out = [place["id"] for place in places if place["people"] is None]
    people = {place["id"]: place["people"] for place in known}
    junction_of = {place["id"]: place["junction"] for place in places}

    open_network = _graph(network, {}, settings["slow_speed_kmh"]["likely"])  # no section is slow when all are open
    searches = {}

    def search(junction):
        """Fastest open routes from a junction, and the piece by which each junction is reached."""
        if junction not in searches:
            came_by = {}
            searches[junction] = (_fastest_from(open_network, junction, came_by), came_by)
        return searches[junction]

    # Road km between every two known places. Two places at one junction have no road trip between them.
    distances = {}
    for origin in known:
        best, _ = search(origin["junction"])
        distances[origin["id"]] = {
            other["id"]: best[other["junction"]][1]
            for other in known
            if other["id"] != origin["id"] and other["junction"] != origin["junction"]
            and other["junction"] in best
        }

    rate = settings["car_trips_per_resident_per_day"]
    means = settings["mean_trip_km"]
    fits = {key: fit_beta(distances, people, means[key]) for key in ("low", "likely", "high")}
    runs = [_trips(distances, people, rate[r], fits[m][0]) for r in ("low", "high") for m in fits]
    likely = _trips(distances, people, rate["likely"], fits["likely"][0])

    flow = {}  # piece index -> vehicles a day both ways, most likely values
    rows = []
    order = [place["id"] for place in known]
    for n, origin in enumerate(order):
        _, came_by = search(junction_of[origin])
        for destination in order[n + 1:]:
            if destination not in distances[origin]:
                continue
            both = (origin, destination), (destination, origin)
            value = sum(likely[pair] for pair in both)
            pieces = _pieces_to(network, came_by, junction_of[origin], junction_of[destination])
            for index in pieces:
                flow[index] = flow.get(index, 0.0) + value
            if not touched & {network["pieces"][index]["section"] for index in pieces}:
                continue
            values = [sum(run[pair] for pair in both) for run in runs] + [value]
            rows.append({
                "id": f"gravity-{origin}-{destination}",
                "from": origin,
                "to": destination,
                "vehicles_per_day": {"value": value, "low": min(values), "high": max(values)},
                "upper_limit": None,
                "kind": "gravity",
                "provider": None,
                "year": None,
                "month": None,
                "vehicle_classes": None,
                "label": LABEL,
                "source": "Engine: gravity estimate (ivan/engine/gravity.py) from the people of places.json, the "
                          "road km of network.json, the trip rate and the mean trip length of the settings",
            })

    checks = []
    for row in traffic:
        counted = row["vehicles_per_day"]["value"]
        if counted is None or row.get("kind") == "gravity":
            continue
        _, came_by = search(junction_of[row["from"]])
        pieces = _pieces_to(network, came_by, junction_of[row["from"]], junction_of[row["to"]])
        length = sum(network["pieces"][index]["length_m"] for index in pieces)
        # Convention: the flow "on the counted road" is the length-weighted mean flow along the corridor's
        # route, since a count's exact station is not known for every corridor.
        modelled = (sum(flow.get(index, 0.0) * network["pieces"][index]["length_m"] for index in pieces) / length
                    if length else None)
        checks.append({"corridor": row["id"], "counted_vehicles_per_day": counted, "kind": row.get("kind"),
                       "modelled_vehicles_per_day": modelled})

    about = {
        "trip_rate_per_resident_per_day": rate["likely"],
        "trips_per_day": rate["likely"] * sum(people[place] for place in distances if distances[place]),
        "mean_trip_km": {key: means[key] for key in fits},
        "beta": {key: fits[key][0] for key in fits},
        "mean_trip_reached": {key: fits[key][1] for key in fits},
        "places_left_out": left_out,
        "pairs": sum(len(row) for row in distances.values()) // 2,
        "pairs_written": len(rows),
        "checks": checks,
        "label": LABEL,
        "source": "Engine: production-constrained gravity model; beta fitted to the mean trip length of the "
                  "settings (Hyman's method). A mean trip that the area cannot reach gives beta 0, said in "
                  "mean_trip_reached. Trips leaving the study area are kept inside it",
    }
    return rows, about
