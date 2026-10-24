"""
Statistical helpers for GeoAI Tehran analyses.

Provides:
- Pearson & Spearman correlation with p-values
- OLS regression (slope, intercept, R², p-value)
- Scatter plot with trendline
"""
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Optional

from scipy import stats as sp_stats
import matplotlib.pyplot as plt
import matplotlib as mpl

# Global matplotlib settings for publication-quality output
mpl.rcParams.update({
    "figure.dpi": 100,
    "savefig.dpi": 300,
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "legend.fontsize": 9,
})


def correlation_analysis(
    x: np.ndarray,
    y: np.ndarray,
    x_name: str = "x",
    y_name: str = "y",
) -> dict:
    """
    Compute Pearson and Spearman correlations.

    Returns dict with coefficients, p-values, n.
    """
    mask = ~(np.isnan(x) | np.isnan(y))
    x_clean = x[mask]
    y_clean = y[mask]
    n = len(x_clean)

    pearson_r, pearson_p = sp_stats.pearsonr(x_clean, y_clean)
    spearman_r, spearman_p = sp_stats.spearmanr(x_clean, y_clean)

    # 95% CI for Pearson (Fisher z)
    if n > 3:
        z = np.arctanh(pearson_r)
        se = 1.0 / np.sqrt(n - 3)
        z_crit = 1.96  # 95%
        ci_low = np.tanh(z - z_crit * se)
        ci_high = np.tanh(z + z_crit * se)
    else:
        ci_low = ci_high = np.nan

    return {
        "x": x_name,
        "y": y_name,
        "n": int(n),
        "pearson_r": round(float(pearson_r), 4),
        "pearson_p": float(pearson_p),
        "pearson_ci_low": round(float(ci_low), 4),
        "pearson_ci_high": round(float(ci_high), 4),
        "spearman_rho": round(float(spearman_r), 4),
        "spearman_p": float(spearman_p),
        "r_squared": round(float(pearson_r**2), 4),
        "interpretation": _interpret_r(pearson_r, pearson_p),
    }


def _interpret_r(r: float, p: float) -> str:
    if p >= 0.05:
        return "not significant (p ≥ 0.05)"
    ar = abs(r)
    direction = "positive" if r > 0 else "negative"
    if ar < 0.1:
        strength = "negligible"
    elif ar < 0.3:
        strength = "weak"
    elif ar < 0.5:
        strength = "moderate"
    elif ar < 0.7:
        strength = "strong"
    else:
        strength = "very strong"
    return f"{strength} {direction}"


def ols_regression(x: np.ndarray, y: np.ndarray) -> dict:
    """Simple OLS linear regression (y ~ a + b*x)."""
    mask = ~(np.isnan(x) | np.isnan(y))
    x_clean = x[mask]
    y_clean = y[mask]

    result = sp_stats.linregress(x_clean, y_clean)
    return {
        "slope": round(float(result.slope), 6),
        "intercept": round(float(result.intercept), 6),
        "r_value": round(float(result.rvalue), 4),
        "r_squared": round(float(result.rvalue**2), 4),
        "p_value": float(result.pvalue),
        "std_err": round(float(result.stderr), 6),
        "n": int(len(x_clean)),
    }


def scatter_with_trend(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    x_label: str,
    y_label: str,
    title: str,
    output_path: Path,
    color_col: Optional[str] = None,
    color_label: Optional[str] = None,
    highlight_col: Optional[str] = None,
    highlight_label: Optional[str] = None,
    figsize: tuple = (8, 6),
) -> dict:
    """
    Create a scatter plot with a fitted trendline.

    Returns correlation + regression results.
    """
    data = df[[x_col, y_col]].dropna()
    x = data[x_col].values
    y = data[y_col].values

    corr = correlation_analysis(x, y, x_col, y_col)
    reg = ols_regression(x, y)

    fig, ax = plt.subplots(figsize=figsize)

    # Main scatter
    ax.scatter(x, y, s=15, alpha=0.55, edgecolors="none",
               color="#2c7bb6", label=f"n = {corr['n']}")

    # Optional highlight
    if highlight_col and highlight_col in df.columns:
        hi_mask = df[highlight_col] == True
        if hi_mask.any():
            hi_data = df.loc[hi_mask, [x_col, y_col]].dropna()
            ax.scatter(hi_data[x_col], hi_data[y_col],
                       s=40, alpha=0.9, edgecolors="black", linewidths=0.5,
                       color="#d7191c", label=highlight_label or highlight_col,
                       zorder=3)

    # Trendline
    x_line = np.linspace(x.min(), x.max(), 200)
    y_line = reg["intercept"] + reg["slope"] * x_line
    ax.plot(x_line, y_line, color="#d7191c", linewidth=2,
            label=f"y = {reg['slope']:.4f}x + {reg['intercept']:.2f}")

    # Annotations
    text = (
        f"Pearson r = {corr['pearson_r']:.3f}  (p = {corr['pearson_p']:.2e})\n"
        f"Spearman ρ = {corr['spearman_rho']:.3f}  (p = {corr['spearman_p']:.2e})\n"
        f"R² = {corr['r_squared']:.3f}\n"
        f"{corr['interpretation']}"
    )
    ax.text(0.03, 0.97, text, transform=ax.transAxes,
            va="top", ha="left", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.5",
                     facecolor="white", edgecolor="gray", alpha=0.9))

    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.set_title(title, fontweight="bold")
    ax.grid(True, alpha=0.3, linestyle="--")
    ax.legend(loc="lower right", framealpha=0.9)

    plt.tight_layout()
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[OK] Saved: {output_path}")

    return {"correlation": corr, "regression": reg}