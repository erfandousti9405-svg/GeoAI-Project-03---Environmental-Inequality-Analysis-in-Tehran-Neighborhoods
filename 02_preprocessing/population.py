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
    """
    Load a population raster as a DataArray.

    Parameters
    ----------
    pop_path : Path
        Path to WorldPop or GHSL POP raster.
    source : {"worldpop", "ghsl"}
        Documentation tag for provenance.

    Returns
    -------
    xr.DataArray
        Population counts per pixel.
    """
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
    output_path: Optional[Path] = None,
):
    """
    Compute total population and density per neighborhood.

    Requires population DataArray and polygons to be in the same metric CRS.
    """
    import geopandas as gpd
    import pandas as pd
    from rasterstats import zonal_stats as rstats_zonal

    if isinstance(neighborhood_polygons, (str, Path)):
        neigh = gpd.read_file(neighborhood_polygons)
    else:
        neigh = neighborhood_polygons

    if neigh.crs and str(neigh.crs) != str(population.rio.crs):
        neigh = neigh.to_crs(population.rio.crs)

    neigh_areas_m2 = neigh.geometry.area

    stats = rstats_zonal(
        vectors=neigh.geometry,
        raster=population.values,
        affine=population.rio.transform(),
        stats=["sum"],
        nodata=population.rio.nodata,
    )
    pop_sum = [s.get("sum", 0) or 0 for s in stats]

    df = pd.DataFrame({
        "pop_sum": pop_sum,
        "neigh_area_m2": neigh_areas_m2.values,
    })
    df["pop_density_per_km2"] = (df["pop_sum"] / (df["neigh_area_m2"] / 1e6))

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)

    return df
