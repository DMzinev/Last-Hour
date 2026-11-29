"""Store each list that repeats across the states of a results file once, and put it back.

Purpose:  a scenario with many dates repeats the same lists in thousands of states (Gabrovo with seven dates:
          3,092 states hold 56 distinct lists of places, 7 of corridors, 441 of sections; the file is 43.8 MB
          against the limit of 20 MB per file, requirement X6). Storing each repeated value once loses nothing.
          This runs AFTER the engine, on a results file; the engine itself is unchanged.
Data in:  a results file as ivan/engine/run.py writes it (our requirements section 4.4), or one in the shared form.
Data out: the shared form, or the plain form back.

The shared form (fixed with the readers, do not change it alone):
  - a top-level key "shared": an object of short ids ("b1", "b2", ...) to JSON values;
  - inside "states" only, a state's "sections", "places" or "corridors", or "modelled" inside its "totals", may be
    {"$shared": "<id>"} in place of the value;
  - a value is shared only when the same value (equal as JSON text, key order included) stands in two or more
    states. Decision: only lists and objects are shared; a reference to null or a number is no shorter than it.
  - a reader replaces each reference by the value under its id and drops "shared"; an unknown id is an error.

The shared file is written on one line with no indentation: in a large file the indentation alone is about a
fifth of the bytes. --expand writes the plain form exactly as the engine's main does (indent=1, ensure_ascii=False,
a final newline), so expanding a shared file gives back the engine's own bytes.

Run:  python3 -m ivan.engine.shared_lists <results file> --out <file>            (share)
      python3 -m ivan.engine.shared_lists <shared file> --expand --out <file>    (expand)
"""
import argparse
import copy
import json
from pathlib import Path

STATE_KEYS = ("sections", "places", "corridors")  # the keys of a state that may hold a reference
REFERENCE = "$shared"


def _slots(results):
    """Every place in "states" that may hold a reference, as (container, key) pairs, in file order.

    Input: a results dict. Output: a list of (dict, key) with the key present in the dict. Assumes "states" is a
    list of objects (our requirements 4.4); anything else holds no slot.
    """
    slots = []
    states = results.get("states")
    if not isinstance(states, list):
        return slots
    for state in states:
        if not isinstance(state, dict):
            continue
        for key in STATE_KEYS:
            if key in state:
                slots.append((state, key))
        totals = state.get("totals")
        if isinstance(totals, dict) and "modelled" in totals:
            slots.append((totals, "modelled"))
    return slots


def _is_reference(value):
    return isinstance(value, dict) and list(value) == [REFERENCE]


def _text(value):
    """JSON text of a value with its key order kept; two values are the same value only when this is equal.

    The text also keeps 1 and 1.0, and true and 1, apart, which Python's == would not.
    """
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def share(results):
    """Return a new results dict in the shared form; the input is not changed.

    Input: a results dict in the plain form. Output: the same dict with each list or object that stands in two or
    more slots stored once under "shared" (ids b1, b2, ... in order of first appearance) and a reference in each
    slot. No repeated value: the output equals the input and has no "shared" key.
    Raises ValueError when the input is already shared (a "shared" key or a reference in a slot): sharing twice
    would nest ids, so it is refused rather than passed through.
    """
    if "shared" in results:
        raise ValueError('the results file is already shared (it has a top-level key "shared")')
    out = copy.deepcopy(results)
    slots = _slots(out)
    counts = {}
    texts = []
    for container, key in slots:
        value = container[key]
        if _is_reference(value):
            raise ValueError(f'the results file is already shared (a reference {value!r} stands in a state)')
        if isinstance(value, (list, dict)):
            text = _text(value)
            counts[text] = counts.get(text, 0) + 1
            texts.append(text)
        else:
            texts.append(None)
    ids = {}
    store = {}
    for (container, key), text in zip(slots, texts):
        if text is None or counts[text] < 2:
            continue
        if text not in ids:
            ids[text] = f"b{len(ids) + 1}"
            store[ids[text]] = container[key]
        container[key] = {REFERENCE: ids[text]}
    if store:
        out["shared"] = store
    return out


def expand(results):
    """Return a new results dict in the plain form; the input is not changed.

    Input: a results dict, shared or not. Output: each reference in a slot replaced by its own copy of the value
    under that id, and no "shared" key. A file without references comes back equal.
    Raises ValueError naming the id when a reference points to an id that "shared" does not hold: a missing list
    is unknown, never an empty one.
    """
    out = copy.deepcopy({key: value for key, value in results.items() if key != "shared"})
    store = results.get("shared", {})
    if not isinstance(store, dict):
        raise ValueError('the top-level key "shared" is not an object')
    for container, key in _slots(out):
        value = container[key]
        if not _is_reference(value):
            continue
        name = value[REFERENCE]
        if name not in store:
            raise ValueError(f'a state refers to the shared value "{name}", which "shared" does not hold')
        container[key] = copy.deepcopy(store[name])
    return out


def main(arguments=None):
    """The command line: share a results file, or with --expand write the plain form back."""
    parser = argparse.ArgumentParser(description="Store repeated lists of a results file once, or put them back.")
    parser.add_argument("file", type=Path, help="a results file (our requirements, section 4.4)")
    parser.add_argument("--out", type=Path, required=True, help="the file to write")
    parser.add_argument("--expand", action="store_true", help="write the plain form, as the engine writes it")
    chosen = parser.parse_args(arguments)

    with open(chosen.file, encoding="utf-8") as file:
        results = json.load(file)
    chosen.out.parent.mkdir(parents=True, exist_ok=True)
    with open(chosen.out, "w", encoding="utf-8") as file:
        if chosen.expand:
            # The same call as ivan/engine/run.py's main, so the bytes match the engine's file.
            json.dump(expand(results), file, indent=1, ensure_ascii=False)
        else:
            shared = share(results)
            json.dump(shared, file, ensure_ascii=False, separators=(",", ":"))
            print(f"{chosen.out}: {len(shared.get('shared', {}))} values stored once")
        file.write("\n")


if __name__ == "__main__":
    main()
