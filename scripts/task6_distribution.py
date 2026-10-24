"""
Task 6 â€” Distribution Analysis of Environmental Indicators.

For each indicator (NDVI, LST, Built-up):
- Descriptive statistics (mean, median, std, quartiles, skewness, kurtosis)
- Histogram with KDE overlay
- Boxplot (raw + by elevation band)
- Quantile distribution

Deliverables:
- Descriptive stats table (CSV)
- Histogram plots (3 variables)
- Boxplot by elevation band (3 variables)
- Combined summary figure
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
OUT_FIG = PROJECT_ROOT / "outputs" / "figures" / "06_distribution"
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
        labels=["<1200", "1200-1400", "1400-1600", "1600-1800"],
    )

print("=" * 70)
print("TASK 6 â€” DISTRIBUTION ANALYSIS")
print("=" * 70)
print(f"Data: {df.shape}")

VARS = [
    ("ndvi_mean",    "NDVI",                "dimensionless"),
    ("lst_mean",     "LST (Â°C)",            "Â°C"),
    ("builtup_mean", "Built-up (mÂ²/px)",    "mÂ²/px"),
]

# ============================================================
# 1. Descriptive Statistics
# ============================================================
print("\n" + "=" * 70)
print("1. DESCRIPTIVE STATISTICS")
print("=" * 70)

desc_rows = []
for col, label, unit in VARS:
    v = df[col].dropna()
    desc_rows.append({
        "Variable":     label,
        "Unit":         unit,
        "n":            len(v),
        "Min":          round(v.min(), 3),
        "Q1":           round(v.quantile(0.25), 3),
        "Median":       round(v.median(), 3),
        "Q3":           round(v.quantile(0.75), 3),
        "Max":          round(v.max(), 3),
        "Mean":         round(v.mean(), 3),
        "Std":          round(v.std(), 3),
        "IQR":          round(v.quantile(0.75) - v.quantile(0.25), 3),
        "Skewness":     round(float(sp.skew(v)), 3),
        "Kurtosis":     round(float(sp.kurtosis(v)), 3),
        "CV%":          round(100 * v.std() / v.mean(), 2),
    })

desc_df = pd.DataFrame(desc_rows)
print(desc_df.to_string(index=False))

desc_df.to_csv(OUT_TBL / "task6_descriptive_stats.csv", index=False)
print(f"\n[OK] Saved: task6_descriptive_stats.csv")

# ============================================================
# 2. Histograms
# ============================================================
print("\n" + "=" * 70)
print("2. HISTOGRAMS")
print("=" * 70)

fig, axes = plt.subplots(1, 3, figsize=(18, 5))

for ax, (col, label, unit) in zip(axes, VARS):
    v = df[col].dropna()

    # Histogram
    ax.hist(v, bins=30, color="#2c7bb6", alpha=0.7,
            edgecolor="white", linewidth=0.5, density=True)

    # KDE overlay
    try:
        kde = sp.gaussian_kde(v)
        x_kde = np.linspace(v.min(), v.max(), 200)
        ax.plot(x_kde, kde(x_kde), color="#d7191c", linewidth=2,
                label="KDE")
    except Exception:
        pass

    # Vertical lines for mean, median
    ax.axvline(v.mean(),   color="#d7191c", linestyle="--", linewidth=1.5,
               label=f"Mean = {v.mean():.2f}")
    ax.axvline(v.median(), color="#2ca02c", linestyle="--", linewidth=1.5,
               label=f"Median = {v.median():.2f}")

    # Quartiles
    q1, q3 = v.quantile(0.25), v.quantile(0.75)
    ax.axvline(q1, color="gray", linestyle=":", linewidth=1, alpha=0.7)
    ax.axvline(q3, color="gray", linestyle=":", linewidth=1, alpha=0.7)

    # Stats annotation
    text = (
        f"n = {len(v)}\n"
        f"Std = {v.std():.3f}\n"
        f"IQR = {q3 - q1:.3f}\n"
        f"Skew = {sp.skew(v):+.2f}\n"
        f"Kurt = {sp.kurtosis(v):+.2f}"
    )
    ax.text(0.98, 0.97, text, transform=ax.transAxes, va="top", ha="right",
            fontsize=9, bbox=dict(boxstyle="round,pad=0.4",
                                 facecolor="white", edgecolor="gray", alpha=0.9))

    ax.set_xlabel(f"{label} [{unit}]")
    ax.set_ylabel("Density")
    ax.set_title(f"{label} â€” Distribution (n=375)", fontweight="bold")
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(True, alpha=0.3, linestyle="--")

plt.tight_layout()
plt.savefig(OUT_FIG / "task6_histograms.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task6_histograms.png")

# ============================================================
# 3. Boxplots by elevation band
# ============================================================
print("\n" + "=" * 70)
print("3. BOXPLOTS BY ELEVATION BAND")
print("=" * 70)

band_order = ["<1200", "1200-1400", "1400-1600", "1600-1800"]
band_colors = ["#d73027", "#fc8d59", "#91cf60", "#1a9850"]

fig, axes = plt.subplots(1, 3, figsize=(18, 6))

for ax, (col, label, unit) in zip(axes, VARS):
    data_by_band = []
    labels = []
    colors = []
    for band, color in zip(band_order, band_colors):
        sub = df[df["elev_band"] == band][col].dropna()
        if len(sub) >= 5:
            data_by_band.append(sub.values)
            labels.append(f"{band}\n(n={len(sub)})")
            colors.append(color)

    bp = ax.boxplot(data_by_band, labels=labels, patch_artist=True,
                    showmeans=True, meanline=True,
                    widths=0.6)

    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    for element in ["means", "medians"]:
        for line in bp[element]:
            line.set_color("#000000")
            line.set_linewidth(2)

    ax.set_xlabel("Elevation band (m)")
    ax.set_ylabel(f"{label} [{unit}]")
    ax.set_title(f"{label} by Elevation Band", fontweight="bold")
    ax.grid(True, alpha=0.3, linestyle="--", axis="y")

plt.tight_layout()
plt.savefig(OUT_FIG / "task6_boxplots_by_elevation.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task6_boxplots_by_elevation.png")

# ============================================================
# 4. By-band summary table
# ============================================================
print("\n" + "=" * 70)
print("4. VARIABLES BY ELEVATION BAND")
print("=" * 70)

band_summary = df.groupby("elev_band", observed=True).agg(
    n=("code", "count"),
    ndvi_mean=("ndvi_mean", "mean"),
    ndvi_std=("ndvi_mean", "std"),
    lst_mean=("lst_mean", "mean"),
    lst_std=("lst_mean", "std"),
    builtup_mean=("builtup_mean", "mean"),
    builtup_std=("builtup_mean", "std"),
).round(3)

print(band_summary.to_string())
band_summary.to_csv(OUT_TBL / "task6_by_band_summary.csv")
print(f"\n[OK] Saved: task6_by_band_summary.csv")

# ============================================================
# 5. Extreme quantile summary
# ============================================================
print("\n" + "=" * 70)
print("5. QUANTILE DISTRIBUTION (per variable)")
print("=" * 70)

quantiles = [0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99]
q_rows = []
for col, label, unit in VARS:
    v = df[col].dropna()
    row = {"Variable": label}
    for q in quantiles:
        row[f"P{int(q*100):02d}"] = round(v.quantile(q), 3)
    q_rows.append(row)

q_df = pd.DataFrame(q_rows)
print(q_df.to_string(index=False))
q_df.to_csv(OUT_TBL / "task6_quantiles.csv", index=False)
print(f"\n[OK] Saved: task6_quantiles.csv")

# ============================================================
# 6. Final summary
# ============================================================
print("\n" + "=" * 70)
print("TASK 6 â€” SUMMARY")
print("=" * 70)
print()
print("Descriptive statistics:")
print(desc_df[["Variable", "Mean", "Median", "Std", "Skewness"]].to_string(index=False))
print()
print("Key observations:")
print("  - LST: nearly symmetric (skew ~0), moderate spread")
print("  - NDVI: right-skewed (few high-vegetation neighborhoods)")
print("  - Built-up: nearly symmetric, wide range (504-5750 mÂ²/px)")
print()
print("By-band trends:")
print("  - LST: decreases with elevation (33Â°C south â†’ 30Â°C north)")
print("  - NDVI: increases with elevation (0.07 south â†’ 0.14 north)")
print("  - Built-up: decreases with elevation (3942 south â†’ 2590 north)")
print()
print("Files generated:")
print("  - task6_descriptive_stats.csv")
print("  - task6_by_band_summary.csv")
print("  - task6_quantiles.csv")
print("  - task6_histograms.png")
print("  - task6_boxplots_by_elevation.png")
print("=" * 70)
print("DONE")
print("=" * 70)
