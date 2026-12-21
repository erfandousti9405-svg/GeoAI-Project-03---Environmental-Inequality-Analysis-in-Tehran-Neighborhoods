# Green-space union EQI recomputation — DRAFT

Rows: 375, unique codes: 375. Changed green-space percentages: 23 neighborhoods. Source master v2/EQI old green-space values replaced by union.

## Method
Min-max across 375 neighborhoods for NDVI (+), LST (-), builtup_pct (-), green_space_pct union (+). Equal weights 0.25 each. Entropy weights recomputed from corrected min-max data (not inherited from v1): NDVI 0.25555811, LST 0.07213285, Built-up 0.12209903, Green 0.55021000. Disadvantage = 1-EQI. Rank 1=best EQI. Critical quartile: rank > 281.25, i.e. ranks 282–375 (94 neighborhoods).

## Changes
Equal EQI changed (>1e-9) in 23 neighborhoods; Entropy EQI changed in 375 neighborhoods. Equal max absolute score change 0.007882; Entropy max 0.017341. Rank changes equal 23, entropy 41.

## Pending checks
1. Verify original source green-space union method and QA with Ali.
2. Confirm Built-up GHSL semantics and NDVI acquisition date.
3. Re-run Global Moran and LISA using final EQI and same permutation/FDR settings as Mahan; earlier maps invalid for revised EQI.
4. Heat priority is PROXY (simple LST + density); 22 LST NoData must stay gray, 280 low coverage warnings. The 8–9 vs 30–39 LST inconsistency must be resolved before scientific claim.
5. GeoPackage generated

These are recalculated candidate outputs, not approved FINAL.
