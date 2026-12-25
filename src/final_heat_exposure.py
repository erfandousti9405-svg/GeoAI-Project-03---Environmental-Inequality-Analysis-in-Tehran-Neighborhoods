"""
Population-weighted Heat Exposure — نسخه نهایی بازتولیدپذیر
------------------------------------------------------------
بخش‌های تسک:
  1. بازسازی Pop-weighted Heat Exposure
  2. اتصال به ۳۷۵ محله فقط بر اساس code
  3. تشخیص محله‌های ناسازگار (lst_weighted_mean < min_LST)
  4. محاسبه pop_valid_under_lst و coverage_ratio
  5. آماده‌سازی خروجی برای تحلیل Hotspot
"""

import os
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from rasterio.warp import calculate_default_transform, reproject, Resampling
from shapely.geometry import mapping
from config import PATHS, COLS, NODATA_POP, NODATA_LST, TARGET_CRS

os.makedirs(PATHS["output_dir"], exist_ok=True)


# ---------- ابزار کمکی ----------
def reproject_to_metric(src_path, dst_path, target_crs=TARGET_CRS):
    """تبدیل رستر به CRS متریک و ذخیره موقت."""
    with rasterio.open(src_path) as src:
        transform, width, height = calculate_default_transform(
            src.crs, target_crs, src.width, src.height, *src.bounds
        )
        kwargs = src.meta.copy()
        kwargs.update({
            "crs": target_crs, "transform": transform,
            "width": width, "height": height
        })
        with rasterio.open(dst_path, "w", **kwargs) as dst:
            for i in range(1, src.count + 1):
                reproject(
                    source=rasterio.band(src, i),
                    destination=rasterio.band(dst, i),
                    src_transform=src.transform, src_crs=src.crs,
                    dst_transform=transform, dst_crs=target_crs,
                    resampling=Resampling.bilinear,
                )
    return dst_path


def load_and_align(path, ref_path):
    """اطمینان از هم‌ترازی رستر با رستر مرجع (LST)."""
    with rasterio.open(ref_path) as ref:
        ref_meta = ref.meta.copy()
    out = path.replace(".tif", "_aligned.tif")
    with rasterio.open(path) as src:
        kwargs = src.meta.copy()
        kwargs.update({
            "crs": ref_meta["crs"], "transform": ref_meta["transform"],
            "width": ref_meta["width"], "height": ref_meta["height"]
        })
        with rasterio.open(out, "w", **kwargs) as dst:
            reproject(
                source=rasterio.band(src, 1),
                destination=rasterio.band(dst, 1),
                src_transform=src.transform, src_crs=src.crs,
                dst_transform=ref_meta["transform"], dst_crs=ref_meta["crs"],
                resampling=Resampling.nearest,
            )
    return out


# ---------- محاسبه شاخص برای هر محله ----------
def compute_exposure(neigh_path, pop_path, lst_path):
    neigh = gpd.read_file(neigh_path).to_crs(TARGET_CRS)

    with rasterio.open(lst_path) as lst_src:
        lst_arr = lst_src.read(1).astype("float64")
        lst_nodata = lst_src.nodata
        lst_transform = lst_src.transform
        lst_crs = lst_src.crs

    with rasterio.open(pop_path) as pop_src:
        pop_arr = pop_src.read(1).astype("float64")
        pop_nodata = pop_src.nodata

    rows = []
    for _, row in neigh.iterrows():
        geom = [mapping(row.geometry)]

        # --- ماسک LST ---
        with rasterio.open(lst_path) as src:
            try:
                lst_clip, _ = mask(src, geom, crop=True, nodata=lst_nodata)
            except ValueError:
                rows.append(_empty_row(row))
                continue
        lst_clip = lst_clip[0]
        lst_valid_mask = (lst_clip != lst_nodata) & ~np.isnan(lst_clip) & (lst_clip > -1000)

        # --- ماسک Pop ---
        with rasterio.open(pop_path) as src:
            try:
                pop_clip, _ = mask(src, geom, crop=True, nodata=pop_nodata)
            except ValueError:
                rows.append(_empty_row(row))
                continue
        pop_clip = pop_clip[0]
        pop_valid_mask = (pop_clip != pop_nodata) & ~np.isnan(pop_clip) & (pop_clip >= 0)

        # هم‌پوشانی معتبر
        valid = lst_valid_mask & pop_valid_mask
        n_total = lst_clip.size
        n_valid = int(valid.sum())

        if n_valid == 0:
            rows.append(_empty_row(row))
            continue

        lst_vals = lst_clip[valid]
        pop_vals = pop_clip[valid]

        pop_valid = float(pop_vals.sum())
        pop_total = float(pop_clip[pop_valid_mask].sum()) if pop_valid_mask.any() else 0.0

        # وزن‌دهی با جمعیت؛ اگر جمعیت صفر بود، میانگین ساده
        if pop_valid > 0:
            lst_weighted = float(np.average(lst_vals, weights=pop_vals))
        else:
            lst_weighted = float(np.mean(lst_vals))

        rows.append({
            COLS["code"]: row[COLS["code"]],
            COLS["name"]: row[COLS["name"]],
            "pop_total_worldpop": pop_total,
            "pop_valid_under_lst": pop_valid,
            "lst_weighted_mean": lst_weighted,
            "lst_mean_simple": float(np.mean(lst_vals)),
            "n_valid_pixels": n_valid,
            "coverage_ratio": n_valid / n_total if n_total else 0.0,
            "qa_status": "OK",
            "lst_min_in_neigh": float(np.min(lst_vals)),
            "lst_max_in_neigh": float(np.max(lst_vals)),
        })

    df = pd.DataFrame(rows)

    # QA status
    df.loc[df["coverage_ratio"] < 0.5, "qa_status"] = "WARN_LOW_COVERAGE"
    df.loc[df["n_valid_pixels"] == 0, "qa_status"] = "FAIL"

    # بخش ۳: تشخیص ناسازگاری (دمای وزن‌دار < حداقل LST)
    incons = df[df["lst_weighted_mean"] < df["lst_min_in_neigh"] - 1e-6].copy()
    incons.to_csv(os.path.join(PATHS["output_dir"], "inconsistent_neighborhoods.csv"), index=False)
    print(f"[!] محله‌های ناسازگار: {len(incons)}")

    return df


def _empty_row(row):
    return {
        COLS["code"]: row[COLS["code"]], COLS["name"]: row[COLS["name"]],
        "pop_total_worldpop": 0.0, "pop_valid_under_lst": 0.0,
        "lst_weighted_mean": np.nan, "lst_mean_simple": np.nan,
        "n_valid_pixels": 0, "coverage_ratio": 0.0, "qa_status": "FAIL",
        "lst_min_in_neigh": np.nan, "lst_max_in_neigh": np.nan,
    }


# ---------- اجرای اصلی ----------
if __name__ == "__main__":
    print(">>> تبدیل CRS رسترها ...")
    pop_metric = reproject_to_metric(PATHS["worldpop"], os.path.join(PATHS["output_dir"], "pop_metric.tif"))
    lst_metric = reproject_to_metric(PATHS["lst"], os.path.join(PATHS["output_dir"], "lst_metric.tif"))

    print(">>> هم‌ترازی رستر جمعیت با LST ...")
    pop_aligned = load_and_align(pop_metric, lst_metric)

    print(">>> محاسبه شاخص برای ۳۷۵ محله ...")
    df = compute_exposure(PATHS["neighborhoods"], pop_aligned, lst_metric)

    out_csv = os.path.join(PATHS["output_dir"], "heat_exposure_validated.csv")
    df.to_csv(out_csv, index=False)
    print(f"[✓] خروجی: {out_csv}  ({len(df)} ردیف)")