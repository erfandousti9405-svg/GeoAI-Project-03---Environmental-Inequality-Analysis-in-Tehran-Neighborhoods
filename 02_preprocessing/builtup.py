"""
Built-up Indicator — GHSL GHS-BUILT-S (2020, 100 m).

This is NOT a spectral index (not NDBI).
Values represent built-up surface area in m² per pixel.

Confirmed by team on 2026-10-02:
    Use GHSL BUILT as "Built-up Indicator" — do not label as NDBI.
"""
from pathlib import Path
from typing import Optional

import rioxarray  # noqa: F401
import xarray as xr


def load_builtup(ghsl_built_path: Path) -> xr.DataArray:
    """
    Load GHSL BUILT raster as a DataArray.

    Values: built-up surface area in m² per pixel.
    CRS: ESRI:54009 (Mollweide) — requires reprojection to EPSG:32639
    before zonal statistics.
    """
    built = rioxarray.open_rasterio(ghsl_built_path, masked=True).squeeze()
    built.name = "builtup_m2"
    built.attrs.update({
        "units": "m2_per_pixel",
        "source": "GHSL GHS-BUILT-S R2023A E2020 100m",
        "note": "Built-up Indicator (not NDBI)",
    })
    return built


def builtup_percentage(
    builtup: xr.DataArray,
    neighborhood_polygons,
    output_path: Optional[Path] = None,
):
    """
    Compute the percentage of built-up surface per neighborhood.

    For each neighborhood:
        pct = (sum of built-up m²) / (neighborhood area in m²) × 100

    Requires the builtup DataArray to be reprojected to the same CRS
    as neighborhood_polygons (EPSG:32639).
    """
    import geopandas as gpd
    import numpy as np
    import pandas as pd
    from rasterstats import zonal_stats as rstats_zonal

    if isinstance(neighborhood_polygons, (str, Path)):
        neigh = gpd.read_file(neighborhood_polygons)
    else:
        neigh = neighborhood_polygons

    # Reproject polygons to builtup CRS
    if neigh.crs and str(neigh.crs) != str(builtup.rio.crs):
        neigh = neigh.to_crs(builtup.rio.crs)

    # Neighborhood area in m² (CRS must be metric)
    neigh_areas = neigh.geometry.area

    # Zonal sum of built-up m² per neighborhood
    stats = rstats_zonal(
        vectors=neigh.geometry,
        raster=builtup.values,
        affine=builtup.rio.transform(),
        stats=["sum"],
        nodata=builtup.rio.nodata,
    )
    sums = [s.get("sum", 0) or 0 for s in stats]

    df = pd.DataFrame({
        "builtup_sum_m2": sums,
        "neigh_area_m2": neigh_areas.values,
    })
    df["builtup_pct"] = (df["builtup_sum_m2"] / df["neigh_area_m2"]) * 100

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)

    return df
