"""
Task 11 â€” Final Maps.

Required maps:
1. LST map â€” neighborhood level
2. NDVI map â€” neighborhood level
3. Built-up map â€” neighborhood level
4. LISA clustering map â€” LST

Each map includes:
- Title
- Legend
- Scale bar (5 km)
- North arrow
- CRS label
- Data source citation
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patheffects import withStroke

# Optional: matplotlib-scalebar
try:
    from matplotlib_scalebar.scalebar import ScaleBar
    HAS_SCALEBAR = True
except ImportError:
    HAS_SCALEBAR = False
    print("[WARN] matplotlib-scalebar not installed â€” manual scale bar will be drawn")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
from pipeline import config

# ============================================================
# Config
# ============================================================
OUT_MAP = PROJECT_ROOT / "outputs" / "maps"
OUT_MAP.mkdir(parents=True, exist_ok=True)

# ============================================================
# Load data
# ============================================================
print("=" * 70)
print("TASK 11 â€” FINAL MAPS")
print("=" * 70)

master = pd.read_csv(PROJECT_ROOT / "metadata" / "master_table_v2_with_elevation.csv")
neigh = gpd.read_file(config.NEIGHBORHOODS_PATH)

# Add LISA classes from Task 9-10
lisa_path = PROJECT_ROOT / "outputs" / "tables" / "task10_all_lisa_classes.csv"
if lisa_path.exists():
    lisa = pd.read_csv(lisa_path)
    master = master.merge(
        lisa[["code", "lisa_lst_class", "lisa_lst_label"]],
        on="code", how="left",
    )
    print(f"Loaded LISA classes: {len(lisa)}")
else:
    print("[WARN] LISA classes not found â€” will skip LISA map")
    master["lisa_lst_class"] = 0
    master["lisa_lst_label"] = "Not significant"

# Merge into GeoDataFrame
gdf = neigh.merge(
    master[["code", "lst_mean", "ndvi_mean", "builtup_mean",
            "elevation_m", "lisa_lst_class", "lisa_lst_label"]],
    on="code", how="left",
)

print(f"Total neighborhoods: {len(gdf)}")
print(f"CRS: {gdf.crs}")

# ============================================================
# Helper â€” add common map elements
# ============================================================
def add_map_elements(ax, gdf, title, data_source="Landsat 8 / Sentinel-2"):
    """Add scale bar, north arrow, CRS label, source citation."""
    x_min, x_max = ax.get_xlim()
    y_min, y_max = ax.get_ylim()
    width = x_max - x_min
    height = y_max - y_min

    # ---- Scale bar (5 km) ----
    scale_length = 5000  # 5 km in meters
    x_start = x_min + width * 0.05
    y_start = y_min + height * 0.05

    ax.plot([x_start, x_start + scale_length], [y_start, y_start],
            color="black", linewidth=4, zorder=10)
    ax.plot([x_start, x_start], [y_start - 100, y_start + 100],
            color="black", linewidth=2, zorder=10)
    ax.plot([x_start + scale_length, x_start + scale_length],
            [y_start - 100, y_start + 100],
            color="black", linewidth=2, zorder=10)
    ax.text(x_start + scale_length / 2, y_start + 300, "5 km",
            ha="center", va="bottom", fontweight="bold", fontsize=10,
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", alpha=0.8))

    # ---- North arrow ----
    x_north = x_max - width * 0.08
    y_north = y_max - height * 0.10
    arrow_size = min(width, height) * 0.05

    # Arrow
    ax.annotate(
        "", xy=(x_north, y_north + arrow_size),
        xytext=(x_north, y_north),
        arrowprops=dict(arrowstyle="->", color="black", lw=2.5),
        zorder=10,
    )
    ax.text(x_north, y_north + arrow_size * 1.15, "N",
            ha="center", va="bottom", fontweight="bold", fontsize=12,
            bbox=dict(boxstyle="circle,pad=0.2", facecolor="white",
                     edgecolor="black", alpha=0.9))

    # ---- CRS label ----
    ax.text(0.01, 0.01, "CRS: EPSG:32639 (WGS 84 / UTM 39N)",
            transform=ax.transAxes, ha="left", va="bottom", fontsize=8,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                     edgecolor="gray", alpha=0.9))

    # ---- Source citation ----
    ax.text(0.99, 0.01, f"Source: {data_source}\nGeoAI Project 03 â€” Tehran",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=7,
            style="italic",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                     edgecolor="gray", alpha=0.9))

    # ---- Title ----
    ax.set_title(title, fontweight="bold", fontsize=13, pad=15)


# ============================================================
# Map 1 â€” LST
# ============================================================
print("\n" + "=" * 70)
print("MAP 1: LST")
print("=" * 70)

fig, ax = plt.subplots(figsize=(12, 12))

gdf.plot(
    column="lst_mean",
    cmap="RdYlBu_r",
    legend=True,
    ax=ax,
    edgecolor="black",
    linewidth=0.3,
    legend_kwds={
        "label": "Mean LST (Â°C)",
        "shrink": 0.6,
        "pad": 0.02,
    },
    vmin=27.7, vmax=39.0,
)

add_map_elements(
    ax, gdf,
    "Land Surface Temperature (LST) â€” Tehran Neighborhoods (n=375)",
    data_source="Landsat 8 C2 L2SP (2025-04-10)",
)

ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")

plt.tight_layout()
out_path = OUT_MAP / "task11_map_lst.png"
plt.savefig(out_path, dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: {out_path}")

# ============================================================
# Map 2 â€” NDVI
# ============================================================
print("\n" + "=" * 70)
print("MAP 2: NDVI")
print("=" * 70)

fig, ax = plt.subplots(figsize=(12, 12))

gdf.plot(
    column="ndvi_mean",
    cmap="YlGn",
    legend=True,
    ax=ax,
    edgecolor="black",
    linewidth=0.3,
    legend_kwds={
        "label": "Mean NDVI",
        "shrink": 0.6,
        "pad": 0.02,
    },
    vmin=0.04, vmax=0.28,
)

add_map_elements(
    ax, gdf,
    "Normalized Difference Vegetation Index (NDVI) â€” Tehran Neighborhoods (n=375)",
    data_source="Sentinel-2 L2A (2026-08-29)",
)

ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")

plt.tight_layout()
out_path = OUT_MAP / "task11_map_ndvi.png"
plt.savefig(out_path, dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: {out_path}")

# ============================================================
# Map 3 â€” Built-up
# ============================================================
print("\n" + "=" * 70)
print("MAP 3: Built-up")
print("=" * 70)

fig, ax = plt.subplots(figsize=(12, 12))

gdf.plot(
    column="builtup_mean",
    cmap="OrRd",
    legend=True,
    ax=ax,
    edgecolor="black",
    linewidth=0.3,
    legend_kwds={
        "label": "Built-up (mÂ² per pixel)",
        "shrink": 0.6,
        "pad": 0.02,
    },
    vmin=500, vmax=5750,
)

add_map_elements(
    ax, gdf,
    "Built-up Indicator (GHSL BUILT) â€” Tehran Neighborhoods (n=375)",
    data_source="GHSL GHS-BUILT-S R2023A E2020 (100m)",
)

ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")

plt.tight_layout()
out_path = OUT_MAP / "task11_map_builtup.png"
plt.savefig(out_path, dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: {out_path}")

# ============================================================
# Map 4 â€” LISA clustering (LST)
# ============================================================
print("\n" + "=" * 70)
print("MAP 4: LISA clustering")
print("=" * 70)

# LISA color map
lisa_colors = {
    0: "#e0e0e0",   # Not significant
    1: "#d7191c",   # HH â€” red
    2: "#abd9e9",   # LH â€” light blue
    3: "#2c7bb6",   # LL â€” dark blue
    4: "#fda17b",   # HL â€” light red
}

lisa_labels = {
    0: "Not significant",
    1: "High-High (Hotspot)",
    2: "Low-High (Outlier)",
    3: "Low-Low (Coldspot)",
    4: "High-Low (Outlier)",
}

fig, ax = plt.subplots(figsize=(12, 12))

for cls in [0, 2, 4, 1, 3]:  # order: not sig first, hotspot last (visible on top)
    subset = gdf[gdf["lisa_lst_class"] == cls]
    if len(subset) > 0:
        subset.plot(
            ax=ax, color=lisa_colors[cls],
            edgecolor="black", linewidth=0.3,
            alpha=0.9, zorder=2 + cls,
        )

# Legend
legend_elements = []
for cls in [1, 3, 4, 2, 0]:
    n = int((gdf["lisa_lst_class"] == cls).sum())
    if n > 0:
        legend_elements.append(
            mpatches.Patch(facecolor=lisa_colors[cls], edgecolor="black",
                           label=f"{lisa_labels[cls]} (n={n})")
        )

ax.legend(
    handles=legend_elements, loc="lower left", fontsize=9,
    bbox_to_anchor=(0.02, 0.02), framealpha=0.95,
)

add_map_elements(
    ax, gdf,
    "LISA Clustering of LST â€” Tehran Neighborhoods\n"
    "Global Moran's I = 0.674 (p = 0.001)",
    data_source="Landsat 8 + libpysal/esda",
)

ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")

plt.tight_layout()
out_path = OUT_MAP / "task11_map_lisa_clustering.png"
plt.savefig(out_path, dpi=300, bbox_inches="tight")
plt.close()
print(f"[OK] Saved: {out_path}")

# ============================================================
# Summary
# ============================================================
print("\n" + "=" * 70)
print("TASK 11 â€” SUMMARY")
print("=" * 70)
print()
print("Generated 4 maps:")
print("  1. task11_map_lst.png              â€” LST by neighborhood")
print("  2. task11_map_ndvi.png             â€” NDVI by neighborhood")
print("  3. task11_map_builtup.png          â€” Built-up by neighborhood")
print("  4. task11_map_lisa_clustering.png  â€” LISA clusters of LST")
print()
print(f"Output folder: {OUT_MAP}")
print("=" * 70)
print("DONE")
print("=" * 70)

