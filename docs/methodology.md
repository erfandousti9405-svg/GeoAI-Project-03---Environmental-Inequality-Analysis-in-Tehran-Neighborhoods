\# Methodology â€” GeoAI Tehran Environmental Equity



\*\*Neighborhood-Level Environmental Inequality Assessment in Tehran\*\*



Project 03 â€” Integration of Vector and Raster Data  

Supervisor: Dr. Alireza Sharifi  

Project Manager: Pouriya Shadbakhsh  

Team: Hossein Beigi, Soheil Azimi, Ali Ghabakhlo, Mahan Mahjoob, Erfan Doosti



\---



\## 1. Project Scope



This document records the methodological decisions, data processing steps, decision gates, and known limitations of the GeoAI Tehran Environmental Equity project.



The project analyzes environmental inequalities across \*\*375 neighborhoods\*\* in Tehran, Iran, using integrated vector and raster data. The final output is a \*\*neighborhood-level master table\*\* with 38 columns covering:



\- Land Surface Temperature (LST)

\- Normalized Difference Vegetation Index (NDVI)

\- Built-up Indicator

\- Population and density

\- Green space metrics

\- Environmental vulnerability



\---



\## 2. Decision Gates



Decision Gates are fixed methodological choices that, once locked, apply consistently across all analyses.



\### DG-01 â€” Analysis CRS



\- \*\*Value:\*\* `EPSG:32639` (WGS 84 / UTM zone 39N)

\- \*\*Status:\*\* LOCKED

\- \*\*Rationale:\*\* Both primary raster sources (Landsat, Sentinel-2) are natively in this CRS. All other datasets (WorldPop, GHSL, DEM) are reprojected to it before zonal statistics.

\- \*\*Implication:\*\* All area, distance, and zonal statistics computations are valid (metric CRS).



\### DG-02 â€” Geographic CRS (Raw Inputs)



\- \*\*Value:\*\* `EPSG:4326` (WGS 84)

\- \*\*Status:\*\* LOCKED

\- \*\*Rationale:\*\* Standard geographic CRS for raw inputs (WorldPop, DEM, GHSL in ESRI:54009).



\### DG-03 â€” Reference Year



\- \*\*Value:\*\* 2025

\- \*\*Status:\*\* LOCKED (confirmed 1405/08/05)

\- \*\*Rationale:\*\* LST is the primary analytical target and comes from Landsat 2025. NDVI from Sentinel 2026 is used as a supporting/exploratory layer.

\- \*\*Limitation:\*\* NDVI-LST analyses are reported as \*\*exploratory\*\*, not as simultaneous observations. Documented in LIM-02.



\### DG-04 â€” Temporal Consistency Rule



\- \*\*Rule:\*\* All raster layers snap to the closest acquisition date within the reference year. Temporal deviations are documented in metadata and reported in the Limitations section.

\- \*\*Implementation:\*\* Implemented in Task 7 â€” Temporal Consistency Check (see `metadata/temporal\_consistency.csv`).



\### DG-05 â€” Maximum Temporal Deviation



\- \*\*Value:\*\* Â±1 year

\- \*\*Status:\*\* LOCKED

\- \*\*Rationale:\*\* Balances temporal consistency against data availability.



\### DG-06 â€” Built-up Indicator Source



\- \*\*Value:\*\* GHSL GHS-BUILT-S R2023A (2020, 100 m)

\- \*\*Status:\*\* LOCKED

\- \*\*Rationale:\*\* NDBI (Normalized Difference Built-up Index) requires Landsat SR bands B5 (NIR) and B6 (SWIR), which are \*\*not available\*\* in the current data package. GHSL BUILT is used as a \*\*Built-up Indicator\*\* â€” distinct from spectral NDBI.

\- \*\*Important:\*\* This dataset must NOT be labeled "NDBI" in publications.



\---



\## 3. Data Sources



| Dataset | Source | Acquisition | Resolution | CRS | License |

|---|---|---|---|---|---|

| Landsat 8 C2 L2SP | USGS | 2025-04-10 | 30 m | EPSG:32639 | Public Domain |

| Sentinel-2 MSI L2A | Copernicus | 2026-08-29 | 10/20 m | EPSG:32639 | CC-BY-SA-3.0 |

| WorldPop Iran 2020 | WorldPop Hub | 2020 | \~79 m | EPSG:4326 | CC-BY-4.0 |

| GHSL BUILT 2020 | JRC | 2020 | 100 m | ESRI:54009 | CC-BY-4.0 |

| Copernicus DEM GLO-30 | AWS / Copernicus | 2015 | 30 m | EPSG:4326 | Free |



\*\*Vector data:\*\*

\- Tehran neighborhoods: 375 polygons, EPSG:32639

\- Green space layers (forest, garden, park, grass): from OSM, final corrected versions



\---



\## 4. Data Processing Pipeline



\### 4.1 LST from Landsat 8 C2 L2SP



\*\*Source band:\*\* `ST\_B10` (Surface Temperature, Level-2 product)



\*\*Conversion formula (USGS official):\*\*



```

LST(K)   = DN Ã— 0.00341802 + 149.0

LST(Â°C)  = LST(K) - 273.15

```



\*\*Cloud masking:\*\*

\- Mask applied via `QA\_PIXEL` bits: `FILL (bit 0)`, `DILATED\_CLOUD (bit 1)`, `CLOUD (bit 3)`, `CLOUD\_SHADOW (bit 4)`



\*\*Output:\*\* `data/interim/lst\_landsat\_celsius.tif`



\*\*Coverage check:\*\*

\- Total pixels inside Tehran: \*\*702,690\*\*

\- Valid pixels: \*\*700,680\*\* (99.71%)

\- Masked pixels: \*\*2,010\*\* (0.29% â€” cloud / shadow / water)



\*\*Statistics inside Tehran:\*\*

\- Min: 20.58 Â°C

\- Max: 49.23 Â°C

\- Mean: 33.61 Â°C

\- Std: 3.74 Â°C



\### 4.2 NDVI from Sentinel-2 L2A



\*\*Source bands:\*\* `B04` (Red, 10m) and `B08` (NIR, 10m)



\*\*Formula:\*\*



```

NDVI = (B08 - B04) / (B08 + B04)

```



\*\*Reflectance scale:\*\* DN / 10000



\*\*Cloud masking:\*\*

\- Applied via `SCL` (Scene Classification Layer)

\- Classes excluded: `0 (NoData)`, `1 (Saturated)`, `3 (Cloud shadow)`, `8 (Cloud medium)`, `9 (Cloud high)`, `10 (Cirrus)`, `11 (Snow)`



\*\*Output:\*\* `data/interim/ndvi\_sentinel2.tif`



\### 4.3 Built-up Indicator from GHSL



\*\*Source:\*\* GHSL GHS-BUILT-S R2023A (2020, 100 m)



\*\*Processing:\*\*

\- Reprojected from ESRI:54009 to EPSG:32639

\- Aligned to LST grid for zonal statistics



\*\*Units:\*\* mÂ² per pixel (0 = no built-up, 10,000 = fully built-up)



\*\*Output:\*\* `data/processed/builtup\_ghsl\_clipped\_32639.tif`



\*\*Note:\*\* This is a \*\*Built-up Indicator\*\*, NOT NDBI.



\### 4.4 Population from WorldPop



\*\*Source:\*\* WorldPop Iran 2020 (100 m)



\*\*Processing:\*\*

\- Clipped to Tehran AOI

\- Reprojected from EPSG:4326 to EPSG:32639

\- Effective resolution after reprojection: \~79.6 m



\*\*Output:\*\* `data/processed/worldpop\_irn\_clipped.tif`



\### 4.5 DEM from Copernicus GLO-30



\*\*Source:\*\* `copernicus\_dem\_glo30\_n35e051.tif` (EPSG:4326, 30 m)



\*\*Processing:\*\*

\- Reprojected to match LST grid (`reproject\_match`)

\- \*\*Important:\*\* The elevation values were merged into the master table by `code` field (NOT by positional index). This bug was discovered during development and fixed in `scripts/fix\_dem.py`.



\*\*Output:\*\* `data/interim/dem\_32639\_aligned.tif`



\### 4.6 Zonal Statistics



\*\*Implementation:\*\* `rasterstats.zonal\_stats`



\*\*Statistics computed per neighborhood:\*\*

\- `mean`, `median`, `min`, `max`, `std`, `count`



\*\*Polygons are reprojected to raster CRS on-the-fly\*\* when needed.



\*\*Output:\*\* `metadata/master\_table\_v2\_with\_elevation.csv` (375 rows Ã— 38 columns)



\### 4.7 Merge with Team Outputs



Two external tables are merged with the master table:



\*\*Green Space Indicators\*\* (`green\_space\_indicators.csv`):

\- Provided by Ali Ghabakhlo

\- 375 neighborhoods with area metrics for park, forest, garden, grass

\- Joined by `code`

\- Additional derived column: `green\_per\_capita\_m2 = green\_space\_area\_m2 / pop\_sum`



\*\*Population \& Heat Exposure\*\* (`population\_heat\_exposure.csv`):

\- Provided by Soheil Azimi

\- 375 neighborhoods with population, heat exposure, classes, hotspot flag

\- \*\*Merged by pop\_sum matching\*\* (Soheil used pandas index, not `code`; workaround: 3-decimal match of population\_total â†” pop\_sum)

\- All 375 neighborhoods matched successfully



\---



\## 5. Statistical Analysis



\### 5.1 Bivariate Correlation



For each pair of variables:



\- \*\*Pearson correlation (r)\*\* â€” parametric, measures linear association

\- \*\*Spearman rank correlation (Ï)\*\* â€” non-parametric, measures monotonic association

\- \*\*95% CI for Pearson r\*\* â€” via Fisher z-transformation

\- \*\*p-values\*\* reported for both



\### 5.2 Partial Correlation (controlling for elevation)



Tehran has a strong north-south elevation gradient (1100-1800 m), which confounds bivariate correlations. Partial correlation removes the effect of elevation:



```

r\_partial(X, Y | Z) = corr(residual(X \~ Z), residual(Y \~ Z))

```



Where residuals are computed via OLS regression against elevation.



\### 5.3 Elevation-Band Analysis



Neighborhoods are segmented into 4 elevation bands:

\- `<1200 m` (n=173)

\- `1200-1400 m` (n=129)

\- `1400-1600 m` (n=46)

\- `1600-1800 m` (n=27)



Correlations are recomputed \*\*within each band\*\* to detect elevation-dependent patterns.



\### 5.4 Spatial Autocorrelation



\*\*Global Moran's I:\*\*

\- Measures overall spatial clustering of a variable

\- Formula: `I = (n/W) Ã— (Î£áµ¢ Î£â±¼ wáµ¢â±¼ záµ¢ zâ±¼) / (Î£áµ¢ záµ¢Â²)`

\- Report: `I`, expected `I`, z-score, p-value



\*\*Local Moran's I (LISA):\*\*

\- Identifies local clusters and spatial outliers

\- Classifies into 4 quadrants:

&#x20; - \*\*HH (High-High)\*\* â€” hotspot cluster

&#x20; - \*\*LL (Low-Low)\*\* â€” coldspot cluster

&#x20; - \*\*HL (High-Low)\*\* â€” spatial outlier (high value, low neighbors)

&#x20; - \*\*LH (Low-High)\*\* â€” spatial outlier (low value, high neighbors)

\- Significance threshold: Î± = 0.05



\*\*Spatial weights:\*\*

\- \*\*Queen contiguity\*\* (first-order, shares edge or corner)

\- Row-standardized

\- Implementation: `libpysal.weights.Queen`, `esda.moran.Moran`



\*\*Result summary:\*\*



| Variable | Moran's I | Z-score | p-value |

|---|---|---|---|

| LST | 0.674 | 22.6 | 0.001 |

| NDVI | 0.475 | 15.2 | 0.001 |



\### 5.5 Environmental Vulnerability Index



\*\*Composite formula:\*\*



```

Vulnerability = 0.3 Ã— (1 - norm(NDVI)) + 0.4 Ã— norm(LST) + 0.3 Ã— (1 - norm(Built-up))

```



\*\*Weights:\*\*

\- \*\*LST (0.4)\*\* â€” direct outcome of environmental conditions

\- \*\*NDVI (0.3)\*\* â€” driver

\- \*\*Built-up (0.3)\*\* â€” driver



\*\*Normalization:\*\* Min-max to \[0, 1]



\*\*Interpretation:\*\* Higher score = more vulnerable neighborhood.



\---



\## 6. Key Findings



\### 6.1 Inverted Urban Heat Island in Tehran



\*\*Raw correlations with LST:\*\*



| Variable | Pearson r | p-value |

|---|---|---|

| Built-up | -0.552 | < 0.001 |

| Elevation | -0.402 | < 0.001 |

| Pop density | -0.646 | < 0.001 |

| NDVI | -0.009 | 0.865 (ns) |

| Green space % | +0.249 | < 0.001 |



\*\*Partial correlations (controlling for elevation):\*\*



| Variable | Partial r | p-value |

|---|---|---|

| Built-up | -0.797 | < 0.001 |

| NDVI | +0.259 | < 0.001 |



\*\*Within-band correlations (Built-up Ã— LST):\*\*



| Band | r |

|---|---|

| <1200 m | -0.825 |

| 1200-1400 m | -0.706 |

| 1400-1600 m | -0.769 |

| 1600-1800 m | -0.811 |



\*\*Interpretation:\*\* In Tehran, higher built-up density is associated with \*\*lower\*\* LST â€” the opposite of classic urban heat island theory. This is a real pattern, not an artifact:



1\. \*\*Elevation gradient:\*\* Northern Tehran is 600-700 m higher than southern Tehran. Higher elevation â†’ cooler.

2\. \*\*Urban greenery:\*\* Dense northern neighborhoods are irrigated, shaded, and vegetated.

3\. \*\*Bare land in south:\*\* Lower-density southern areas include bare land, industrial zones, and the airport â€” all of which heat up faster than vegetated urban fabric.



\### 6.2 NDVI-LST Suppression Effect



\*\*Raw:\*\* r = -0.01 (null)  

\*\*Partial (|elevation):\*\* r = +0.26 (p < 0.001)



\*\*Within elevation bands:\*\*



| Band | r | Interpretation |

|---|---|---|

| <1200 m | +0.458 | South: agriculture warms |

| 1200-1400 m | +0.137 | Transition |

| 1400-1600 m | -0.035 | Neutral |

| 1600-1800 m | -0.258 | North: forest cools |



\*\*Interpretation:\*\* NDVI conflates vegetation types. In the south, high-NDVI areas are irrigated agricultural zones, which warm up under solar radiation. In the north, high-NDVI areas are mountain forests, which cool via evapotranspiration and shading. Elevation controls for this confound.



\### 6.3 Spatial Clustering of LST



\*\*Global Moran's I = 0.674\*\* (p = 0.001) â€” strong positive spatial autocorrelation.



\*\*LISA classification (Î±=0.05):\*\*



| Class | Count | % |

|---|---|---|

| HH (Hotspot) | 73 | 19.5% |

| LL (Coldspot) | 67 | 17.9% |

| LH (Outlier) | 4 | 1.1% |

| HL (Outlier) | 2 | 0.5% |

| Not significant | 229 | 61.1% |



\*\*Geographic pattern:\*\*

\- Hotspots concentrated in \*\*southern\*\* Tehran (Districts 15-22): airport, industrial zones, bare land

\- Coldspots concentrated in \*\*northern\*\* Tehran (Districts 1-3): mountain areas, parks, urban greenery

\- Outliers are transitional zones



\*\*Implication:\*\* LST clusters are not random. They reflect real physical processes (elevation + land cover).



\### 6.4 Critical Neighborhoods



Three complementary methods were tested:



\*\*Method A â€” Classic UHI criteria\*\* (manager's original):  

`NDVI < Q25 AND LST > Q75 AND Built-up > Q75`  

\*\*Result: 1 neighborhood\*\* (Vila Shahr)



\*\*Method B â€” Tehran-actual criteria:\*\*  

`NDVI < Q25 AND LST > Q75 AND Built-up < Q25`  

\*\*Result: 5 neighborhoods\*\* (Airport, North Persian Gulf, Shahrak Shahid Bagheri, Shahrak Razaviyeh, Masoudiyeh)



\*\*Method C â€” Composite Vulnerability Score:\*\*  

Weighted score using NDVI, LST, Built-up  

\*\*Result: Top 20 most vulnerable neighborhoods\*\*



\*\*Overlap:\*\*

\- A âˆ© B = 0 (no common neighborhoods)

\- B âˆ© C = 4 (most Method B neighborhoods are in top 20 of Method C)



\*\*Interpretation:\*\* The classic UHI assumption fails in Tehran. "Vulnerable" neighborhoods are \*\*not\*\* the densest neighborhoods (as UHI theory would predict), but rather \*\*low-density bare-land neighborhoods\*\* in the hot southern plain.



\---



\## 7. Known Limitations



\### LIM-01 â€” Inverted UHI Anomaly



Tehran exhibits an inverted UHI pattern: higher built-up â†’ lower LST. This contradicts classic UHI literature from humid cities. The pattern is \*\*real\*\*, not a data artifact, and is explained by elevation and land-cover structure. However, it means:



\- Standard UHI indices (e.g., based on impervious surface area) will \*\*fail\*\* in Tehran.

\- Policy recommendations from humid-climate UHI literature may \*\*not\*\* apply.



\### LIM-02 â€” Temporal Mismatch



| Dataset | Acquisition |

|---|---|

| LST | 2025-04-10 |

| NDVI | 2026-08-29 |

| WorldPop | 2020 |

| GHSL BUILT | 2020 |

| DEM | 2015 |



\*\*All analyses are exploratory and cross-sectional.\*\* They represent approximate associations, not same-date observations. Interpretations must acknowledge this.



\### LIM-03 â€” Elevation Confounding



The strong north-south elevation gradient (1100-1800 m) acts as a \*\*confounder\*\* between NDVI, Built-up, and LST. Raw bivariate correlations are misleading. Only partial correlation (controlling for elevation) reveals the true relationships.



\### LIM-04 â€” Modifiable Areal Unit Problem (MAUP)



All analysis is at \*\*neighborhood scale\*\* (375 units). Intra-neighborhood variation (e.g., a park next to an industrial zone) is averaged out. Results at finer scales (e.g., building-level, 100m grid) may differ substantially.



\### LIM-05 â€” Ecological Fallacy



Neighborhood-level correlations do \*\*not\*\* imply individual-level relationships. A neighborhood with high average LST does not mean every resident experiences high LST.



\### LIM-06 â€” Edge Effects in LST



LST raster values at mountain edges and water bodies are extreme (-9.4Â°C to 54.4Â°C). These do not affect neighborhood-level statistics (all neighborhood values are within 27-39Â°C) but should be excluded from any pixel-level analysis.



\### LIM-07 â€” Built-up Definition



GHSL BUILT measures \*\*built-up surface area\*\*, not building height, material, or albedo. Two pixels with the same built-up area might have very different thermal behaviors depending on construction type.



\---



\## 8. Reproducibility



\### 8.1 Environment



\- \*\*Python:\*\* 3.11+

\- \*\*Dependencies:\*\* See `requirements.txt`

\- \*\*Package versions:\*\* Pinned with `>=,<` ranges to allow patch-level updates but prevent major version breaks



\### 8.2 Execution



\*\*Full pipeline:\*\*



```

python src/run\_all.py

```



\*\*All analysis tasks:\*\*



```

python scripts/run\_all\_tasks.py

```



Both commands are self-contained. Project root is auto-detected from `.gitignore` location.



\### 8.3 Outputs



All intermediate and final outputs are reproducible:



```

data/interim/         â€” LST, NDVI, aligned DEM

metadata/             â€” Master table, QA reports

outputs/tables/       â€” CSV outputs (correlations, clusters)

outputs/figures/      â€” PNG figures (scatter, heatmap, etc.)

outputs/maps/         â€” Final maps

```



\### 8.4 Random Seeds



Moran's I permutation tests use `seed=42` for reproducibility.



\---



\## 9. References



\- \*\*Landsat C2 L2SP:\*\* USGS. https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products

\- \*\*Sentinel-2 L2A:\*\* ESA. https://sentinel.esa.int/web/sentinel/user-guides/sentinel-2-msi

\- \*\*WorldPop:\*\* University of Southampton. https://hub.worldpop.org

\- \*\*GHSL:\*\* European Commission JRC. https://human-settlement.emergency.copernicus.eu

\- \*\*Copernicus DEM:\*\* ESA / Copernicus. https://dataspace.copernicus.eu

\- \*\*PySAL / esda:\*\* PySAL developers. https://pysal.org/esda



\---



\## 10. Document History



| Version | Date | Changes |

|---|---|---|

| v1.0 | 1405/07/26 | Initial methodology (Tasks 1-3) |

| v2.0 | 1405/08/01 | Added elevation analysis, all 12 tasks documented |



\---



\*\*End of methodology document.\*\*


