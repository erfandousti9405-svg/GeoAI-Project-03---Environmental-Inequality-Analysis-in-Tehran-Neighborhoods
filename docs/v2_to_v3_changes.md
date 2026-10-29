\# Master Table — v2 to v3 Changelog



\*\*Date:\*\* 1405/08/02  

\*\*Author:\*\* Hossein Beigi  

\*\*Reviewer:\*\* Pouriya Shadbakhsh



\---



\## Scope



This document records changes from `master\_table\_v2\_with\_elevation.csv` (v2)

to `master\_table\_v3.csv` (v3), in response to project manager's review.



\*\*Pixel-level verification is OPEN\*\* — pending final raster delivery from

Mahan (task owner). v3 reflects structural fixes only.



\---



\## Fix 1 — Merge validation



\### Before (v2)

\- `build\_master\_table()` used `how="outer"` without `validate`

\- No pre-merge checks for unique IDs or orphan rows

\- Risk: silent row duplication or missing neighborhoods



\### After (v3)

\- `build\_master\_table()` now:

&#x20; - Validates primary table has unique `code` (375 unique)

&#x20; - Validates each indicator has unique `code`

&#x20; - Rejects any indicator with orphan IDs (not present in primary)

&#x20; - Uses `how="left"` + `validate="one\_to\_one"`

&#x20; - Verifies row count unchanged after merge

\- If any check fails, raises exception (no silent failures)



\### Verification

\- v3 rows: 375 ✓

\- v3 unique IDs: 375 ✓

\- No orphans in any indicator ✓



\---



\## Fix 2 — Built-up units



\### Before (v2)

Column `builtup\_mean` was described as "m²/px" (ambiguous — could mean

30m LST grid pixel or 100m GHSL cell). Column `builtup\_sum` was

described as "m²" (correct, but not documented).



\### After (v3)

Three explicit columns:

\- \*\*`builtup\_m2\_per\_cell`\*\* — zonal mean on raw GHSL raster

&#x20; (0–10,000; value = built-up m² within 100m × 100m cell)

\- \*\*`builtup\_pct`\*\* = `builtup\_m2\_per\_cell / 100` (0–100%)

\- \*\*`builtup\_total\_m2`\*\* — zonal sum on raw GHSL (total built-up m²)



\*\*Computation:\*\* Zonal statistics still run on the \*\*original GHSL raster\*\*

(ESRI:54009, 100m). `rasterstats` reprojects polygons to raster CRS,

preserving the m²/100m-cell unit. No raster reprojection is applied.



\*\*Correlation unchanged:\*\* Since `builtup\_pct` = linear transform of

`builtup\_m2\_per\_cell`, Pearson r with LST is identical.



\---



\## Fix 3 — Raster alignment check



\### Before (v2)

No explicit verification that LST and NDVI shared CRS/transform/bounds/shape.



\### After (v3)

New function `zonal.validate\_alignment()` reports:

\- CRS equality

\- Transform equality (a, b, c, d, e, f)

\- Bounds equality (left, bottom, right, top)

\- Shape equality



\*\*Result:\*\* LST (30m) and NDVI (10m) differ in resolution — \*\*expected\*\*.

Zonal statistics run independently per raster; polygons reprojected

on-the-fly by rasterstats.



\---



\## Fix 4 — Area discrepancy



\### Investigation

Compared `neighborhood\_area\_m2` (from Ali's source file) to

`geometry.area` (from `tehran\_neighborhoods\_final.gpkg`).



\### Result

\- Mean difference: \*\*\~0.077%\*\* (see `metadata/area\_discrepancy.csv`)

\- Max |difference|: < 0.5%



\### Cause

Ali computed areas from a slightly different geometry processing chain

(e.g., intermediate GeoPackage before final export). Rounding differences

in CRS transformation (EPSG:4326 → EPSG:32639) also contribute.



\### Impact

\*\*Negligible.\*\* All analyses use consistent source (Ali's `neighborhood\_area\_m2`).

No downstream effect.



\---



\## Fix 5 — Negative correlation (Built-up × LST and Density × LST)



Full analysis: `docs/investigation\_negative\_correlation.md`



\*\*Summary:\*\* The negative correlation is \*\*real\*\*, caused by three factors:

1\. Elevation (north-south gradient 1100–1800 m)

2\. Land cover (dense north = shaded/vegetated; sparse south = bare/industrial)

3\. Spatial autocorrelation (neighborhoods cluster by elevation + land cover)



\*\*Within-band correlations remain -0.7 to -0.8\*\* even after controlling for

elevation — so the pattern is robust, not an artifact.



\---



\## Fix 6 — Deliverables



| File | Description |

|---|---|

| `metadata/master\_table\_v3.csv` | 375 × N (updated columns) |

| `metadata/qa\_v3\_report.txt` | Structural QA report |

| `metadata/master\_table\_v3\_missing.csv` | Missing per column |

| `metadata/area\_discrepancy.csv` | Area comparison (375 rows) |

| `docs/investigation\_negative\_correlation.md` | Scientific explanation |

| `docs/v2\_to\_v3\_changes.md` | This file |



\---



\## Open Items (Pending Manager Decision)



1\. \*\*Reference Year\*\* — PENDING (Landsat 2025 vs Sentinel 2026)

2\. \*\*Pixel-level verification\*\* — pending Mahan's final rasters

3\. \*\*Analysis scripts\*\* — will use `builtup\_pct` after v3.1 (pixel-final)

4\. \*\*NDBI\*\* — not computed (Landsat SR bands unavailable)

