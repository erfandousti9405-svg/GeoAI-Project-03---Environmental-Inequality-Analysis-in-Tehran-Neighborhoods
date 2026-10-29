"""
Master Neighborhood Table — final assembly with STRICT validation.

FIX (v3): All merges are LEFT-joins on `code` with explicit validation.
- No `outer` merge
- All input tables must have unique IDs
- All indicator IDs must exist in primary
- Merge must not change row count
"""
import pandas as pd
from pathlib import Path
from typing import List, Optional


def validate_unique_ids(df: pd.DataFrame, id_col: str, name: str) -> None:
    """Raise if ID column missing, has NaN, or has duplicates."""
    if id_col not in df.columns:
        raise ValueError(f"[{name}] Missing ID column: {id_col}")

    n_total = len(df)
    n_missing = int(df[id_col].isna().sum())
    n_unique = df[id_col].nunique()

    if n_missing > 0:
        raise ValueError(f"[{name}] {n_missing} missing IDs in {id_col}")
    if n_unique != n_total:
        raise ValueError(
            f"[{name}] {n_total - n_unique} duplicate IDs in {id_col}"
        )

    print(f"[OK] {name}: {n_total} rows, all IDs unique")


def build_master_table(
    neighborhood_id_field: str,
    primary_df: pd.DataFrame,
    indicator_dfs: List[pd.DataFrame],
    output_path: Optional[Path] = None,
) -> pd.DataFrame:
    """
    Build master table via LEFT-join with strict validation.
    """
    id_col = neighborhood_id_field

    # 1. Validate primary
    validate_unique_ids(primary_df, id_col, "primary")

    # 2. Validate all indicators
    for i, df in enumerate(indicator_dfs, 1):
        validate_unique_ids(df, id_col, f"indicator_{i}")

    # 3. Check for orphan rows
    primary_ids = set(primary_df[id_col])
    for i, df in enumerate(indicator_dfs, 1):
        df_ids = set(df[id_col])
        orphans = df_ids - primary_ids
        if orphans:
            raise ValueError(
                f"[indicator_{i}] {len(orphans)} IDs not in primary: "
                f"{list(orphans)[:5]}"
            )
        print(f"[OK] indicator_{i}: all IDs found in primary")

    # 4. Merge with one_to_one validation
    master = primary_df.copy()
    n_before = len(master)

    for i, df in enumerate(indicator_dfs, 1):
        master = master.merge(
            df,
            on=id_col,
            how="left",
            validate="one_to_one",
            suffixes=("", f"_dup{i}"),
        )
        if len(master) != n_before:
            raise ValueError(
                f"indicator_{i}: row count changed {n_before} -> {len(master)}"
            )

    # 5. Final checks
    if master[id_col].duplicated().any():
        raise ValueError("Final table has duplicate IDs")

    print(f"[OK] Master table: {master.shape}")

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        master.to_csv(output_path, index=False)
        print(f"[OK] Saved: {output_path}")

    return master


def validate_master_table(
    master: pd.DataFrame,
    max_missing_pct: float = 5.0,
) -> pd.DataFrame:
    """Per-column QA summary."""
    rows = []
    n = len(master)
    for col in master.columns:
        missing = int(master[col].isna().sum())
        pct = round(100 * missing / n, 2) if n > 0 else 0
        row = {
            "column": col,
            "dtype": str(master[col].dtype),
            "missing_count": missing,
            "missing_pct": pct,
            "status": "OK" if pct <= max_missing_pct else "HIGH_MISSING",
        }
        if pd.api.types.is_numeric_dtype(master[col]):
            row["min"] = master[col].min()
            row["max"] = master[col].max()
        rows.append(row)
    return pd.DataFrame(rows)
