"""
Quick sanity check â€” verify key findings.
"""
import sys
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats as sp

PROJECT_ROOT = Path(__file__).resolve().parent.parent

master = pd.read_csv(
    PROJECT_ROOT / "metadata" / "master_table_v2_with_elevation.csv"
)

print("=" * 70)
print("SANITY CHECK â€” verify key findings")
print("=" * 70)

# 1. Overall correlations
print("\n1. Overall correlations (raw):")
for x, y in [("elevation_m", "lst_mean"),
             ("builtup_mean", "lst_mean"),
             ("ndvi_mean", "lst_mean")]:
    v = master[[x, y]].dropna()
    r, p = sp.pearsonr(v[x], v[y])
    print(f"   {x:15s} Ã— {y:10s}: r = {r:+.3f}  (p = {p:.2e})")

# 2. NE corner (northern slopes) vs SW corner (southern plain) check
print("\n2. Regional comparison (mean values):")
north = master[master["elevation_m"] > 1500]
south = master[master["elevation_m"] < 1200]

print(f"   North (n={len(north)}, elev>1500m):")
print(f"     LST      = {north['lst_mean'].mean():.2f} Â°C")
print(f"     NDVI     = {north['ndvi_mean'].mean():.3f}")
print(f"     Built-up = {north['builtup_mean'].mean():.0f} mÂ²/px")
print(f"   South (n={len(south)}, elev<1200m):")
print(f"     LST      = {south['lst_mean'].mean():.2f} Â°C")
print(f"     NDVI     = {south['ndvi_mean'].mean():.3f}")
print(f"     Built-up = {south['builtup_mean'].mean():.0f} mÂ²/px")

# 3. Known hotspots check
print("\n3. Known hotspot neighborhoods (high LST):")
top_lst = master.nlargest(5, "lst_mean")[
    ["code", "NAME_MAHAL", "elevation_m", "builtup_mean", "ndvi_mean", "lst_mean"]
]
print(top_lst.to_string(index=False))

print("\n4. Known cool neighborhoods (low LST):")
bot_lst = master.nsmallest(5, "lst_mean")[
    ["code", "NAME_MAHAL", "elevation_m", "builtup_mean", "ndvi_mean", "lst_mean"]
]
print(bot_lst.to_string(index=False))

print("\n" + "=" * 70)
print("Sanity check complete.")
print("=" * 70)

