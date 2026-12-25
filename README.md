# GeoAI Project 03
## Environmental Inequality Analysis in Tehran Neighborhoods

## 1. Project Overview

GeoAI Project 03 investigates the spatial distribution of environmental conditions and environmental inequality across the neighborhoods of Tehran, Iran. The project integrates vector-based neighborhood boundaries with raster-derived environmental indicators and population-related datasets to develop a reproducible geospatial analysis workflow.

The main analytical unit is the Tehran neighborhood. The current integrated master dataset covers **375 neighborhoods**, identified by a unique neighborhood code.

The workflow combines GIS operations, remote-sensing indicators, Python-based geospatial processing, environmental quality assessment, and spatial statistical analysis.

## 2. Research Objectives

The project aims to:

- Integrate raster and vector geospatial datasets at the neighborhood level.
- Examine the spatial distribution of vegetation and environmental heat.
- Calculate and compare neighborhood-level environmental indicators.
- Develop an Environmental Quality Index (EQI) using normalized indicators.
- Examine spatial patterns and spatial autocorrelation in EQI results.
- Assess environmental disadvantage and identify neighborhoods requiring further attention.
- Maintain a documented, reproducible workflow with explicit quality-control records and methodological limitations.

## 3. Study Area and Analysis Unit

- **Study area:** Tehran, Iran.
- **Analysis unit:** Tehran neighborhoods.
- **Number of neighborhoods in the current master dataset:** 375.
- **Neighborhood identifier:** `code`.
- **Coordinate reference system used by the current mapping GeoPackage:** EPSG:32639.

Spatial joins and data integration should use the neighborhood `code` field. Before using any dataset, check that neighborhood identifiers are unique and that the expected 375 neighborhoods are represented.

## 4. Main Indicators and Analytical Components

The project uses or documents the following indicators and analytical components:

| Component | Description |
|---|---|
| NDVI | Satellite-derived vegetation indicator. |
| LST | Land Surface Temperature indicator. |
| Built-up | Built-up environment indicator retained in the integrated workflow. |
| Green space | Neighborhood green-space coverage derived from the Union workflow. |
| Green space per capita | Green-space area relative to neighborhood population. |
| EQI | Environmental Quality Index based on normalized environmental indicators. |
| Environmental disadvantage | Complementary interpretation of EQI results. |
| Moran's I | Global spatial autocorrelation analysis. |
| LISA | Local spatial association and cluster analysis. |
| Heat-priority proxy | A separate proxy indicator combining LST and corrected population-density information. |

### EQI interpretation

The EQI workflow uses normalized environmental indicators. In the documented scenarios, NDVI and green space are treated as positive indicators, while LST and Built-up are treated as negative indicators. Equal-weight and Entropy-weight scenarios are retained for comparison.

EQI values and neighborhood rankings describe relative conditions within the study area. They should not be interpreted as regulatory thresholds or proof of causal relationships.

### Heat-priority proxy

The heat-priority output is a **proxy for prioritization**, not a verified measure of population-weighted heat exposure. Obsolete or unverified exposure indicators are excluded from the current integrated master dataset. The proxy must not be described as direct or population-weighted exposure.

## 5. Current Reference Datasets

The following files are designated as the current shared project references:

| File | Repository path | Purpose |
|---|---|---|
| Integrated master dataset | `data/processed/integration/Tehran_375_Master_Integrated_QA.csv` | Current shared master table for the 375 neighborhoods. |
| Mapping GeoPackage | `data/processed/gis/release/Tehran_375_Maps_Integrated_QA.gpkg` | Current spatial dataset for mapping and GIS visualization. |
| Integrated data dictionary | `metadata/Data_Dictionary_Integrated.csv` | Definitions and missing-value information for the current master dataset. |
| Updated source metadata | `metadata/Source_Metadata_UPDATED.csv` | Updated source information and acquisition-date notes. |
| EQI priority output | `data/processed/eqi/EQI_Environmental_Priority_UNION_QA.csv` | Union-based EQI and environmental-priority output. |
| Handover guide | `docs/handover/README_Handover.md` | Instructions for using the current project delivery. |

**Version policy:** Earlier master tables and intermediate outputs are retained for traceability and historical comparison. They are not the current shared reference unless explicitly identified as such in the handover documentation. The file `Tehran_375_Master_RELEASE_QA.csv` is retained as a release/QA candidate and should not replace the current shared master without team approval.

## 6. Repository Structure

The repository is organized by data lifecycle, analysis, GIS outputs, and documentation. The main directories include:

```text
.
├── 02_preprocessing/     # Preprocessing workflows
├── configs/              # Project and processing configurations
├── data/
│   ├── Raw/              # Original input data
│   ├── intermediate/     # Intermediate processing outputs
│   ├── processed/        # Processed and integrated datasets
│   └── qa/               # Data quality and validation outputs
├── docs/
│   ├── handover/         # Project handover instructions
│   ├── methodology/      # Methodological documentation
│   ├── qa/               # Quality assurance reports
│   └── reports/          # Scientific and project reports
├── figures/              # Figures generated during analysis
├── maps/                 # Map documentation and map-related files
├── metadata/             # Data dictionaries and source metadata
├── notebooks/            # Exploratory and analytical notebooks
├── qgis/                 # QGIS project files and resources
├── results/
│   └── spatial_analysis/ # Spatial statistics and analytical results
├── src/
│   └── qa/               # Python scripts for QA and reproduction
├── tables/               # Supporting tables
├── tests/                # Tests and validation checks
├── CITATION.cff          # Citation metadata
├── README.md             # Project overview and instructions
└── requirements.txt      # Python dependencies
```

Some folders may contain additional subdirectories as the workflow evolves. Consult the relevant README, handover notes, and metadata files before using a specific dataset.

## 7. Technologies

The project uses a combination of GIS and Python geospatial tools, including:

- Python
- QGIS
- GeoPandas
- Rasterio
- rioxarray
- NumPy
- Pandas
- SciPy
- Matplotlib
- Statsmodels

Additional packages may be required by individual scripts or notebooks. Check the relevant script and environment configuration before execution.

## 8. Environment Setup

### Clone the repository

```bash
git clone https://github.com/erfandousti9405-svg/GeoAI-Project-03---Environmental-Inequality-Analysis-in-Tehran-Neighborhoods.git
cd GeoAI-Project-03---Environmental-Inequality-Analysis-in-Tehran-Neighborhoods
```

### Create and activate a virtual environment

```bash
python -m venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Some geospatial packages may require platform-specific dependencies. If installation fails, consult the official installation guidance for the relevant package and QGIS version.

## 9. Reproducibility and Quality Assurance

The repository maintains scripts, intermediate datasets, reports, and QA outputs to support review and reproducibility.

Examples of current QA and processing scripts include:

- `src/qa/eqi/rebuild_environmental_priority.py`
- `src/qa/release/rebuild_delivery.py`

Run scripts only after checking their input paths, configuration, required packages, and output destinations. Do not overwrite reference datasets or historical outputs unless the team has agreed on the change.

Quality assurance files should be interpreted alongside their accompanying reports and metadata. A file name containing `QA`, `DRAFT`, or `RELEASE` does not, by itself, indicate final scientific approval.

## 10. Data Sources and Temporal Limitations

The project combines datasets that may represent different acquisition years or dates. Current documentation identifies, among other items:

- WorldPop and GHSL population/built-environment products: 2020.
- Landsat-derived LST: 2025-04-10, previously documented but requiring independent re-verification.
- Sentinel-2 NDVI: acquisition date remains provisional and inconsistent across project records; both 2026-02-20 and 2026-08-29 have appeared in the documentation.
- OpenStreetMap: extraction date is currently unknown.

Always consult `metadata/Source_Metadata_UPDATED.csv` before citing or interpreting acquisition dates. Temporal mismatch between datasets is a limitation and should be acknowledged in reports and maps.

## 11. Current Limitations and Interpretation Notes

The current delivery is a **release candidate with notes**, not a declaration that all scientific validation is complete. Important limitations include:

1. The Sentinel-2 NDVI acquisition date requires confirmation from original imagery metadata.
2. The LST date and certain LST coverage/scale issues require further verification.
3. The existing Built-up indicator is retained for consistency; independent GHSL comparisons are validation/sensitivity material and do not automatically replace it.
4. The original LISA permutation method has not yet been fully cross-validated against the independent implementation.
5. The heat-priority indicator is a proxy and must not be presented as verified population-weighted exposure.
6. Some neighborhoods have missing or low-coverage LST QA flags; consult the release QA summary and map guide.
7. Spatial associations do not establish causality.

For map production, use the current GeoPackage and `maps/Map_Field_Guide.csv`. Follow the documented treatment of NoData neighborhoods and avoid presenting relative rank groups as physical risk thresholds.

## 12. Documentation and Handover

Before using or updating project outputs, review:

- `docs/handover/README_Handover.md`
- `metadata/Data_Dictionary_Integrated.csv`
- `metadata/Source_Metadata_UPDATED.csv`
- `maps/README_Maps.md`
- `maps/Map_Field_Guide.csv`
- The relevant QA reports under `docs/qa/` and QA datasets under `data/qa/`

The handover documentation identifies current reference files, ownership, known limitations, and remaining validation tasks.

## 13. Citation

If you use this repository, its code, or its research workflow, please cite the project using the metadata in `CITATION.cff`.

## 14. Project Team

The project team and author information are maintained in `CITATION.cff`.

---

**Project status:** Release candidate — Ready with Notes.  
**Current shared master:** `data/processed/integration/Tehran_375_Master_Integrated_QA.csv`  
**Current mapping dataset:** `data/processed/gis/release/Tehran_375_Maps_Integrated_QA.gpkg`
