"""
Master Pipeline Runner — GeoAI Tehran.

Run all steps with one command:
    python src/run_all.py

Steps:
1. Check inputs
2. Generate LST raster (if missing)
3. Generate NDVI raster (if missing)
4. Load neighborhoods
5. Zonal statistics (LST, NDVI, Built-up, Population)
6. Load team outputs (Ali + Soheil)
7. Build Master Table v2
8. Automated QA
"""
import sys
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import geopandas as gpd

from pipeline import config
from pipeline import ndvi, lst, population, zonal, master_table, qa


def header(n, title):
    print()
    print("=" * 72)
    print(f"STEP {n}: {title}")
    print("=" * 72)


def main():
    start = datetime.now()
    print("GeoAI Tehran — Full Pipeline")
    print(f"Started:      {start.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Project root: {config.PROJECT_ROOT}")

    config.ensure_dirs()
    ID = config.NEIGHBORHOOD_ID_FIELD

    # STEP 1 — Inputs
    header(1, "Check input data")
    missing = []
    for name, path in config.RASTERS.items():
        if not Path(path).exists():
            missing.append(f"Raster: {name} → {path}")
    for name, path in [
        ("Neighborhoods", config.NEIGHBORHOODS_PATH),
        ("Green Space", config.GREEN_SPACE_INDICATORS),
        ("Heat Exposure", config.POP_HEAT_EXPOSURE),
    ]:
        if not Path(path).exists():
            missing.append(f"{name} → {path}")
    if missing:
        print("[FAIL] Missing:")
        for m in missing:
            print(f"  - {m}")
        sys.exit(1)
    print("[OK] All inputs present")

    # STEP 2 — LST
    header(2, "Generate LST raster")
    lst_path = config.INTERIM / "lst_landsat_celsius.tif"
    if lst_path.exists():
        print(f"[SKIP] Already exists: {lst_path.name}")
    else:
        lst.compute_lst(
            st_b10_path=config.RASTERS["landsat_st_b10"],
            qa_pixel_path=config.RASTERS["landsat_qa_px"],
            output_path=lst_path, to_celsius=True,
        )
        print(f"[OK] Generated: {lst_path.name}")

    # STEP 3 — NDVI
    header(3, "Generate NDVI raster")
    ndvi_path = config.INTERIM / "ndvi_sentinel2.tif"
    if ndvi_path.exists():
        print(f"[SKIP] Already exists: {ndvi_path.name}")
    else:
        ndvi.compute_ndvi(
            b04_path=config.RASTERS["sentinel_b04"],
            b08_path=config.RASTERS["sentinel_b08"],
            scl_path=config.RASTERS["sentinel_scl"],
            output_path=ndvi_path,
        )
        print(f"[OK] Generated: {ndvi_path.name}")

    # STEP 4 — Neighborhoods
    header(4, "Load neighborhoods")
    neigh = gpd.read_file(config.NEIGHBORHOODS_PATH)
    print(f"[OK] {len(neigh)} neighborhoods, CRS={neigh.crs}")

    # STEP 5 — Zonal stats
    header(5, "Zonal statistics")
    lst_stats = zonal.zonal_stats(
        raster_path=lst_path, polygons=neigh,
        stats=["mean", "median", "min", "max", "std", "count"],
        id_field=ID, prefix="lst",
    )
    ndvi_stats = zonal.zonal_stats(
        raster_path=ndvi_path, polygons=neigh,
        stats=["mean", "median", "min", "max", "std", "count"],
        id_field=ID, prefix="ndvi",
    )
    builtup_stats = zonal.zonal_stats(
        raster_path=config.RASTERS["ghsl_built"], polygons=neigh,
        stats=["mean", "sum"], id_field=ID, prefix="builtup",
    )
    pop_raster = population.load_population(config.RASTERS["worldpop"])
    pop_stats = population.population_sum(
        population=pop_raster, neighborhood_polygons=neigh, id_field=ID,
    )
    print(f"[OK] LST:      {lst_stats.shape}")
    print(f"[OK] NDVI:     {ndvi_stats.shape}")
    print(f"[OK] Built-up: {builtup_stats.shape}")
    print(f"[OK] Pop:      {pop_stats.shape}")

    # STEP 6 — Team outputs
    header(6, "Load team outputs")
    ali = pd.read_csv(config.GREEN_SPACE_INDICATORS)
    ali = ali[[
        "code", "NAME_MAHAL", "reg_no", "neighborhood_area_m2",
        "park_area_m2", "forest_area_m2", "garden_area_m2", "grass_area_m2",
        "green_space_area_m2", "green_space_pct",
    ]]
    ali = ali.merge(pop_stats[[ID, "pop_sum"]], on=ID, how="left")
    ali["green_per_capita_m2"] = (
        ali["green_space_area_m2"] /
        ali["pop_sum"].replace(0, float("nan"))
    )
    ali = ali.drop(columns=["pop_sum"])

    soheil = pd.read_csv(config.POP_HEAT_EXPOSURE)
    soheil["pop_round"] = soheil["population_total"].round(3)
    mapping = pop_stats[[ID, "pop_sum"]].copy()
    mapping["pop_round"] = mapping["pop_sum"].round(3)
    soheil = soheil.merge(mapping[[ID, "pop_round"]], on="pop_round", how="left")
    soheil = soheil.rename(columns={ID: "code", "mean_lst": "mean_lst_soheil"})
    soheil = soheil.drop(columns=["neighborhood_id", "area_km2",
                                  "population_total", "pop_round"])
    soheil = soheil[["code", "pop_weighted_heat_exposure", "mean_lst_soheil",
                     "density_class", "lst_class", "exposure_class", "hotspot"]]
    print(f"[OK] Ali:    {ali.shape}")
    print(f"[OK] Soheil: {soheil.shape}")

    # STEP 7 — Master Table
    header(7, "Build Master Table v2")
    master = master_table.build_master_table(
        neighborhood_id_field=ID,
        indicator_dfs=[lst_stats, ndvi_stats, builtup_stats, pop_stats, ali, soheil],
        output_path=config.MASTER_TABLE_V2_OUT,
    )
    print(f"[OK] Shape: {master.shape}")
    print(f"[OK] Saved: {config.MASTER_TABLE_V2_OUT}")

    # STEP 8 — QA
    header(8, "Automated QA")
    qa.run_full_qa(master, config.METADATA_DIR, id_col=ID)

    # Done
    end = datetime.now()
    print()
    print("=" * 72)
    print(f"PIPELINE COMPLETE — {((end - start).total_seconds()):.1f}s")
    print("=" * 72)


if __name__ == "__main__":
    main()
