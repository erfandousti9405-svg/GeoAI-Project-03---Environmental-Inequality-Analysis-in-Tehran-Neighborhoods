"""
Raster-to-Neighborhood Pipeline — GeoAI Tehran.

Confirmed decisions (2026-10-02):
- LST       → Landsat 8 C2 L2SP ST_B10
- NDVI      → Sentinel-2 L2A B04/B08 + SCL mask
- Built-up  → GHSL BUILT 2020 (Built-up Indicator, NOT NDBI)
- Population→ WorldPop 2020
- DEM       → Copernicus GLO-30
"""
from . import config, ndvi, lst, builtup, population, zonal, master_table, qa

__version__ = "0.3.0"