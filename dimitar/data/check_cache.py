"""Can a scenario folder be built with no request to a map server?

What it does: for one recipe it says whether the roads and the places of its study area are
already among the answers kept in its cache folder. NOTHING is sent: the road library is made to
fail where it would ask a server, and that failure is the answer "not in the cache".

Why: on 28 Nov 2026 the main server of OpenStreetMap's query service did not accept connections.
The Gabrovo folder was then built from the team's download of the same day, with no request.
The library names each kept answer after the request it belongs to, so the same area and the
same settings find it again; another area does not.

Reads:  the recipe (its "area", "cache" and "places" blocks) and the files of its cache folder.
Writes: nothing, except the outline file of the area if the recipe has none yet.

Run from the repository folder:
    python -X utf8 dimitar/data/check_cache.py dimitar/data/recipes/gabrovo-hypothetical.json
"""

import json
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))

import people  # noqa: E402
import roads  # noqa: E402


class NotInTheCache(RuntimeError):
    """The library wanted to ask a server."""


def refuse(*args, **kwargs):
    raise NotInTheCache()


def check(recipe_path, say=print):
    """Say for the roads and for the places of one recipe whether they are in its cache.

    Input: the path of a recipe; say = where the lines go.
    Output: {"roads": True or False, "places": True or False}.
    """
    recipe_path = Path(recipe_path).resolve()
    base = recipe_path.parent
    recipe = json.loads(recipe_path.read_text(encoding="utf-8"))
    cache = (base / recipe["cache"]).resolve()
    kept = len(list(cache.glob("*.json"))) if cache.is_dir() else 0
    say(f"cache folder: {cache} ({kept} kept answers)")

    asked = (requests.get, requests.post)
    requests.get = requests.post = refuse          # from here on no request can leave this computer
    found = {}
    try:
        roads.use_cache(cache)
        area = roads.study_area(recipe["area"], base)
        for what, fetch in (("roads", lambda: roads.download_roads(area)),
                            ("places", lambda: people.download_places(area, recipe["places"]["types"]))):
            try:
                fetch()
                found[what] = True
                say(f"{what}: in the cache; the build needs no server for them")
            except NotInTheCache:
                found[what] = False
                say(f"{what}: NOT in the cache; the build would ask a server")
    finally:
        requests.get, requests.post = asked
    return found


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python -X utf8 dimitar/data/check_cache.py <recipe.json>")
    result = check(sys.argv[1])
    sys.exit(0 if all(result.values()) else 1)
