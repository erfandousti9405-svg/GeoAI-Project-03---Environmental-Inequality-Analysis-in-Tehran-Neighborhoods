"""
NDVI — Normalized Difference Vegetation Index from Sentinel-2 Level-2A.

Confirmed by team on 2026-10-02.

Formula:
    NDVI = (B08 - B04) / (B08 + B04)

Bands:
    B04 = Red (10 m)
    B08 = NIR (10 m)
    SCL = Scene Classification Layer (20 m) — for cloud/shadow masking

Sentinel-2 L2A reflectance is stored as integers with scale factor 1/10000.
BOA (Bottom-of-Atmosphere) reflectance is provided in L2A products.

Note: Presence of SCL indicates Level-2A (not Level-1C).
"""
from pathlib import Path
from typing import Optional

import numpy as np
import rioxarray  # noqa: F401
import xarray as xr


# Sentinel-2 L2A reflectance scale
S2_L2A_SCALE = 1.0 / 10000.0

# SCL classes to exclude (Sentinel-2 Scene Classification)
# 0 = NoData, 1 = Saturated/Defective, 3 = Cloud shadow,
# 8 = Cloud medium probability, 9 = Cloud high probability,
# 10 = Thin cirrus, 11 = Snow/Ice
SCL_MASK_VALUES = [0, 1, 3, 8, 9, 10, 11]


def compute_ndvi(
    b04_path: Path,
    b08_path: Path,
    scl_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
) -> xr.DataArray:
    """
    Compute NDVI from Sentinel-2 B04 (Red) and B08 (NIR).

    Parameters
    ----------
    b04_path : Path
        Path to Sentinel-2 B04 raster (Red).
    b08_path : Path
        Path to Sentinel-2 B08 raster (NIR).
    scl_path : Path, optional
        Path to SCL for cloud/shadow masking.
    output_path : Path, optional
        If provided, writes NDVI GeoTIFF.

    Returns
    -------
    xr.DataArray
        NDVI values in [-1, 1].
    """
    # Load B04 and B08
    red = rioxarray.open_rasterio(b04_path, masked=True).squeeze().astype("float32")
    nir = rioxarray.open_rasterio(b08_path, masked=True).squeeze().astype("float32")

    # Apply reflectance scale
    red = red * S2_L2A_SCALE
    nir = nir * S2_L2A_SCALE

    # Align grids if resolutions differ
    if red.shape != nir.shape:
        nir = nir.rio.reproject_match(red, resampling=1)  # bilinear

    # Compute NDVI
    denom = nir + red
    ndvi = xr.where(denom > 0, (nir - red) / denom, np.nan)

    # Cloud/shadow mask via SCL
    if scl_path is not None and Path(scl_path).exists():
        scl = rioxarray.open_rasterio(scl_path, masked=True).squeeze()
        scl = scl.rio.reproject_match(ndvi, resampling=0)  # nearest for classes
        mask = scl.isin(SCL_MASK_VALUES)
        ndvi = ndvi.where(~mask)

    ndvi.name = "NDVI"
    ndvi.attrs.update({
        "units": "dimensionless",
        "source": "Sentinel-2 L2A B04/B08",
        "cloud_masked": scl_path is not None,
    })

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        ndvi.rio.to_raster(output_path, dtype="float32", nodata=-9999.0)

    return ndvi


def mask_clouds(ndvi: xr.DataArray, scl: xr.DataArray) -> xr.DataArray:
    """
    Mask NDVI values that fall on cloud / shadow / water pixels using SCL.
    """
    scl = scl.rio.reproject_match(ndvi, resampling=0)
    mask = scl.isin(SCL_MASK_VALUES)
    return ndvi.where(~mask)
