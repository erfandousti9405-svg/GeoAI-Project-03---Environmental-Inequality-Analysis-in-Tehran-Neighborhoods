# NDVI acquisition date — evidence review

**Task owner:** Mahan Mahjoub (raster QA), Hossein Beiki (metadata/master table). **Integration:** Project coordination.

**Best-supported documented acquisition date: 2026-08-29 (provisional; not independently verified against the original Sentinel-2 product metadata).**

## Evidence
- `QA_Raster_Report.txt`: Sentinel-2 MSI L2A (B04+B08); acquisition 2026-08-29.
- `pixel_qa_methods.md`: tile T39SWV; acquisition 2026-08-29 (14:16 UTC).
- `01_spatial_metadata (2).ipynb` and other notebook versions: `acquisition_date: 2026-08-29`.
- `sample_ndvi.tif` raster tag: `T39SWV_20260829T071619 (2026-08-29)`.

## Important discrepancy
The tile/product timestamp embedded in the sample raster (`071619`) differs from the hour (`14:16 UTC`) documented in `pixel_qa_methods.md`. A separate 2026-02-20 date was previously reported but its originating source has not been reconciled. Do not assert an exact acquisition hour or call the date conclusively verified until original source product metadata is checked.

## Immediate map label
`NDVI — Sentinel-2 (documented acquisition: 2026-08-29; source metadata verification pending)`.

## Release status
**Ready with Notes** for documentation/QA, **not** final proof of acquisition date.
