"""
Elevation-aware analysis â€” corrected version.

Now using fixed elevations from master_table_v2_with_elevation.csv.

Outputs:
1. Elevation bands summary
2. Within-band correlations
3. Partial correlations (correct)
4. Scatter plots colored by elevation
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats as sp

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

# ============================================================
# Load corrected data
# ============================================================
print("=" * 70)
print("Loading corrected master table")
print("=" * 70)

master = pd.read_csv(
    PROJECT_ROOT / "metadata" / "master_table_v2_with_elevation.csv"
)
print(f"Master: {master.shape}")
print(f"Elevation range: {master['elevation_m'].min():.0f} - {master['elevation_m'].max():.0f} m")

# ============================================================
# 1. Elevation bands summary
# ============================================================
print("\n" + "=" * 70)
print("1. ELEVATION BANDS SUMMARY")
print("=" * 70)

master["elev_band"] = pd.cut(
    master["elevation_m"],
    bins=[0, 1200, 1400, 1600, 1800, 2500],
    labels=["<1200", "1200-1400", "1400-1600", "1600-1800", ">1800"],
)

summary = master.groupby("elev_band", observed=True).agg(
    n=("code", "count"),
    elev_mean=("elevation_m", "mean"),
    lst_mean=("lst_mean", "mean"),
    ndvi_mean=("ndvi_mean", "mean"),
    builtup_mean=("builtup_mean", "mean"),
).round(2)

print(summary.to_string())

# ============================================================
# 2. Within-band correlations
# ============================================================
print("\n" + "=" * 70)
print("2. WITHIN-BAND CORRELATIONS")
print("=" * 70)

for band in master["elev_band"].dropna().unique():
    sub = master[master["elev_band"] == band]
    n = len(sub)
    if n < 10:
        continue

    # Built-up vs LST
    v = sub[["builtup_mean", "lst_mean"]].dropna()
    r_bu, p_bu = sp.pearsonr(v["builtup_mean"], v["lst_mean"])

    # NDVI vs LST
    v = sub[["ndvi_mean", "lst_mean"]].dropna()
    r_nd, p_nd = sp.pearsonr(v["ndvi_mean"], v["lst_mean"])

    print(f"\n  Band {band} (n={n}):")
    print(f"    Built-up Ã— LST:  r = {r_bu:+.3f}  (p = {p_bu:.4f})")
    print(f"    NDVI Ã— LST:      r = {r_nd:+.3f}  (p = {p_nd:.4f})")

# ============================================================
# 3. Partial correlations
# ============================================================
print("\n" + "=" * 70)
print("3. PARTIAL CORRELATIONS (controlling for elevation)")
print("=" * 70)

def partial_corr(x, y, z):
    mask = ~(np.isnan(x) | np.isnan(y) | np.isnan(z))
    x, y, z = x[mask], y[mask], z[mask]
    sx, ix, _, _, _ = sp.linregress(z, x)
    res_x = x - (ix + sx * z)
    sy, iy, _, _, _ = sp.linregress(z, y)
    res_y = y - (iy + sy * z)
    r, p = sp.pearsonr(res_x, res_y)
    return r, p, len(x)

for x_col, label in [("builtup_mean", "Built-up"), ("ndvi_mean", "NDVI")]:
    r, p, n = partial_corr(
        master[x_col].values,
        master["lst_mean"].values,
        master["elevation_m"].values,
    )
    print(f"  {label:10s} Ã— LST | elevation:  r = {r:+.3f}  (p = {p:.2e}, n = {n})")

# ============================================================
# 4. Scatter plots colored by elevation
# ============================================================
print("\n" + "=" * 70)
print("4. SCATTER PLOTS")
print("=" * 70)

out_dir = PROJECT_ROOT / "outputs" / "figures" / "elevation_analysis"
out_dir.mkdir(parents=True, exist_ok=True)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

for ax, (x_col, x_label) in zip(axes, [
    ("builtup_mean", "Built-up (mÂ²/px)"),
    ("ndvi_mean", "NDVI (dimensionless)"),
]):
    sc = ax.scatter(
        master[x_col], master["lst_mean"],
        c=master["elevation_m"],
        cmap="viridis", s=18, alpha=0.7,
        edgecolors="none",
    )
    ax.set_xlabel(x_label)
    ax.set_ylabel("LST (Â°C)")
    ax.set_title(f"LST vs {x_label.split(' (')[0]} â€” colored by elevation",
                 fontweight="bold")
    ax.grid(True, alpha=0.3, linestyle="--")
    plt.colorbar(sc, ax=ax, label="Elevation (m)")

plt.tight_layout()
output_path = out_dir / "lst_vs_x_colored_by_elevation.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")
print(f"[OK] Saved: {output_path}")
plt.close()

# ============================================================
# 5. Save updated master (with bands)
# ============================================================
out_csv = PROJECT_ROOT / "metadata" / "master_table_v2_with_elevation.csv"
master.to_csv(out_csv, index=False)
print(f"\n[OK] Updated master: {out_csv}")

print("\n" + "=" * 70)
print("DONE")
print("=" * 70)

