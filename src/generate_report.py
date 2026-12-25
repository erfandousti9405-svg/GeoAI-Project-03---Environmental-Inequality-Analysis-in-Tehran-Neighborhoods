import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "Output_Inequality")

def main():
    print(">>> در حال تولید گزارش نهایی...")
    
    # خواندن فایل‌های خروجی
    df_main = pd.read_csv(os.path.join(OUT_DIR, "population_exposure_analysis.csv"))
    df_vuln = pd.read_csv(os.path.join(OUT_DIR, "vulnerable_neighborhoods.csv"))
    df_share = pd.read_csv(os.path.join(OUT_DIR, "part5_pop_share_by_group.csv"))
    df_lst_groups = pd.read_csv(os.path.join(OUT_DIR, "part1_lst_groups.csv"))

    report = []
    report.append("# گزارش تحلیل نابرابری مواجهه گرمایی (Heat Exposure Inequality)\n")
    
    # بخش ۱: توزیع جمعیت
    report.append("## ۱. توزیع جمعیت در گروه‌های دمایی")
    report.append("بر اساس آستانه علمی صدک ۹۰ (Hot) و صدک ۱۰ (Cold):")
    for _, row in df_lst_groups.iterrows():
        report.append(f"- **گروه {row['lst_group']}:** {row['n_neighborhoods']} محله | جمعیت: {row['pop_total']:,.0f} نفر ({row['pop_share_%']:.1f}%)")
    
    # بخش ۲ و ۳: همبستگی و آسیب‌پذیری
    report.append("\n## ۲. ارتباط تراکم و مواجهه گرمایی")
    report.append("نتایج نشان می‌دهد که همبستگی بین تراکم جمعیت و دمای وزن‌دار در محلات تهران (با فرض مساحت ثابت) برابر است با:")
    corr_val = df_main[["pop_density", "lst_weighted_mean"]].corr().iloc[0, 1]
    report.append(f"- **ضریب همبستگی پیرسون:** {corr_val:.3f}")
    if corr_val > 0:
        report.append("- **تفسیر:** ارتباط مستقیم و مثبت وجود دارد؛ یعنی محلات با تراکم بالاتر، مواجهه گرمایی بیشتری را تجربه می‌کنند.")
    else:
        report.append("- **تفسیر:** ارتباط معکوس یا ضعیفی وجود دارد.")

    # بخش ۴: محلات آسیب‌پذیر
    report.append(f"\n## ۳. محلات آسیب‌پذیر (جمعیت بالا + گرمای بالا)")
    report.append(f"تعداد **{len(df_vuln)} محله** در وضعیت بحرانی قرار دارند (هم‌زمان در صدک ۷۵ جمعیت و صدک ۹۰ دما).")
    report.append("\n### ۱۰ محله بحرانی برتر:")
    report.append("| رتبه | نام محله | جمعیت | دمای وزن‌دار |")
    report.append("|---|---|---|---|")
    for i, (_, row) in enumerate(df_vuln.head(10).iterrows(), 1):
        report.append(f"| {i} | {row['neighborhood_name']} | {row['pop_total_worldpop']:,.0f} | {row['lst_weighted_mean']:.2f} |")

    # بخش ۵: سهم جمعیت
    report.append("\n## ۴. سهم جمعیت در گروه‌های مواجهه")
    for _, row in df_share.iterrows():
        report.append(f"- **مواجهه {row['exposure_group']}:** {row['pop']:,.0f} نفر ({row['pop_share_%']:.1f}%)")

    report.append("\n## ⚠️ محدودیت‌ها")
    report.append("- به دلیل عدم دسترسی به لایه مرز محلات، تراکم جمعیت بر اساس مساحت پیش‌فرض تخمین زده شده است.")
    report.append("- لایه فضای سبز (NDVI) در اختیار نبود؛ بنابراین شرط «فضای سبز پایین» در شناسایی محلات آسیب‌پذیر لحاظ نشده است.")

    # ذخیره گزارش
    report_path = os.path.join(OUT_DIR, "report_inequality.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report))
        
    print(f"✅ گزارش نهایی با موفقیت ساخته شد: {report_path}")

if __name__ == "__main__":
    main()