"""
Task 8 â€” Multivariate Correlation Matrix + Heatmap.

Variables:
- lst_mean (target)
- ndvi_mean, builtup_mean, elevation_m (drivers)
- pop_density_per_km2, green_space_pct, green_per_capita_m2 (secondary)
- pop_weighted_heat_exposure, vulnerability (composite)

Deliverables:
- Full Pearson correlation matrix (CSV)
- Full Spearman correlation matrix (CSV)
- Significance matrix (p-values)
- Heatmap (triangular, with stars for significance)
- Strong/weak relationship summary
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats as sp

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

OUT_FIG = PROJECT_ROOT / "outputs" / "figures" / "08_correlation"
OUT_TBL = PROJECT_ROOT / "outputs" / "tables"
OUT_FIG.mkdir(parents=True, exist_ok=True)
OUT_TBL.mkdir(parents=True, exist_ok=True)

# ============================================================
# Load data
# ============================================================
df = pd.read_csv(PROJECT_ROOT / "metadata" / "master_table_v2_with_elevation.csv")

# Add vulnerability column if missing
if "vulnerability" not in df.columns:
    def minmax_norm(x):
        return (x - x.min()) / (x.max() - x.min())
    df["vulnerability"] = (
        0.3 * (1 - minmax_norm(df["ndvi_mean"])) +
        0.4 * minmax_norm(df["lst_mean"]) +
        0.3 * (1 - minmax_norm(df["builtup_mean"]))
    )

print("=" * 70)
print("TASK 8 â€” CORRELATION MATRIX")
print("=" * 70)
print(f"Data: {df.shape}")

# ============================================================
# Variable list (ordered: target first, then drivers)
# ============================================================
VARIABLES = [
    "lst_mean",
    "ndvi_mean",
    "builtup_mean",
    "elevation_m",
    "pop_density_per_km2",
    "green_space_pct",
    "green_per_capita_m2",
    "pop_weighted_heat_exposure",
    "vulnerability",
]

LABELS = [
    "LST",
    "NDVI",
    "Built-up",
    "Elevation",
    "Pop Density",
    "Green %",
    "Green per Capita",
    "Heat Exposure",
    "Vulnerability",
]

data = df[VARIABLES].dropna()
n = len(data)
k = len(VARIABLES)
print(f"n = {n}, vars = {k}")

# ============================================================
# 1. Compute Pearson + p-values
# ============================================================
pearson_r = np.zeros((k, k))
pearson_p = np.zeros((k, k))

for i in range(k):
    for j in range(k):
        r, p = sp.pearsonr(data[VARIABLES[i]], data[VARIABLES[j]])
        pearson_r[i, j] = r
        pearson_p[i, j] = p

pearson_df = pd.DataFrame(pearson_r, index=LABELS, columns=LABELS).round(3)
pearson_p_df = pd.DataFrame(pearson_p, index=LABELS, columns=LABELS)
pearson_df.to_csv(OUT_TBL / "task8_pearson_r.csv")
pearson_p_df.to_csv(OUT_TBL / "task8_pearson_p.csv")
print(f"\n[OK] Saved: task8_pearson_r.csv, task8_pearson_p.csv")

# ============================================================
# 2. Compute Spearman + p-values
# ============================================================
spearman_r = np.zeros((k, k))
spearman_p = np.zeros((k, k))

for i in range(k):
    for j in range(k):
        r, p = sp.spearmanr(data[VARIABLES[i]], data[VARIABLES[j]])
        spearman_r[i, j] = r
        spearman_p[i, j] = p

spearman_df = pd.DataFrame(spearman_r, index=LABELS, columns=LABELS).round(3)
spearman_df.to_csv(OUT_TBL / "task8_spearman_r.csv")
print(f"[OK] Saved: task8_spearman_r.csv")

# ============================================================
# 3. Print Pearson matrix
# ============================================================
print("\n" + "=" * 70)
print("PEARSON CORRELATION MATRIX")
print("=" * 70)
print(pearson_df.to_string())

# ============================================================
# 4. Heatmap â€” triangular, with significance stars
# ============================================================
fig, ax = plt.subplots(figsize=(12, 10))

# Mask upper triangle
mask = np.triu(np.ones_like(pearson_r, dtype=bool), k=1)

# Custom colormap: RdBu_r centered at 0
import matplotlib.colors as mcolors
cmap = plt.cm.RdBu_r

# Plot
im = ax.imshow(
    np.ma.masked_array(pearson_r, mask=mask),
    cmap=cmap, vmin=-1, vmax=1, aspect="equal",
)

# Colorbar
cbar = plt.colorbar(im, ax=ax, shrink=0.75)
cbar.set_label("Pearson correlation coefficient", fontweight="bold")

# Axes ticks
ax.set_xticks(range(k))
ax.set_yticks(range(k))
ax.set_xticklabels(LABELS, rotation=45, ha="right", fontsize=10)
ax.set_yticklabels(LABELS, fontsize=10)

# Cell annotations
for i in range(k):
    for j in range(i + 1):
        r = pearson_r[i, j]
        p = pearson_p[i, j]
        # Stars for significance
        if p < 0.001:
            stars = "***"
        elif p < 0.01:
            stars = "**"
        elif p < 0.05:
            stars = "*"
        else:
            stars = ""
        text = f"{r:.2f}{stars}"
        # White text on dark cells, black on light cells
        color = "white" if abs(r) > 0.5 else "black"
        ax.text(j, i, text, ha="center", va="center",
                fontsize=9, color=color, fontweight="bold")

ax.set_title(
    "Pearson Correlation Matrix â€” Tehran Neighborhoods (n=375)\n"
    "*** p<0.001, ** p<0.01, * p<0.05",
    fontweight="bold", fontsize=12, pad=15,
)

plt.tight_layout()
plt.savefig(OUT_FIG / "task8_correlation_heatmap.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"\n[OK] Saved: task8_correlation_heatmap.png")

# ============================================================
# 5. Strong/weak relationship summary
# ============================================================
print("\n" + "=" * 70)
print("RELATIONSHIP STRENGTH ANALYSIS")
print("=" * 70)

# Build list of all pairs
pairs = []
for i in range(k):
    for j in range(i + 1, k):
        r = pearson_r[i, j]
        p = pearson_p[i, j]
        abs_r = abs(r)
        if p >= 0.05:
            strength = "ns"
        elif abs_r < 0.1:
            strength = "negligible"
        elif abs_r < 0.3:
            strength = "weak"
        elif abs_r < 0.5:
            strength = "moderate"
        elif abs_r < 0.7:
            strength = "strong"
        else:
            strength = "very strong"
        direction = "positive" if r > 0 else "negative"
        pairs.append({
            "var_1": LABELS[i],
            "var_2": LABELS[j],
            "pearson_r": round(r, 3),
            "abs_r": round(abs_r, 3),
            "p_value": round(p, 6),
            "direction": direction,
            "strength": strength,
        })

pairs_df = pd.DataFrame(pairs).sort_values("abs_r", ascending=False)
pairs_df.to_csv(OUT_TBL / "task8_all_pairs.csv", index=False)

print(f"\nTop 10 STRONGEST correlations:")
print(pairs_df.head(10).to_string(index=False))

print(f"\nTop 5 WEAKEST (but significant) correlations:")
sig_pairs = pairs_df[pairs_df["p_value"] < 0.05]
print(sig_pairs.tail(5).to_string(index=False))

# ============================================================
# 6. Focus: correlations with LST
# ============================================================
print("\n" + "=" * 70)
print("CORRELATIONS WITH LST (target)")
print("=" * 70)

lst_idx = LABELS.index("LST")
lst_corrs = []
for j in range(k):
    if j == lst_idx:
        continue
    r = pearson_r[lst_idx, j]
    p = pearson_p[lst_idx, j]
    lst_corrs.append({
        "variable": LABELS[j],
        "pearson_r": round(r, 3),
        "p_value": round(p, 6),
        "direction": "positive" if r > 0 else "negative",
    })

lst_df = pd.DataFrame(lst_corrs).sort_values("pearson_r", ascending=False)
print(lst_df.to_string(index=False))
lst_df.to_csv(OUT_TBL / "task8_correlations_with_lst.csv", index=False)

# ============================================================
# 7. Focus: correlations with Vulnerability
# ============================================================
print("\n" + "=" * 70)
print("CORRELATIONS WITH VULNERABILITY")
print("=" * 70)

vuln_idx = LABELS.index("Vulnerability")
vuln_corrs = []
for j in range(k):
    if j == vuln_idx:
        continue
    r = pearson_r[vuln_idx, j]
    p = pearson_p[vuln_idx, j]
    vuln_corrs.append({
        "variable": LABELS[j],
        "pearson_r": round(r, 3),
        "p_value": round(p, 6),
    })

vuln_df = pd.DataFrame(vuln_corrs).sort_values("pearson_r", ascending=False)
print(vuln_df.to_string(index=False))
vuln_df.to_csv(OUT_TBL / "task8_correlations_with_vulnerability.csv", index=False)

# ============================================================
# 8. Summary
# ============================================================
print("\n" + "=" * 70)
print("TASK 8 â€” SUMMARY")
print("=" * 70)
print()
print(f"Sample: n = {n} neighborhoods")
print(f"Variables: {k}")
print(f"Total pairs: {len(pairs_df)}")
print()
print("TOP CORRELATIONS WITH LST:")
top_lst = lst_df.head(5)
for _, row in top_lst.iterrows():
    sig = "***" if row["p_value"] < 0.001 else "**" if row["p_value"] < 0.01 else "*" if row["p_value"] < 0.05 else ""
    print(f"  LST Ã— {row['variable']:22s}: r = {row['pearson_r']:+.3f}{sig}")
print()
print("Files generated:")
print("  - task8_pearson_r.csv")
print("  - task8_pearson_p.csv")
print("  - task8_spearman_r.csv")
print("  - task8_all_pairs.csv")
print("  - task8_correlations_with_lst.csv")
print("  - task8_correlations_with_vulnerability.csv")
print("  - task8_correlation_heatmap.png")
print("=" * 70)
print("DONE")
print("=" * 70)

