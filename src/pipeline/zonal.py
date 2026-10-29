"""
Zonal Statistics — neighborhood-level aggregation.

Uses rasterstats with on-the-fly polygon reprojection.
Polygons are reprojected to the raster CRS before computation.
"""
from pathlib import Path
from typing import List, Optional, Union

import geopandas as gpd
import pandas as pd
import rasterio
from rasterstats import zonal_stats as rstats_zonal


DEFAULT_STATS = ["mean", "median", "min", "max", "std", "count"]


def zonal_stats(
    raster_path: Union[Path, str],
    polygons: gpd.GeoDataFrame,
    stats: Optional[List[str]] = None,
    id_field: Optional[str] = None,
    prefix: Optional[str] = None,
    all_touched: bool = False,
) -> pd.DataFrame:
    """
    Compute zonal statistics of a raster over polygons.

    Parameters
    ----------
    raster_path : Path or str
        Raster file to aggregate.
    polygons : GeoDataFrame
        Polygon geometries (neighborhoods).
    stats : list of str, optional
        Statistics to compute. Default: mean, median, min, max, std, count.
    id_field : str, optional
        Column in polygons with unique ID. If None, uses index.
    prefix : str, optional
        Prefix for output columns. Default: raster filename stem.
    all_touched : bool, default False
        If True, includes all pixels touched by polygon.

    Returns
    -------
    pd.DataFrame
        One row per polygon, with columns for each statistic.
    """
    raster_path = Path(raster_path)
    stats = stats or DEFAULT_STATS
    prefix = prefix or raster_path.stem

    # Neighborhood IDs
    if id_field and id_field in polygons.columns:
        ids = polygons[id_field].values
    else:
        id_field = "id"
        ids = polygons.index.values

    # Reproject polygons to raster CRS if needed
    with rasterio.open(raster_path) as src:
        raster_crs = src.crs
        nodata = src.nodata

    polys = polygons
    if polys.crs and str(polys.crs) != str(raster_crs):
        polys = polys.to_crs(raster_crs)

    # Run zonal stats
    result = rstats_zonal(
        vectors=polys.geometry,
        raster=str(raster_path),
        stats=stats,
        all_touched=all_touched,
        nodata=nodata,
    )

    df = pd.DataFrame(result)
    df = df.rename(columns={c: f"{prefix}_{c}" for c in stats})
    df.insert(0, id_field, ids)

    return df


def zonal_stats_masked(
    raster_path: Union[Path, str],
    mask_path: Union[Path, str],
    polygons: gpd.GeoDataFrame,
    mask_values: List[int],
    stats: Optional[List[str]] = None,
    id_field: Optional[str] = None,
    prefix: Optional[str] = None,
) -> pd.DataFrame:
    """
    Zonal stats with pre-applied mask.

    NOTE: In the current pipeline, masking is done inside compute_ndvi
    and compute_lst (via SCL and QA_PIXEL). This function is a
    placeholder for cases where a standalone mask raster is provided.
    """
    raise NotImplementedError(
        "zonal_stats_masked: apply masking inside compute_ndvi/compute_lst "
        "before calling zonal_stats on the resulting raster."
    )


# ============================================================
# v3: Raster alignment validation
# ============================================================
def validate_alignment(rasters_dict: dict, tolerance: float = 1e-6) -> dict:
    """
    Verify all rasters in rasters_dict align: CRS, transform, bounds, shape.

    Parameters
    ----------
    rasters_dict : dict
        {name: xr.DataArray}
    tolerance : float
        Absolute tolerance for transform/bounds comparison (meters).

    Returns
    -------
    dict
        {name: list_of_issues}. Empty list = aligned with first raster.
    """
    if not rasters_dict:
        return {}

    names = list(rasters_dict.keys())
    ref_name = names[0]
    ref = rasters_dict[ref_name]
    ref_crs = str(ref.rio.crs)
    ref_transform = ref.rio.transform()
    ref_bounds = ref.rio.bounds()
    ref_shape = ref.shape

    results = {ref_name: []}

    for name in names[1:]:
        r = rasters_dict[name]
        issues = []

        if str(r.rio.crs) != ref_crs:
            issues.append(f"CRS: {r.rio.crs} vs {ref_crs}")

        t = r.rio.transform()
        for attr in ["a", "b", "c", "d", "e", "f"]:
            if abs(getattr(t, attr) - getattr(ref_transform, attr)) > tolerance:
                issues.append(
                    f"Transform.{attr}: {getattr(t, attr):.8f} vs "
                    f"{getattr(ref_transform, attr):.8f}"
                )
                break

        b = r.rio.bounds()
        for i, bn in enumerate(["left", "bottom", "right", "top"]):
            if abs(b[i] - ref_bounds[i]) > tolerance:
                issues.append(f"Bounds.{bn}: {b[i]:.2f} vs {ref_bounds[i]:.2f}")

        if r.shape != ref_shape:
            issues.append(f"Shape: {r.shape} vs {ref_shape}")

        results[name] = issues

    return results
