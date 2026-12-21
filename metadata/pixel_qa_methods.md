\# Pixel-Level QA Methods — NDVI, Built-up, LST



\*\*Purpose:\*\* Document the methods used to generate pixel-level QA statistics

for the three main raster indicators, for independent verification.



\---



\## 1. Overview



For each raster (NDVI, LST, Built-up), per-neighborhood pixel statistics are

computed:



| Column | Meaning |

|---|---|

| `n\_total` | Total raster pixels intersecting the polygon (all, including NoData) |

| `n\_valid` | Pixels with valid values (NoData excluded) |

| `n\_nodata` | `n\_total - n\_valid` |

| `coverage\_pct` | `100 \* n\_valid / n\_total` |

| `min` | Minimum valid value in neighborhood |

| `max` | Maximum valid value |

| `mean` | Mean valid value |

| `std` | Standard deviation of valid values |

| `source\_raster` | Dataset name |

| `source\_version` | Specific tile / acquisition date |



\---



\## 2. Raster Sources



\### NDVI — Sentinel-2 MSI L2A



\- \*\*File:\*\* `ndvi\_sentinel2.tif`

\- \*\*Tile:\*\* T39SWV

\- \*\*Acquisition:\*\* 2026-08-29 (14:16 UTC)

\- \*\*Source bands:\*\* B04 (Red, 10m), B08 (NIR, 10m)

\- \*\*CRS:\*\* EPSG:32639

\- \*\*Resolution:\*\* 10 m

\- \*\*NoData value:\*\* -9999.0

\- \*\*Computation:\*\* `NDVI = (B08 - B04) / (B08 + B04)` after scaling by 1/10000



\### LST — Landsat 8 C2 L2SP ST\_B10



\- \*\*File:\*\* `lst\_landsat\_celsius.tif`

\- \*\*Scene:\*\* LC08\_L2SP\_164035\_20250410 (WRS-2 path 164, row 035)

\- \*\*Acquisition:\*\* 2025-04-10

\- \*\*Source band:\*\* ST\_B10 (Surface Temperature)

\- \*\*CRS:\*\* EPSG:32639

\- \*\*Resolution:\*\* 30 m

\- \*\*NoData value:\*\* -9999.0 (but stored as masked array)

\- \*\*Computation:\*\*

LST(K) = DN * 0.00341802 + 149.0
LST(°C) = LST(K) - 273.15


### Built-up — GHSL GHS-BUILT-S R2023A E2020

- **File:** `GHS_BUILT_S_E2020_GLOBE_R2023A_54009_100_V1_0_R5_C23.tif`
- **Version:** R2023A, Epoch 2020
- **CRS:** ESRI:54009 (Mollweide) — **not reprojected**
- **Resolution:** 100 m
- **NoData value:** 65535
- **Unit:** m² of built-up surface per 100m × 100m cell (0–10,000)
- **Note:** This is a **Built-up Indicator**, NOT NDBI.

---

## 3. Zonal Statistics Method

**Library:** `rasterstats.zonal_stats`

**Statistics computed:** `count`, `min`, `max`, `mean`, `std`

**Parameters:**
- `nodata` — explicit (source-specific, see table above)
- `all_touched = False` — only pixels whose center lies inside the polygon
- `geojson_out = False`

**Two passes per raster:**

1. **Valid count** (`nodata=<raster nodata>`) → gives `n_valid`
2. **Total count** (`nodata=None`) → gives `n_total`

Then: `n_nodata = n_total - n_valid`, `coverage_pct = 100 * n_valid / n_total`

**Why two passes?** `zonal_stats` with `nodata` excludes NoData pixels from `count`.
To count NoData, we must run a second pass without the mask.

**CRS handling:** Polygons are reprojected to raster CRS **on-the-fly**
by `rasterstats`. No raster reprojection is applied.

---

## 4. Cloud Masking

### NDVI (Sentinel-2)

Cloud mask applied **before** saving `ndvi_sentinel2.tif`:

- **Mask source:** SCL (Scene Classification Layer, 20m)
- **Classes masked:** 0, 1, 3, 8, 9, 10, 11
- 0 = NoData
- 1 = Saturated / Defective
- 3 = Cloud shadow
- 8 = Cloud medium probability
- 9 = Cloud high probability
- 10 = Thin cirrus
- 11 = Snow / Ice
- **Method:** `SCL.isin([0,1,3,8,9,10,11])` → NaN
- **Implementation:** `src/pipeline/ndvi.py::compute_ndvi()`

### LST (Landsat 8)

Cloud mask applied **before** saving `lst_landsat_celsius.tif`:

- **Mask source:** QA_PIXEL (30m)
- **Bits masked:**
- Bit 0 (Fill)
- Bit 1 (Dilated Cloud)
- Bit 3 (Cloud)
- Bit 4 (Cloud Shadow)
- **Method:** `(QA_PIXEL & mask_bits) > 0` → NaN
- **Implementation:** `src/pipeline/lst.py::compute_lst()`

### Built-up (GHSL)

**No cloud mask needed** — GHSL is a derived product (already filtered
through the GHSL pipeline).

---

## 5. Resampling

**No resampling is applied** in the QA step. Each raster is processed at
its native resolution:

| Raster | Native resolution | Native CRS |
|---|---|---|
| NDVI | 10 m | EPSG:32639 |
| LST | 30 m | EPSG:32639 |
| Built-up | 100 m | ESRI:54009 |

Polygons are reprojected to each raster's CRS on-the-fly by `rasterstats`.
Raster-to-raster resampling is **not** performed — each raster is evaluated
independently.

**Consequence:** Neighborhood-level statistics (mean NDVI, mean LST, mean
Built-up) reflect different pixel grids. This is intentional and does not
bias correlations (see `docs/methodology.md`, §5).

---

## 6. Sample GeoTIFFs

To verify CRS, transform, NoData, and pixel values without transferring
the full rasters, two small samples are generated:

| File | AOI | Size (approx.) |
|---|---|---|
| `sample_ndvi.tif` | Central Tehran (51.35–51.42 E, 35.68–35.73 N) | ~5–10 MB |
| `sample_builtup.tif` | Same AOI | ~100–500 KB |

**Method:**
1. Build AOI polygon in EPSG:4326
2. Transform to source CRS
3. `rasterio.mask.mask(src, [aoi], crop=True)`
4. Save with LZW compression, original profile preserved

**Implementation:** `scripts/pixel_qa.py::create_sample_tif()`

---

## 7. Reproducibility

Run:

```bash
python scripts/pixel_qa.py

Outputs:

metadata/pixel_qa_ndvi.csv

metadata/pixel_qa_lst.csv

metadata/pixel_qa_builtup.csv

metadata/pixel_qa_summary.csv

data/interim/sample_ndvi.tif

data/interim/sample_builtup.tif

---

## 8. Known Limitations
Different resolutions: 10m (NDVI), 30m (LST), 100m (Built-up).
Statistics are not on the same grid.

Different CRS for Built-up: ESRI:54009 (Mollweide). Correlation
with LST uses polygon-level statistics (mean), not pixel-level pairing.

Temporal mismatch: NDVI (Aug 2026) vs LST (Apr 2025).

all_touched=False: Edge pixels not counted. Small neighborhoods
may have low coverage.

---

### Coverage Reporting — Two Modes

All pixel statistics use `all_touched=False` (default), meaning only pixels
whose **center** lies inside the polygon are counted. Pixels on the polygon
boundary are excluded.

**Consequence for n_nodata:**
- LST raster has 44.59% NoData overall (26,547,295 of 59,532,431 pixels)
- But inside neighborhoods: `n_nodata = 0` for all 375
- Reason: all NoData pixels are outside polygon interiors — in mountains,
  water bodies, and raster edges. Boundary pixels are excluded by
  `all_touched=False`.

**Boundary sensitivity:**
Running with `all_touched=True` would include edge pixels — but this
changes per-neighborhood n_total by ~1-2% and doesn't affect min/max/mean/std
meaningfully.

**Consistency:** All analysis in `master_table_v2/v3` uses the same
`all_touched=False` setting. QA results are consistent with the analysis.

---

## 9. Version History

| Version | Date | Author |
| v1.0 | 1405/08/03 | Hossein BeiKi |