"""
Master script — runs all analysis tasks in sequence.

Usage (from project root):
    python scripts/run_all_tasks.py
"""
import subprocess
import sys
from pathlib import Path
from datetime import datetime

# Auto-detect project root from this file's location
PROJECT_ROOT = Path(__file__).resolve().parent.parent
PYTHON = sys.executable

TASKS = [
    ("fix_dem.py",                    "Fix DEM alignment"),
    ("elevation_analysis.py",         "Elevation bands + partial correlations"),
    ("task4_ndvi_lst.py",             "NDVI-LST relationship"),
    ("task5_builtup_lst.py",          "Built-up-LST relationship"),
    ("task6_distribution.py",         "Distribution analysis"),
    ("task7_critical.py",             "Critical neighborhoods"),
    ("task8_correlation_matrix.py",   "Correlation matrix"),
    ("task9_10_morans_i.py",          "Spatial autocorrelation (Moran's I)"),
    ("task11_maps.py",                "Final maps"),
]


def main():
    start = datetime.now()
    print("=" * 70)
    print("GEOAI TEHRAN — RUN ALL TASKS")
    print("=" * 70)
    print(f"Started: {start.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Python: {PYTHON}")
    print(f"Total tasks: {len(TASKS)}")
    print()

    failed = []
    for i, (script, description) in enumerate(TASKS, 1):
        script_path = PROJECT_ROOT / "scripts" / script

        print()
        print("=" * 70)
        print(f"TASK {i}/{len(TASKS)}: {description}")
        print(f"Script: {script}")
        print("=" * 70)

        if not script_path.exists():
            print(f"[FAIL] Script not found: {script_path}")
            failed.append(script)
            continue

        try:
            subprocess.run(
                [PYTHON, str(script_path)],
                cwd=str(PROJECT_ROOT),
                check=True,
            )
            print(f"[OK] {script} completed")
        except subprocess.CalledProcessError as e:
            print(f"[FAIL] {script} (exit code {e.returncode})")
            failed.append(script)
        except Exception as e:
            print(f"[ERROR] {script}: {e}")
            failed.append(script)

    end = datetime.now()
    duration = (end - start).total_seconds()

    print()
    print("=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)
    print(f"Duration: {duration:.1f} seconds")
    print(f"Successful: {len(TASKS) - len(failed)}/{len(TASKS)}")

    if failed:
        print(f"\nFailed scripts:")
        for s in failed:
            print(f"  - {s}")
        sys.exit(1)
    else:
        print(f"\nAll tasks completed successfully.")
    print("=" * 70)


if __name__ == "__main__":
    main()