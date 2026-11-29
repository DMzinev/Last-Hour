"""Two fields the page reads from a date and must not compute itself (our requirements section 4.4).

Purpose:  1. "lead_in_doubt": the rule of the project counts an "unclear" road section as closed until a report
             arrives (requirement P2). So part of a date's "people cut off" may hold only because of unclear
             sections. This splits the figure into the people cut off even with every unclear section open
             ("firm") and the rest ("in doubt"), so that the page can draw a two-part bar without subtracting.
          2. "locator": a road section with no name is headed "Unnamed road" on the page; several such rows cannot
             be told apart. The locator names the nearest place of places.json and the road's number or class.
Data in:  the run (ivan/engine/run.py, _Run): its network, places, main town, settings and bridges.
Data out: lead_in_doubt: a dict or None; locators: {section: text or None}.

People are counted by ivan/engine/cost.py's state_cost, the engine's one way of counting people cut off, with no
traffic (people do not depend on traffic), so this module holds no reachability of its own.
Only the standard library is needed.
"""
from ivan.engine.cost import state_cost

# Trying each unclear section alone costs one search of the network each: measured on 29 Nov 2026 at about 0.4 s
# for a Gabrovo date with 40 unclear sections. Evros's dates have up to 74. Above this count the reason names no
# count of sections: a limit of effort, not a rule of the data (revisit for a network much larger than Evros's).
TRY_ONE_BY_ONE_AT_MOST = 100
PLACES_LISTED = 5
REASON_LONGEST = 110
# Beyond this straight-line distance "near <place>" would mislead more than help (Assumed, not measured).
LOCATOR_WITHIN_M = 10_000

SOURCE = ("Engine: the people cut off of this date's state (unclear road sections count as closed until a report "
          "arrives), counted again with every unclear section open and all else as it is; most likely values")


def _cut_off(engine, statuses):
    """(people cut off, ids of the places cut off) for these statuses, by state_cost."""
    totals = state_cost(engine.network, statuses, [], engine.places, engine.scenario["main_town"],
                        engine.likely)["totals"]
    return totals["people_cut_off"], totals["places_cut_off"]


def _opened(statuses, sections):
    return {**statuses, **{section: "open" for section in sections}}


def _depends_on(engine, statuses, unclear, people, firm):
    """The unclear sections on which the people in doubt depend, or None when that cannot be said cheaply.

    A section counts when opening it alone returns somebody; the set is kept only if opening all of it together
    returns everyone in doubt, so that "cut off only while these stay unchecked" is what the network shows.
    Two unclear sections in a row return nobody alone: then no set is claimed (None)."""
    if len(unclear) > TRY_ONE_BY_ONE_AT_MOST:
        return None
    matters = [section for section in unclear if _cut_off(engine, _opened(statuses, [section]))[0] < people]
    if not matters or _cut_off(engine, _opened(statuses, matters))[0] != firm:
        return None
    return matters


def _sections_words(engine, sections):
    """"2 bridges", "1 road section": the words for a set of sections. Nothing is said of the water: the same
    roads under the same water must read the same whichever way the water was found (test_engine_elevation)."""
    count = len(sections)
    if all(section in engine.bridges for section in sections):
        words = "bridge" if count == 1 else "bridges"
    else:
        words = "road section" if count == 1 else "road sections"
    return f"{count} {words}"


def _reason(place_name, people_in_doubt, condition):
    """One plain line of at most REASON_LONGEST characters. With one place in doubt it is named; a name too long
    for the line, or several places, give the count of people instead."""
    if place_name is not None:
        line = f"{place_name} is cut off only while {condition}."
        if len(line) <= REASON_LONGEST:
            return line
    return f"{people_in_doubt:,} of these people are cut off only while {condition}."


def lead_in_doubt(engine, date, statuses, people_cut_off, label):
    """The split of a date's people cut off into firm and in doubt, or None.

    In:  engine          the run (see the header)
         date            the date's id
         statuses        the statuses of the date (rule P1)
         people_cut_off  the date's people cut off as its state counts them; None when unknown
         label           the label of the state's totals
    Out: {"people_firm", "people_in_doubt", "places": [{"name", "people"}], "more_places", "unclear_sections",
          "reason", "label", "source"}, or None when the date has no unclear section, nobody is in doubt, or the
          people cut off are unknown (no split of an unknown).
    """
    unclear = [section for section, status in statuses.items() if status == "unclear"]
    if not unclear or people_cut_off is None:
        return None
    # Imported here: ivan/engine/run.py imports this module before it defines weakest.
    from ivan.engine.run import weakest
    people, places_now = _cut_off(engine, statuses)
    if people != people_cut_off:
        raise ValueError(f"People cut off on {date}: the state counts {people_cut_off}, state_cost {people}.")
    firm, places_firm = _cut_off(engine, _opened(statuses, unclear))
    if firm == people:
        return None
    about = {place["id"]: place for place in engine.places}
    still_cut = set(places_firm)
    in_doubt = sorted((about[place] for place in places_now if place not in still_cut),
                      key=lambda place: -place["people"])
    listed = [{"name": place["name"], "people": place["people"]} for place in in_doubt[:PLACES_LISTED]]

    depends = _depends_on(engine, statuses, unclear, people, firm)
    if depends is None:
        condition = "unchecked road sections count as closed"
    else:
        condition = f"{_sections_words(engine, depends)} {'stays' if len(depends) == 1 else 'stay'} unchecked"
    reason = _reason(in_doubt[0]["name"] if len(in_doubt) == 1 else None, people - firm, condition)
    return {
        "people_firm": firm,
        "people_in_doubt": people - firm,
        "places": listed,
        "more_places": len(in_doubt) - len(listed),
        "unclear_sections": len(unclear),
        "reason": reason,
        # Counted by the engine from the state's inputs: never stronger than Derived.
        "label": weakest([label, "Derived"]),
        "source": SOURCE,
    }


def attach(engine, date, statuses, totals):
    """Write "lead_in_doubt" into the totals of a date's own state, when there is one to write."""
    lead = lead_in_doubt(engine, date, statuses, totals["people_cut_off"], totals["label"])
    if lead is not None:
        totals["lead_in_doubt"] = lead


def locators(network, places, sections):
    """{section: "near <place>[, road <ref> | , <class> road]" or None} for the listed sections.

    The middle of a section is the mean of the middles of its pieces; the place is the nearest of places.json in a
    straight line. The road's number (ref) or class (road_type) is that of the section's first piece, as the
    section's name is (ivan/engine/run.py). None for a section that has a name, and where no place lies within
    LOCATOR_WITHIN_M. Derived: computed here from the network's coordinates.
    """
    # Imported here: ivan/engine/run.py imports this module before it defines _distance_m.
    from ivan.engine.run import _distance_m
    junctions = {junction["id"]: junction for junction in network["junctions"]}
    wanted = set(sections)
    pieces = {}
    for piece in network["pieces"]:
        if piece["section"] in wanted:
            pieces.setdefault(piece["section"], []).append(piece)
    spots = [(place["name"], junctions[place["junction"]]) for place in places]
    out = {}
    for section in sections:
        own = pieces.get(section, [])
        if not own or own[0].get("name"):
            out[section] = None
            continue
        ends = [junctions[end] for piece in own for end in (piece["from"], piece["to"])]
        lat = sum(end["lat"] for end in ends) / len(ends)
        lon = sum(end["lon"] for end in ends) / len(ends)
        distance, name = min(((_distance_m(lat, lon, spot["lat"], spot["lon"]), name) for name, spot in spots),
                             default=(None, None))
        if distance is None or distance > LOCATOR_WITHIN_M:
            out[section] = None
            continue
        text = f"near {name}"
        if own[0].get("ref"):
            text += f", road {own[0]['ref']}"
        elif own[0].get("road_type"):
            text += f", {own[0]['road_type'].replace('_', ' ')} road"
        out[section] = text
    return out
