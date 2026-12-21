"""
LST — Land Surface Temperature from Landsat 8 Collection 2 Level-2.

Confirmed by team on 2026-10-02.

Formula (USGS Collection 2 Level-2 Surface Temperature):
    LST(K)   = DN * 0.00341802 + 149.0
    LST(°C)  = LST(K) - 273.15

Reference:
    U.S. Geological Survey, Landsat Collection 2 Level-2 Science Product
    https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products
"""
from pathlib import Path
from typing import Optional

import numpy as np
import rioxarray  # noqa: F401  (registers .rio accessor)
import xarray as xr


# Landsat Collection 2 Level-2 ST_B10 conversion constants
ST_B10_SCALE = 0.00341802
ST_B10_OFFSET = 149.0
KELVIN_TO_CELSIUS = 273.15

# QA_PIXEL bits to mask (Landsat Collection 2)
QA_FILL          = 1 << 0
QA_DILATED_CLOUD = 1 << 1
QA_CLOUD         = 1 << 3
QA_CLOUD_SHADOW  = 1 << 4

QA_MASK_BITS = QA_FILL | QA_DILATED_CLOUD | QA_CLOUD | QA_CLOUD_SHADOW


def compute_lst(
    st_b10_path: Path,
    qa_pixel_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
    to_celsius: bool = True,
) -> xr.DataArray:
    """
    Compute Land Surface Temperature from Landsat ST_B10.

    Parameters
    ----------
    st_b10_path : Path
        Path to Landsat ST_B10 raster (Collection 2 Level-2).
    qa_pixel_path : Path, optional
        Path to QA_PIXEL raster for cloud/shadow masking.
    output_path : Path, optional
        If provided, writes LST GeoTIFF to this path.
    to_celsius : bool, default True
        If True, converts Kelvin to Celsius.

    Returns
    -------
    xr.DataArray
        LST values in Celsius (or Kelvin if to_celsius=False).
    """
    # Load ST_B10
    st = rioxarray.open_rasterio(st_b10_path, masked=True).squeeze()

    # Apply scale and offset → Kelvin
    lst_k = st.astype("float32") * ST_B10_SCALE + ST_B10_OFFSET

    # Mask invalid DN (0 is fill for ST_B10)
    lst_k = lst_k.where(st > 0)

    # Apply QA mask if provided
    if qa_pixel_path is not None and Path(qa_pixel_path).exists():
        qa = rioxarray.open_rasterio(qa_pixel_path, masked=True).squeeze()
        qa = qa.rio.reproject_match(lst_k, resampling=0)  # nearest
        cloud_mask = (qa.astype("uint16") & QA_MASK_BITS) > 0
        lst_k = lst_k.where(~cloud_mask)

    # Convert to Celsius
    if to_celsius:
        lst_out = lst_k - KELVIN_TO_CELSIUS
    else:
        lst_out = lst_k

    lst_out.name = "LST"
    lst_out.attrs.update({
        "units": "degC" if to_celsius else "K",
        "source": "Landsat 8 C2 L2SP ST_B10",
        "scale_factor": ST_B10_SCALE,
        "offset": ST_B10_OFFSET,
        "cloud_masked": qa_pixel_path is not None,
    })

    # Save if requested
    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        lst_out.rio.to_raster(output_path, dtype="float32", nodata=-9999.0)

    return lst_out


def apply_qa_mask(lst: xr.DataArray, qa_pixel: xr.DataArray) -> xr.DataArray:
    """
    Apply QA_PIXEL mask to an LST DataArray.

    Masks pixels flagged as fill, cloud, cloud shadow, or dilated cloud.
    """
    qa = qa_pixel.rio.reproject_match(lst, resampling=0)
    cloud_mask = (qa.astype("uint16") & QA_MASK_BITS) > 0
    return lst.where(~cloud_mask)
