"""
Master Neighborhood Table — final assembly.

Merges all neighborhood-level indicators into a single table keyed by
neighborhood ID.
"""
from pathlib import Path
from typing import List, Optional

import pandas as pd


def build_master_table(
    neighborhood_id_field: str,
    indicator_dfs: List[pd.DataFrame],
    output_path: Optional[Path] = None,
) -> pd.DataFrame:
    """
    Merge indicator DataFrames into a single Master Table.

    Parameters
    ----------
    neighborhood_id_field : str
        Column name shared across all indicator tables.
    indicator_dfs : list of pd.DataFrame
        Indicator tables, each keyed by neighborhood_id_field.
    output_path : Path, optional
        If provided, writes the master table as CSV.

    Returns
    -------
    pd.DataFrame
        Master table with one row per neighborhood.
    """
    master = None
    for df in indicator_dfs:
        if df is None or df.empty:
            continue
        if master is None:
            master = df.copy()
        else:
            master = master.merge(df, on=neighborhood_id_field, how="outer")

    if master is None:
        master = pd.DataFrame()

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        master.to_csv(output_path, index=False)

    return master


def validate_master_table(
    master: pd.DataFrame,
    max_missing_pct: float = 5.0,
) -> pd.DataFrame:
    """
    Validate the master table: missing values, dtypes, ranges.

    Returns a QA DataFrame with one row per column.
    """
    rows = []
    n = len(master)
    for col in master.columns:
        missing = int(master[col].isna().sum())
        pct = round(100 * missing / n, 2) if n > 0 else 0
        row = {
            "column":        col,
            "dtype":         str(master[col].dtype),
            "missing_count": missing,
            "missing_pct":   pct,
            "status":        "OK" if pct <= max_missing_pct else "HIGH_MISSING",
        }
        if pd.api.types.is_numeric_dtype(master[col]):
            row["min"] = master[col].min()
            row["max"] = master[col].max()
        rows.append(row)
    return pd.DataFrame(rows)
