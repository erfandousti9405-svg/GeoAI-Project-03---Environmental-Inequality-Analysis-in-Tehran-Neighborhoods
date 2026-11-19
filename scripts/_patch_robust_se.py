from pathlib import Path

PATH = Path(r"E:\Hossein\WGS\WGS03\scripts\statistical_analysis.py")
content = PATH.read_text(encoding="utf-8")

# ---- 1. Add robust_standard_errors function before "def write_summary" ----
new_function = '''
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
        print("\\n[OK] No significance changes between classical and HC3")
    else:
        print(f"\\n[WARN] {n_changed} variables changed significance with HC3")

    comparison.to_csv(config.METADATA_DIR / "regression_robust_se.csv", index=False)
    print("[OK] Saved: metadata/regression_robust_se.csv")
    return comparison


'''

# Insert before write_summary
marker = "def write_summary("
idx = content.find(marker)
if idx < 0:
    print("[ERROR] write_summary not found")
    exit(1)

# Only add if not already present
if "def robust_standard_errors" in content:
    print("[SKIP] robust_standard_errors already exists")
else:
    content = content[:idx] + new_function + content[idx:]
    print("[OK] Added robust_standard_errors function")

# ---- 2. Add call in main() ----
old_call = "band_df, comp_df = regional_analysis(df, models)"
new_call = (
    "band_df, comp_df = regional_analysis(df, models)\n"
    "    robust_standard_errors(models, df)"
)

if "robust_standard_errors(models, df)" in content:
    print("[SKIP] robust_standard_errors call already exists")
elif old_call in content:
    content = content.replace(old_call, new_call, 1)
    print("[OK] Added robust_standard_errors call in main()")
else:
    print("[ERROR] regional_analysis call not found")
    exit(1)

PATH.write_text(content, encoding="utf-8")
print("[DONE] statistical_analysis.py patched")
