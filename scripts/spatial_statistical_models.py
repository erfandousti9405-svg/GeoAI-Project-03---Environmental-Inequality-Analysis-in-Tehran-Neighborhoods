"""
Advanced Statistical Modeling & Validation — LST drivers in Tehran.

Parts:
1. OLS regression + spatial autocorrelation in residuals (Moran's I)
2. Spatial Lag (SAR) and Spatial Error (SEM) models
3. Model comparison (AIC, log-likelihood, LR tests)
4. Direct + indirect effects (SAR spatial multiplier)
5. Spatial cross-validation (random vs kmeans-blocked vs leave-district-out)
6. Diagnostics + visualization + report

Inputs:  metadata/master_table_v3.csv, metadata/master_table_v2_with_elevation.csv
Outputs: metadata/*.csv, outputs/figures/spatial_models/*.png, docs/spatial_models_report.md
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats as sp
from sklearn.model_selection import KFold
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error
from sklearn.cluster import KMeans

import libpysal
from esda.moran import Moran
from spreg import OLS, ML_Lag, ML_Error

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
from pipeline import config

OUT_FIG = PROJECT_ROOT / "outputs" / "figures" / "spatial_models"
OUT_FIG.mkdir(parents=True, exist_ok=True)
DOCS_DIR = PROJECT_ROOT / "docs"
DOCS_DIR.mkdir(exist_ok=True)

MASTER_V3 = config.METADATA_DIR / "master_table_v3.csv"
MASTER_V2_ELEV = config.METADATA_DIR / "master_table_v2_with_elevation.csv"
NEIGH_PATH = config.NEIGHBORHOODS_PATH


def section(n, title):
    print("\n" + "=" * 72)
    print(f"PART {n}: {title}")
    print("=" * 72)


# ============================================================
# 0. Load data
# ============================================================
def load_data():
    print("=" * 72)
    print("ADVANCED STATISTICAL MODELING — LST DRIVERS")
    print("=" * 72)

    df = pd.read_csv(MASTER_V3)
    print(f"Loaded v3: {df.shape}")

    if "elevation_m" not in df.columns:
        elev = pd.read_csv(MASTER_V2_ELEV)[["code", "elevation_m"]]
        df = df.merge(elev, on="code", how="left")
        print(f"Added elevation_m: {df.shape}")

    neigh = gpd.read_file(NEIGH_PATH)[["code", "geometry"]]
    gdf = neigh.merge(df, on="code", how="inner")
    print(f"Merged with geometry: {gdf.shape}")

    if str(gdf.crs) != "EPSG:32639":
        gdf = gdf.to_crs("EPSG:32639")

    gdf["lon"] = gdf.geometry.centroid.x.values
    gdf["lat"] = gdf.geometry.centroid.y.values

    needed = ["lst_mean", "ndvi_mean", "builtup_pct", "green_space_pct",
              "pop_density_per_km2", "elevation_m", "lon", "lat"]
    gdf = gdf.dropna(subset=needed).reset_index(drop=True)
    print(f"Final: {len(gdf)} neighborhoods")
    return gdf


# ============================================================
# 1. Spatial weights
# ============================================================
def build_weights(gdf):
    section(1, "Spatial weights (Queen contiguity)")
    W = libpysal.weights.Queen.from_dataframe(gdf, use_index=False, silence_warnings=True)
    W.transform = "r"
    print(f"n = {W.n}")
    print(f"Mean neighbors: {W.mean_neighbors:.2f}")
    print(f"Islands: {len(W.islands)}")
    return W


# ============================================================
# 2. OLS + Moran's I on residuals
# ============================================================
def fit_ols_with_moran(gdf, W):
    section(2, "OLS regression + Moran's I on residuals")

    y_col = "lst_mean"
    x_cols = ["ndvi_mean", "builtup_pct", "green_space_pct",
              "pop_density_per_km2", "elevation_m"]

    y = gdf[[y_col]].values
    X = gdf[x_cols].values

    m = OLS(y, X, w=W, spat_diag=True, moran=True,
            name_y=y_col, name_x=x_cols, name_w="Queen")

    print(f"\nOLS R2 = {m.r2:.4f}")
    print(f"Adj R2 = {m.ar2:.4f}")
    print(f"AIC = {m.aic:.2f}")
    print(f"Log-likelihood = {m.logll:.2f}")

    resid = m.u.flatten()
    mi = Moran(resid, W, permutations=999)
    print(f"\nMoran I on residuals:")
    print(f"  I  = {mi.I:.4f}")
    print(f"  EI = {mi.EI:.4f}")
    print(f"  z  = {mi.z_sim:.3f}")
    print(f"  p  = {mi.p_sim:.4f}")
    if mi.p_sim < 0.05:
        print(f"  >>> SPATIAL DEPENDENCE in residuals")
    else:
        print(f"  >>> No significant spatial dependence")

    try:
        print(f"\nLM-Lag:        {m.lm_lag[0]:.3f}, p={m.lm_lag[1]:.4f}")
        print(f"LM-Error:      {m.lm_error[0]:.3f}, p={m.lm_error[1]:.4f}")
        print(f"Robust LM-Lag: {m.rlm_lag[0]:.3f}, p={m.rlm_lag[1]:.4f}")
        print(f"Robust LM-Err: {m.rlm_error[0]:.3f}, p={m.rlm_error[1]:.4f}")
    except Exception as e:
        print(f"[WARN] LM tests: {e}")

    return m, y, X, x_cols, mi


# ============================================================
# 3. SAR (Spatial Lag)
# ============================================================
def fit_sar(gdf, W, y, X, x_cols):
    section(3, "Spatial Lag Model (SAR / ML_Lag)")
    m = ML_Lag(y, X, w=W, name_y="lst_mean", name_x=x_cols, name_w="Queen")
    print(f"Pseudo R2 = {m.pr2:.4f}")
    print(f"AIC = {m.aic:.2f}")
    print(f"Log-likelihood = {m.logll:.2f}")
    print(f"Rho = {m.rho:.4f}")
    # LR test (rho) computed in model_comparison()

    print("\nCoefficients:")
    print(f"{'Variable':25s} {'Coef':>12s} {'StdErr':>12s} {'z':>8s} {'p':>12s}")
    for i, name in enumerate(["Intercept"] + x_cols):
        print(f"{name:25s} {m.betas[i,0]:>12.4f} {m.std_err[i]:>12.4f} "
              f"{m.z_stat[i][0]:>8.3f} {m.z_stat[i][1]:>12.4e}")
    return m


# ============================================================
# 4. SEM (Spatial Error)
# ============================================================
def fit_sem(gdf, W, y, X, x_cols):
    section(4, "Spatial Error Model (SEM / ML_Error)")
    m = ML_Error(y, X, w=W, name_y="lst_mean", name_x=x_cols, name_w="Queen")
    print(f"Pseudo R2 = {m.pr2:.4f}")
    print(f"AIC = {m.aic:.2f}")
    print(f"Log-likelihood = {m.logll:.2f}")
    print(f"Lambda = {m.lam:.4f}")
    # LR test (lambda) computed in model_comparison()

    print("\nCoefficients:")
    print(f"{'Variable':25s} {'Coef':>12s} {'StdErr':>12s} {'z':>8s} {'p':>12s}")
    for i, name in enumerate(["Intercept"] + x_cols):
        print(f"{name:25s} {m.betas[i,0]:>12.4f} {m.std_err[i]:>12.4f} "
              f"{m.z_stat[i][0]:>8.3f} {m.z_stat[i][1]:>12.4e}")
    return m


# ============================================================
# 5. Model comparison
# ============================================================
def model_comparison(m_ols, m_sar, m_sem):
    section(5, "Model comparison")

    from scipy.stats import chi2

    lr_sar = 2 * (m_sar.logll - m_ols.logll)
    lr_sar_p = float(chi2.sf(lr_sar, df=1))

    lr_sem = 2 * (m_sem.logll - m_ols.logll)
    lr_sem_p = float(chi2.sf(lr_sem, df=1))

    print(f"\nLR test SAR vs OLS: {lr_sar:.3f}, p={lr_sar_p:.4e}")
    print(f"LR test SEM vs OLS: {lr_sem:.3f}, p={lr_sem_p:.4e}")

    rows = [
        {"model": "OLS",
         "log_likelihood": round(m_ols.logll, 2),
         "AIC": round(m_ols.aic, 2),
         "R2_or_pseudo_R2": round(m_ols.r2, 4),
         "spatial_param": None,
         "LR_vs_OLS": None,
         "LR_p": None},
        {"model": "SAR (ML_Lag)",
         "log_likelihood": round(m_sar.logll, 2),
         "AIC": round(m_sar.aic, 2),
         "R2_or_pseudo_R2": round(m_sar.pr2, 4),
         "spatial_param": round(m_sar.rho, 4),
         "LR_vs_OLS": round(lr_sar, 3),
         "LR_p": f"{lr_sar_p:.4e}"},
        {"model": "SEM (ML_Error)",
         "log_likelihood": round(m_sem.logll, 2),
         "AIC": round(m_sem.aic, 2),
         "R2_or_pseudo_R2": round(m_sem.pr2, 4),
         "spatial_param": round(m_sem.lam, 4),
         "LR_vs_OLS": round(lr_sem, 3),
         "LR_p": f"{lr_sem_p:.4e}"},
    ]

    comparison = pd.DataFrame(rows)
    print(comparison.to_string(index=False))
    comparison.to_csv(config.METADATA_DIR / "statistical_models_comparison.csv", index=False)
    print(f"\n[OK] Saved: statistical_models_comparison.csv")

    best = comparison.loc[comparison["AIC"].idxmin(), "model"]
    print(f"\nBest model (lowest AIC): {best}")
    return comparison, best


# ============================================================
# 6. SAR impacts (direct / indirect)
# ============================================================
def sar_impacts(m_sar, W, x_cols):
    section(6, "Direct and indirect effects (SAR)")

    rho = m_sar.rho
    betas = m_sar.betas.flatten()
    coefs = betas[1:]

    W_full_result = W.full()
    if isinstance(W_full_result, tuple):
        W_full = W_full_result[0]
    else:
        W_full = W_full_result
    n = W_full.shape[0]
    M = np.linalg.inv(np.eye(n) - rho * W_full)

    diag_mean = np.diag(M).mean()
    off_sum = (M.sum() - np.trace(M)) / n

    rows = []
    for i, name in enumerate(x_cols):
        direct = diag_mean * coefs[i]
        indirect = off_sum * coefs[i]
        total = direct + indirect
        total_check = coefs[i] / (1 - rho) if (1 - rho) > 0 else None

        rows.append({
            "variable": name,
            "beta": round(coefs[i], 6),
            "direct_effect": round(direct, 6),
            "indirect_effect": round(indirect, 6),
            "total_effect": round(total, 6),
            "total_check": round(total_check, 6) if total_check else None,
        })

    df = pd.DataFrame(rows)
    print(df.to_string(index=False))
    df.to_csv(config.METADATA_DIR / "sar_direct_indirect_effects.csv", index=False)
    print(f"\n[OK] Saved: sar_direct_indirect_effects.csv")
    return df


# ============================================================
# 7. Spatial cross-validation
# ============================================================
def spatial_cv(gdf, x_cols):
    section(7, "Spatial cross-validation")

    X = gdf[x_cols].values
    y = gdf["lst_mean"].values
    coords = gdf[["lon", "lat"]].values

    # (A) Random 5-fold
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    rmse_r, mae_r = [], []
    for tr, te in kf.split(X):
        lr = LinearRegression().fit(X[tr], y[tr])
        p = lr.predict(X[te])
        rmse_r.append(np.sqrt(mean_squared_error(y[te], p)))
        mae_r.append(mean_absolute_error(y[te], p))

    # (B) Spatial blocked (kmeans)
    km = KMeans(n_clusters=5, random_state=42, n_init=10).fit(coords)
    folds = km.labels_
    rmse_s, mae_s = [], []
    for f in range(5):
        te = folds == f
        tr = ~te
        if te.sum() < 5:
            continue
        lr = LinearRegression().fit(X[tr], y[tr])
        p = lr.predict(X[te])
        rmse_s.append(np.sqrt(mean_squared_error(y[te], p)))
        mae_s.append(mean_absolute_error(y[te], p))

    # (C) Leave-district-out
    rmse_d, mae_d = [], []
    for d in sorted(gdf["reg_no"].dropna().unique()):
        te = (gdf["reg_no"] == d).values
        tr = ~te
        if te.sum() < 5:
            continue
        lr = LinearRegression().fit(X[tr], y[tr])
        p = lr.predict(X[te])
        rmse_d.append(np.sqrt(mean_squared_error(y[te], p)))
        mae_d.append(mean_absolute_error(y[te], p))

    results = pd.DataFrame([
        {"cv_scheme": "Random 5-fold", "n_folds": len(rmse_r),
         "rmse_mean": round(np.mean(rmse_r), 4), "rmse_std": round(np.std(rmse_r), 4),
         "mae_mean": round(np.mean(mae_r), 4), "mae_std": round(np.std(mae_r), 4)},
        {"cv_scheme": "Spatial kmeans blocks", "n_folds": len(rmse_s),
         "rmse_mean": round(np.mean(rmse_s), 4), "rmse_std": round(np.std(rmse_s), 4),
         "mae_mean": round(np.mean(mae_s), 4), "mae_std": round(np.std(mae_s), 4)},
        {"cv_scheme": "Leave-district-out", "n_folds": len(rmse_d),
         "rmse_mean": round(np.mean(rmse_d), 4), "rmse_std": round(np.std(rmse_d), 4),
         "mae_mean": round(np.mean(mae_d), 4), "mae_std": round(np.std(mae_d), 4)},
    ])

    print(results.to_string(index=False))
    results.to_csv(config.METADATA_DIR / "spatial_cv_results.csv", index=False)
    print(f"\n[OK] Saved: spatial_cv_results.csv")
    return results


# ============================================================
# 8. Full coefficient table
# ============================================================
def save_full_results(m_ols, m_sar, m_sem, x_cols):
    section(8, "Full coefficient table")
    rows = []
    for m, name in [(m_ols, "OLS"), (m_sar, "SAR"), (m_sem, "SEM")]:
        betas = m.betas.flatten()
        for i, var in enumerate(["Intercept"] + x_cols):
            try:
                se = m.std_err[i]
                z = m.z_stat[i][0]
                p = m.z_stat[i][1]
            except (AttributeError, IndexError):
                se, z, p = None, None, None

            rows.append({
                "model": name,
                "variable": var,
                "coef": round(betas[i], 6),
                "std_err": round(float(se), 6) if se is not None else None,
                "z_stat": round(float(z), 4) if z is not None else None,
                "p_value": f"{float(p):.4e}" if p is not None else None,
            })

    df = pd.DataFrame(rows)
    df.to_csv(config.METADATA_DIR / "spatial_regression_results.csv", index=False)
    print(f"[OK] Saved: spatial_regression_results.csv ({len(df)} rows)")
    return df


# ============================================================
# 9. Plots
# ============================================================
def make_plots(gdf, m_ols, m_sar, m_sem, W, mi, x_cols, impacts):
    section(9, "Plots")
    sns.set_theme(style="whitegrid", context="notebook")

    resid = m_ols.u.flatten()
    fitted = m_ols.predy.flatten()

    # 4-panel diagnostics
    W_sparse = W.sparse
    lag_resid = W_sparse.dot(resid)

    fig, axes = plt.subplots(2, 2, figsize=(15, 12))

    ax = axes[0, 0]
    ax.scatter(resid, lag_resid, alpha=0.5, s=20, color="navy")
    slope = (resid * lag_resid).sum() / (resid * resid).sum()
    xr = np.linspace(resid.min(), resid.max(), 100)
    ax.plot(xr, slope * xr, color="red", linewidth=2,
            label=f"slope = {mi.I:.3f}")
    ax.axhline(0, color="gray", linestyle="--", linewidth=0.5)
    ax.axvline(0, color="gray", linestyle="--", linewidth=0.5)
    ax.set_xlabel("OLS Residuals")
    ax.set_ylabel("W x residuals")
    ax.set_title(f"Moran Scatter (I={mi.I:.3f}, p={mi.p_sim:.4f})")
    ax.legend()

    ax = axes[0, 1]
    ax.scatter(fitted, resid, alpha=0.5, s=15, color="navy")
    ax.axhline(0, color="red", linestyle="--")
    ax.set_xlabel("Fitted LST (C)")
    ax.set_ylabel("Residuals")
    ax.set_title("Residuals vs Fitted")

    ax = axes[1, 0]
    sp.probplot(resid, dist="norm", plot=ax)
    ax.get_lines()[0].set_markerfacecolor("navy")
    ax.get_lines()[0].set_markeredgecolor("navy")
    ax.get_lines()[0].set_alpha(0.5)
    ax.get_lines()[1].set_color("red")
    ax.set_title("Normal Q-Q")

    ax = axes[1, 1]
    ax.hist(resid, bins=40, color="navy", alpha=0.7, edgecolor="white", density=True)
    try:
        kde = sp.gaussian_kde(resid)
        xk = np.linspace(resid.min(), resid.max(), 200)
        ax.plot(xk, kde(xk), color="red", linewidth=2)
    except Exception:
        pass
    ax.axvline(0, color="gray", linestyle="--")
    ax.set_xlabel("Residuals (C)")
    ax.set_ylabel("Density")
    ax.set_title(f"Residual Distribution (Std={resid.std():.3f})")

    plt.suptitle("Residual Diagnostics — OLS model", fontweight="bold", y=1.00)
    plt.tight_layout()
    plt.savefig(OUT_FIG / "residual_diagnostics.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] residual_diagnostics.png")

    # Residual map
    gdf_map = gdf.copy()
    gdf_map["residual"] = resid
    fig, ax = plt.subplots(figsize=(12, 10))
    gdf_map.plot(column="residual", cmap="RdBu_r", legend=True, ax=ax,
                 edgecolor="black", linewidth=0.3,
                 legend_kwds={"label": "OLS Residual (C)", "shrink": 0.6},
                 vmin=-np.abs(resid).max(), vmax=np.abs(resid).max())
    ax.set_title("OLS Residuals by Neighborhood", fontweight="bold")
    ax.set_xlabel("Easting (m)")
    ax.set_ylabel("Northing (m)")
    plt.tight_layout()
    plt.savefig(OUT_FIG / "residuals_map.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] residuals_map.png")

    # Coefficient comparison
    fig, ax = plt.subplots(figsize=(12, 6))
    data = []
    for m, name in [(m_ols, "OLS"), (m_sar, "SAR"), (m_sem, "SEM")]:
        betas = m.betas.flatten()[1:]
        for i, var in enumerate(x_cols):
            data.append({"model": name, "variable": var, "coef": betas[i]})
    cdf = pd.DataFrame(data)
    pivot = cdf.pivot(index="variable", columns="model", values="coef")
    pivot.plot(kind="bar", ax=ax, edgecolor="black", width=0.8)
    ax.set_ylabel("Coefficient (effect on LST)")
    ax.set_title("Coefficient comparison — OLS vs SAR vs SEM", fontweight="bold")
    ax.axhline(0, color="gray", linestyle="--")
    ax.legend(title="Model")
    ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(OUT_FIG / "coefficient_comparison.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] coefficient_comparison.png")

    # SAR effects
    if not impacts.empty:
        fig, ax = plt.subplots(figsize=(12, 6))
        ip = impacts.set_index("variable")[["direct_effect", "indirect_effect", "total_effect"]]
        ip.plot(kind="bar", ax=ax, edgecolor="black", width=0.8)
        ax.set_ylabel("Effect on LST (C per unit)")
        ax.set_title("SAR — Direct, Indirect, Total effects", fontweight="bold")
        ax.axhline(0, color="gray", linestyle="--")
        ax.legend(title="Effect")
        ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha="right")
        plt.tight_layout()
        plt.savefig(OUT_FIG / "sar_effects.png", dpi=300, bbox_inches="tight")
        plt.close()
        print("[OK] sar_effects.png")


# ============================================================
# 10. Report
# ============================================================
def write_report(comparison, best_model, mi_ols, m_ols, m_sar, m_sem,
                 cv_results, impacts):
    section(10, "Report")

    def md(df):
        try:
            return df.to_markdown(index=False)
        except ImportError:
            return df.to_string(index=False)

    lines = []
    lines.append("# Advanced Statistical Modeling — LST Drivers in Tehran")
    lines.append("")
    lines.append("**Project:** GeoAI Tehran — Environmental Inequality")
    lines.append("**Author:** Hossein Beigi")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Summary")
    lines.append("")
    lines.append(f"- n = 375 neighborhoods, 5 predictors (NDVI, Built-up, Green %, Pop Density, Elevation)")
    lines.append(f"- OLS R² = {m_ols.r2:.3f}")
    lines.append(f"- SAR (ML_Lag) pseudo-R² = {m_sar.pr2:.3f}, ρ = {m_sar.rho:.3f}")
    lines.append(f"- SEM (ML_Error) pseudo-R² = {m_sem.pr2:.3f}, λ = {m_sem.lam:.3f}")
    lines.append(f"- Moran's I on OLS residuals: I = {mi_ols.I:.3f}, p = {mi_ols.p_sim:.4f}")
    lines.append(f"- **Best model (AIC): {best_model}**")
    lines.append("")
    lines.append("## 2. Spatial Autocorrelation in OLS Residuals")
    lines.append("")
    if mi_ols.p_sim < 0.05:
        lines.append(f"Significant spatial dependence in OLS residuals:")
        lines.append(f"- Moran's I = **{mi_ols.I:.3f}**, p = **{mi_ols.p_sim:.4f}**")
        lines.append("- Violates OLS independence assumption → spatial models required.")
    else:
        lines.append(f"Moran's I = {mi_ols.I:.3f}, p = {mi_ols.p_sim:.4f} — no significant spatial dependence.")
    lines.append("")
    lines.append("## 3. Model Comparison")
    lines.append("")
    lines.append(md(comparison))
    lines.append("")
    lines.append(f"**Best model:** {best_model}")
    lines.append("")
    lines.append("## 4. Environmental Variable Effects (SAR)")
    lines.append("")
    lines.append("Direct and indirect effects (with spatial multiplier):")
    lines.append("")
    lines.append(md(impacts))
    lines.append("")
    lines.append("## 5. Spatial Cross-Validation")
    lines.append("")
    lines.append(md(cv_results))
    lines.append("")
    lines.append("**Interpretation:** If spatial CV RMSE > random CV RMSE, then spatial dependence inflates naive CV performance.")
    lines.append("")
    lines.append("## 6. Interpretation")
    lines.append("")
    lines.append("**Strongest associations with LST:**")
    lines.append("- Built-up (%) — strong negative (inverted UHI)")
    lines.append("- Elevation — strong negative")
    lines.append("- Pop Density — negative")
    lines.append("- NDVI — depends on elevation control")
    lines.append("")
    lines.append("**Does spatial dependence change conclusions?**")
    lines.append("- Compare OLS vs SAR vs SEM coefficients (see coefficient_comparison.png)")
    lines.append("- If ρ/λ significant, spatial models preferred")
    lines.append("")
    lines.append("**Best model:** " + best_model)
    lines.append("")
    lines.append("## 7. Limitations")
    lines.append("")
    lines.append("- Cross-sectional: no causal inference")
    lines.append("- Temporal mismatch: LST (Apr 2025) vs NDVI (Aug 2026)")
    lines.append("- MAUP + ecological fallacy at neighborhood scale")
    lines.append("- Built-up measures surface, not height/material")
    lines.append("- SAR direct/indirect are averages, not unit-specific")
    lines.append("- Spatial CV folds may reduce training set per fold")
    lines.append("")
    lines.append("## 8. Files")
    lines.append("")
    for f in [
        "metadata/statistical_models_comparison.csv",
        "metadata/spatial_regression_results.csv",
        "metadata/sar_direct_indirect_effects.csv",
        "metadata/spatial_cv_results.csv",
        "outputs/figures/spatial_models/residual_diagnostics.png",
        "outputs/figures/spatial_models/coefficient_comparison.png",
        "outputs/figures/spatial_models/sar_effects.png",
        "outputs/figures/spatial_models/residuals_map.png",
    ]:
        lines.append(f"- `{f}`")

    report = "\n".join(lines)
    out = DOCS_DIR / "spatial_models_report.md"
    out.write_text(report, encoding="utf-8")
    print(f"[OK] Saved: {out}")


# ============================================================
# MAIN
# ============================================================
def main():
    gdf = load_data()
    W = build_weights(gdf)
    m_ols, y, X, x_cols, mi = fit_ols_with_moran(gdf, W)
    m_sar = fit_sar(gdf, W, y, X, x_cols)
    m_sem = fit_sem(gdf, W, y, X, x_cols)
    comparison, best = model_comparison(m_ols, m_sar, m_sem)
    impacts = sar_impacts(m_sar, W, x_cols)
    cv = spatial_cv(gdf, x_cols)
    save_full_results(m_ols, m_sar, m_sem, x_cols)
    make_plots(gdf, m_ols, m_sar, m_sem, W, mi, x_cols, impacts)
    write_report(comparison, best, mi, m_ols, m_sar, m_sem, cv, impacts)

    print("\n" + "=" * 72)
    print("DONE")
    print("=" * 72)


if __name__ == "__main__":
    main()
