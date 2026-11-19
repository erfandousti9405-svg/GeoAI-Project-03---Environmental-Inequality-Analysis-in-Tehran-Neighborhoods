"""
Statistical Analysis — LST drivers in Tehran neighborhoods.

Parts:
1. Descriptive stats + Pearson/Spearman correlation matrix
2. Partial correlations (controlling for elevation, then elevation+location)
3. Multiple OLS regression (baseline, +location controls)
4. Multicollinearity (VIF) + Residual diagnostics
5. Regional differences (elev_band + reg_no)
6. Visualization (heatmaps, scatter, diagnostics, forest plots)

Inputs:  metadata/master_table_v3.csv
Outputs: metadata/*.csv, outputs/figures/statistical_analysis/*.png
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
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.stattools import durbin_watson

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
from pipeline import config

OUT_FIG = PROJECT_ROOT / "outputs" / "figures" / "statistical_analysis"
OUT_FIG.mkdir(parents=True, exist_ok=True)

MASTER_PATH = config.METADATA_DIR / "master_table_v3.csv"
NEIGH_PATH = config.NEIGHBORHOODS_PATH


def section(n, title):
    print("\n" + "=" * 72)
    print(f"PART {n}: {title}")
    print("=" * 72)


# ============================================================
# 0. Load & prepare
# ============================================================
def load_data():
    df = pd.read_csv(MASTER_PATH)
    print(f"Loaded master table: {df.shape}")

    # If elevation_m missing, merge from v2_with_elevation
    if "elevation_m" not in df.columns:
        v2_elev_path = config.METADATA_DIR / "master_table_v2_with_elevation.csv"
        if not v2_elev_path.exists():
            raise FileNotFoundError(f"Need elevation file: {v2_elev_path}")
        elev = pd.read_csv(v2_elev_path)[["code", "elevation_m"]]
        df = df.merge(elev, on="code", how="left")
        print(f"Added elevation_m from v2_with_elevation: {df.shape}")

    # If elev_band missing, compute from elevation_m
    if "elev_band" not in df.columns:
        df["elev_band"] = pd.cut(
            df["elevation_m"],
            bins=[0, 1200, 1400, 1600, 1800, 2500],
            labels=["<1200", "1200-1400", "1400-1600", "1600-1800", ">1800"],
        )
        print("Computed elev_band")

    # Add centroids lat/lon
    neigh = gpd.read_file(NEIGH_PATH)
    neigh_wgs = neigh.to_crs("EPSG:4326")
    centroids = neigh_wgs.geometry.centroid
    neigh_df = pd.DataFrame({
        "code": neigh["code"].values,
        "lon": centroids.x.values,
        "lat": centroids.y.values,
    })
    df = df.merge(neigh_df, on="code", how="left")

    vars_needed = [
        "code", "NAME_MAHAL", "reg_no", "elev_band",
        "lst_mean", "ndvi_mean", "builtup_pct", "green_space_pct",
        "pop_density_per_km2", "elevation_m", "lon", "lat",
    ]
    missing = [v for v in vars_needed if v not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = df[vars_needed].copy()
    df["elev_band"] = df["elev_band"].astype(str)

    n_missing = df.isna().sum().sum()
    print(f"Missing cells (before dropna): {n_missing}")

    numeric_cols = [c for c in vars_needed if c not in ("code", "NAME_MAHAL", "elev_band")]
    df = df.dropna(subset=numeric_cols).reset_index(drop=True)
    print(f"Final analysis dataset: {df.shape}")
    return df


def descriptive_stats(df):
    section(1, "Descriptive statistics")

    vars_ = ["lst_mean", "ndvi_mean", "builtup_pct", "green_space_pct",
             "pop_density_per_km2", "elevation_m"]
    labels = {
        "lst_mean": "LST (°C)",
        "ndvi_mean": "NDVI",
        "builtup_pct": "Built-up (%)",
        "green_space_pct": "Green Space (%)",
        "pop_density_per_km2": "Pop Density (per km²)",
        "elevation_m": "Elevation (m)",
    }

    rows = []
    for v in vars_:
        x = df[v]
        rows.append({
            "Variable": labels[v],
            "n": int(x.count()),
            "Mean": round(x.mean(), 4),
            "Std": round(x.std(), 4),
            "Min": round(x.min(), 4),
            "Q25": round(x.quantile(0.25), 4),
            "Median": round(x.median(), 4),
            "Q75": round(x.quantile(0.75), 4),
            "Max": round(x.max(), 4),
            "Skew": round(x.skew(), 4),
            "Kurtosis": round(x.kurtosis(), 4),
        })
    desc = pd.DataFrame(rows)
    print(desc.to_string(index=False))
    desc.to_csv(config.METADATA_DIR / "statistical_analysis.csv", index=False)
    print(f"\n[OK] Saved: metadata/statistical_analysis.csv")
    return desc, vars_, labels


def correlation_matrices(df, vars_, labels):
    section(2, "Pearson & Spearman correlation matrices")

    n = len(vars_)
    pearson_r = np.zeros((n, n))
    pearson_p = np.zeros((n, n))
    spearman_r = np.zeros((n, n))
    spearman_p = np.zeros((n, n))

    for i in range(n):
        for j in range(n):
            x, y = df[vars_[i]].values, df[vars_[j]].values
            pr, pp = sp.pearsonr(x, y)
            sr, sp_ = sp.spearmanr(x, y)
            pearson_r[i, j] = pr
            pearson_p[i, j] = pp
            spearman_r[i, j] = sr
            spearman_p[i, j] = sp_

    var_labels = [labels[v] for v in vars_]

    pd.DataFrame(pearson_r, index=var_labels, columns=var_labels).round(3).to_csv(
        config.METADATA_DIR / "correlation_pearson.csv"
    )
    pd.DataFrame(pearson_p, index=var_labels, columns=var_labels).to_csv(
        config.METADATA_DIR / "correlation_pearson_pvalues.csv"
    )
    pd.DataFrame(spearman_r, index=var_labels, columns=var_labels).round(3).to_csv(
        config.METADATA_DIR / "correlation_spearman.csv"
    )
    pd.DataFrame(spearman_p, index=var_labels, columns=var_labels).to_csv(
        config.METADATA_DIR / "correlation_spearman_pvalues.csv"
    )
    print("[OK] Saved 4 correlation CSVs")
    print("\nPearson matrix:")
    print(pd.DataFrame(pearson_r, index=var_labels, columns=var_labels).round(3).to_string())

    return pearson_r, pearson_p, spearman_r, spearman_p, var_labels


def partial_correlations(df):
    section(3, "Partial correlations with LST")

    def partial_corr(x, y, controls):
        """Partial correlation of x and y, controlling for a DataFrame of controls."""
        mask = ~(df[x].isna() | df[y].isna() | controls.isna().any(axis=1))
        x_v, y_v = df.loc[mask, x].values, df.loc[mask, y].values
        c_v = controls.loc[mask].values
        c_v = sm.add_constant(c_v)

        rx = sm.OLS(x_v, c_v).fit().resid
        ry = sm.OLS(y_v, c_v).fit().resid
        r, p = sp.pearsonr(rx, ry)
        return r, p, int(mask.sum())

    rows = []
    for var_name, label in [
        ("ndvi_mean", "NDVI"),
        ("builtup_pct", "Built-up (%)"),
        ("green_space_pct", "Green Space (%)"),
        ("pop_density_per_km2", "Pop Density"),
    ]:
        # Control 1: elevation only
        r1, p1, n1 = partial_corr(var_name, "lst_mean", df[["elevation_m"]])
        # Control 2: elevation + lon + lat
        r2, p2, n2 = partial_corr(var_name, "lst_mean", df[["elevation_m", "lon", "lat"]])
        rows.append({
            "Variable": label,
            "n": n1,
            "r_partial_elev": round(r1, 4),
            "p_partial_elev": f"{p1:.3e}",
            "r_partial_elev_loc": round(r2, 4),
            "p_partial_elev_loc": f"{p2:.3e}",
        })

    partial = pd.DataFrame(rows)
    print(partial.to_string(index=False))
    partial.to_csv(config.METADATA_DIR / "partial_correlations.csv", index=False)
    print(f"\n[OK] Saved: metadata/partial_correlations.csv")
    return partial


# ============================================================
# 4. OLS regression models
# ============================================================
def run_ols(data, formula, name):
    model = sm.OLS.from_formula(formula, data=data).fit()
    return model, name


def format_model_results(model, name, data, key_vars):
    """Return DataFrame of coefficient table for one model."""
    rows = []
    for var in model.params.index:
        coef = model.params[var]
        se = model.bse[var]
        t = model.tvalues[var]
        p = model.pvalues[var]
        ci_low, ci_high = model.conf_int().loc[var]

        # Standardized coef (only for continuous vars)
        std_coef = np.nan
        if var in key_vars:
            try:
                sd_x = data[var].std()
                sd_y = data["lst_mean"].std()
                std_coef = round(coef * sd_x / sd_y, 4)
            except Exception:
                pass

        rows.append({
            "model": name,
            "variable": var,
            "coef": round(coef, 6),
            "std_err": round(se, 6),
            "t": round(t, 4),
            "p": f"{p:.4e}",
            "ci_low": round(ci_low, 6),
            "ci_high": round(ci_high, 6),
            "std_coef": std_coef,
        })
    return pd.DataFrame(rows)


def regression_models(df):
    section(4, "Multiple OLS regression")

    # Baseline (drivers only)
    formula_m1 = "lst_mean ~ ndvi_mean + builtup_pct + green_space_pct + pop_density_per_km2"
    # + elevation
    formula_m2 = formula_m1 + " + elevation_m"
    # + elevation + location (lon, lat)
    formula_m3 = formula_m2 + " + lon + lat"
    # + elevation + reg_no (fixed effects)
    formula_m4 = formula_m1 + " + elevation_m + C(reg_no)"

    key_vars = ["ndvi_mean", "builtup_pct", "green_space_pct",
                "pop_density_per_km2", "elevation_m", "lon", "lat"]

    models = {}
    for name, formula in [
        ("M1_drivers_only", formula_m1),
        ("M2_+elevation", formula_m2),
        ("M3_+elev+location", formula_m3),
        ("M4_+elev+regno", formula_m4),
    ]:
        m = sm.OLS.from_formula(formula, data=df).fit()
        models[name] = m
        print(f"\n[{name}]")
        print(f"  R²      = {m.rsquared:.4f}")
        print(f"  Adj R²  = {m.rsquared_adj:.4f}")
        print(f"  AIC     = {m.aic:.2f}")
        print(f"  BIC     = {m.bic:.2f}")
        print(f"  F-stat  = {m.fvalue:.2f}  (p = {m.f_pvalue:.2e})")

    # Combine coefficient tables
    all_coef = pd.concat([
        format_model_results(m, name, df, key_vars)
        for name, m in models.items()
    ], ignore_index=True)
    all_coef.to_csv(config.METADATA_DIR / "regression_results.csv", index=False)
    print(f"\n[OK] Saved: metadata/regression_results.csv")

    # Model fit summary
    fit_rows = []
    for name, m in models.items():
        fit_rows.append({
            "model": name,
            "n": int(m.nobs),
            "R2": round(m.rsquared, 4),
            "Adj_R2": round(m.rsquared_adj, 4),
            "AIC": round(m.aic, 2),
            "BIC": round(m.bic, 2),
            "F_stat": round(m.fvalue, 2),
            "F_pvalue": f"{m.f_pvalue:.2e}",
            "df_model": int(m.df_model),
            "df_resid": int(m.df_resid),
        })
    fit_df = pd.DataFrame(fit_rows)
    print("\nModel comparison:")
    print(fit_df.to_string(index=False))
    fit_df.to_csv(config.METADATA_DIR / "regression_model_comparison.csv", index=False)

    return models, key_vars


# ============================================================
# 5. VIF
# ============================================================
def compute_vif(df, models):
    section(5, "Multicollinearity (VIF)")

    # VIF for model M3 predictors
    predictors = ["ndvi_mean", "builtup_pct", "green_space_pct",
                  "pop_density_per_km2", "elevation_m", "lon", "lat"]

    X = df[predictors].copy()
    X = sm.add_constant(X)

    vif_data = pd.DataFrame()
    vif_data["Variable"] = predictors
    vif_data["VIF"] = [
        variance_inflation_factor(X.values, i + 1)  # skip constant
        for i in range(len(predictors))
    ]
    vif_data["Status"] = vif_data["VIF"].apply(
        lambda v: "OK" if v < 5 else ("WARN" if v < 10 else "SEVERE")
    )

    print(vif_data.round(3).to_string(index=False))
    vif_data.round(3).to_csv(config.METADATA_DIR / "vif_table.csv", index=False)
    print(f"\n[OK] Saved: metadata/vif_table.csv")
    return vif_data


# ============================================================
# 6. Residual diagnostics
# ============================================================
def residual_diagnostics(models, df):
    section(6, "Residual diagnostics (Model M3)")

    m = models["M3_+elev+location"]

    # Residuals, fitted, leverage
    resid = m.resid
    fitted = m.fittedvalues
    influence = m.get_influence()
    leverage = influence.hat_matrix_diag
    cooks = influence.cooks_distance[0]

    # Tests
    # 1. Shapiro-Wilk (normality) — sample limited to 5000 for safety
    sw_sample = resid if len(resid) <= 5000 else np.random.RandomState(42).choice(resid, 5000, replace=False)
    sw_stat, sw_p = sp.shapiro(sw_sample)

    # 2. Breusch-Pagan (homoscedasticity)
    bp_lm, bp_lm_p, bp_f, bp_f_p = het_breuschpagan(resid, m.model.exog)

    # 3. Durbin-Watson (autocorrelation)
    dw = durbin_watson(resid)

    diag = pd.DataFrame([
        {"Test": "Shapiro-Wilk (normality)", "Statistic": round(sw_stat, 4), "p_value": f"{sw_p:.3e}", "Interpretation": "Residuals normally distributed" if sw_p > 0.05 else "Residuals NOT normally distributed"},
        {"Test": "Breusch-Pagan (homoscedasticity)", "Statistic": round(bp_lm, 4), "p_value": f"{bp_lm_p:.3e}", "Interpretation": "Constant variance" if bp_lm_p > 0.05 else "Heteroscedastic (use robust SE)"},
        {"Test": "Durbin-Watson (autocorrelation)", "Statistic": round(dw, 4), "p_value": "—", "Interpretation": "~2.0 = no autocorrelation" if 1.5 < dw < 2.5 else "Possible autocorrelation"},
        {"Test": "Max Cook's Distance", "Statistic": round(cooks.max(), 4), "p_value": "—", "Interpretation": "OK if < 1.0" if cooks.max() < 1.0 else f"{int((cooks>1).sum())} influential points"},
        {"Test": "Max Leverage", "Statistic": round(leverage.max(), 4), "p_value": "—", "Interpretation": "OK if < 3p/n" if leverage.max() < 3*len(m.params)/len(df) else "High-leverage points exist"},
    ])

    print(diag.to_string(index=False))
    diag.to_csv(config.METADATA_DIR / "regression_diagnostics.csv", index=False)
    print(f"\n[OK] Saved: metadata/regression_diagnostics.csv")

    return m, resid, fitted, leverage, cooks


# ============================================================
# 7. Regional differences
# ============================================================
def regional_analysis(df, models):
    section(7, "Regional differences")

    # --- A) By elev_band ---
    print("\n[A] LST by elevation band")
    bands = sorted(df["elev_band"].dropna().unique())
    print(f"Bands: {bands}")

    # ANOVA across bands
    groups = [df.loc[df["elev_band"] == b, "lst_mean"].dropna().values for b in bands]
    groups = [g for g in groups if len(g) >= 3]
    f_stat, f_p = sp.f_oneway(*groups)
    print(f"One-way ANOVA (LST ~ elev_band): F = {f_stat:.2f}, p = {f_p:.2e}")

    # Per-band regression (drop elevation since it's near-constant within band)
    band_results = []
    for b in bands:
        sub = df[df["elev_band"] == b].copy()
        if len(sub) < 20:
            continue
        try:
            m = sm.OLS.from_formula(
                "lst_mean ~ ndvi_mean + builtup_pct + green_space_pct + pop_density_per_km2",
                data=sub
            ).fit()
            row = {"elev_band": b, "n": int(m.nobs), "R2": round(m.rsquared, 4), "Adj_R2": round(m.rsquared_adj, 4)}
            for var in ["ndvi_mean", "builtup_pct", "green_space_pct", "pop_density_per_km2"]:
                if var in m.params.index:
                    row[f"{var}_coef"] = round(m.params[var], 6)
                    row[f"{var}_p"] = f"{m.pvalues[var]:.3e}"
            band_results.append(row)
        except Exception as e:
            print(f"[WARN] band {b}: {e}")

    band_df = pd.DataFrame(band_results)
    print("\nPer-band models:")
    print(band_df.to_string(index=False))
    band_df.to_csv(config.METADATA_DIR / "by_elev_band_models.csv", index=False)

    # --- B) By reg_no ---
    print("\n[B] LST by administrative district (reg_no)")
    reg_groups = [df.loc[df["reg_no"] == r, "lst_mean"].dropna().values
                  for r in sorted(df["reg_no"].dropna().unique())]
    reg_groups = [g for g in reg_groups if len(g) >= 3]
    if len(reg_groups) >= 2:
        f2, p2 = sp.f_oneway(*reg_groups)
        print(f"One-way ANOVA (LST ~ reg_no): F = {f2:.2f}, p = {p2:.2e}")

    # --- C) F-test between nested models ---
    print("\n[C] Nested model comparison (F-test)")

    m_m2 = models["M2_+elevation"]
    m_m3 = models["M3_+elev+location"]
    m_m4 = models["M4_+elev+regno"]

    # M2 vs M3
    from statsmodels.stats.anova import anova_lm
    try:
        comp_m2_m3 = anova_lm(m_m2, m_m3)
        print(f"\nM2 vs M3 (adding lon, lat):")
        print(comp_m2_m3.round(4).to_string())
    except Exception as e:
        print(f"[WARN] {e}")
        comp_m2_m3 = None

    # M2 vs M4
    try:
        comp_m2_m4 = anova_lm(m_m2, m_m4)
        print(f"\nM2 vs M4 (adding reg_no FE):")
        print(comp_m2_m4.round(4).to_string())
    except Exception as e:
        print(f"[WARN] {e}")
        comp_m2_m4 = None

    # Save comparison
    comparison_rows = []
    for name, cmp in [("M2_vs_M3", comp_m2_m3), ("M2_vs_M4", comp_m2_m4)]:
        if cmp is not None and len(cmp) >= 2:
            comparison_rows.append({
                "comparison": name,
                "F": round(cmp.iloc[-1]["F"], 4) if "F" in cmp.columns else "—",
                "p": cmp.iloc[-1]["Pr(>F)"] if "Pr(>F)" in cmp.columns else "—",
                "df_diff": int(cmp.iloc[-1]["df_diff"]) if "df_diff" in cmp.columns else "—",
                "r2_improvement": round(cmp.iloc[-1]["R^2"] if "R^2" in cmp.columns else 0, 4),
            })

    if comparison_rows:
        comp_df = pd.DataFrame(comparison_rows)
        print("\nModel comparison summary:")
        print(comp_df.to_string(index=False))
        comp_df.to_csv(config.METADATA_DIR / "regional_model_comparison.csv", index=False)
    else:
        comp_df = pd.DataFrame()
        print("[WARN] No F-test comparison saved")

    return band_df, comp_df


# ============================================================
# 8. Visualizations
# ============================================================
def make_plots(df, pearson_r, pearson_p, spearman_r, spearman_p,
               var_labels, models, vif_data, m3, resid, fitted, leverage, cooks,
               band_df):
    section(8, "Visualizations")

    sns.set_theme(style="whitegrid", context="notebook")

    # ---- 1. Pearson heatmap ----
    fig, ax = plt.subplots(figsize=(10, 8))
    mask = np.triu(np.ones_like(pearson_r, dtype=bool), k=1)
    sns.heatmap(
        pearson_r, mask=mask, annot=True, fmt=".2f",
        cmap="RdBu_r", vmin=-1, vmax=1, square=True,
        cbar_kws={"shrink": 0.7, "label": "Pearson r"},
        xticklabels=var_labels, yticklabels=var_labels,
        ax=ax,
    )
    ax.set_title("Pearson Correlation Matrix — LST drivers\nTehran neighborhoods (n=375)",
                 fontweight="bold")
    plt.tight_layout()
    plt.savefig(OUT_FIG / "01_correlation_heatmap_pearson.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] 01_correlation_heatmap_pearson.png")

    # ---- 2. Spearman heatmap ----
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(
        spearman_r, mask=mask, annot=True, fmt=".2f",
        cmap="RdBu_r", vmin=-1, vmax=1, square=True,
        cbar_kws={"shrink": 0.7, "label": "Spearman ρ"},
        xticklabels=var_labels, yticklabels=var_labels,
        ax=ax,
    )
    ax.set_title("Spearman Correlation Matrix — LST drivers\nTehran neighborhoods (n=375)",
                 fontweight="bold")
    plt.tight_layout()
    plt.savefig(OUT_FIG / "02_correlation_heatmap_spearman.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] 02_correlation_heatmap_spearman.png")

    # ---- 3. Scatter matrix ----
    plot_cols = ["lst_mean", "ndvi_mean", "builtup_pct", "green_space_pct",
                 "pop_density_per_km2", "elevation_m"]
    g = sns.pairplot(
        df[plot_cols].rename(columns={c: v for c, v in zip(
            plot_cols,
            ["LST", "NDVI", "Built-up", "Green %", "Pop Density", "Elevation"]
        )}),
        corner=True,
        plot_kws={"alpha": 0.4, "s": 15},
        diag_kws={"alpha": 0.6},
    )
    g.figure.suptitle("Scatter matrix — LST drivers", y=1.02, fontweight="bold")
    plt.savefig(OUT_FIG / "03_scatter_matrix.png", dpi=200, bbox_inches="tight")
    plt.close()
    print("[OK] 03_scatter_matrix.png")

    # ---- 4. VIF bar plot ----
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = {"OK": "#2ca02c", "WARN": "#ff7f0e", "SEVERE": "#d62728"}
    bar_colors = [colors[s] for s in vif_data["Status"]]
    ax.barh(vif_data["Variable"], vif_data["VIF"], color=bar_colors, edgecolor="black")
    ax.axvline(5, color="gray", linestyle="--", label="VIF = 5 (warn)")
    ax.axvline(10, color="red", linestyle="--", label="VIF = 10 (severe)")
    ax.set_xlabel("VIF")
    ax.set_title("Variance Inflation Factor — multicollinearity check",
                 fontweight="bold")
    ax.legend()
    plt.tight_layout()
    plt.savefig(OUT_FIG / "04_vif_barplot.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] 04_vif_barplot.png")

    # ---- 5. Coefficient forest plot (M3) ----
    m = models["M3_+elev+location"]
    key_terms = [v for v in m.params.index if v != "Intercept"]
    coefs = m.params[key_terms].values
    cis = m.conf_int().loc[key_terms].values
    pvals = m.pvalues[key_terms].values

    fig, ax = plt.subplots(figsize=(10, 6))
    y_pos = np.arange(len(key_terms))
    ax.errorbar(
        coefs, y_pos,
        xerr=[coefs - cis[:, 0], cis[:, 1] - coefs],
        fmt="o", color="navy", ecolor="gray", capsize=3, markersize=8,
    )
    ax.axvline(0, color="red", linestyle="--", linewidth=1)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{t}  (p={p:.2e})" for t, p in zip(key_terms, pvals)])
    ax.set_xlabel("Coefficient (effect on LST, °C per unit)")
    ax.set_title("Regression Coefficients — Model M3 (with elevation + location)",
                 fontweight="bold")
    ax.invert_yaxis()
    plt.tight_layout()
    plt.savefig(OUT_FIG / "05_regression_forest_plot.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] 05_regression_forest_plot.png")

    # ---- 6. Residual diagnostics 4-panel ----
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # (a) Residuals vs Fitted
    ax = axes[0, 0]
    ax.scatter(fitted, resid, alpha=0.4, s=15, color="navy")
    ax.axhline(0, color="red", linestyle="--")
    ax.set_xlabel("Fitted values")
    ax.set_ylabel("Residuals")
    ax.set_title("Residuals vs Fitted")

    # (b) Normal Q-Q
    ax = axes[0, 1]
    sp.probplot(resid, dist="norm", plot=ax)
    ax.get_lines()[0].set_markerfacecolor("navy")
    ax.get_lines()[0].set_markeredgecolor("navy")
    ax.get_lines()[0].set_alpha(0.5)
    ax.get_lines()[1].set_color("red")
    ax.set_title("Normal Q-Q")

    # (c) Scale-Location
    ax = axes[1, 0]
    std_resid = np.sqrt(np.abs(resid / resid.std()))
    ax.scatter(fitted, std_resid, alpha=0.4, s=15, color="navy")
    ax.set_xlabel("Fitted values")
    ax.set_ylabel("√|Standardized residuals|")
    ax.set_title("Scale-Location")

    # (d) Cook's distance
    ax = axes[1, 1]
    ax.stem(np.arange(len(cooks)), cooks, basefmt=" ")
    ax.set_xlabel("Observation index")
    ax.set_ylabel("Cook's distance")
    ax.set_title("Cook's Distance (influence)")
    threshold = 4 / len(cooks)
    ax.axhline(threshold, color="red", linestyle="--",
               label=f"4/n = {threshold:.4f}")
    ax.legend()

    plt.suptitle("Residual Diagnostics — Model M3", fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(OUT_FIG / "06_residual_diagnostics_4panel.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] 06_residual_diagnostics_4panel.png")

    # ---- 7. Residual histogram ----
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hist(resid, bins=40, color="navy", alpha=0.7, edgecolor="white", density=True)
    # KDE overlay
    try:
        kde = sp.gaussian_kde(resid)
        x_kde = np.linspace(resid.min(), resid.max(), 200)
        ax.plot(x_kde, kde(x_kde), color="red", linewidth=2, label="KDE")
    except Exception:
        pass
    ax.axvline(0, color="gray", linestyle="--")
    ax.set_xlabel("Residuals")
    ax.set_ylabel("Density")
    ax.set_title(f"Residual Distribution — Model M3\nStd = {resid.std():.3f}, n = {len(resid)}",
                 fontweight="bold")
    ax.legend()
    plt.tight_layout()
    plt.savefig(OUT_FIG / "07_residual_histogram.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] 07_residual_histogram.png")

    # ---- 8. LST by elev_band ----
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))

    ax = axes[0]
    sns.boxplot(data=df, x="elev_band", y="lst_mean", ax=ax, palette="viridis")
    ax.set_title("LST by Elevation Band", fontweight="bold")
    ax.set_xlabel("Elevation band")
    ax.set_ylabel("Mean LST (°C)")
    ax.tick_params(axis="x", rotation=30)

    ax = axes[1]
    sns.boxplot(data=df, x="reg_no", y="lst_mean", ax=ax, palette="viridis")
    ax.set_title("LST by Administrative District (reg_no)", fontweight="bold")
    ax.set_xlabel("District")
    ax.set_ylabel("Mean LST (°C)")

    plt.tight_layout()
    plt.savefig(OUT_FIG / "08_regional_lst_boxplots.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("[OK] 08_regional_lst_boxplots.png")

    # ---- 9. Regional coefficients comparison ----
    if not band_df.empty:
        coef_vars = [c for c in band_df.columns if c.endswith("_coef")]
        if coef_vars:
            fig, ax = plt.subplots(figsize=(12, 6))
            band_df_idx = band_df.set_index("elev_band")[coef_vars]
            band_df_idx.plot(kind="bar", ax=ax, edgecolor="black", width=0.75)
            ax.set_ylabel("Coefficient")
            ax.set_xlabel("Elevation band")
            ax.set_title("Regional Coefficient Comparison — per Elevation Band",
                         fontweight="bold")
            ax.axhline(0, color="gray", linestyle="--")
            ax.legend(loc="best", fontsize=9, title="Predictors")
            ax.tick_params(axis="x", rotation=30)
            plt.tight_layout()
            plt.savefig(OUT_FIG / "09_regional_coefficients.png", dpi=300, bbox_inches="tight")
            plt.close()
            print("[OK] 09_regional_coefficients.png")


# ============================================================
# 9. Summary report
# ============================================================

def robust_standard_errors(models, df):
    """Refit M3 with HC3 robust standard errors (heteroscedasticity)."""
    section(10, "Robust Standard Errors (HC3)")

    formula_m3 = (
        "lst_mean ~ ndvi_mean + builtup_pct + green_space_pct + "
        "pop_density_per_km2 + elevation_m + lon + lat"
    )
    m3_classical = models["M3_+elev+location"]
    m3_robust = sm.OLS.from_formula(formula_m3, data=df).fit(cov_type="HC3")

    comparison = pd.DataFrame({
        "variable": m3_classical.params.index,
        "coef": m3_classical.params.values.round(6),
        "se_classical": m3_classical.bse.values.round(6),
        "se_HC3": m3_robust.bse.values.round(6),
        "t_classical": m3_classical.tvalues.values.round(3),
        "t_HC3": m3_robust.tvalues.values.round(3),
        "p_classical": [f"{p:.3e}" for p in m3_classical.pvalues],
        "p_HC3": [f"{p:.3e}" for p in m3_robust.pvalues],
    })
    comparison["sig_change"] = comparison.apply(
        lambda r: "same" if (float(r["p_classical"]) < 0.05) == (float(r["p_HC3"]) < 0.05) else "CHANGED",
        axis=1
    )

    print(comparison.to_string(index=False))

    n_changed = (comparison["sig_change"] == "CHANGED").sum()
    if n_changed == 0:
        print("\n[OK] No significance changes between classical and HC3")
    else:
        print(f"\n[WARN] {n_changed} variables changed significance with HC3")

    comparison.to_csv(config.METADATA_DIR / "regression_robust_se.csv", index=False)
    print("[OK] Saved: metadata/regression_robust_se.csv")
    return comparison


def write_summary(df, desc, partial, models, vif_data, diag, band_df, comp_df):
    section(9, "Summary report")

    lines = []
    lines.append("=" * 72)
    lines.append("STATISTICAL ANALYSIS — LST Drivers in Tehran Neighborhoods")
    lines.append("=" * 72)
    lines.append(f"Data: {MASTER_PATH.name}")
    lines.append(f"n = {len(df)} neighborhoods")
    lines.append("")

    lines.append("-" * 72)
    lines.append("1. CORRELATION SUMMARY")
    lines.append("-" * 72)
    pearson = pd.read_csv(config.METADATA_DIR / "correlation_pearson.csv", index_col=0)
    lines.append("Pearson correlation with LST:")
    lst_row = pearson.loc["LST (°C)"]
    for var, val in lst_row.items():
        if var != "LST (°C)":
            lines.append(f"  {var:25s}: r = {val:+.3f}")
    lines.append("")

    lines.append("-" * 72)
    lines.append("2. PARTIAL CORRELATIONS WITH LST")
    lines.append("-" * 72)
    for _, row in partial.iterrows():
        lines.append(f"  {row['Variable']:20s}: "
                     f"r(elev) = {row['r_partial_elev']:+.3f}  |  "
                     f"r(elev+loc) = {row['r_partial_elev_loc']:+.3f}")
    lines.append("")

    lines.append("-" * 72)
    lines.append("3. REGRESSION MODELS")
    lines.append("-" * 72)
    for name, m in models.items():
        lines.append(f"  {name:25s}: R² = {m.rsquared:.3f}, Adj R² = {m.rsquared_adj:.3f}, AIC = {m.aic:.1f}")
    lines.append("")

    lines.append("-" * 72)
    lines.append("4. MULTICOLLINEARITY (VIF)")
    lines.append("-" * 72)
    for _, row in vif_data.iterrows():
        lines.append(f"  {row['Variable']:25s}: VIF = {row['VIF']:.2f}  [{row['Status']}]")
    lines.append("")

    lines.append("-" * 72)
    lines.append("5. RESIDUAL DIAGNOSTICS")
    lines.append("-" * 72)
    for _, row in diag.iterrows():
        lines.append(f"  {row['Test']:35s}: {row['Interpretation']}")
    lines.append("")

    lines.append("-" * 72)
    lines.append("6. REGIONAL DIFFERENCES")
    lines.append("-" * 72)
    if not band_df.empty:
        lines.append("Per-band model fits:")
        for _, row in band_df.iterrows():
            lines.append(f"  {row['elev_band']:10s} (n={row['n']}): R² = {row['R2']:.3f}")
    lines.append("")

    lines.append("-" * 72)
    lines.append("7. LIMITATIONS")
    lines.append("-" * 72)
    lines.append("  - Cross-sectional: no causal inference")
    lines.append("  - Neighborhood-level: MAUP, ecological fallacy")
    lines.append("  - Temporal mismatch: LST (Apr 2025) vs NDVI (Aug 2026)")
    lines.append("  - Built-up measures surface, not height/material")
    lines.append("")

    report = "\n".join(lines)
    out = config.METADATA_DIR / "statistical_analysis_report.txt"
    out.write_text(report, encoding="utf-8")
    print(report)
    print(f"\n[OK] Saved: {out}")


# ============================================================
# MAIN
# ============================================================
def main():
    print("=" * 72)
    print("STATISTICAL ANALYSIS — LST DRIVERS")
    print("=" * 72)

    df = load_data()
    desc, vars_, labels = descriptive_stats(df)
    pearson_r, pearson_p, spearman_r, spearman_p, var_labels = correlation_matrices(df, vars_, labels)
    partial = partial_correlations(df)
    models, key_vars = regression_models(df)
    vif_data = compute_vif(df, models)
    m3, resid, fitted, leverage, cooks = residual_diagnostics(models, df)
    band_df, comp_df = regional_analysis(df, models)
    robust_standard_errors(models, df)
    make_plots(df, pearson_r, pearson_p, spearman_r, spearman_p,
               var_labels, models, vif_data, m3, resid, fitted, leverage, cooks, band_df)
    write_summary(df, desc, partial, models, vif_data,
                  pd.read_csv(config.METADATA_DIR / "regression_diagnostics.csv"),
                  band_df, comp_df)

    print("\n" + "=" * 72)
    print("DONE")
    print("=" * 72)


if __name__ == "__main__":
    main()
