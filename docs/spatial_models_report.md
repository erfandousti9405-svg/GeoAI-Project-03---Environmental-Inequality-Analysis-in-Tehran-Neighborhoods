# Advanced Statistical Modeling — LST Drivers in Tehran

**Project:** GeoAI Tehran — Environmental Inequality
**Author:** Hossein Beigi

---

## 1. Summary

- n = 375 neighborhoods, 5 predictors (NDVI, Built-up, Green %, Pop Density, Elevation)
- OLS R² = 0.752
- SAR (ML_Lag) pseudo-R² = 0.835, ρ = 0.462
- SEM (ML_Error) pseudo-R² = 0.744, λ = 0.735
- Moran's I on OLS residuals: I = 0.397, p = 0.0010
- **Best model (AIC): SEM (ML_Error)**

## 2. Spatial Autocorrelation in OLS Residuals

Significant spatial dependence in OLS residuals:
- Moran's I = **0.397**, p = **0.0010**
- Violates OLS independence assumption → spatial models required.

## 3. Model Comparison

| model          |   log_likelihood |     AIC |   R2_or_pseudo_R2 |   spatial_param |   LR_vs_OLS |         LR_p |
|:---------------|-----------------:|--------:|------------------:|----------------:|------------:|-------------:|
| OLS            |          -585.85 | 1183.7  |            0.752  |        nan      |     nan     | nan          |
| SAR (ML_Lag)   |          -517.15 | 1048.29 |            0.8353 |          0.4617 |     137.403 |   9.8431e-32 |
| SEM (ML_Error) |          -510.28 | 1032.57 |            0.7439 |          0.7348 |     151.128 |   9.8292e-35 |

**Best model:** SEM (ML_Error)

## 4. Environmental Variable Effects (SAR)

Direct and indirect effects (with spatial multiplier):

| variable            |       beta |   direct_effect |   indirect_effect |   total_effect |   total_check |
|:--------------------|-----------:|----------------:|------------------:|---------------:|--------------:|
| ndvi_mean           | -12.2243   |      -12.7994   |         -9.91185  |     -22.7112   |    -22.7112   |
| builtup_pct         |  -0.136488 |       -0.142909 |         -0.110669 |      -0.253577 |     -0.253577 |
| green_space_pct     |  -0.009823 |       -0.010285 |         -0.007965 |      -0.01825  |     -0.01825  |
| pop_density_per_km2 |  -5.7e-05  |       -6e-05    |         -4.6e-05  |      -0.000107 |     -0.000107 |
| elevation_m         |  -0.004233 |       -0.004433 |         -0.003433 |      -0.007865 |     -0.007865 |

## 5. Spatial Cross-Validation

| cv_scheme             |   n_folds |   rmse_mean |   rmse_std |   mae_mean |   mae_std |
|:----------------------|----------:|------------:|-----------:|-----------:|----------:|
| Random 5-fold         |         5 |      1.1788 |     0.1318 |     0.829  |    0.0882 |
| Spatial kmeans blocks |         5 |      1.2563 |     0.4812 |     0.9203 |    0.3015 |
| Leave-district-out    |        22 |      1.1594 |     0.635  |     0.9083 |    0.5201 |

**Interpretation:** If spatial CV RMSE > random CV RMSE, then spatial dependence inflates naive CV performance.

## 6. Interpretation

**Strongest associations with LST:**
- Built-up (%) — strong negative (inverted UHI)
- Elevation — strong negative
- Pop Density — negative
- NDVI — depends on elevation control

**Does spatial dependence change conclusions?**
- Compare OLS vs SAR vs SEM coefficients (see coefficient_comparison.png)
- If ρ/λ significant, spatial models preferred

**Best model:** SEM (ML_Error)

## 7. Limitations

- Cross-sectional: no causal inference
- Temporal mismatch: LST (Apr 2025) vs NDVI (Aug 2026)
- MAUP + ecological fallacy at neighborhood scale
- Built-up measures surface, not height/material
- SAR direct/indirect are averages, not unit-specific
- Spatial CV folds may reduce training set per fold

## 8. Files

- `metadata/statistical_models_comparison.csv`
- `metadata/spatial_regression_results.csv`
- `metadata/sar_direct_indirect_effects.csv`
- `metadata/spatial_cv_results.csv`
- `outputs/figures/spatial_models/residual_diagnostics.png`
- `outputs/figures/spatial_models/coefficient_comparison.png`
- `outputs/figures/spatial_models/sar_effects.png`
- `outputs/figures/spatial_models/residuals_map.png`