"""
Task 9-10 â€” Spatial Autocorrelation Analysis.

Global Moran's I:
- Measures overall spatial clustering of LST and NDVI
- Report Moran's I statistic, expected I, z-score, p-value

Local Moran's I (LISA):
- Identifies local clusters (High-High, Low-Low, High-Low, Low-High)
- Generates cluster map

Spatial weights:
- Queen contiguity (first-order neighbors sharing edge/corner)
- Row-standardized
- Documented and justified

Deliverables:
- Global Moran's I tables (LST + NDVI)
- LISA cluster maps
- Cluster membership table
- Interpretation report
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import libpysal
from esda.moran import Moran, Moran_Local

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
from pipeline import config

# ============================================================
# Config
# ============================================================
OUT_FIG = PROJECT_ROOT / "outputs" / "figures" / "09_morans_i"
OUT_MAP = PROJECT_ROOT / "outputs" / "maps"
OUT_TBL = PROJECT_ROOT / "outputs" / "tables"
for p in [OUT_FIG, OUT_MAP, OUT_TBL]:
    p.mkdir(parents=True, exist_ok=True)

# ============================================================
# Load data
# ============================================================
print("=" * 70)
print("TASK 9-10 â€” SPATIAL AUTOCORRELATION (MORAN'S I)")
print("=" * 70)

df = pd.read_csv(PROJECT_ROOT / "metadata" / "master_table_v2_with_elevation.csv")
neigh = gpd.read_file(config.NEIGHBORHOODS_PATH)

print(f"Master: {df.shape}")
print(f"Neighborhoods: {len(neigh)}")

# ============================================================
# Compute vulnerability if missing
# ============================================================
if "vulnerability" not in df.columns:
    print("\n[INFO] vulnerability not in master â€” computing now")
    print("       Formula: 0.3*(1-norm(NDVI)) + 0.4*norm(LST) + 0.3*(1-norm(Built-up))")
    
    def minmax_norm(x):
        return (x - x.min()) / (x.max() - x.min())
    
    df["vulnerability"] = (
        0.3 * (1 - minmax_norm(df["ndvi_mean"])) +
        0.4 * minmax_norm(df["lst_mean"]) +
        0.3 * (1 - minmax_norm(df["builtup_mean"]))
    )
    
    # Save back to master for future use
    df.to_csv(PROJECT_ROOT / "metadata" / "master_table_v2_with_elevation.csv",
              index=False)
    print(f"       [OK] Added and saved to master")

# ============================================================
# Merge into GeoDataFrame
# ============================================================
gdf = neigh.merge(
    df[["code", "lst_mean", "ndvi_mean", "builtup_mean", "elevation_m",
        "vulnerability"]],
    on="code", how="left",
)

print(f"\nMerged GDF: {len(gdf)}")
print(f"CRS: {gdf.crs}")
print(f"Missing LST: {gdf['lst_mean'].isna().sum()}")
print(f"Missing NDVI: {gdf['ndvi_mean'].isna().sum()}")

# ============================================================
# 1. Spatial weights â€” Queen contiguity
# ============================================================
print("\n" + "=" * 70)
print("1. SPATIAL WEIGHTS")
print("=" * 70)
print("Method: Queen contiguity (first-order, shares edge or corner)")
print("Row-standardized: yes")
print("Rationale: Neighborhoods are polygons; Queen contiguity captures")
print("           all adjacent neighborhoods (shared boundaries).")

# Build Queen weights
W = libpysal.weights.Queen.from_dataframe(
    gdf, use_index=False, silence_warnings=True,
)
W.transform = "r"  # row-standardize

print(f"\nTotal neighborhoods: {W.n}")
print(f"Average neighbors: {W.mean_neighbors:.2f}")
print(f"Islands (no neighbors): {len(W.islands)}")

if len(W.islands) > 0:
    print(f"  Island IDs: {W.islands}")

# ============================================================
# 2. Global Moran's I â€” LST
# ============================================================
print("\n" + "=" * 70)
print("2. GLOBAL MORAN'S I â€” LST")
print("=" * 70)

lst = gdf["lst_mean"].values
mi_lst = Moran(lst, W, permutations=999)

print(f"  Moran's I         : {mi_lst.I:.4f}")
print(f"  Expected I (E[I]) : {mi_lst.EI:.4f}")
print(f"  Variance          : (not available in this esda version)")
print(f"  Z-score           : {mi_lst.z_sim:.4f}")
print(f"  P-value (sim)     : {mi_lst.p_sim:.4f}")
print(f"  P-value (norm)    : {mi_lst.p_norm:.4f}")

if mi_lst.I > mi_lst.EI:
    direction = "CLUSTERED (positive)"
else:
    direction = "DISPERSED (negative)"

if mi_lst.p_sim < 0.001:
    sig = "HIGHLY SIGNIFICANT (p < 0.001)"
elif mi_lst.p_sim < 0.01:
    sig = "VERY SIGNIFICANT (p < 0.01)"
elif mi_lst.p_sim < 0.05:
    sig = "SIGNIFICANT (p < 0.05)"
else:
    sig = "NOT SIGNIFICANT"

print(f"\n  Interpretation: {direction} â€” {sig}")
print(f"  LST values show {'spatial clustering' if mi_lst.I > mi_lst.EI else 'spatial dispersion'}")

# ============================================================
# 3. Global Moran's I â€” NDVI
# ============================================================
print("\n" + "=" * 70)
print("3. GLOBAL MORAN'S I â€” NDVI")
print("=" * 70)

ndvi = gdf["ndvi_mean"].values
mi_ndvi = Moran(ndvi, W, permutations=999)

print(f"  Moran's I         : {mi_ndvi.I:.4f}")
print(f"  Expected I (E[I]) : {mi_ndvi.EI:.4f}")
print(f"  Variance          : (not available in this esda version)")
print(f"  Z-score           : {mi_ndvi.z_sim:.4f}")
print(f"  P-value (sim)     : {mi_ndvi.p_sim:.4f}")
print(f"  P-value (norm)    : {mi_ndvi.p_norm:.4f}")

if mi_ndvi.I > mi_ndvi.EI:
    direction = "CLUSTERED (positive)"
else:
    direction = "DISPERSED (negative)"

if mi_ndvi.p_sim < 0.001:
    sig = "HIGHLY SIGNIFICANT (p < 0.001)"
elif mi_ndvi.p_sim < 0.01:
    sig = "VERY SIGNIFICANT (p < 0.01)"
elif mi_ndvi.p_sim < 0.05:
    sig = "SIGNIFICANT (p < 0.05)"
else:
    sig = "NOT SIGNIFICANT"

print(f"\n  Interpretation: {direction} â€” {sig}")

# ============================================================
# 4. Save global results
# ============================================================
global_results = pd.DataFrame([
    {
        "Variable": "LST",
        "Morans_I": round(mi_lst.I, 4),
        "Expected_I": round(mi_lst.EI, 4),
        "Variance": 0.0,
        "Z_score": round(mi_lst.z_sim, 4),
        "P_value_sim": round(mi_lst.p_sim, 4),
        "P_value_norm": round(mi_lst.p_norm, 4),
        "Direction": "clustered" if mi_lst.I > mi_lst.EI else "dispersed",
    },
    {
        "Variable": "NDVI",
        "Morans_I": round(mi_ndvi.I, 4),
        "Expected_I": round(mi_ndvi.EI, 4),
        "Variance": 0.0,
        "Z_score": round(mi_ndvi.z_sim, 4),
        "P_value_sim": round(mi_ndvi.p_sim, 4),
        "P_value_norm": round(mi_ndvi.p_norm, 4),
        "Direction": "clustered" if mi_ndvi.I > mi_ndvi.EI else "dispersed",
    },
])

global_results.to_csv(OUT_TBL / "task9_global_morans_i.csv", index=False)
print(f"\n[OK] Saved: task9_global_morans_i.csv")

# ============================================================
# 5. Local Moran's I â€” LST
# ============================================================
print("\n" + "=" * 70)
print("5. LOCAL MORAN'S I (LISA) â€” LST")
print("=" * 70)

mi_local_lst = Moran_Local(lst, W, permutations=999, seed=42)

lisa_significant = mi_local_lst.p_sim < 0.05
lisa_class = np.zeros_like(mi_local_lst.q)
lisa_class[lisa_significant] = mi_local_lst.q[lisa_significant]

class_counts = {
    "HH (Hotspot)":        int((lisa_class == 1).sum()),
    "LH (Low-High)":       int((lisa_class == 2).sum()),
    "LL (Cold spot)":      int((lisa_class == 3).sum()),
    "HL (High-Low)":       int((lisa_class == 4).sum()),
    "Not significant":     int((lisa_class == 0).sum()),
}

print(f"Local Moran's I classification (LST, Î±=0.05):")
for cls, count in class_counts.items():
    pct = 100 * count / len(gdf)
    print(f"  {cls:20s}: {count:3d} ({pct:.1f}%)")

gdf["lisa_lst_class"] = lisa_class
gdf["lisa_lst_p"] = mi_local_lst.p_sim
gdf["lisa_lst_i"] = mi_local_lst.Is

class_labels = {
    0: "Not significant",
    1: "High-High (Hotspot)",
    2: "Low-High (Outlier)",
    3: "Low-Low (Coldspot)",
    4: "High-Low (Outlier)",
}
gdf["lisa_lst_label"] = gdf["lisa_lst_class"].map(class_labels)

cluster_table = gdf[gdf["lisa_lst_class"] != 0][
    ["code", "NAME_MAHAL", "lst_mean", "lisa_lst_class",
     "lisa_lst_label", "lisa_lst_i", "lisa_lst_p"]
].sort_values(["lisa_lst_class", "lisa_lst_p"])

cluster_table.to_csv(OUT_TBL / "task10_lisa_lst_clusters.csv", index=False)
print(f"\n[OK] Saved: task10_lisa_lst_clusters.csv")

# ============================================================
# 6. LISA cluster map â€” LST
# ============================================================
print("\n" + "=" * 70)
print("6. LISA MAP â€” LST")
print("=" * 70)

colors_map = {
    0: "#e0e0e0",
    1: "#d7191c",
    2: "#abd9e9",
    3: "#2c7bb6",
    4: "#fda17b",
}

fig, ax = plt.subplots(figsize=(12, 12))

for cls, color in colors_map.items():
    subset = gdf[gdf["lisa_lst_class"] == cls]
    if len(subset) > 0:
        subset.plot(
            ax=ax, color=color, edgecolor="black", linewidth=0.3,
            alpha=0.9,
        )

legend_elements = [
    mpatches.Patch(facecolor="#d7191c", edgecolor="black",
                   label=f"High-High (Hotspot) n={class_counts['HH (Hotspot)']}"),
    mpatches.Patch(facecolor="#2c7bb6", edgecolor="black",
                   label=f"Low-Low (Coldspot) n={class_counts['LL (Cold spot)']}"),
    mpatches.Patch(facecolor="#fda17b", edgecolor="black",
                   label=f"High-Low (Outlier) n={class_counts['HL (High-Low)']}"),
    mpatches.Patch(facecolor="#abd9e9", edgecolor="black",
                   label=f"Low-High (Outlier) n={class_counts['LH (Low-High)']}"),
    mpatches.Patch(facecolor="#e0e0e0", edgecolor="black",
                   label=f"Not significant n={class_counts['Not significant']}"),
]

ax.legend(handles=legend_elements, loc="lower left", fontsize=10,
          bbox_to_anchor=(0.02, 0.02), framealpha=0.95)

ax.set_title(
    f"LISA Cluster Map â€” LST (Global Moran's I = {mi_lst.I:.3f}, p = {mi_lst.p_sim:.3f})\n"
    "Red = Hotspot, Blue = Coldspot, Î± = 0.05",
    fontweight="bold", fontsize=12,
)
ax.set_xlabel("Easting (m) â€” EPSG:32639")
ax.set_ylabel("Northing (m) â€” EPSG:32639")

plt.tight_layout()
plt.savefig(OUT_MAP / "task10_lisa_lst_map.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: task10_lisa_lst_map.png")

# ============================================================
# 7. LISA â€” NDVI
# ============================================================
print("\n" + "=" * 70)
print("7. LISA â€” NDVI")
print("=" * 70)

mi_local_ndvi = Moran_Local(ndvi, W, permutations=999, seed=42)
lisa_ndvi_significant = mi_local_ndvi.p_sim < 0.05
lisa_ndvi_class = np.zeros_like(mi_local_ndvi.q)
lisa_ndvi_class[lisa_ndvi_significant] = mi_local_ndvi.q[lisa_ndvi_significant]

gdf["lisa_ndvi_class"] = lisa_ndvi_class
gdf["lisa_ndvi_label"] = gdf["lisa_ndvi_class"].map(class_labels)

ndvi_class_counts = {
    "HH (Hotspot)":        int((lisa_ndvi_class == 1).sum()),
    "LH (Low-High)":       int((lisa_ndvi_class == 2).sum()),
    "LL (Cold spot)":      int((lisa_ndvi_class == 3).sum()),
    "HL (High-Low)":       int((lisa_ndvi_class == 4).sum()),
    "Not significant":     int((lisa_ndvi_class == 0).sum()),
}

print(f"NDVI LISA classification:")
for cls, count in ndvi_class_counts.items():
    print(f"  {cls:20s}: {count:3d}")

# ============================================================
# 8. Save full GDF with LISA classes
# ============================================================
gdf_out = gdf[[
    "code", "NAME_MAHAL", "lst_mean", "ndvi_mean", "builtup_mean",
    "elevation_m", "vulnerability",
    "lisa_lst_class", "lisa_lst_label", "lisa_lst_p",
    "lisa_ndvi_class", "lisa_ndvi_label",
]]
gdf_out.to_csv(OUT_TBL / "task10_all_lisa_classes.csv", index=False)
print(f"\n[OK] Saved: task10_all_lisa_classes.csv")

# ============================================================
# 9. Summary
# ============================================================
print("\n" + "=" * 70)
print("TASK 9-10 â€” SUMMARY")
print("=" * 70)
print()
print("GLOBAL MORAN'S I:")
print(f"  LST:  I = {mi_lst.I:.3f}  (p = {mi_lst.p_sim:.3f})")
print(f"  NDVI: I = {mi_ndvi.I:.3f}  (p = {mi_ndvi.p_sim:.3f})")
print()
print("LOCAL MORAN'S I â€” LST:")
for cls, count in class_counts.items():
    pct = 100 * count / len(gdf)
    print(f"  {cls:20s}: {count:3d} ({pct:.1f}%)")
print()
print("INTERPRETATION:")

if mi_lst.p_sim < 0.05 and mi_lst.I > 0:
    print("  LST exhibits statistically significant spatial clustering.")
    print(f"  Hotspots (HH): {class_counts['HH (Hotspot)']} neighborhoods")
    print(f"  Coldspots (LL): {class_counts['LL (Cold spot)']} neighborhoods")
    print("  â†’ LST clusters are real, not random.")
else:
    print("  LST does NOT exhibit significant spatial clustering.")

if mi_ndvi.p_sim < 0.05 and mi_ndvi.I > 0:
    print("  NDVI also shows significant spatial clustering.")

print()
print("NOTE:")
print("  Moran's I results identify WHERE clustering occurs.")
print("  They are NOT a validation of EQI (that's Task 6-7).")
print("  Rather, they provide context for area-based policy.")
print()
print("=" * 70)
print("DONE")
print("=" * 70)




