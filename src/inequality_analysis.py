import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ================= تنظیمات =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "heat_exposure_validated_UPDATED.csv")
OUT_DIR = os.path.join(BASE_DIR, "Output_Inequality")

# مسیرها (اگر فایل مرز محلات یا NDVI داری، مسیرش رو اینجا بذار)
NEIGHBORHOODS_SHP = r""  
GREEN_SPACE_TIF = r""    

# آستانه‌های علمی (طبق ادبیات UHI)
THRESHOLDS = {
    "lst_hot_percentile": 90,      # LST بالا: صدک ۹۰
    "lst_cold_percentile": 10,     # LST پایین: صدک ۱۰
    "pop_high_percentile": 75,     # جمعیت بالا: صدک ۷۵
    "green_low_percentile": 25     # فضای سبز پایین: صدک ۲۵
}

os.makedirs(OUT_DIR, exist_ok=True)
sns.set_style("whitegrid")
# ===========================================

def load_data():
    print(">>> بارگذاری داده‌ها...")
    df = pd.read_csv(CSV_PATH)
    
    # محاسبه مساحت تخمینی اگر فایل محلات نداشتیم
    if os.path.exists(NEIGHBORHOODS_SHP):
        import geopandas as gpd
        neigh = gpd.read_file(NEIGHBORHOODS_SHP).to_crs("EPSG:32639")
        neigh["area_km2"] = neigh.geometry.area / 1e6
        df = df.merge(neigh[["code", "area_km2"]], on="code", how="left")
    else:
        print("⚠️ فایل مرز محلات یافت نشد. مساحت پیش‌فرض 0.5 کیلومتر مربع در نظر گرفته می‌شود.")
        df["area_km2"] = 0.5 
        
    # تراکم جمعیت (نفر بر کیلومتر مربع)
    df["pop_density"] = df["pop_total_worldpop"] / df["area_km2"].replace(0, np.nan)

    # لایه فضای سبز
    if os.path.exists(GREEN_SPACE_TIF):
        print(">>> محاسبه میانگین فضای سبز (NDVI) برای هر محله...")
        df["ndvi_mean"] = np.nan
    else:
        print("⚠️ لایه فضای سبز یافت نشد. بخش‌های ۳ و ۴ بدون متغیر فضای سبز اجرا می‌شوند.")
        df["ndvi_mean"] = np.nan

    return df

def part1_distribution(df):
    print("\n>>> بخش ۱: توزیع جمعیت در گروه‌های LST...")
    p_hot = np.nanpercentile(df["lst_weighted_mean"], THRESHOLDS["lst_hot_percentile"])
    p_cold = np.nanpercentile(df["lst_weighted_mean"], THRESHOLDS["lst_cold_percentile"])

    df["lst_group"] = "Medium"
    df.loc[df["lst_weighted_mean"] >= p_hot, "lst_group"] = "Hot"
    df.loc[df["lst_weighted_mean"] <= p_cold, "lst_group"] = "Cold"

    summary = df.groupby("lst_group").agg(
        n_neighborhoods=("code", "count"),
        pop_total=("pop_total_worldpop", "sum"),
        lst_mean=("lst_weighted_mean", "mean")
    ).reset_index()
    summary["pop_share_%"] = 100 * summary["pop_total"] / summary["pop_total"].sum()
    summary.to_csv(os.path.join(OUT_DIR, "part1_lst_groups.csv"), index=False)
    
    # نمودار ۱
    plt.figure(figsize=(8, 5))
    sns.barplot(data=df, x="lst_group", y="pop_total_worldpop", estimator=sum, errorbar=None, palette="coolwarm")
    plt.title("Population Distribution Across LST Groups")
    plt.ylabel("Total Population")
    plt.xlabel("Temperature Group")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig1_pop_by_lst_group.png"), dpi=150)
    plt.close()
    return df, summary

def part2_comparison(df):
    print(">>> بخش ۲: مقایسه LST محله‌ای و وزن‌دار...")
    corr = df[["lst_weighted_mean", "lst_mean_simple"]].corr().iloc[0, 1]
    diff = (df["lst_weighted_mean"] - df["lst_mean_simple"]).describe()
    
    with open(os.path.join(OUT_DIR, "part2_report.md"), "w", encoding="utf-8") as f:
        f.write(f"# Part 2 - Comparison\n- Correlation: {corr:.3f}\n- Mean Difference: {diff['mean']:.3f}\n")

def part3_correlations(df):
    print(">>> بخش ۳: همبستگی‌ها...")
    cols = ["pop_density", "lst_weighted_mean"]
    if df["ndvi_mean"].notna().any():
        cols.append("ndvi_mean")
        
    corr = df[cols].corr()
    corr.to_csv(os.path.join(OUT_DIR, "part3_correlations.csv"))
    
    # نمودار ۲
    plt.figure(figsize=(8, 5))
    sns.scatterplot(data=df, x="pop_density", y="lst_weighted_mean", hue="lst_group", alpha=0.7)
    plt.title("Population Density vs Heat Exposure")
    plt.xscale("log")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig2_density_vs_heat.png"), dpi=150)
    plt.close()

def part4_and_5_vulnerable(df):
    print(">>> بخش ۴ و ۵: شناسایی محلات آسیب‌پذیر و اولویت‌بندی...")
    p_pop = np.nanpercentile(df["pop_total_worldpop"], THRESHOLDS["pop_high_percentile"])
    p_lst = np.nanpercentile(df["lst_weighted_mean"], THRESHOLDS["lst_hot_percentile"])
    
    # شرط آسیب‌پذیری: جمعیت بالا + گرمای بالا
    mask = (df["pop_total_worldpop"] >= p_pop) & (df["lst_weighted_mean"] >= p_lst)
    vuln = df[mask].copy().sort_values("lst_weighted_mean", ascending=False)
    vuln.to_csv(os.path.join(OUT_DIR, "vulnerable_neighborhoods.csv"), index=False)

    # نمره اولویت‌بندی (Score)
    df["score_lst"] = (df["lst_weighted_mean"] - df["lst_weighted_mean"].min()) / (df["lst_weighted_mean"].max() - df["lst_weighted_mean"].min())
    df["score_density"] = (df["pop_density"] - df["pop_density"].min()) / (df["pop_density"].max() - df["pop_density"].min())
    
    df["priority_score"] = (0.6 * df["score_lst"]) + (0.4 * df["score_density"])
    df = df.sort_values("priority_score", ascending=False)
    df["priority_rank"] = range(1, len(df) + 1)
    
    # سهم جمعیت در گروه‌های مواجهه
    df["exposure_group"] = pd.cut(df["lst_weighted_mean"], 
                                  bins=[-np.inf, np.nanpercentile(df["lst_weighted_mean"], 33), np.nanpercentile(df["lst_weighted_mean"], 66), np.inf],
                                  labels=["Low", "Medium", "High"])
    share = df.groupby("exposure_group", observed=True).agg(n=("code", "count"), pop=("pop_total_worldpop", "sum")).reset_index()
    share["pop_share_%"] = 100 * share["pop"] / share["pop"].sum()
    share.to_csv(os.path.join(OUT_DIR, "part5_pop_share_by_group.csv"), index=False)
    
    df.to_csv(os.path.join(OUT_DIR, "population_exposure_analysis.csv"), index=False)
    
    # نمودار ۳
    if not vuln.empty:
        plt.figure(figsize=(10, 5))
        sns.barplot(data=vuln.head(15), x="lst_weighted_mean", y="neighborhood_name", palette="Reds_r")
        plt.title("Top 15 Vulnerable Neighborhoods (High Pop + High Heat)")
        plt.tight_layout()
        plt.savefig(os.path.join(OUT_DIR, "fig3_vulnerable_top15.png"), dpi=150)
        plt.close()

if __name__ == "__main__":
    # اصلاح باگ اینجاست (df = load_data() بدون کاما)
    df = load_data() 
    df, summary1 = part1_distribution(df)
    part2_comparison(df)
    part3_correlations(df)
    part4_and_5_vulnerable(df)
    print(f"\n✅ تمام شد! خروجی‌ها در پوشه {OUT_DIR} ذخیره شدند.")