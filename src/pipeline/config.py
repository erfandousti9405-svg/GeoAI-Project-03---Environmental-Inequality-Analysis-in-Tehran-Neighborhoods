"""
Pipeline Configuration — GeoAI Tehran.

Central place for paths, CRS, and reference settings used by the
raster-to-neighborhood pipeline.
"""
from pathlib import Path


# ============================================================
# Project root & data directories
# ============================================================
def find_project_root(marker: str = ".gitignore") -> Path:
    """Locate the project root by walking upward until marker is found."""
    current = Path(__file__).resolve()
    for parent in [current, *current.parents]:
        if (parent / marker).exists():
            return parent
    return Path(__file__).resolve().parents[2]


PROJECT_ROOT = find_project_root()
DATA_ROOT = PROJECT_ROOT / "data"
RAW = DATA_ROOT / "raw"
PROCESSED = DATA_ROOT / "processed"
INTERIM = DATA_ROOT / "interim"
METADATA_DIR = PROJECT_ROOT / "metadata"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
DOCS_DIR = PROJECT_ROOT / "docs"


# ============================================================
# CRS & analysis settings
# ============================================================
ANALYSIS_CRS = "EPSG:32639"
GEOGRAPHIC_CRS = "EPSG:4326"


# ============================================================
# Reference Years
# ============================================================
REFERENCE_YEAR_LANDSAT = 2025
REFERENCE_YEAR_SENTINEL = 2026
REFERENCE_YEAR_POPULATION = 2020
REFERENCE_YEAR_BUILTUP = 2020
REFERENCE_YEAR_DEM = 2015
REFERENCE_YEAR_STATUS = "OPEN"


# ============================================================
# Neighborhood reference
# ============================================================
NEIGHBORHOODS_PATH = PROCESSED / "tehran_neighborhoods_final.gpkg"
NEIGHBORHOOD_ID_FIELD = "code"


# ============================================================
# Raster paths
# ============================================================
RASTERS = {
    "landsat_st_b10": RAW / "landsat" / "landsat_st_b10.tif",
    "landsat_st_qa":  RAW / "landsat" / "landsat_st_qa.tif",
    "landsat_qa_px":  RAW / "landsat" / "landsat_qa_pixel.tif",
    "sentinel_b04":   RAW / "sentinel2" / "sentinel2_b04_10m.jp2",
    "sentinel_b08":   RAW / "sentinel2" / "sentinel2_b08_10m.jp2",
    "sentinel_scl":   RAW / "sentinel2" / "sentinel2_scl_20m.jp2",
    "worldpop":       RAW / "worldpop" / "worldpop_irn_2020_100m.tif",
    "ghsl_pop":       RAW / "ghsl" / "ghsl_pop_2020_100m.tif",
    "ghsl_built":     RAW / "ghsl" / "ghsl_built_2020_100m.tif",
    "dem":            RAW / "dem" / "copernicus_dem_glo30_n35e051.tif",
}


# ============================================================
# Team output paths
# ============================================================
GREEN_SPACE_INDICATORS = PROCESSED / "green_space_indicators.csv"
POP_HEAT_EXPOSURE = PROCESSED / "population_heat_exposure.csv"


# ============================================================
# Output paths
# ============================================================
MASTER_TABLE_OUT = METADATA_DIR / "master_table_v1.csv"
MASTER_TABLE_V2_OUT = METADATA_DIR / "master_table_v2.csv"
ZONAL_QA_OUT = METADATA_DIR / "zonal_qa.csv"
COVERAGE_QA_OUT = METADATA_DIR / "coverage_qa.csv"


def ensure_dirs() -> None:
    """Create required directories if missing."""
    for p in [RAW, PROCESSED, INTERIM, METADATA_DIR, OUTPUTS_DIR, DOCS_DIR]:
        p.mkdir(parents=True, exist_ok=True)