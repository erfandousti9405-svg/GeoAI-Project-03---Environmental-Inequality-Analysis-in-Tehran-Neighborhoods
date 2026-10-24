"""
Population Indicators — WorldPop 2020 (100 m).

Output at neighborhood level:
- Sum of population
- Population density (population per km²)
"""
from pathlib import Path
from typing import Literal, Optional

import rioxarray  # noqa: F401
import xarray as xr


def load_population(
    pop_path: Path,
    source: Literal["worldpop", "ghsl"] = "worldpop",
) -> xr.DataArray:
    """Load a population raster as a DataArray."""
    pop = rioxarray.open_rasterio(pop_path, masked=True).squeeze()
    pop.name = "population"
    pop.attrs.update({
        "units": "people_per_pixel",
        "source": source,
    })
    return pop


def population_sum(
    population: xr.DataArray,
    neighborhood_polygons,
    id_field: Optional[str] = None,
    output_path: Optional[Path] = None,
):
    """
    Compute total population and density per neighborhood.

    Returns DataFrame with columns:
        [id_field, pop_sum, pop_density_per_km2]
    """
    import geopandas as gpd
    import pandas as pd
    from rasterstats import zonal_stats as rstats_zonal

    if isinstance(neighborhood_polygons, (str, Path)):
        neigh = gpd.read_file(neighborhood_polygons)
    else:
        neigh = neighborhood_polygons

    # Detect ID field
    if id_field and id_field in neigh.columns:
        ids = neigh[id_field].values
    else:
        id_field = "id"
        ids = neigh.index.values

    # ---- Compute area in METRIC CRS (EPSG:32639) BEFORE reprojecting ----
    if neigh.crs is None:
        raise ValueError("Neighborhood polygons must have a CRS set")

    neigh_metric = neigh.to_crs(epsg=32639)
    neigh_areas_m2 = neigh_metric.geometry.area.values

    # ---- Reproject to population CRS for zonal stats only ----
    if str(neigh.crs) != str(population.rio.crs):
        neigh_for_raster = neigh.to_crs(population.rio.crs)
    else:
        neigh_for_raster = neigh

    # Zonal sum of population
    stats = rstats_zonal(
        vectors=neigh_for_raster.geometry,
        raster=population.values,
        affine=population.rio.transform(),
        stats=["sum"],
        nodata=population.rio.nodata,
    )
    pop_sum = [s.get("sum", 0) or 0 for s in stats]

    # pop_density_per_km2 = pop_sum / area_km2
    pop_density = [
        (p / (a / 1e6)) if a > 0 else 0
        for p, a in zip(pop_sum, neigh_areas_m2)
    ]

    df = pd.DataFrame({
        id_field: ids,
        "pop_sum": pop_sum,
        "pop_density_per_km2": pop_density,
    })

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)

    return df