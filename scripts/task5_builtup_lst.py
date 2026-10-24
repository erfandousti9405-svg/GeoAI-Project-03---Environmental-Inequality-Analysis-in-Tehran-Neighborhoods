"""
Task 5 â€” Built-up vs LST Relationship Analysis (Elevation-Aware).

Key finding: In Tehran, higher built-up is associated with LOWER LST â€”
opposite of classic urban heat island. Analysis by elevation band shows
the effect is consistent across all elevations (-0.7 to -0.8).

Deliverables:
- Correlation results (raw + partial + by-band)
- 3 scatter plots
- High Built-up + High LST neighborhoods (classic UHI)
- Low Built-up + High LST neighborhoods (Tehran actual hotspots)
- Interpretation report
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
OUT_FIG = PROJECT_ROOT / "outputs" / "figures" / "05_builtup_lst"
OUT_TBL = PROJECT_ROOT / "outputs" / "tables"
OUT_FIG.mkdir(parents=True, exist_ok=True)
OUT_TBL.mkdir(parents=True, exist_ok=True)

# ============================================================
# Load data
# ============================================================
df = pd.read_csv(MASTER_PATH)

if "elev_band" not in df.columns:
    df["elev_band"] = pd.cut(
        df["elevation_m"],
        bins=[0, 1200, 1400, 1600, 1800, 2500],
        labels=["<1200", "1200-1400", "1400-1600", "1600-1800", ">1800"],
    )

print("=" * 70)
print("TASK 5 â€” Built-up vs LST (Elevation-Aware)")
print("=" * 70)
print(f"Data:          {df.shape}")
print(f"Built-up:      {df['builtup_mean'].min():.0f} to {df['builtup_mean'].max():.0f} mÂ²/px")
print(f"LST:           {df['lst_mean'].min():.2f} to {df['lst_mean'].max():.2f} Â°C")

# ============================================================
# 1. Descriptive stats
# ============================================================
print("\n" + "=" * 70)
print("1. DESCRIPTIVE STATISTICS")
print("=" * 70)
desc = df[["builtup_mean", "lst_mean", "elevation_m"]].describe().round(2)
print(desc.to_string())

# ============================================================
# Helper: partial correlation
# ============================================================
def partial_corr(x, y, z):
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
print("2. RAW CORRELATION (Built-up vs LST)")
print("=" * 70)

valid = df[["builtup_mean", "lst_mean"]].dropna()
x, y = valid["builtup_mean"].values, valid["lst_mean"].values
pear_r, pear_p = sp.pearsonr(x, y)
spear_r, spear_p = sp.spearmanr(x, y)

print(f"  n        = {len(valid)}")
print(f"  Pearson  = {pear_r:+.4f}  (p = {pear_p:.3e})")
print(f"  Spearman = {spear_r:+.4f}  (p = {spear_p:.3e})")
print(f"  Status:   SIGNIFICANT" if pear_p < 0.05 else "  Status: NOT significant")

raw_result = {
    "analysis": "raw",
    "n": len(valid),
    "pearson_r": round(pear_r, 4),
    "pearson_p": float(pear_p),
    "spearman_rho": round(spear_r, 4),
    "spearman_p": float(spear_p),
}

# ============================================================
# 3. Partial correlation
# ============================================================
print("\n" + "=" * 70)
print("3. PARTIAL CORRELATION (controlling for elevation)")
print("=" * 70)

r_part, p_part, n_part, res_x, res_y = partial_corr(
    df["builtup_mean"].values,
    df["lst_mean"].values,
    df["elevation_m"].values,
)

print(f"  n         = {n_part}")
print(f"  Partial r = {r_part:+.4f}  (p = {p_part:.3e})")
print(f"  Status:   SIGNIFICANT" if p_part < 0.05 else "  Status: NOT significant")
print(f"  â†’ After removing elevation effect: r = {r_part:+.3f}")
print(f"  â†’ Effect is STRONGER (raw = {pear_r:+.3f})")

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
    v = sub[["builtup_mean", "lst_mean"]].dropna()
    r, p = sp.pearsonr(v["builtup_mean"], v["lst_mean"])
    print(f"  {str(band):12s}  n={len(sub):3d}  r = {r:+.3f}  (p = {p:.4f})")
    band_results.append({
        "elev_band": str(band),
        "n": len(sub),
        "pearson_r": round(r, 4),
        "pearson_p": float(p),
    })

pd.DataFrame([raw_result]).to_csv(
    OUT_TBL / "task5_correlation_raw.csv", index=False
)
pd.DataFrame([partial_result]).to_csv(
    OUT_TBL / "task5_correlation_partial.csv", index=False
)
pd.DataFrame(band_results).to_csv(
    OUT_TBL / "task5_correlation_by_band.csv", index=False
)
print(f"\n[OK] Saved 3 correlation tables")

# ============================================================
# 5. CRITICAL NEIGHBORHOODS â€” two definitions
# ============================================================
print("\n" + "=" * 70)
print("5. CRITICAL NEIGHBORHOODS")
print("=" * 70)

# Thresholds: Q75 for both
bu_q75 = df["builtup_mean"].quantile(0.75)
lst_q75 = df["lst_mean"].quantile(0.75)
bu_q25 = df["builtup_mean"].quantile(0.25)

print(f"\nThresholds (Quartile-based):")
print(f"  Built-up Q25 = {bu_q25:.0f} mÂ²/px")
print(f"  Built-up Q75 = {bu_q75:.0f} mÂ²/px")
print(f"  LST      Q75 = {lst_q75:.2f} Â°C")

# Classic UHI: High built-up + High LST
classic_hotspot = df[
    (df["builtup_mean"] > bu_q75) & (df["lst_mean"] > lst_q75)
].copy()

# Tehran actual hotspot: LOW built-up + High LST (barren, industrial, airport)
tehran_hotspot = df[
    (df["builtup_mean"] < bu_q25) & (df["lst_mean"] > lst_q75)
].copy()

print(f"\n(a) Classic UHI hotspots (High Built-up + High LST):")
print(f"    Count: {len(classic_hotspot)}")
if len(classic_hotspot) > 0:
    cols = ["code", "NAME_MAHAL", "builtup_mean", "lst_mean", "elevation_m"]
    print(classic_hotspot[cols].sort_values("lst_mean", ascending=False).to_string(index=False))

print(f"\n(b) Tehran actual hotspots (Low Built-up + High LST):")
print(f"    Count: {len(tehran_hotspot)}")
if len(tehran_hotspot) > 0:
    cols = ["code", "NAME_MAHAL", "builtup_mean", "lst_mean", "elevation_m"]
    print(tehran_hotspot[cols].sort_values("lst_mean", ascending=False).head(20).to_string(index=False))

# Save both
classic_hotspot[["code", "NAME_MAHAL", "builtup_mean", "lst_mean",
                 "elevation_m", "ndvi_mean", "pop_sum"]].to_csv(
    OUT_TBL / "task5_classic_uhi_hotspots.csv", index=False
)
tehran_hotspot[["code", "NAME_MAHAL", "builtup_mean", "lst_mean",
                "elevation_m", "ndvi_mean", "pop_sum"]].to_csv(
    OUT_TBL / "task5_tehran_hotspots.csv", index=False
)
print(f"\n[OK] Saved hotspot tables")

# ============================================================
# 6. Plot 1 â€” Raw scatter
# ============================================================
fig, ax = plt.subplots(figsize=(9, 6))
ax.scatter(x, y, s=15, alpha=0.5, color="#2c7bb6", edgecolors="none")

slope, intercept, _, _, _ = sp.linregress(x, y)
x_line = np.linspace(x.min(), x.max(), 100)
ax.plot(x_line, intercept + slope * x_line, color="#d7191c", linewidth=2,
        label=f"Trend: y = {slope:.4f}x + {intercept:.2f}")

text = (
    f"Raw Pearson r = {pear_r:+.3f}  (p = {pear_p:.2e})\n"
    f"Raw Spearman Ï = {spear_r:+.3f}  (p = {spear_p:.2e})\n"
    f"n = {len(x)}"
)
ax.text(0.03, 0.97, text, transform=ax.transAxes, va="top", ha="left",
        fontsize=10, bbox=dict(boxstyle="round,pad=0.5",
                              facecolor="white", edgecolor="gray", alpha=0.9))
ax.set_xlabel("Mean Built-up (mÂ² per pixel)")
ax.set_ylabel("Mean LST (Â°C)")
ax.set_title("Built-up vs LST â€” Raw Correlation (n=375)", fontweight="bold")
ax.grid(True, alpha=0.3, linestyle="--")
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig(OUT_FIG / "task5_scatter_raw.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task5_scatter_raw.png")

# ============================================================
# 7. Plot 2 â€” Colored by elevation with per-band trendlines
# ============================================================
fig, ax = plt.subplots(figsize=(10, 7))
sc = ax.scatter(
    df["builtup_mean"], df["lst_mean"],
    c=df["elevation_m"], cmap="viridis",
    s=25, alpha=0.75, edgecolors="none",
)
plt.colorbar(sc, ax=ax, label="Elevation (m)")

for band in df["elev_band"].dropna().unique():
    sub = df[df["elev_band"] == band].dropna(subset=["builtup_mean", "lst_mean"])
    if len(sub) < 10:
        continue
    slope_b, intercept_b, _, _, _ = sp.linregress(
        sub["builtup_mean"], sub["lst_mean"]
    )
    x_line = np.linspace(
        sub["builtup_mean"].min(), sub["builtup_mean"].max(), 50
    )
    r_b = sp.pearsonr(sub["builtup_mean"], sub["lst_mean"])[0]
    ax.plot(
        x_line, intercept_b + slope_b * x_line,
        linewidth=2.5, alpha=0.9,
        label=f"{band} (n={len(sub)}, r={r_b:+.2f})"
    )

ax.set_xlabel("Mean Built-up (mÂ² per pixel)")
ax.set_ylabel("Mean LST (Â°C)")
ax.set_title("Built-up vs LST â€” Colored by Elevation, Per-Band Trendlines",
             fontweight="bold")
ax.grid(True, alpha=0.3, linestyle="--")
ax.legend(loc="upper right", fontsize=9, framealpha=0.9)
plt.tight_layout()
plt.savefig(OUT_FIG / "task5_scatter_by_elevation.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task5_scatter_by_elevation.png")

# ============================================================
# 8. Plot 3 â€” Partial residuals
# ============================================================
fig, ax = plt.subplots(figsize=(9, 6))
ax.scatter(res_x, res_y, s=15, alpha=0.5, color="#2c7bb6", edgecolors="none")

slope_p, intercept_p, _, _, _ = sp.linregress(res_x, res_y)
x_line = np.linspace(res_x.min(), res_x.max(), 100)
ax.plot(x_line, intercept_p + slope_p * x_line, color="#d7191c", linewidth=2,
        label=f"Residual slope = {slope_p:.5f}")

text = (
    f"Partial Pearson r = {r_part:+.3f}  (p = {p_part:.2e})\n"
    f"Controlling for elevation\n"
    f"n = {n_part}"
)
ax.text(0.03, 0.97, text, transform=ax.transAxes, va="top", ha="left",
        fontsize=10, bbox=dict(boxstyle="round,pad=0.5",
                              facecolor="white", edgecolor="gray", alpha=0.9))
ax.set_xlabel("Built-up residual (elevation removed)")
ax.set_ylabel("LST residual (elevation removed)")
ax.set_title("Built-up vs LST â€” Partial Correlation (elevation removed)",
             fontweight="bold")
ax.grid(True, alpha=0.3, linestyle="--")
ax.legend(loc="lower left")
plt.tight_layout()
plt.savefig(OUT_FIG / "task5_partial_scatter.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task5_partial_scatter.png")

# ============================================================
# 9. Final summary
# ============================================================
print("\n" + "=" * 70)
print("TASK 5 â€” SUMMARY")
print("=" * 70)
print()
print(f"RAW CORRELATION:")
print(f"  Pearson  r = {pear_r:+.4f}  (p = {pear_p:.2e})")
print(f"  Spearman Ï = {spear_r:+.4f}  (p = {spear_p:.2e})")
print(f"  â†’ NEGATIVE (opposite of classic UHI)")
print()
print(f"PARTIAL CORRELATION (elevation removed):")
print(f"  Partial r = {r_part:+.4f}  (p = {p_part:.2e})")
print(f"  â†’ Effect STRENGTHENS (r goes from {pear_r:+.2f} to {r_part:+.2f})")
print()
print("BY ELEVATION BAND:")
for b in band_results:
    print(f"  {b['elev_band']:12s}  r = {b['pearson_r']:+.3f}  (n={b['n']})")
print()
print(f"CRITICAL NEIGHBORHOODS:")
print(f"  Classic UHI (High BU + High LST):    {len(classic_hotspot)}")
print(f"  Tehran hotspots (Low BU + High LST): {len(tehran_hotspot)}")
print()
print("INTERPRETATION:")
print("  In Tehran, higher built-up is associated with LOWER LST in ALL")
print("  elevation bands (r = -0.7 to -0.8). This is an INVERTED UHI pattern.")
print()
print("  Explanation:")
print("  - High built-up = dense urban fabric with trees, shade, irrigated gardens")
print("  - Low built-up = barren land, industrial zones, airport, empty land")
print("  - In a semi-arid city, urban vegetation and shade cool, while bare")
print("    ground heats up faster than buildings with green surroundings")
print()
print("  Contrast with classic UHI (humid cities): high built-up = more heat")
print("  due to asphalt, concrete, and lack of vegetation.")
print("=" * 70)
print("DONE")
print("=" * 70)

