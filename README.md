# GeoAI Project 03 — Tehran Environmental Inequality

**Neighborhood-level environmental inequality assessment in Tehran using integrated vector and raster data.**

---

## Overview

This project analyzes environmental inequalities across 375 neighborhoods in Tehran, Iran, focusing on:

- Land Surface Temperature (LST)
- Normalized Difference Vegetation Index (NDVI)
- Built-up density
- Population exposure
- Environmental vulnerability

**Key finding:** Tehran exhibits an *inverted urban heat island* pattern — higher built-up density is associated with *cooler* temperatures, driven by the strong north-south elevation gradient and the presence of irrigated urban greenery.

---

## Repository Structure

```
.
├── README.md
├── requirements.txt
├── .gitignore
├── src/
│   ├── pipeline/               # Core processing modules
│   │   ├── config.py
│   │   ├── lst.py
│   │   ├── ndvi.py
│   │   ├── builtup.py
│   │   ├── population.py
│   │   ├── zonal.py
│   │   ├── master_table.py
│   │   └── qa.py
│   ├── analysis/               # Reusable analysis helpers
│   │   └── stats.py
│   └── run_all.py              # Full pipeline runner
├── scripts/                    # Task-specific scripts
│   ├── fix_dem.py
│   ├── elevation_analysis.py
│   ├── task4_ndvi_lst.py
│   ├── task5_builtup_lst.py
│   ├── task6_distribution.py
│   ├── task7_critical.py
│   ├── task8_correlation_matrix.py
│   ├── task9_10_morans_i.py
│   ├── task11_maps.py
│   └── run_all_tasks.py        # Run all tasks in sequence
├── notebooks/                  # Exploratory notebooks
├── data/
│   ├── raw/                    # Original datasets (not tracked)
│   ├── interim/                # Intermediate rasters
│   └── processed/              # Analysis-ready vectors
├── metadata/                   # CSV outputs, QA reports
├── outputs/
│   ├── figures/
│   ├── maps/
│   └── tables/
└── docs/                       # Methodology
```

---

## Data Sources

| Dataset | Source | Resolution | CRS |
|---|---|---|---|
| Landsat 8 C2 L2SP | USGS | 30 m | EPSG:32639 |
| Sentinel-2 MSI L2A | Copernicus | 10/20 m | EPSG:32639 |
| WorldPop 2020 | WorldPop Hub | 100 m | EPSG:4326 |
| GHSL BUILT 2020 | JRC | 100 m | ESRI:54009 |
| Copernicus DEM GLO-30 | AWS Open Data | 30 m | EPSG:4326 |

Vector data:
- Tehran neighborhoods (375 polygons, EPSG:32639)
- Green space layers (forest, garden, park, grass) from OSM

---

## Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Data preparation

Place the following files in the corresponding `data/` subfolders:

**`data/raw/landsat/`**
- `landsat_st_b10.tif`
- `landsat_qa_pixel.tif`

**`data/raw/sentinel2/`**
- `sentinel2_b04_10m.jp2`
- `sentinel2_b08_10m.jp2`
- `sentinel2_scl_20m.jp2`

**`data/raw/worldpop/`**
- `worldpop_irn_2020_100m.tif`

**`data/raw/ghsl/`**
- `ghsl_built_2020_100m.tif`

**`data/raw/dem/`**
- `copernicus_dem_glo30_n35e051.tif`

**`data/processed/`**
- `tehran_neighborhoods_final.gpkg` (375 polygons, EPSG:32639)
- `green_space_indicators.csv` (team output)
- `population_heat_exposure.csv` (team output)

### 4. Verify project root detection

The project root is automatically detected by walking up from `src/pipeline/config.py` until `.gitignore` is found. No manual path editing is required.

If you cloned to a non-standard location, verify detection works:

```python
import sys
sys.path.insert(0, "src")
from pipeline import config
print(config.PROJECT_ROOT)
```

---

## Running the Pipeline

### Full pipeline (from scratch)

```bash
python src/run_all.py
```

This will:
1. Generate LST raster from Landsat
2. Generate NDVI raster from Sentinel-2
3. Run zonal statistics for LST, NDVI, Built-up, Population
4. Merge with team outputs
5. Build `master_table_v2.csv`
6. Run automated QA

### All analysis tasks (after pipeline)

```bash
python scripts/run_all_tasks.py
```

This runs 9 sequential scripts:
- DEM alignment fix
- Elevation analysis
- Tasks 4-11 (NDVI-LST, Built-up-LST, Distribution, Critical, Correlation matrix, Moran's I, Maps)

### Individual tasks

```bash
python scripts/task4_ndvi_lst.py
python scripts/task5_builtup_lst.py
python scripts/task6_distribution.py
python scripts/task7_critical.py
python scripts/task8_correlation_matrix.py
python scripts/task9_10_morans_i.py
python scripts/task11_maps.py
```

---

## Outputs

### Metadata (`metadata/`)
- `master_table_v2_with_elevation.csv` — final table (375 × 38)
- `qa_neighborhoods.csv` — per-neighborhood QA flags
- `qa_neighborhoods_report.txt` — human-readable QA

### Tables (`outputs/tables/`)
- Correlation results (Tasks 4, 5, 8)
- Descriptive statistics (Task 6)
- Critical neighborhoods (Task 7)
- LISA cluster membership (Task 10)

### Figures (`outputs/figures/`)
- Scatter plots (Tasks 4, 5)
- Histograms and boxplots (Task 6)
- Correlation heatmap (Task 8)

### Maps (`outputs/maps/`)
- `task11_map_lst.png` — LST by neighborhood
- `task11_map_ndvi.png` — NDVI by neighborhood
- `task11_map_builtup.png` — Built-up by neighborhood
- `task11_map_lisa_clustering.png` — LISA clusters

---

## Key Findings

### 1. Inverted Urban Heat Island

| Analysis | Correlation with LST | p-value |
|---|---|---|
| Built-up (raw) | -0.55 | < 0.001 |
| Built-up (partial \| elevation) | -0.80 | < 0.001 |
| Pop density | -0.65 | < 0.001 |
| Elevation | -0.40 | < 0.001 |

**Interpretation:** In Tehran, higher built-up density is associated with lower LST — the opposite of classic UHI. This is explained by the strong north-south elevation gradient and the presence of irrigated urban greenery in dense northern areas.

### 2. NDVI-LST Relationship (elevation-aware)

| Analysis | Correlation with LST | p-value |
|---|---|---|
| Raw | -0.01 | 0.87 (ns) |
| Partial \| elevation | +0.26 | < 0.001 |
| Band <1200m | +0.46 | < 0.001 |
| Band 1600-1800m | -0.26 | 0.19 |

**Interpretation:** NDVI conflates vegetation types. Agricultural areas in the south are warmer than mountain forests in the north. Elevation control reveals a net positive effect (+0.26).

### 3. Spatial Autocorrelation

| Variable | Global Moran's I | Z-score | p-value |
|---|---|---|---|
| LST | 0.674 | 22.9 | 0.001 |
| NDVI | 0.475 | 15.9 | 0.001 |

**LISA (LST):**
- **73 hotspots** (High-High) — predominantly south Tehran
- **67 coldspots** (Low-Low) — predominantly north Tehran
- 6 spatial outliers

**Interpretation:** LST exhibits strong, statistically significant spatial clustering driven by elevation and urban morphology.

### 4. Critical Neighborhoods

Three complementary methods:

| Method | Criterion | Neighborhoods |
|---|---|---|
| A: Classic UHI | High BU + High LST + Low NDVI | 1 |
| B: Tehran-actual | Low BU + High LST + Low NDVI | 5 |
| C: Composite Vulnerability | Weighted score (0.3·NDVI + 0.4·LST + 0.3·BU) | Top 20 |

**Interpretation:** Classic UHI criteria fail in Tehran. Low built-up neighborhoods (airports, bare land, industrial zones) are hotter than high-density urban fabric.

---

## Decision Gates

| Decision | Value | Status |
|---|---|---|
| Analysis CRS | EPSG:32639 | Locked |
| Geographic CRS | EPSG:4326 | Locked |
| Reference Year | 2025 | PENDING |
| NDBI source | GHSL BUILT (not NDBI) | Locked |

---

## Limitations

1. **Temporal mismatch:** NDVI (Aug 2026) vs LST (Apr 2025)
2. **Elevation confounding:** strong north-south gradient in Tehran
3. **MAUP:** aggregation at neighborhood scale masks intra-neighborhood variation
4. **Ecological fallacy:** neighborhood-level correlations ≠ individual-level relationships
5. **Built-up definition:** GHSL BUILT measures built-up surface, not building height or materials

---

## Authors

- **Supervisor:** Dr. Alireza Sharifi
- **Project Manager:** Pouriya Shadbakhsh
- **Team Members:** Hossein Beigi, Soheil Azimi, Ali Ghabakhlo, Mahan Mahjoob, Erfan Doosti

---

## License

For academic and research use only.

```

---

## فایل ۵ — `docs/methodology.md`

**مسیر:** `docs/methodology.md`

```markdown
# Methodology — GeoAI Tehran Environmental Equity

This document records the methodological decisions, decision gates, and
known limitations of the project.

---

## Decision Gates

### DG-01 — Analysis CRS
- **Value:** EPSG:32639 (WGS 84 / UTM zone 39N)
- **Status:** LOCKED
- **Rationale:** Both primary raster sources (Landsat, Sentinel-2) are
  natively in this CRS. All other datasets are reprojected to it.

### DG-02 — Geographic CRS
- **Value:** EPSG:4326 (WGS 84)
- **Status:** LOCKED
- **Rationale:** Standard geographic CRS for raw inputs.

### DG-03 — Reference Year
- **Value:** 2025
- **Status:** PENDING — awaiting team confirmation
- **Note:** Sentinel-2 acquisition (2026-08-29) deviates by +1 year.

### DG-04 — Temporal Consistency Rule
- **Rule:** All raster layers snap to the closest acquisition date within
  the reference year. Temporal deviations are recorded in metadata and
  reported in the Limitations section.

### DG-05 — Maximum Temporal Deviation
- **Value:** ±1 year
- **Status:** LOCKED

### DG-06 — Built-up Indicator Source
- **Value:** GHSL GHS-BUILT-S R2023A (2020, 100 m)
- **Status:** LOCKED
- **Rationale:** NDBI (spectral index) requires Landsat SR bands B5 (NIR)
  and B6 (SWIR), which are not available in the current data package.
  GHSL BUILT is used as a Built-up Indicator — distinct from spectral NDBI.

---

## Data Processing Pipeline

### 1. LST from Landsat 8 C2 L2SP

```
LST(K) = DN × 0.00341802 + 149.0
LST(°C) = LST(K) - 273.15
```

- Source: `landsat_st_b10.tif` (30 m, EPSG:32639)
- Cloud mask: `landsat_qa_pixel.tif`, bits: Fill, Dilated Cloud, Cloud, Cloud Shadow
- Output: `data/interim/lst_landsat_celsius.tif`

### 2. NDVI from Sentinel-2 L2A

```
NDVI = (B08 - B04) / (B08 + B04)
```

- Reflectance scale: 1/10000
- Cloud mask: `sentinel2_scl_20m.jp2`, classes: 0,1,3,8,9,10,11
- Output: `data/interim/ndvi_sentinel2.tif`

### 3. Built-up from GHSL

- Source: `ghsl_built_2020_100m.tif` (ESRI:54009)
- Reprojected to EPSG:32639
- Units: m² per pixel
- Output: `data/processed/builtup_ghsl_clipped_32639.tif`

### 4. Population from WorldPop

- Source: `worldpop_irn_2020_100m.tif` (EPSG:4326)
- Output: `data/processed/worldpop_irn_clipped.tif` (~79.6 m effective)

### 5. DEM from Copernicus

- Source: `copernicus_dem_glo30_n35e051.tif` (EPSG:4326)
- Reprojected to match LST grid
- Output: `data/interim/dem_32639_aligned.tif`

### 6. Zonal Statistics

- Implementation: `rasterstats.zonal_stats`
- Statistics: mean, median, min, max, std, count
- Polygons reprojected to raster CRS on-the-fly
- Output: `metadata/master_table_v2_with_elevation.csv` (375 × 38)

---

## Statistical Analysis

### Correlation
- Pearson (parametric, linear)
- Spearman (non-parametric, monotonic)
- Partial correlation (controlling for elevation)
- Segmented by elevation band (4 bands)

### Spatial Autocorrelation
- Global Moran's I (999 permutations)
- Local Moran's I (LISA, α = 0.05)
- Queen contiguity weights, row-standardized
- Implementation: `libpysal`, `esda`

### Vulnerability Composite
```
Vulnerability = 0.3·(1 - norm(NDVI)) + 0.4·norm(LST) + 0.3·(1 - norm(Built-up))
```
- Min-max normalization
- Weights: LST (0.4) reflects direct outcome; NDVI/Built-up (0.3 each) reflect drivers

---

## Known Limitations

### LIM-01 — Inverted UHI Anomaly
In Tehran, higher built-up is associated with lower LST — opposite of
classic UHI. This is not an error but a real pattern, explained by:
- Strong elevation gradient (1100-1800 m) from south to north
- Irrigated urban greenery in dense northern areas
- Bare land / industrial zones in the lower-density south heat up more

### LIM-02 — Temporal Mismatch
- LST: 2025-04-10 (Landsat)
- NDVI: 2026-08-29 (Sentinel-2)
- WorldPop / GHSL: 2020
- DEM: 2015

All analyses are therefore interpreted as **exploratory** and **cross-sectional**, not as same-date observations.

### LIM-03 — Elevation Confounding
The Pearson correlation between NDVI and LST is null (r = -0.01) without
elevation control. After partial correlation, r = +0.26. This is a
suppression effect: elevation masks the true NDVI-LST relationship.

### LIM-04 — Aggregation (MAUP)
All analysis is at neighborhood scale. Intra-neighborhood variation is
not captured. Results at finer scales may differ.

### LIM-05 — Edge Effects
LST raster values beyond neighborhood boundaries show extreme values
(-9.42°C to 54.43°C) at mountain/water edges. These do not affect
neighborhood-level statistics.

---

## References

- Landsat Collection 2 Level-2 Science Products:
  https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products
- Sentinel-2 L2A Products: https://sentinel.esa.int/web/sentinel/user-guides/sentinel-2-msi
- WorldPop: https://hub.worldpop.org
- GHSL: https://human-settlement.emergency.copernicus.eu
- Copernicus DEM: https://dataspace.copernicus.eu
- PySAL / esda: https://pysal.org/esda
```
