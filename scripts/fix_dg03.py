"""
Fix DG-03 in methodology.md — set Reference Year to LOCKED.

Reads and writes with UTF-8 encoding. Uses exact string match.
"""
from pathlib import Path

PATH = Path(r"E:\Hossein\WGS\WGS03\docs\methodology.md")

content = PATH.read_text(encoding="utf-8")
print(f"File size: {len(content):,} chars")
print(f"PENDING occurrences before: {content.count('PENDING')}")

replacements = [
    (
        "- **Status:** PENDING (awaiting final team confirmation)",
        "- **Status:** LOCKED (confirmed 1405/08/05)"
    ),
    (
        "- **Deviation:** Sentinel-2 acquisition (2026-08-29) deviates by +1 year from reference year.",
        "- **Rationale:** LST is the primary analytical target and comes from Landsat 2025. NDVI from Sentinel 2026 is used as a supporting/exploratory layer."
    ),
    (
        "- **Note:** Final decision will be locked during Integration phase.",
        "- **Limitation:** NDVI-LST analyses are reported as **exploratory**, not as simultaneous observations. Documented in LIM-02."
    ),
]

n_replaced = 0
for old, new in replacements:
    if old in content:
        content = content.replace(old, new, 1)
        n_replaced += 1
        print(f"[OK] Replaced: {old[:60]}...")
    else:
        print(f"[MISS] Not found: {old[:60]}...")

PATH.write_text(content, encoding="utf-8")
print(f"\n[DONE] {n_replaced}/3 replacements")

# Verify
final = PATH.read_text(encoding="utf-8")
n_pending = final.count("PENDING")
print(f"\nPENDING occurrences after: {n_pending}")
if n_pending == 0:
    print("[OK] PENDING removed successfully")
else:
    print("[WARN] PENDING still present — check manually")
    # Show context
    idx = final.find("PENDING")
    if idx >= 0:
        print(f"Context: ...{final[max(0,idx-80):idx+80]}...")
