"""The cost of one state: which corridors have a detour, what it costs, and who is cut off.

Purpose:  the core arithmetic of decision 019 (traffic per road times its detour) and decision 020 (people cut
          off and the output exposed).
Data in:  the road network, the status of each section, the traffic of each corridor, the places and the
          settings, in the shapes of agreement A (our requirements, section 4.3).
Data out: one row per corridor with every factor behind its euros (requirement C10), and the totals.

No trained model is used here. A corridor flagged "modelled" (the gravity estimate, ivan/engine/gravity.py) is
costed the same way but summed apart, in totals["modelled"], and never added to the counted totals (C4). A corridor's cost is
    vehicles x people per car x extra hours x value of time  +  vehicles x extra km x cost per km.
Routes are searched with Dijkstra's algorithm from the standard library, so the engine needs no road-network
library for this step.
"""
import heapq

# Statuses on which a section cannot be driven. "unclear" counts as closed until a report arrives
# (requirement P2); the other result is computed by calling state_cost again with the section open.
NOT_PASSABLE = {"closed", "unclear", "confirmed_closed"}


def _graph(network, statuses, slow_speed_kmh):
    """Build who-is-next-to-whom for one state.

    Out: {junction: [(neighbour, minutes, km, piece index), ...]}. A closed piece is left out; a slow piece is
    driven at the slow speed. A section that is not named in `statuses` is open.
    """
    graph = {junction["id"]: [] for junction in network["junctions"]}
    for index, piece in enumerate(network["pieces"]):
        status = statuses.get(piece["section"], "open")
        if status in NOT_PASSABLE:
            continue
        speed = slow_speed_kmh if status == "slow" else piece["speed_kmh"]
        km = piece["length_m"] / 1000
        minutes = km / speed * 60
        graph[piece["from"]].append((piece["to"], minutes, km, index))
        graph[piece["to"]].append((piece["from"], minutes, km, index))
    return graph


def _fastest_from(graph, start, came_by=None):
    """Fastest routes from one junction: {junction: (minutes, km along that route)}.

    Junctions that cannot be reached are missing from the result. If `came_by` is a dict, it is filled with
    the piece by which each junction is reached, so that a route can be read back (ivan/engine/gravity.py).
    """
    best = {start: (0.0, 0.0)}
    queue = [(0.0, 0.0, start)]
    while queue:
        minutes, km, here = heapq.heappop(queue)
        if minutes > best[here][0]:
            continue
        for neighbour, step_minutes, step_km, index in graph[here]:
            candidate = (minutes + step_minutes, km + step_km)
            if neighbour not in best or candidate[0] < best[neighbour][0]:
                best[neighbour] = candidate
                if came_by is not None:
                    came_by[neighbour] = index
                heapq.heappush(queue, (candidate[0], candidate[1], neighbour))
    return best


def corridor_euros(vehicles, extra_minutes, extra_km, settings):
    """The two money parts of one corridor: (lost time in euros, extra kilometres in euros).

    This is the only place where the formula of decision 019 is written. The cost of a state uses it with the
    most likely values, and the 1,000 repeats use it with the values drawn for one repeat.
    """
    lost_time = (
        vehicles
        * settings["people_per_car"]
        * extra_minutes
        / 60
        * settings["value_of_time_eur_per_person_hour"]
    )
    return lost_time, vehicles * extra_km * settings["cost_per_km_eur_per_car"]


def state_cost(network, statuses, traffic, places, main_town, settings):
    """Cost one state.

    In:
      network    {"junctions": [{"id"}], "pieces": [{"from", "to", "length_m", "speed_kmh", "section"}]}
      statuses   {section id: status}; sections that are not named are open
      traffic    [{"corridor", "from", "to", "vehicles_per_day"}, optional "modelled": True]; from and to are
                 place ids; vehicles_per_day is None where the traffic is unknown
      places     [{"id", "junction", "people"}]; people is None where unknown
      main_town  the id of the place that the others must be able to reach
      settings   value_of_time_eur_per_person_hour, cost_per_km_eur_per_car, people_per_car, slow_speed_kmh,
                 output_per_person_per_day_eur (one value each; the ranges are applied by the caller)
    Out:
      {"corridors": [...], "places": [...], "totals": {...}}
      places: one row for each place other than the main town: has it a route to the main town, and how many
      minutes longer that route is (requirement S10).

    Rules:
      - Extra time and extra distance are measured on the same route, the fastest one (requirement C3).
      - A corridor with no route is counted, not priced (decision 019, point 4).
      - A corridor with unknown traffic gets no euros; its extra minutes and km are still reported.
        A missing value stays missing: it is never treated as zero.
      - With a place cut off and no counted corridor cut, the counted vehicles with no route are unknown.
      - The output exposed is people cut off x output per person per day. It is an upper bound and is never
        added to the detour cost (decision 020).
    """
    junction_of = {place["id"]: place["junction"] for place in places}
    before = _graph(network, {}, settings["slow_speed_kmh"])
    now = _graph(network, statuses, settings["slow_speed_kmh"])
    routes_before = {}
    routes_now = {}

    def routes(cache, graph, start):
        if start not in cache:
            cache[start] = _fastest_from(graph, start)
        return cache[start]

    corridors = []
    # One set of sums for the counted corridors and one for the modelled ones (requirement C4).
    # no_route_unknown: a cut corridor whose traffic is unknown makes the whole count unknown (D8).
    sums = {group: {"lost_time": 0.0, "extra_km": 0.0, "priced": 0, "without_traffic": 0, "no_route": 0,
                    "no_route_unknown": False, "cut": 0}
            for group in ("counted", "modelled")}
    for row in traffic:
        group = sums["modelled" if row.get("modelled") else "counted"]
        start, end = junction_of[row["from"]], junction_of[row["to"]]
        usual = routes(routes_before, before, start).get(end)
        if usual is None:
            raise ValueError(f"Corridor {row['corridor']} has no route even with every road open.")
        current = routes(routes_now, now, start).get(end)
        vehicles = row["vehicles_per_day"]
        line = {
            "corridor": row["corridor"],
            "vehicles_per_day": vehicles,
            "route": current is not None,
            "extra_minutes": None,
            "extra_km": None,
            "lost_time_eur": None,
            "extra_km_eur": None,
        }
        corridors.append(line)
        if current is None:
            group["cut"] += 1
            if vehicles is None:
                group["no_route_unknown"] = True
            else:
                group["no_route"] += vehicles
            continue
        line["extra_minutes"] = current[0] - usual[0]
        line["extra_km"] = current[1] - usual[1]
        if vehicles is None:
            group["without_traffic"] += 1
            continue
        line["lost_time_eur"], line["extra_km_eur"] = corridor_euros(
            vehicles, line["extra_minutes"], line["extra_km"], settings
        )
        group["lost_time"] += line["lost_time_eur"]
        group["extra_km"] += line["extra_km_eur"]
        group["priced"] += 1

    usual_from_town = routes(routes_before, before, junction_of[main_town])
    reachable = routes(routes_now, now, junction_of[main_town])
    place_rows = []
    cut_off = []
    for place in places:
        if place["id"] == main_town:
            continue
        if place["junction"] not in usual_from_town:
            # Such a place would be counted as cut off by the flood, which it is not.
            raise ValueError(f"Place {place['id']} has no road to the main town even with every road open.")
        has_route = place["junction"] in reachable
        extra = None
        if has_route:
            extra = reachable[place["junction"]][0] - usual_from_town[place["junction"]][0]
        else:
            cut_off.append(place)
        place_rows.append({"id": place["id"], "route": has_route, "extra_minutes_to_main_town": extra})
    people_known = all(p["people"] is not None for p in cut_off)
    people_cut_off = sum(p["people"] for p in cut_off) if people_known else None
    output_per_person = settings.get("output_per_person_per_day_eur")
    exposed = None
    if people_cut_off is not None and output_per_person is not None:
        exposed = people_cut_off * output_per_person

    counted = _money_totals(sums["counted"])
    # People are cut off, but no counted corridor is cut: no count covers their trips, so the vehicles with no
    # route are unknown, not 0 (Tsarevo on 5 Sep 2023). The gravity line has its own figure and keeps it.
    if cut_off and sums["counted"]["cut"] == 0:
        counted["vehicles_per_day_with_no_route"] = None
    modelled = _money_totals(sums["modelled"]) if any(row.get("modelled") for row in traffic) else None
    return {
        "corridors": corridors,
        "places": place_rows,
        "totals": {
            **counted,
            "modelled": modelled,
            "places_cut_off": [p["id"] for p in cut_off],
            "people_cut_off": people_cut_off,
            "output_exposed_eur_per_day": exposed,
        },
    }


def _money_totals(group):
    """The detour cost and the vehicles with no route of one group of corridors.

    With no priced corridor and some traffic unknown, there is no total to show: None, not zero.
    """
    nothing_known = group["priced"] == 0 and group["without_traffic"] > 0
    return {
        "lost_time_eur": None if nothing_known else group["lost_time"],
        "extra_km_eur": None if nothing_known else group["extra_km"],
        "detour_cost_eur": None if nothing_known else group["lost_time"] + group["extra_km"],
        "corridors_without_traffic": group["without_traffic"],
        "vehicles_per_day_with_no_route": None if group["no_route_unknown"] else group["no_route"],
    }
