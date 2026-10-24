# Data Quality Notes — GeoAI Tehran

## Vector Green Layers — RESOLVED

**Date Resolved:** 2026-09-27
**Status:** RESOLVED

Corrected `_final.gpkg` files were provided by Ali Ghabakhloo and are
now in `data/processed/` with standard names:

| Layer | Count | Expected | Status |
|---|---|---|---|
| `tehran_forest.gpkg` | 864 | 864 | ✅ |
| `tehran_garden.gpkg` | 1832 | 1832 | ✅ |
| `tehran_park.gpkg` | 2620 | 2620 | ✅ |
| `tehran_grass.gpkg` | 2400 | 2400 | ✅ |

Overlap analysis was re-run on the corrected layers. Results:
- Pre-correction: 301 overlapping feature pairs (~2.86 million m²)
- Post-correction: 12 pairs with ~0 m² total area

The 12 remaining pairs are **boundary slivers** (shared edges between
adjacent polygons) — not actual area overlaps. They are reported for
completeness but do not affect downstream analysis.

---

## Other Open Items

See `open_items.csv` for pending items:
- Reference Year (OPEN — finalize after Mahan's dataset summary)
- Landsat and Sentinel level confirmation
- Temporal deviations for GHSL and DEM