# GeoAI Project 03 — Tehran Environmental Inequality

**Neighborhood-Level Environmental Inequality Assessment in Tehran**

Integration of vector and raster data for environmental equity analysis at
neighborhood scale using NDVI, LST, Built-up, Green Space, and Population.

---

## Team

- **Supervisor:** Dr. Alireza Sharifi
- **Project Manager:** Pouriya Shadbakhsh
- **Team Members:** Hossein Beigi, Soheil Azimi, Ali Ghabakhlo, Mahan Mahjoob, Erfan Doosti

---

## Research Questions

1. **NDVI–LST relationship** — Which neighborhoods have low NDVI and high LST?
2. **Satellite vs vector green space** — Does satellite-derived NDVI match mapped green space?
3. **Composite environmental disadvantage** — Which neighborhoods have high built-up, low green, low accessibility?
4. **Population exposure** — How does the inequality pattern change when population is considered?
5. **Spatial patterns of EQI** — Do neighborhoods with similar conditions cluster spatially?

---

## Datasets

| Dataset | Source | Resolution | CRS | Role |
|---|---|---|---|---|
| Landsat 8 (C2 L2) | USGS Earth Explorer | 30 m | EPSG:32639 | LST |
| Sentinel-2 MSI L2A | Copernicus Data Space | 10 / 20 m | EPSG:32639 | NDVI |


---

## Setup


pip install -r requirements.txt

| WorldPop Iran 2020 | WorldPop Hub | 100 m | EPSG:4326 | Population |
| GHSL POP 2020 | JRC GHSL | 100 m | ESRI:54009 | Population (alt) |
| GHSL BUILT 2020 | JRC GHSL | 100 m | ESRI:54009 | Built-up |
| Copernicus DEM GLO-30 | AWS Open Data | 30 m | EPSG:4326 | DEM |

Vector data:
- Tehran neighborhoods (375 polygons)
- Green space layers (forest, garden, park, grass) from OSM

---

## Repository Structure

├── data/
│ ├── raw/ # Original datasets (not tracked in Git)
│ ├── interim/ # Intermediate files during preprocessing
│ └── processed/ # Final analysis-ready datasets
├── metadata/ # Data inventories and metadata CSVs
├── notebooks/ # Analysis notebooks
│ └── 00_setup/
├── src/ # Reusable Python modules
├── outputs/ # Maps, figures, tables
└── docs/ # Methodology and documentation
