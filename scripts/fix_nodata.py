"""
Rewrite NDVI and LST rasters with explicit nodata=-9999.

Writes to *_v2.tif files — original files are NOT modified.

Reason: Original files have nodata=None. Pixels that were masked as NaN
in memory are stored as plain float32 values — rasterstats cannot detect
them as NoData.
"""
import sys
from pathlib import Path
import numpy as np
import rioxarray
import rasterio

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
from pipeline import config


NODATA_TARGET = -9999.0

FILES = {
    "LST":  (config.INTERIM / "lst_landsat_celsius.tif",
             config.INTERIM / "lst_landsat_celsius_v2.tif"),
    "NDVI": (config.INTERIM / "ndvi_sentinel2.tif",
             config.INTERIM / "ndvi_sentinel2_v2.tif"),
}


def fix_nodata(src_path: Path, dst_path: Path):
    print(f"\nProcessing: {src_path.name}")
    print(f"  Output:  {dst_path.name}")

    da = rioxarray.open_rasterio(src_path, masked=True).squeeze()
    arr = da.values.astype("float32")

    n_nan = int(np.isnan(arr).sum())
    n_total = arr.size
    print(f"  Shape:   {arr.shape}")
    print(f"  Total:   {n_total:,}")
    print(f"  NaN:     {n_nan:,} ({100*n_nan/n_total:.2f}%)")

    # Replace NaN with NODATA_TARGET
    arr[np.isnan(arr)] = NODATA_TARGET

    # Read profile
    with rasterio.open(src_path) as src:
        profile = src.profile.copy()

    profile.update(
        nodata=NODATA_TARGET,
        dtype="float32",
        compress="lzw",
    )

    # Write new file
    if dst_path.exists():
        dst_path.unlink()

    with rasterio.open(dst_path, "w", **profile) as dst:
        dst.write(arr[np.newaxis, :, :])

    # Verify
    with rasterio.open(dst_path) as src:
        print(f"  [OK] nodata={src.nodata}, dtype={src.dtypes[0]}")

    size_mb = dst_path.stat().st_size / (1024 * 1024)
    print(f"  [OK] size: {size_mb:.1f} MB")


def main():
    print("=" * 72)
    print("FIX NODATA — write v2 files (originals untouched)")
    print("=" * 72)

    for name, (src, dst) in FILES.items():
        if not src.exists():
            print(f"\n[SKIP] {name}: not found: {src}")
            continue
        fix_nodata(src, dst)

    print("\n" + "=" * 72)
    print("DONE")
    print("=" * 72)


if __name__ == "__main__":
    main()
