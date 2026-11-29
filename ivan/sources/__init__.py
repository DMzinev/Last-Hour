"""Readers of the Copernicus flood products, as a native part of the engine.

Purpose:  let the engine itself read the Copernicus products (the Emergency Management Service's rapid
          mapping packages, the Global Flood Monitoring) instead of taking finished flood rows from a data
          build outside it.
Data in:  a scenario folder's road pieces (steps.py) and one LAYER per product (one reader module per product).
Data out: flood rows in the form of flood.json (combine.py), the same form dimitar/data/water.py writes.
How the engine uses them: ivan/engine/products.py, for a date of scenario.json that names its products in
          "water" (our requirements, section 4.3, requirement P5); it registers one reader per source name.

The common form, a LAYER: {piece id: [one reading per step of the piece, in the order of steps.piece_steps]}.
A reading is a dict:
  "water"        True | False | None   None: the product says nothing about this step (outside its area).
  "seen"         True | False          True: a satellite saw the water (False: a model put it there).
  "depth_m"      number | None         None: the product gives no depth there. Give the depth wherever the
                                       product's depth source has a value, without masking it by the layer's
                                       own water: combine.py counts it only on wet steps (water.py, line 299).
  "cannot_judge" True | False          True: the product itself says it cannot tell (a mask, such as the
                                       exclusion layer of the Global Flood Monitoring).
Two optional keys, needed to give the rows water.py gives (each defaults as written):
  "looked"         True | False        True: a satellite image covers this step, so its seen water is known
                                       (water or no water). Default: the value of "seen". A rapid-mapping
                                       reader sets it from the image outline (imageFootprintA), a Global Flood
                                       Monitoring reader wherever the tile has data.
  "depth_at_least" True | False        True: depth_m is only a lower bound (a depth-class area such as
                                       "0.50 to 1.00" gives 0.5). Default False.

The calculation core (ivan/engine/) and these two core modules need only the standard library. A reader may
import numpy, rasterio, pyproj, shapely or geopandas, inside its functions, so that the core imports without
them.
"""
