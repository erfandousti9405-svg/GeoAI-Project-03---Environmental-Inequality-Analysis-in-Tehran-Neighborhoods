"""
Fix DEM zonal stats â€” merge by `code`, not by position.

Previous bug: elevations were assigned by positional order.
Master table (sorted by code) and neighborhoods (sorted by OBJECTID)
have different orders â†’ wrong elevations.

Fix: use `code` field explicitly in zonal_stats output.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rioxarray
from rasterio.enums import Resampling
from rasterstats import zonal_stats
from scipy import stats as sp

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
from pipeline import config

# ------------------------------------------------------------------
# 1. Open DEM and LST (reference grid)
# ------------------------------------------------------------------
print("=" * 70)
print("STEP 1: Open DEM and LST")
print("=" * 70)

dem = rioxarray.open_rasterio(config.RASTERS["dem"]).squeeze()
lst = rioxarray.open_rasterio(
    config.INTERIM / "lst_landsat_celsius.tif"
).squeeze()

print(f"DEM CRS: {dem.rio.crs}, res: {dem.rio.resolution()}, shape: {dem.shape}")
print(f"LST CRS: {lst.rio.crs}, res: {lst.rio.resolution()}, shape: {lst.shape}")

# ------------------------------------------------------------------
# 2. Reproject DEM to match LST grid
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("STEP 2: Reproject DEM to match LST grid")
print("=" * 70)

dem_aligned = dem.rio.reproject_match(lst, resampling=Resampling.bilinear)
dem_path = PROJECT_ROOT / "data" / "interim" / "dem_32639_aligned.tif"
dem_aligned.rio.to_raster(dem_path, dtype="float32", nodata=-9999.0)

print(f"Aligned DEM shape: {dem_aligned.shape}")
print(f"Aligned DEM bounds: {dem_aligned.rio.bounds()}")

# ------------------------------------------------------------------
# 3. Zonal stats with `code` field explicitly returned
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("STEP 3: Zonal stats with `code` field")
print("=" * 70)

neigh = gpd.read_file(config.NEIGHBORHOODS_PATH)
print(f"Neighborhoods: {len(neigh)}")
print(f"CRS: {neigh.crs}")

# Get neighborhood `code` values as a numpy array
codes = neigh["code"].values

# Run zonal stats â€” result is in the SAME ORDER as neigh
elev_stats = zonal_stats(
    neigh.to_crs("EPSG:32639"),
    str(dem_path),
    stats=["mean", "min", "max"],
    nodata=-9999.0,
)

# Build a DataFrame keyed by `code` â€” THIS IS THE CRITICAL FIX
elev_df = pd.DataFrame({
    "code":            codes,
    "elevation_m":     [s["mean"] for s in elev_stats],
    "elevation_min_m": [s["min"]  for s in elev_stats],
    "elevation_max_m": [s["max"]  for s in elev_stats],
})

print(f"Elevation DataFrame: {elev_df.shape}")
print(f"First 5 rows:")
print(elev_df.head().to_string(index=False))

# ------------------------------------------------------------------
# 4. Verify uniqueness
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("STEP 4: Verify `code` uniqueness")
print("=" * 70)

n_unique = elev_df["code"].nunique()
n_total = len(elev_df)
print(f"Total: {n_total}, Unique codes: {n_unique}")
if n_unique != n_total:
    raise ValueError("Duplicate codes in elevation DataFrame!")
print("OK: All codes unique")

# ------------------------------------------------------------------
# 5. Load master table and MERGE by `code` (NOT positional)
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("STEP 5: Merge into master table by `code`")
print("=" * 70)

master = pd.read_csv(config.MASTER_TABLE_V2_OUT)
print(f"Master: {master.shape}")

# Drop existing elevation columns if any
for col in ["elevation_m", "elevation_min_m", "elevation_max_m", "elev_band"]:
    if col in master.columns:
        master = master.drop(columns=[col])

# LEFT merge â€” preserves master order and correct code match
master = master.merge(
    elev_df[["code", "elevation_m", "elevation_min_m", "elevation_max_m"]],
    on="code",
    how="left",
    validate="one_to_one",
)

print(f"After merge: {master.shape}")
print(f"Missing elevations: {master['elevation_m'].isna().sum()}")

# Add elevation band
master["elev_band"] = pd.cut(
    master["elevation_m"],
    bins=[0, 1200, 1400, 1600, 1800, 2500],
    labels=["<1200", "1200-1400", "1400-1600", "1600-1800", ">1800"],
)

# ------------------------------------------------------------------
# 6. SANITY CHECK â€” known neighborhoods
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("STEP 6: SANITY CHECK â€” known neighborhoods")
print("=" * 70)

check_codes = [105, 107, 101, 103, 1901, 1904, 901, 2019]
check = master[master["code"].isin(check_codes)][
    ["code", "NAME_MAHAL", "elevation_m", "lst_mean"]
].sort_values("elevation_m", ascending=False)

print(check.to_string(index=False))

print()
print("Expected:")
print("  North (105, 107, 101, 103) -> elevation ~1500-2000m, LST ~28-30 C")
print("  South (1901, 1904, 901, 2019) -> elevation ~1100-1200m, LST ~36-39 C")

# ------------------------------------------------------------------
# 7. Verify overall correlation
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("STEP 7: Overall elevation-LST correlation")
print("=" * 70)

valid = master.dropna(subset=["elevation_m", "lst_mean"])
r, p = sp.pearsonr(valid["elevation_m"], valid["lst_mean"])
print(f"Elevation vs LST:  r = {r:+.3f}  (p = {p:.2e})")
print(f"Expected: negative (higher elevation -> cooler)")
print(f"Status:   {'FIXED' if r < -0.3 else 'STILL WRONG'}")

# ------------------------------------------------------------------
# 8. Save
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("STEP 8: Save corrected master table")
print("=" * 70)

out = PROJECT_ROOT / "metadata" / "master_table_v2_with_elevation.csv"
master.to_csv(out, index=False)
print(f"[OK] Saved: {out}")

print("\n" + "=" * 70)
print("DONE")
print("=" * 70)

