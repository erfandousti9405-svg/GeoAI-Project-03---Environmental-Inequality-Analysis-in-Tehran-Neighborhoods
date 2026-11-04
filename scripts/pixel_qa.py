"""
Pixel-level QA for NDVI, Built-up, LST.

For each raster:
- Zonal stats per neighborhood with valid/NoData pixel counts
- Per-neighborhood coverage %
- Min, Max, Mean, Std
- Source raster name + version

For NDVI and Built-up (large rasters):
- Generate small sample GeoTIFF from a fixed AOI (central Tehran)

Outputs:
- metadata/pixel_qa_ndvi.csv
- metadata/pixel_qa_builtup.csv
- metadata/pixel_qa_lst.csv
- data/interim/sample_ndvi.tif
- data/interim/sample_builtup.tif
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.mask import mask as rio_mask
import rioxarray
from rasterstats import zonal_stats
from shapely.geometry import box

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
from pipeline import config

ID = config.NEIGHBORHOOD_ID_FIELD

# ============================================================
# Raster registry
# ============================================================
RASTERS = {
    "ndvi": {
        "path": config.INTERIM / "ndvi_sentinel2_v2.tif",
        "source": "Sentinel-2 MSI L2A",
        "version": "T39SWV_20260829T071619 (2026-08-29)",
    },
    "lst": {
        "path": config.INTERIM / "lst_landsat_celsius_v2.tif",
        "source": "Landsat 8 C2 L2SP ST_B10",
        "version": "LC08_L2SP_164035_20250410 (2025-04-10)",
    },
    "builtup": {
        "path": config.RASTERS["ghsl_built"],  # raw GHSL, ESRI:54009
        "source": "GHSL GHS-BUILT-S R2023A E2020",
        "version": "GHS_BUILT_S_E2020_GLOBE_R2023A_54009_100_V1_0_R5_C23",
    },
}

# AOI for small sample GeoTIFF (central Tehran, ~2x2 km)
SAMPLE_AOI_BOUNDS = {
    "lon_min": 51.35, "lat_min": 35.68,
    "lon_max": 51.42, "lat_max": 35.73,
}


def section(n, title):
    print("\n" + "=" * 72)
    print(f"STEP {n}: {title}")
    print("=" * 72)


# ============================================================
# 1. Pixel-level zonal stats per raster
# ============================================================
def pixel_stats_per_raster(raster_path, neigh_gdf, id_col):
    """
    Compute per-neighborhood pixel stats with two modes:
    - all_touched=False (default): only pixels with center inside polygon
    - all_touched=True: all pixels touching polygon (including edges)

    Returns DataFrame with both.
    """
    with rasterio.open(raster_path) as src:
        raster_crs = src.crs
        nodata_val = src.nodata

    neigh = neigh_gdf.copy()
    if neigh.crs != raster_crs:
        neigh = neigh.to_crs(raster_crs)

    # Pass 1: all_touched=False (default)
    stats_F = zonal_stats(
        neigh.geometry.values, str(raster_path),
        stats=["count", "min", "max", "mean", "std"],
        nodata=nodata_val, all_touched=False, geojson_out=False,
    )
    stats_total_F = zonal_stats(
        neigh.geometry.values, str(raster_path),
        stats=["count"], nodata=None, all_touched=False, geojson_out=False,
    )

    # Pass 2: all_touched=True
    stats_T = zonal_stats(
        neigh.geometry.values, str(raster_path),
        stats=["count"], nodata=nodata_val, all_touched=True, geojson_out=False,
    )
    stats_total_T = zonal_stats(
        neigh.geometry.values, str(raster_path),
        stats=["count"], nodata=None, all_touched=True, geojson_out=False,
    )

    rows = []
    for i in range(len(neigh)):
        s, st, sT, stT = stats_F[i], stats_total_F[i], stats_T[i], stats_total_T[i]

        n_valid = s["count"] or 0
        n_total = st["count"] or 0
        n_nodata = max(0, n_total - n_valid)
        cov = (100.0 * n_valid / n_total) if n_total > 0 else 0.0

        n_valid_T = sT["count"] or 0
        n_total_T = stT["count"] or 0
        n_nodata_T = max(0, n_total_T - n_valid_T)
        cov_T = (100.0 * n_valid_T / n_total_T) if n_total_T > 0 else 0.0

        rows.append({
            id_col: neigh.iloc[i][id_col],
            # Strict (all_touched=False)
            "n_total_strict": int(n_total),
            "n_valid_strict": int(n_valid),
            "n_nodata_strict": int(n_nodata),
            "coverage_pct_strict": round(cov, 2),
            # Inclusive (all_touched=True)
            "n_total_inclusive": int(n_total_T),
            "n_valid_inclusive": int(n_valid_T),
            "n_nodata_inclusive": int(n_nodata_T),
            "coverage_pct_inclusive": round(cov_T, 2),
            # Statistics (from strict pass)
            "min": round(s["min"], 4) if s["min"] is not None else None,
            "max": round(s["max"], 4) if s["max"] is not None else None,
            "mean": round(s["mean"], 4) if s["mean"] is not None else None,
            "std": round(s["std"], 4) if s["std"] is not None else None,
        })

    return pd.DataFrame(rows)

def pixel_stats_per_raster(raster_path, neigh_gdf, id_col):
    """
    Compute per-neighborhood pixel stats including valid/nodata counts.

    Returns DataFrame with:
      code, n_total, n_valid, n_nodata, coverage_pct,
      min, max, mean, std
    """
    with rasterio.open(raster_path) as src:
        raster_crs = src.crs
        nodata_val = src.nodata

    neigh = neigh_gdf.copy()
    if neigh.crs != raster_crs:
        neigh = neigh.to_crs(raster_crs)

    # zonal_stats with nodata explicit
    stats = zonal_stats(
        neigh.geometry.values,
        str(raster_path),
        stats=["count", "min", "max", "mean", "std"],
        nodata=nodata_val,
        all_touched=False,
        geojson_out=False,
    )

    # Total pixels per neighborhood (all, including nodata)
    # Use count of all pixels (not masked) with nodata=None
    stats_total = zonal_stats(
        neigh.geometry.values,
        str(raster_path),
        stats=["count"],
        nodata=None,
        all_touched=False,
        geojson_out=False,
    )

    rows = []
    for i, (s, st) in enumerate(zip(stats, stats_total)):
        n_valid = s["count"] if s["count"] is not None else 0
        n_total = st["count"] if st["count"] is not None else 0
        n_nodata = max(0, n_total - n_valid)
        coverage_pct = (100.0 * n_valid / n_total) if n_total > 0 else 0.0

        rows.append({
            id_col: neigh.iloc[i][id_col],
            "n_total": int(n_total),
            "n_valid": int(n_valid),
            "n_nodata": int(n_nodata),
            "coverage_pct": round(coverage_pct, 2),
            "min": round(s["min"], 4) if s["min"] is not None else None,
            "max": round(s["max"], 4) if s["max"] is not None else None,
            "mean": round(s["mean"], 4) if s["mean"] is not None else None,
            "std": round(s["std"], 4) if s["std"] is not None else None,
        })

    return pd.DataFrame(rows)


# ============================================================
# 2. Small sample GeoTIFF from AOI
# ============================================================
def create_sample_tif(raster_path, output_path, bounds_lonlat, description=""):
    """
    Clip a small AOI from a raster and save as GeoTIFF.

    bounds_lonlat: dict with lon_min, lat_min, lon_max, lat_max (EPSG:4326)
    """
    with rasterio.open(raster_path) as src:
        src_crs = src.crs

        # If src is geographic (4326), use bounds directly
        # Otherwise convert
        if str(src_crs) == "EPSG:4326":
            aoi = box(
                bounds_lonlat["lon_min"], bounds_lonlat["lat_min"],
                bounds_lonlat["lon_max"], bounds_lonlat["lat_max"],
            )
        else:
            from pyproj import Transformer
            transformer = Transformer.from_crs("EPSG:4326", src_crs, always_xy=True)
            xs, ys = transformer.transform(
                [bounds_lonlat["lon_min"], bounds_lonlat["lon_max"],
                 bounds_lonlat["lon_min"], bounds_lonlat["lon_max"]],
                [bounds_lonlat["lat_min"], bounds_lonlat["lat_min"],
                 bounds_lonlat["lat_max"], bounds_lonlat["lat_max"]],
            )
            aoi = box(min(xs), min(ys), max(xs), max(ys))

        # Clip
        try:
            clipped, clipped_transform = rio_mask(
                src, [aoi], crop=True, nodata=src.nodata,
            )
        except ValueError as e:
            print(f"[WARN] Clip failed for {raster_path.name}: {e}")
            return False

        # Update profile
        profile = src.profile.copy()
        profile.update(
            height=clipped.shape[1],
            width=clipped.shape[2],
            transform=clipped_transform,
            compress="lzw",
        )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with rasterio.open(output_path, "w", **profile) as dst:
            dst.write(clipped)
            dst.update_tags(description=description)

        size_kb = output_path.stat().st_size / 1024
        print(f"[OK] Saved: {output_path} ({size_kb:.1f} KB)")
        return True


# ============================================================
# 3. Main
# ============================================================
def main():
    print("=" * 72)
    print("PIXEL-LEVEL QA FOR NDVI, BUILT-UP, LST")
    print("=" * 72)

    # Load neighborhoods
    neigh = gpd.read_file(config.NEIGHBORHOODS_PATH)
    print(f"Neighborhoods: {len(neigh)}, CRS={neigh.crs}")

    summary_rows = []

    # ============================================================
    # Process each raster
    # ============================================================
    for name, cfg in RASTERS.items():
        path = cfg["path"]
        if not path.exists():
            print(f"\n[SKIP] {name}: file not found: {path}")
            continue

        section(f"Processing {name.upper()}", f"Raster: {path.name}")

        # Pixel stats
        print(f"Source raster: {path.name}")
        with rasterio.open(path) as src:
            print(f"  CRS:        {src.crs}")
            print(f"  Resolution: {src.res}")
            print(f"  Shape:      {src.shape}")
            print(f"  Bands:      {src.count}")
            print(f"  NoData:     {src.nodata}")
            print(f"  Dtype:      {src.dtypes[0]}")

        df = pixel_stats_per_raster(path, neigh, ID)
        df.insert(1, "source_raster", cfg["source"])
        df.insert(2, "source_version", cfg["version"])

        out = config.METADATA_DIR / f"pixel_qa_{name}.csv"
        df.to_csv(out, index=False)
        print(f"[OK] Saved: {out} ({len(df)} rows)")

        # Summary
        summary_rows.append({
            "raster": name,
            "source": cfg["source"],
            "version": cfg["version"],
            "neighborhoods": len(df),
            "mean_coverage_pct": round(df["coverage_pct"].mean(), 2),
            "min_coverage_pct": round(df["coverage_pct"].min(), 2),
            "total_valid_pixels": int(df["n_valid"].sum()),
            "total_nodata_pixels": int(df["n_nodata"].sum()),
        })

    # Summary table
    section(99, "Summary")
    summary = pd.DataFrame(summary_rows)
    print(summary.to_string(index=False))
    summary.to_csv(config.METADATA_DIR / "pixel_qa_summary.csv", index=False)
    print(f"\n[OK] Saved: metadata/pixel_qa_summary.csv")

    # ============================================================
    # Sample GeoTIFFs for NDVI and Built-up
    # ============================================================
    section(100, "Creating sample GeoTIFFs")

    samples = [
        ("ndvi", config.INTERIM / "sample_ndvi.tif"),
        ("builtup", config.INTERIM / "sample_builtup.tif"),
    ]

    for name, out_path in samples:
        if name not in RASTERS:
            continue
        if not RASTERS[name]["path"].exists():
            print(f"[SKIP] {name}: source missing")
            continue
        create_sample_tif(
            RASTERS[name]["path"],
            out_path,
            SAMPLE_AOI_BOUNDS,
            description=(
                f"Sample of {RASTERS[name]['source']} "
                f"({RASTERS[name]['version']}) â€” central Tehran AOI"
            ),
        )

    # ============================================================
    # Done
    # ============================================================
    print("\n" + "=" * 72)
    print("PIXEL QA COMPLETE")
    print("=" * 72)
    print("\nGenerated files:")
    for name in RASTERS:
        p = config.METADATA_DIR / f"pixel_qa_{name}.csv"
        if p.exists():
            print(f"  {p}")
    print(f"  {config.METADATA_DIR / 'pixel_qa_summary.csv'}")
    for _, out in samples:
        if out.exists():
            size_kb = out.stat().st_size / 1024
            print(f"  {out} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()




