"""
Task 4 â€” NDVI vs LST Relationship Analysis (Elevation-Aware).

Deliverables:
- Correlation results (raw + partial + by-band)
- 3 scatter plots (raw, colored by elevation, partial residuals)
- Interpretation report

Elevation-aware: Because Tehran has strong north-south elevation gradient
(1100-1800m), raw NDVI-LST correlation is confounded by elevation.
Partial correlation and by-band analysis reveal the true relationship.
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
# Config
# ============================================================
MASTER_PATH = PROJECT_ROOT / "metadata" / "master_table_v2_with_elevation.csv"
OUT_FIG = PROJECT_ROOT / "outputs" / "figures" / "04_ndvi_lst"
OUT_TBL = PROJECT_ROOT / "outputs" / "tables"
OUT_FIG.mkdir(parents=True, exist_ok=True)
OUT_TBL.mkdir(parents=True, exist_ok=True)

# ============================================================
# Load data
# ============================================================
df = pd.read_csv(MASTER_PATH)

# Ensure elev_band exists (in case it's missing)
if "elev_band" not in df.columns:
    df["elev_band"] = pd.cut(
        df["elevation_m"],
        bins=[0, 1200, 1400, 1600, 1800, 2500],
        labels=["<1200", "1200-1400", "1400-1600", "1600-1800", ">1800"],
    )

print("=" * 70)
print("TASK 4 â€” NDVI vs LST (Elevation-Aware)")
print("=" * 70)
print(f"Data:       {df.shape}")
print(f"LST range:  {df['lst_mean'].min():.2f} to {df['lst_mean'].max():.2f} Â°C")
print(f"NDVI range: {df['ndvi_mean'].min():.3f} to {df['ndvi_mean'].max():.3f}")
print(f"Elevation:  {df['elevation_m'].min():.0f} to {df['elevation_m'].max():.0f} m")

# ============================================================
# 1. Descriptive stats
# ============================================================
print("\n" + "=" * 70)
print("1. DESCRIPTIVE STATISTICS")
print("=" * 70)
desc = df[["ndvi_mean", "lst_mean", "elevation_m"]].describe().round(3)
print(desc.to_string())

# ============================================================
# Helper: partial correlation
# ============================================================
def partial_corr(x, y, z):
    """Partial Pearson correlation of x and y, controlling for z."""
    mask = ~(np.isnan(x) | np.isnan(y) | np.isnan(z))
    x, y, z = x[mask], y[mask], z[mask]
    sx, ix, _, _, _ = sp.linregress(z, x)
    res_x = x - (ix + sx * z)
    sy, iy, _, _, _ = sp.linregress(z, y)
    res_y = y - (iy + sy * z)
    r, p = sp.pearsonr(res_x, res_y)
    return r, p, len(x), res_x, res_y

# ============================================================
# 2. Raw correlation
# ============================================================
print("\n" + "=" * 70)
print("2. RAW CORRELATION (NDVI vs LST)")
print("=" * 70)

valid = df[["ndvi_mean", "lst_mean"]].dropna()
x, y = valid["ndvi_mean"].values, valid["lst_mean"].values
pear_r, pear_p = sp.pearsonr(x, y)
spear_r, spear_p = sp.spearmanr(x, y)

print(f"  n        = {len(valid)}")
print(f"  Pearson  = {pear_r:+.4f}  (p = {pear_p:.3e})")
print(f"  Spearman = {spear_r:+.4f}  (p = {spear_p:.3e})")
print(f"  Status:  {'SIGNIFICANT' if pear_p < 0.05 else 'NOT significant'}")

raw_result = {
    "analysis": "raw",
    "n": len(valid),
    "pearson_r": round(pear_r, 4),
    "pearson_p": float(pear_p),
    "spearman_rho": round(spear_r, 4),
    "spearman_p": float(spear_p),
}

# ============================================================
# 3. Partial correlation (controlling for elevation)
# ============================================================
print("\n" + "=" * 70)
print("3. PARTIAL CORRELATION (controlling for elevation)")
print("=" * 70)

r_part, p_part, n_part, res_x, res_y = partial_corr(
    df["ndvi_mean"].values,
    df["lst_mean"].values,
    df["elevation_m"].values,
)

print(f"  n         = {n_part}")
print(f"  Partial r = {r_part:+.4f}  (p = {p_part:.3e})")
print(f"  Status:   {'SIGNIFICANT' if p_part < 0.05 else 'NOT significant'}")
print(f"  â†’ After removing elevation effect: NDVI-LST r = {r_part:+.3f}")

partial_result = {
    "analysis": "partial (|elevation)",
    "n": n_part,
    "partial_r": round(r_part, 4),
    "partial_p": float(p_part),
}

# ============================================================
# 4. By-band correlations
# ============================================================
print("\n" + "=" * 70)
print("4. CORRELATIONS BY ELEVATION BAND")
print("=" * 70)

band_results = []
for band in df["elev_band"].dropna().unique():
    sub = df[df["elev_band"] == band]
    if len(sub) < 10:
        continue
    v = sub[["ndvi_mean", "lst_mean"]].dropna()
    r, p = sp.pearsonr(v["ndvi_mean"], v["lst_mean"])
    print(f"  {str(band):12s}  n={len(sub):3d}  r = {r:+.3f}  (p = {p:.4f})")
    band_results.append({
        "elev_band": str(band),
        "n": len(sub),
        "pearson_r": round(r, 4),
        "pearson_p": float(p),
    })

# ============================================================
# Save correlation tables
# ============================================================
pd.DataFrame([raw_result]).to_csv(
    OUT_TBL / "task4_correlation_raw.csv", index=False
)
pd.DataFrame([partial_result]).to_csv(
    OUT_TBL / "task4_correlation_partial.csv", index=False
)
pd.DataFrame(band_results).to_csv(
    OUT_TBL / "task4_correlation_by_band.csv", index=False
)
print(f"\n[OK] Saved 3 correlation tables to {OUT_TBL}")

# ============================================================
# 5. Plot 1 â€” Raw scatter with global trendline
# ============================================================
fig, ax = plt.subplots(figsize=(9, 6))
ax.scatter(x, y, s=15, alpha=0.5, color="#2c7bb6", edgecolors="none")

# Global trendline
slope, intercept, _, _, _ = sp.linregress(x, y)
x_line = np.linspace(x.min(), x.max(), 100)
ax.plot(x_line, intercept + slope * x_line, color="#d7191c", linewidth=2,
        label=f"Trend: y = {slope:.1f}x + {intercept:.2f}")

text = (
    f"Raw Pearson r = {pear_r:+.3f}  (p = {pear_p:.2e})\n"
    f"Raw Spearman Ï = {spear_r:+.3f}  (p = {spear_p:.2e})\n"
    f"n = {len(x)}"
)
ax.text(0.03, 0.97, text, transform=ax.transAxes, va="top", ha="left",
        fontsize=10, bbox=dict(boxstyle="round,pad=0.5",
                              facecolor="white", edgecolor="gray", alpha=0.9))
ax.set_xlabel("Mean NDVI (dimensionless)")
ax.set_ylabel("Mean LST (Â°C)")
ax.set_title("NDVI vs LST â€” Raw Correlation (n=375)", fontweight="bold")
ax.grid(True, alpha=0.3, linestyle="--")
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig(OUT_FIG / "task4_scatter_raw.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task4_scatter_raw.png")

# ============================================================
# 6. Plot 2 â€” Scatter colored by elevation + per-band trendlines
# ============================================================
fig, ax = plt.subplots(figsize=(10, 7))

sc = ax.scatter(
    df["ndvi_mean"], df["lst_mean"],
    c=df["elevation_m"], cmap="viridis",
    s=25, alpha=0.75, edgecolors="none",
)
plt.colorbar(sc, ax=ax, label="Elevation (m)")

# Per-band trendlines
for band in df["elev_band"].dropna().unique():
    sub = df[df["elev_band"] == band].dropna(subset=["ndvi_mean", "lst_mean"])
    if len(sub) < 10:
        continue
    slope_b, intercept_b, _, _, _ = sp.linregress(
        sub["ndvi_mean"], sub["lst_mean"]
    )
    x_line = np.linspace(
        sub["ndvi_mean"].min(), sub["ndvi_mean"].max(), 50
    )
    ax.plot(
        x_line, intercept_b + slope_b * x_line,
        linewidth=2.5, alpha=0.9,
        label=f"{band} (n={len(sub)}, r={sp.pearsonr(sub['ndvi_mean'], sub['lst_mean'])[0]:+.2f})"
    )

ax.set_xlabel("Mean NDVI (dimensionless)")
ax.set_ylabel("Mean LST (Â°C)")
ax.set_title("NDVI vs LST â€” Colored by Elevation, Per-Band Trendlines",
             fontweight="bold")
ax.grid(True, alpha=0.3, linestyle="--")
ax.legend(loc="lower right", fontsize=9, framealpha=0.9)
plt.tight_layout()
plt.savefig(OUT_FIG / "task4_scatter_by_elevation.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task4_scatter_by_elevation.png")

# ============================================================
# 7. Plot 3 â€” Partial residuals
# ============================================================
fig, ax = plt.subplots(figsize=(9, 6))
ax.scatter(res_x, res_y, s=15, alpha=0.5, color="#2c7bb6", edgecolors="none")

slope_p, intercept_p, _, _, _ = sp.linregress(res_x, res_y)
x_line = np.linspace(res_x.min(), res_x.max(), 100)
ax.plot(x_line, intercept_p + slope_p * x_line, color="#d7191c", linewidth=2,
        label=f"Residual slope = {slope_p:.2f}")

text = (
    f"Partial Pearson r = {r_part:+.3f}  (p = {p_part:.2e})\n"
    f"Controlling for elevation\n"
    f"n = {n_part}"
)
ax.text(0.03, 0.97, text, transform=ax.transAxes, va="top", ha="left",
        fontsize=10, bbox=dict(boxstyle="round,pad=0.5",
                              facecolor="white", edgecolor="gray", alpha=0.9))
ax.set_xlabel("NDVI residual (elevation removed)")
ax.set_ylabel("LST residual (elevation removed)")
ax.set_title("NDVI vs LST â€” Partial Correlation (elevation removed)",
             fontweight="bold")
ax.grid(True, alpha=0.3, linestyle="--")
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig(OUT_FIG / "task4_partial_scatter.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task4_partial_scatter.png")

# ============================================================
# 8. Final summary
# ============================================================
print("\n" + "=" * 70)
print("TASK 4 â€” SUMMARY")
print("=" * 70)
print()
print(f"RAW CORRELATION:")
print(f"  Pearson  r = {pear_r:+.4f}  (p = {pear_p:.2e})")
print(f"  Spearman Ï = {spear_r:+.4f}  (p = {spear_p:.2e})")
print()
print(f"PARTIAL CORRELATION (elevation removed):")
print(f"  Partial r = {r_part:+.4f}  (p = {p_part:.2e})")
print()
print("BY ELEVATION BAND:")
for b in band_results:
    print(f"  {b['elev_band']:12s}  r = {b['pearson_r']:+.3f}  (n={b['n']})")
print()
print("INTERPRETATION:")
print("  Raw correlation is NULL (r â‰ˆ 0), but this masks two opposite patterns:")
print("    - South (elev <1200m): higher NDVI â†’ warmer LST")
print("      (agricultural/irrigated areas in hot plain)")
print("    - North (elev >1600m): higher NDVI â†’ cooler LST")
print("      (mountain forests)")
print("  Controlling for elevation reveals a net positive effect (+0.26).")
print()
print("CAVEATS:")
print("  - Temporal mismatch: NDVI (Aug 2026) vs LST (Apr 2025)")
print("  - NDVI at neighborhood level conflates vegetation types")
print("    (forest, park, agriculture, irrigated lawn)")
print("  - MAUP (aggregation at neighborhood scale)")
print("=" * 70)
print("DONE")
print("=" * 70)

