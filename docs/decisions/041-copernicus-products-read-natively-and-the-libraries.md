# 041. Copernicus products are read natively by the engine's package ivan/sources; the libraries are installed

- Date and time: 29 Nov 2026, morning (EET); the exact time of Ivan's words is (to be completed). The common
  form was committed at 10:14 (d930930); the libraries were installed before 09:54 (e5416c3).
- Status: **in progress.** Taken by Ivan; the work is partly committed (the common form, steps, combine) and
  partly not (the two readers, `ivan/engine/products.py`, `ivan/engine/run.py` changes, their tests: untracked
  or modified in the working tree at the time of writing). Dimitar has not seen it.
  Quoted: "It's about utilising CEMS and GFM for indirect costs after all - as a whole"; "Use the Copernicus GFM
  and EMS for the other scenarios as well. As a native part of the engine. For libraries - install them."
- Context: until now the Copernicus products reached the engine only as finished rows in `flood.json`, made by
  the data build (`dimitar/data/water.py`, needs geopandas and others). Global Flood Monitoring (GFM) had been
  "checked, not used" (decision 014, point 11; the empty result for Tsarevo, decision 011).
- Options:
  1. Keep the data build as the only reader. Against: the engine does not use the products itself; Ivan's word.
  2. **A package `ivan/sources/` with one reader per product**, in a common form (a layer: per road piece, one
     reading per 5 m step: water, seen by a satellite, depth, cannot judge, looked), and a step that turns the
     layers into the flood rows the engine already reads. For: native; the rules of `water.py` are followed
     line by line. Against: libraries in a project that was standard library only.
- Decision: option 2.
  - `ivan/sources/steps.py` (5 m steps along a piece), `combine.py` (layers to flood rows by the rules of
    `water.py`), `__init__.py` (the form): commit d930930. Readers `cems_rapid_mapping.py` (packages of the
    rapid-mapping service) and `gfm.py` (GFM ensemble flood and exclusion layers): not committed yet.
    `ivan/engine/products.py` lets a date name its products and checks the libraries before a reader runs.
  - **The calculation core `ivan/engine/` still needs only the standard library when a folder brings finished
    rows.** The readers import numpy, rasterio, pyproj, shapely or geopandas inside their functions; a missing
    library is refused by name.
  - Libraries installed in a virtual environment `.venv` (not committed) at Ivan's word: pytest, numpy,
    pillow, requests, rasterio, pyproj, shapely, geopandas, pandas, networkx, osmnx and what they pull in.
    `pyrightconfig.json` points the type checker at it (commit e5416c3). `docs/stack.md` section 2 lists the
    versions and licences.
- **What is not decided:**
  - Whether the water that GFM sees counts as **Observed**. It waits for a before-and-after table on Evros: the
    same dates read with and without GFM, beside the rapid-mapping product. Until then GFM is not an input of
    any committed result and no sentence may say it is.
  - Which scenarios get the native readers, and whether the committed results files are written again with
    them: (to be completed).
  - Whether `ivan/engine/run.py` reads a date's products by default. The readers are not wired into a
    committed engine today.
- Reason: the project must use Copernicus data in the calculation, not only in a data build outside it, and
  say exactly how (requirement X7).
- Consequences (what a presenter must say out loud):
  - Today the Evros result still comes from the rows that `dimitar/data/water.py` wrote from the rapid-mapping
    packages of EMSR868 (19, 24, 26, 27 Feb 2026). The native readers are being built to give the same rows;
    until a result is written with them, do not say "the engine reads the satellite products".
  - GFM: the products on the machine are single Sentinel-1 passes (2023 and 2026 files), 20 m cells, in the
    Equi7 projection. The GFM gives no depth. A 0 in its flood layer is not "dry" (an excluded pixel is also
    0); the reader treats exclusion and no-data as unknown.
  - The reader of the rapid-mapping product treats a road step outside the area of interest as unknown; the
    data build read it as dry. The native rows can only be fewer, never more.
  - The licences of the libraries are in `docs/stack.md`; certifi is MPL-2.0 and `numpy` carries several
    licences; none was checked against the repository's MIT licence by a lawyer (no legal advice).
- Related files: `ivan/sources/` (all), `ivan/engine/products.py`, `ivan/engine/run.py`,
  `ivan/tests/test_sources_core.py` (committed), `ivan/tests/test_sources_cems.py`, `test_sources_gfm.py`,
  `test_sources_wiring.py` (not committed), `pyrightconfig.json`, `requirements.txt`, `docs/stack.md`.
  Commits: d930930, e5416c3. Decisions 011, 014, 039, 040.
