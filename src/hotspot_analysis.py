"""تعریف Hotspot + بررسی اختلاف ۴۹ موردی با جدول حسین"""
import os, numpy as np, pandas as pd
from config import PATHS, COLS, HOTSPOT_METHODS

def apply_hotspot(df, method_cfg):
    if method_cfg["type"] == "percentile":
        thr = np.nanpercentile(df["lst_weighted_mean"], method_cfg["value"])
        return (df["lst_weighted_mean"] >= thr).astype(int), f"LST >= P{method_cfg['value']} ({thr:.2f})"
    if method_cfg["type"] == "mean_std":
        m, s = df["lst_weighted_mean"].mean(), df["lst_weighted_mean"].std()
        thr = m + method_cfg["value"] * s
        return (df["lst_weighted_mean"] >= thr).astype(int), f"LST >= mean+{method_cfg['value']}std ({thr:.2f})"
    if method_cfg["type"] == "combined":
        lst_thr = np.nanpercentile(df["lst_weighted_mean"], method_cfg["lst_pct"])
        pop_thr = np.nanpercentile(df["pop_total_worldpop"], method_cfg["pop_pct"])
        flag = ((df["lst_weighted_mean"] >= lst_thr) & (df["pop_total_worldpop"] >= pop_thr)).astype(int)
        return flag, f"LST>=P{method_cfg['lst_pct']} & Pop>=P{method_cfg['pop_pct']}"
    raise ValueError(method_cfg["type"])

def main():
    df = pd.read_csv(os.path.join(PATHS["output_dir"], "heat_exposure_validated.csv"))

    if not os.path.exists(PATHS["hossein_master"]):
        print("جدول حسین یافت نشد — فقط محاسبه Hotspot انجام می‌شود.")
        for name, cfg in HOTSPOT_METHODS.items():
            flag, desc = apply_hotspot(df, cfg)
            print(f"{name}: {flag.sum()} hotspot | {desc}")
        return

    master = pd.read_csv(PATHS["hossein_master"])
    merged = df.merge(
        master[[COLS["code"], COLS["hotspot"]]],
        on=COLS["code"], how="inner"
    )
    print(f"تعداد ردیف مشترک: {len(merged)}")

    best = None
    report_lines = ["# گزارش تحلیل Hotspot\n"]
    for name, cfg in HOTSPOT_METHODS.items():
        flag, desc = apply_hotspot(merged, cfg)
        diff = (flag != merged[COLS["hotspot"]].astype(int))
        n_diff = int(diff.sum())
        report_lines.append(f"- **{name}** — {desc} | اختلاف: {n_diff}")
        if best is None or n_diff < best[1]:
            best = (name, n_diff, flag, desc)

    name, n_diff, flag, desc = best
    merged["hotspot_calc"] = flag
    merged["hotspot_diff"] = (flag != merged[COLS["hotspot"]].astype(int))
    diff_df = merged[merged["hotspot_diff"]]
    diff_df.to_csv(os.path.join(PATHS["output_dir"], "hotspot_diff.csv"), index=False)

    report_lines.append(f"\n## بهترین تطابق: **{name}** ({desc}) — {n_diff} اختلاف\n")
    if not diff_df.empty:
        report_lines.append("### محله‌های دارای اختلاف")
        for _, r in diff_df.iterrows():
            report_lines.append(
                f"- `{r[COLS['code']]}` {r[COLS['name']]}: calc={r['hotspot_calc']}, "
                f"hossein={int(r[COLS['hotspot']])}, LST={r['lst_weighted_mean']:.2f}"
            )

    with open(os.path.join(PATHS["output_dir"], "hotspot_diff_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    print(f"[✓] گزارش: hotspot_diff_report.md — اختلاف: {n_diff}")

if __name__ == "__main__":
    main()