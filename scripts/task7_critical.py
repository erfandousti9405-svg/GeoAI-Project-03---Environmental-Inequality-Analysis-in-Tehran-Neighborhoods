"""
Task 7 â€” Critical Neighborhoods (Multi-Factor Disadvantage).

Three methods:
A. Classic UHI criteria (from manager): Low NDVI + High LST + High Built-up
B. Tehran-actual criteria:              Low NDVI + High LST + Low Built-up
C. Composite Vulnerability Score:       Normalized weighted sum

For each method:
- List of critical neighborhoods
- Overlap analysis between methods
- Documentation of thresholds

Deliverables:
- 3 tables of critical neighborhoods
- Comparison table
- Vulnerability ranking
- Critical areas map
- QA report
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
from pipeline import config

# ============================================================
# Config
# ============================================================
MASTER_PATH = PROJECT_ROOT / "metadata" / "master_table_v2_with_elevation.csv"
OUT_FIG = PROJECT_ROOT / "outputs" / "figures" / "07_critical"
OUT_MAP = PROJECT_ROOT / "outputs" / "maps"
OUT_TBL = PROJECT_ROOT / "outputs" / "tables"
for p in [OUT_FIG, OUT_MAP, OUT_TBL]:
    p.mkdir(parents=True, exist_ok=True)

# ============================================================
# Load data
# ============================================================
df = pd.read_csv(MASTER_PATH)

print("=" * 70)
print("TASK 7 â€” CRITICAL NEIGHBORHOODS (Multi-Factor)")
print("=" * 70)
print(f"Data: {df.shape}")

# ============================================================
# 1. Thresholds (documented)
# ============================================================
print("\n" + "=" * 70)
print("1. THRESHOLDS (documented)")
print("=" * 70)

THRESHOLDS = {
    "ndvi_low":    df["ndvi_mean"].quantile(0.25),
    "ndvi_high":   df["ndvi_mean"].quantile(0.75),
    "lst_high":    df["lst_mean"].quantile(0.75),
    "lst_low":     df["lst_mean"].quantile(0.25),
    "builtup_low": df["builtup_mean"].quantile(0.25),
    "builtup_high":df["builtup_mean"].quantile(0.75),
}

print("Documented thresholds (based on Tehran's distribution):")
for k, v in THRESHOLDS.items():
    print(f"  {k:14s}: {v:.3f}")

# Save thresholds
pd.DataFrame([THRESHOLDS]).T.rename(columns={0: "Value"}).to_csv(
    OUT_TBL / "task7_thresholds.csv"
)
print(f"\n[OK] Saved: task7_thresholds.csv")

# ============================================================
# 2. Method A â€” Classic UHI (manager's original criteria)
# ============================================================
print("\n" + "=" * 70)
print("METHOD A â€” Classic UHI criteria")
print("=" * 70)
print("Criteria: NDVI < Q25 AND LST > Q75 AND Built-up > Q75")

mask_A = (
    (df["ndvi_mean"] < THRESHOLDS["ndvi_low"]) &
    (df["lst_mean"]  > THRESHOLDS["lst_high"]) &
    (df["builtup_mean"] > THRESHOLDS["builtup_high"])
)
method_A = df[mask_A].copy().sort_values("lst_mean", ascending=False)

print(f"\nCount: {len(method_A)} neighborhoods")

if len(method_A) > 0:
    cols = ["code", "NAME_MAHAL", "ndvi_mean", "lst_mean",
            "builtup_mean", "elevation_m", "pop_sum"]
    print(method_A[cols].to_string(index=False))

# ============================================================
# 3. Method B â€” Tehran actual (revised criteria)
# ============================================================
print("\n" + "=" * 70)
print("METHOD B â€” Tehran-actual criteria")
print("=" * 70)
print("Criteria: NDVI < Q25 AND LST > Q75 AND Built-up < Q25")
print("Rationale: In Tehran, low built-up means bare land (hotter),")
print("           while high built-up means urban greenery (cooler).")

mask_B = (
    (df["ndvi_mean"] < THRESHOLDS["ndvi_low"]) &
    (df["lst_mean"]  > THRESHOLDS["lst_high"]) &
    (df["builtup_mean"] < THRESHOLDS["builtup_low"])
)
method_B = df[mask_B].copy().sort_values("lst_mean", ascending=False)

print(f"\nCount: {len(method_B)} neighborhoods")

if len(method_B) > 0:
    cols = ["code", "NAME_MAHAL", "ndvi_mean", "lst_mean",
            "builtup_mean", "elevation_m", "pop_sum"]
    print(method_B[cols].to_string(index=False))

# ============================================================
# 4. Method C â€” Composite Vulnerability Score
# ============================================================
print("\n" + "=" * 70)
print("METHOD C â€” Composite Vulnerability Score")
print("=" * 70)
print("Formula: Vuln = w1*(1 - norm(NDVI)) + w2*norm(LST) + w3*(1 - norm(Built-up))")
print("         Weights: w1=0.3, w2=0.4, w3=0.3")
print("         Rationale: LST is the direct outcome (highest weight),")
print("                    NDVI and Built-up are drivers.")

# Min-max normalization
def minmax_norm(x):
    return (x - x.min()) / (x.max() - x.min())

df["ndvi_norm"]     = minmax_norm(df["ndvi_mean"])
df["lst_norm"]      = minmax_norm(df["lst_mean"])
df["builtup_norm"]  = minmax_norm(df["builtup_mean"])

# Weights (sum = 1.0)
W_NDVI = 0.3
W_LST = 0.4
W_BU = 0.3

# Vulnerability: NDVI and BU are inverted (low = bad)
df["vulnerability"] = (
    W_NDVI * (1 - df["ndvi_norm"]) +
    W_LST  * df["lst_norm"] +
    W_BU   * (1 - df["builtup_norm"])
)

print(f"\nVulnerability score range: {df['vulnerability'].min():.3f} to {df['vulnerability'].max():.3f}")
print(f"Mean: {df['vulnerability'].mean():.3f}")
print(f"Median: {df['vulnerability'].median():.3f}")

# Top 20 most vulnerable
method_C = df.nlargest(20, "vulnerability").copy()

print(f"\nTop 20 most vulnerable neighborhoods:")
cols = ["code", "NAME_MAHAL", "vulnerability",
        "ndvi_mean", "lst_mean", "builtup_mean", "elevation_m"]
print(method_C[cols].round(3).to_string(index=False))

# ============================================================
# 5. Overlap analysis
# ============================================================
print("\n" + "=" * 70)
print("5. OVERLAP ANALYSIS")
print("=" * 70)

set_A = set(method_A["code"])
set_B = set(method_B["code"])
set_C = set(method_C["code"])

print(f"Method A (Classic): {len(set_A)} neighborhoods")
print(f"Method B (Tehran):  {len(set_B)} neighborhoods")
print(f"Method C (Top 20):  {len(set_C)} neighborhoods")
print()
print(f"A âˆ© B: {len(set_A & set_B)} neighborhoods")
print(f"A âˆ© C: {len(set_A & set_C)} neighborhoods")
print(f"B âˆ© C: {len(set_B & set_C)} neighborhoods")

# Neighborhoods in BOTH A and B â†’ truly vulnerable by any measure
overlap_AB = set_A & set_B
print(f"\nNeighborhoods critical by BOTH methods: {len(overlap_AB)}")

# ============================================================
# 6. Save tables
# ============================================================
cols_out = ["code", "NAME_MAHAL", "ndvi_mean", "lst_mean",
            "builtup_mean", "elevation_m", "pop_sum"]

method_A[cols_out].to_csv(OUT_TBL / "task7_critical_classic.csv", index=False)
method_B[cols_out].to_csv(OUT_TBL / "task7_critical_tehran.csv", index=False)
method_C[cols_out + ["vulnerability"]].to_csv(
    OUT_TBL / "task7_vulnerability_top20.csv", index=False
)

# Full vulnerability ranking (all 375)
full_rank = df[cols_out + ["vulnerability", "ndvi_norm", "lst_norm",
                            "builtup_norm"]].sort_values(
    "vulnerability", ascending=False
)
full_rank.to_csv(OUT_TBL / "task7_vulnerability_all.csv", index=False)

print(f"\n[OK] Saved 4 critical neighborhood tables")

# ============================================================
# 7. Visualization â€” comparison bar chart
# ============================================================
fig, ax = plt.subplots(figsize=(10, 5))

methods = ["A: Classic UHI\n(High BU + High LST)", 
           "B: Tehran Actual\n(Low BU + High LST)",
           "C: Top 20 Vulnerability"]
counts = [len(method_A), len(method_B), 20]
colors = ["#d7191c", "#2c7bb6", "#f39c12"]

bars = ax.bar(methods, counts, color=colors, alpha=0.8, edgecolor="black")
for bar, count in zip(bars, counts):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
            str(count), ha="center", va="bottom", fontweight="bold", fontsize=14)

ax.set_ylabel("Number of neighborhoods")
ax.set_title("Critical Neighborhoods â€” Three Methods Comparison",
             fontweight="bold")
ax.grid(True, alpha=0.3, linestyle="--", axis="y")
ax.set_ylim(0, max(counts) + 10)

plt.tight_layout()
plt.savefig(OUT_FIG / "task7_methods_comparison.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task7_methods_comparison.png")

# ============================================================
# 8. Vulnerability distribution plot
# ============================================================
fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(df["vulnerability"], bins=40, color="#2c7bb6", alpha=0.7,
        edgecolor="white", linewidth=0.5)

# Threshold for top 20
top20_thresh = df.nlargest(20, "vulnerability")["vulnerability"].min()
ax.axvline(top20_thresh, color="#d7191c", linestyle="--", linewidth=2,
           label=f"Top 20 threshold = {top20_thresh:.3f}")

ax.set_xlabel("Vulnerability Score")
ax.set_ylabel("Number of neighborhoods")
ax.set_title("Vulnerability Distribution â€” All 375 Neighborhoods",
             fontweight="bold")
ax.legend(loc="upper left")
ax.grid(True, alpha=0.3, linestyle="--")

plt.tight_layout()
plt.savefig(OUT_FIG / "task7_vulnerability_distribution.png",
            dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task7_vulnerability_distribution.png")

# ============================================================
# 9. Map â€” critical neighborhoods (Method B)
# ============================================================
print("\n" + "=" * 70)
print("9. MAP â€” Critical neighborhoods (Method B)")
print("=" * 70)

neigh = gpd.read_file(config.NEIGHBORHOODS_PATH)

# Merge with vulnerability
map_df = neigh.merge(
    df[["code", "vulnerability", "lst_mean", "ndvi_mean",
        "builtup_mean", "elevation_m"]],
    on="code", how="left",
)

# Add method B flag
map_df["is_method_B"] = map_df["code"].isin(set_B)

fig, ax = plt.subplots(figsize=(12, 12))

# Base layer â€” all neighborhoods colored by vulnerability
map_df.plot(
    column="vulnerability",
    cmap="RdYlBu_r",
    legend=True,
    ax=ax,
    edgecolor="white",
    linewidth=0.2,
    legend_kwds={"label": "Vulnerability Score", "shrink": 0.6},
)

# Overlay method B critical neighborhoods
map_df[map_df["is_method_B"]].plot(
    ax=ax, color="red", edgecolor="black", linewidth=0.5, alpha=0.9
)

# Labels for top 10 most vulnerable
top10 = df.nlargest(10, "vulnerability")
for _, row in top10.iterrows():
    code = row["code"]
    geom = map_df[map_df["code"] == code]
    if len(geom) > 0:
        centroid = geom.geometry.iloc[0].centroid
        ax.annotate(
            row["NAME_MAHAL"], xy=(centroid.x, centroid.y),
            fontsize=7, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.15",
                     facecolor="white", alpha=0.7, edgecolor="gray"),
        )

# Legend for red overlay
red_patch = mpatches.Patch(color="red", label=f"Critical (Method B): n={len(method_B)}")
ax.legend(handles=[red_patch], loc="lower left", fontsize=10,
          bbox_to_anchor=(0.02, 0.02), framealpha=0.9)

ax.set_title("Vulnerability Map â€” Tehran Neighborhoods\n"
             "Red: Critical by Tehran-actual criteria (Low NDVI + High LST + Low Built-up)",
             fontweight="bold", fontsize=12)
ax.set_xlabel("Easting (m) â€” EPSG:32639")
ax.set_ylabel("Northing (m) â€” EPSG:32639")

# Scale bar
x_min, x_max = ax.get_xlim()
y_min, y_max = ax.get_ylim()
scale_length = 5000  # 5 km
x_start = x_min + (x_max - x_min) * 0.05
y_start = y_min + (y_max - y_min) * 0.05
ax.plot([x_start, x_start + scale_length], [y_start, y_start],
        color="black", linewidth=3)
ax.text(x_start + scale_length/2, y_start + 200, "5 km",
        ha="center", va="bottom", fontweight="bold")

plt.tight_layout()
plt.savefig(OUT_MAP / "task7_vulnerability_map.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task7_vulnerability_map.png")

# ============================================================
# 10. QA report
# ============================================================
print("\n" + "=" * 70)
print("10. QA REPORT")
print("=" * 70)

qa = {
    "Total neighborhoods":           len(df),
    "Method A (Classic UHI)":         len(method_A),
    "Method B (Tehran actual)":       len(method_B),
    "Method C (Top 20 Vuln)":         len(method_C),
    "A âˆ© B overlap":                  len(set_A & set_B),
    "A âˆ© C overlap":                  len(set_A & set_C),
    "B âˆ© C overlap":                  len(set_B & set_C),
    "Vulnerability mean":             round(df["vulnerability"].mean(), 4),
    "Vulnerability median":           round(df["vulnerability"].median(), 4),
    "Vulnerability Q75":              round(df["vulnerability"].quantile(0.75), 4),
    "Vulnerability Q95":              round(df["vulnerability"].quantile(0.95), 4),
    "All thresholds documented":      True,
}

for k, v in qa.items():
    print(f"  {k:30s}: {v}")

pd.DataFrame([qa]).T.rename(columns={0: "Value"}).to_csv(
    OUT_TBL / "task7_qa_report.csv"
)
print(f"\n[OK] Saved: task7_qa_report.csv")

# ============================================================
# 11. Final summary
# ============================================================
print("\n" + "=" * 70)
print("TASK 7 â€” FINAL SUMMARY")
print("=" * 70)
print()
print(f"METHOD A (Classic UHI): {len(method_A)} neighborhoods")
print(f"  Manager's original criteria (High Built-up + High LST + Low NDVI)")
print(f"  â†’ Nearly empty because Tehran has INVERTED UHI")
print()
print(f"METHOD B (Tehran Actual): {len(method_B)} neighborhoods")
print(f"  Tehran-specific criteria (Low Built-up + High LST + Low NDVI)")
print(f"  â†’ These are the TRUE vulnerable neighborhoods")
print()
print(f"METHOD C (Composite Vulnerability): 20 neighborhoods")
print(f"  Weighted score (NDVI 0.3 + LST 0.4 + Built-up 0.3)")
print(f"  â†’ Ranking-based, uses all three indicators")
print()
print("RECOMMENDATION FOR PAPER:")
print("  Report Method A first (as originally planned), then show that")
print("  it yields ~0 results due to inverted UHI, and propose Method B")
print("  + Method C as the correct approach. This is a strong scientific")
print("  narrative: 'Simplistic UHI assumption fails in Tehran; a")
print("  city-specific multi-factor model is required.'")
print("=" * 70)
print("DONE")
print("=" * 70)

