"""
Quality Assurance module for neighborhood-level indicators.

Checks:
1. Exact count (375 neighborhoods)
2. Unique IDs
3. Missing values
4. Out-of-range values (per-indicator scientific bounds)

Outputs:
- qa_neighborhoods.csv          (per-neighborhood flags)
- qa_neighborhoods_report.txt   (human-readable summary)
"""
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Optional, Tuple


EXPECTED_COUNT = 375

# Scientific ranges for Tehran
EXPECTED_RANGES: Dict[str, Tuple[float, float]] = {
    "lst_mean":                    (15.0, 55.0),
    "lst_median":                  (15.0, 55.0),
    "lst_min":                     (10.0, 40.0),
    "lst_max":                     (25.0, 65.0),
    "lst_std":                     (0.0, 10.0),
    "ndvi_mean":                   (-0.3, 1.0),
    "ndvi_median":                 (-0.3, 1.0),
    "ndvi_min":                    (-1.0, 0.5),
    "ndvi_max":                    (0.0, 1.0),
    "ndvi_std":                    (0.0, 1.0),
    "builtup_mean":                (0.0, 10_000.0),
    "builtup_sum":                 (0.0, 1e10),
    "pop_sum":                     (0.0, np.inf),
    "pop_density_per_km2":         (0.0, 200_000.0),
    "green_space_pct":             (0.0, 100.0),
    "green_per_capita_m2":         (0.0, np.inf),
    "pop_weighted_heat_exposure":  (15.0, 55.0),
    "mean_lst_soheil":             (15.0, 55.0),
}


def validate_count(df: pd.DataFrame, expected: int = EXPECTED_COUNT) -> dict:
    actual = len(df)
    return {
        "check": "Count",
        "expected": expected,
        "actual": actual,
        "status": "PASS" if actual == expected else "FAIL",
        "details": f"{actual} neighborhoods" if actual == expected
                   else f"Expected {expected}, got {actual}",
    }


def validate_unique_ids(df: pd.DataFrame, id_col: str = "code") -> dict:
    if id_col not in df.columns:
        return {"check": "Unique IDs", "status": "FAIL",
                "details": f"Column '{id_col}' not found"}
    dups = int(df[id_col].duplicated().sum())
    return {
        "check": "Unique IDs",
        "status": "PASS" if dups == 0 else "FAIL",
        "details": f"{dups} duplicate IDs" if dups > 0 else "All unique",
    }


def validate_missing(df: pd.DataFrame) -> dict:
    total = df.size
    missing = int(df.isna().sum().sum())
    by_col = {c: int(n) for c, n in df.isna().sum().items() if n > 0}
    return {
        "check": "Missing Values",
        "total_cells": total,
        "missing": missing,
        "missing_pct": round(100 * missing / total, 4),
        "status": "PASS" if missing == 0 else "WARN",
        "details": f"{missing} / {total} cells missing",
        "missing_by_col": by_col,
    }


def validate_ranges(df: pd.DataFrame,
                    ranges: Optional[dict] = None) -> dict:
    ranges = ranges or EXPECTED_RANGES
    violations = []
    for col, (min_val, max_val) in ranges.items():
        if col not in df.columns:
            continue
        s = df[col].dropna()
        if s.empty:
            continue
        below = int((s < min_val).sum())
        above = int((s > max_val).sum())
        if below > 0 or above > 0:
            violations.append({
                "column": col,
                "expected": f"[{min_val}, {max_val}]",
                "actual_min": round(float(s.min()), 4),
                "actual_max": round(float(s.max()), 4),
                "below_count": below,
                "above_count": above,
                "total_violations": below + above,
            })
    return {
        "check": "Range Validation",
        "columns_checked": len(ranges),
        "violations_count": len(violations),
        "status": "PASS" if not violations else "WARN",
        "violations": violations,
    }


def per_neighborhood_qa(df: pd.DataFrame,
                        id_col: str = "code",
                        ranges: Optional[dict] = None) -> pd.DataFrame:
    ranges = ranges or EXPECTED_RANGES
    qa = pd.DataFrame({id_col: df[id_col]})
    qa["has_missing"] = df.isna().any(axis=1)
    qa["n_missing"] = df.isna().sum(axis=1)

    for col, (min_val, max_val) in ranges.items():
        if col not in df.columns:
            continue
        qa[f"flag_{col}"] = (
            (df[col] < min_val) | (df[col] > max_val) | df[col].isna()
        )

    flag_cols = [c for c in qa.columns if c.startswith("flag_")]
    qa["any_flag"] = qa[flag_cols].any(axis=1) if flag_cols else False
    qa["n_flags"] = qa[flag_cols].sum(axis=1) if flag_cols else 0
    return qa


def run_full_qa(master: pd.DataFrame,
                output_dir: Path,
                id_col: str = "code") -> dict:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    results = {
        "count": validate_count(master),
        "unique_ids": validate_unique_ids(master, id_col),
        "missing": validate_missing(master),
        "ranges": validate_ranges(master),
    }

    overall = "PASS" if all(
        results[k]["status"] == "PASS"
        for k in ["count", "unique_ids"]
    ) else "FAIL"

    qa_per = per_neighborhood_qa(master, id_col)
    qa_per.to_csv(output_dir / "qa_neighborhoods.csv", index=False)

    # Report
    L = []
    L.append("=" * 72)
    L.append("QA REPORT — NEIGHBORHOOD-LEVEL MASTER TABLE")
    L.append("=" * 72)
    L.append(f"\nOverall Status: {overall}\n")

    L.append("-" * 72)
    L.append("1. COUNT CHECK")
    L.append("-" * 72)
    c = results["count"]
    L.append(f"  Status:   {c['status']}")
    L.append(f"  Expected: {c['expected']}")
    L.append(f"  Actual:   {c['actual']}")
    L.append(f"  Details:  {c['details']}\n")

    L.append("-" * 72)
    L.append("2. UNIQUE IDs CHECK")
    L.append("-" * 72)
    u = results["unique_ids"]
    L.append(f"  Status:  {u['status']}")
    L.append(f"  Details: {u['details']}\n")

    L.append("-" * 72)
    L.append("3. MISSING VALUES CHECK")
    L.append("-" * 72)
    m = results["missing"]
    L.append(f"  Status:      {m['status']}")
    L.append(f"  Total cells: {m['total_cells']:,}")
    L.append(f"  Missing:     {m['missing']:,} ({m['missing_pct']}%)")
    if m["missing_by_col"]:
        L.append("  Columns with missing:")
        for col, n in m["missing_by_col"].items():
            L.append(f"    - {col}: {n}")
    L.append("")

    L.append("-" * 72)
    L.append("4. RANGE VALIDATION")
    L.append("-" * 72)
    r = results["ranges"]
    L.append(f"  Status:          {r['status']}")
    L.append(f"  Columns checked: {r['columns_checked']}")
    L.append(f"  Violations:      {r['violations_count']}")
    if r["violations"]:
        L.append("\n  Out-of-range columns:")
        for v in r["violations"]:
            L.append(f"    {v['column']}:")
            L.append(f"      Expected:  {v['expected']}")
            L.append(f"      Actual:    [{v['actual_min']}, {v['actual_max']}]")
            L.append(f"      Violations: {v['total_violations']} "
                     f"(below: {v['below_count']}, above: {v['above_count']})")
    L.append("")

    L.append("-" * 72)
    L.append("5. PER-NEIGHBORHOOD FLAGS")
    L.append("-" * 72)
    L.append(f"  Neighborhoods with any flag: {int(qa_per['any_flag'].sum())}")
    L.append(f"  Total individual flags:      {int(qa_per['n_flags'].sum())}")
    if qa_per["any_flag"].any():
        ids = qa_per.loc[qa_per["any_flag"], id_col].tolist()
        L.append(f"  Flagged IDs: {ids[:20]}{'...' if len(ids) > 20 else ''}")
    L.append("\n" + "=" * 72)
    L.append("END OF REPORT")
    L.append("=" * 72)

    text = "\n".join(L)
    (output_dir / "qa_neighborhoods_report.txt").write_text(text, encoding="utf-8")
    print(text)
    print(f"\n[OK] Saved: {output_dir / 'qa_neighborhoods.csv'}")
    print(f"[OK] Saved: {output_dir / 'qa_neighborhoods_report.txt'}")

    return results