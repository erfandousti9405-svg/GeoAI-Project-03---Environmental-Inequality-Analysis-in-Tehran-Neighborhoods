import os
import pandas as pd
import difflib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "heat_exposure_validated.csv")
OUT_CSV = os.path.join(BASE_DIR, "heat_exposure_validated_UPDATED.csv")
QA_REPORT = os.path.join(BASE_DIR, "qa_report_7_neighborhoods.md")

# اسم‌هایی که پوریا داده
TARGETS = ["گلاب‌دره", "چیذر", "مرادآباد", "شهرک کوهسار", "المهدی", "بیمه", "نازی‌آباد"]

def normalize_text(text):
    """حذف فاصله، نیم‌فاصله، و علائم نگارشی برای مقایسه بهتر"""
    if pd.isna(text): return ""
    text = str(text).replace("‌", "").replace(" ", "").replace("_", "").replace("-", "")
    return text.strip()

def find_best_match(target, choices):
    """پیدا کردن شبیه‌ترین اسم با الگوریتم Difflib"""
    target_norm = normalize_text(target)
    choices_norm = [normalize_text(c) for c in choices]
    
    matches = difflib.get_close_matches(target_norm, choices_norm, n=1, cutoff=0.5)
    if matches:
        idx = choices_norm.index(matches[0])
        return choices[idx]
    return None

def main():
    df = pd.read_csv(CSV_PATH)
    original_cols = list(df.columns)
    
    print(f"✅ فایل بارگذاری شد. تعداد کل: {len(df)} محله\n")
    
    # ساخت ستون جدید برای شناسایی ۷ محله
    df["is_7_problematic"] = False
    found_names = []

    print("=" * 60)
    print("🔍 جستجوی هوشمند ۷ محله مغایرت")
    print("=" * 60)

    for target in TARGETS:
        # اول جستجوی دقیق (حاوی کلمه)
        match = df[df["neighborhood_name"].astype(str).str.contains(normalize_text(target), na=False)]
        
        # اگه پیدا نشد، از شباهت متنی استفاده کن
        if match.empty:
            best_name = find_best_match(target, df["neighborhood_name"].tolist())
            if best_name:
                match = df[df["neighborhood_name"] == best_name]
        
        if not match.empty:
            actual_name = match.iloc[0]["neighborhood_name"]
            code = match.iloc[0]["code"]
            found_names.append(actual_name)
            df.loc[df["code"] == code, "is_7_problematic"] = True
            print(f"✅ «{target}» -> پیدا شد: «{actual_name}» (code={code})")
        else:
            print(f"❌ «{target}» -> پیدا نشد (حتی با شباهت متنی)")

    # --- ساخت گزارش QA ---
    print("\n" + "=" * 60)
    print("📝 تولید گزارش QA")
    print("=" * 60)

    report = ["# گزارش بررسی کیفیت (QA) و ۷ محله مغایرت\n"]
    report.append("## ۱. وضعیت ۷ محله مورد نظر پوریا\n")
    
    for target in TARGETS:
        match_name = find_best_match(target, found_names)
        if match_name:
            r = df[df["neighborhood_name"] == match_name].iloc[0]
            report.append(f"### {r['neighborhood_name']} (code={r['code']})")
            report.append(f"- **دمای وزن‌دار:** {r['lst_weighted_mean']:.3f}")
            report.append(f"- **پوشش معتبر (coverage):** {r['coverage_ratio']:.3f}")
            report.append(f"- **تعداد پیکسل معتبر:** {r['n_valid_pixels']}")
            report.append(f"- **وضعیت QA:** `{r['qa_status']}`\n")
        else:
            report.append(f"### {target}\n- ❌ در لیست ۳۷۵ محله پیدا نشد.\n")

    report.append("## ۲. آمار کلی کیفیت داده‌ها\n")
    qa_counts = df["qa_status"].value_counts()
    for status, count in qa_counts.items():
        report.append(f"- **{status}:** {count} محله")
    
    report.append(f"\n- **میانگین پوشش (Coverage):** {df['coverage_ratio'].mean():.3f}")
    report.append(f"- **تعداد محلات با پوشش کمتر از 50%:** {(df['coverage_ratio'] < 0.5).sum()} محله\n")

    report.append("## ۳. تحلیل و علت‌یابی\n")
    report.append("- **علت اصلی پوشش پایین (WARN):** تفاوت رزولوشن رستر WorldPop (100m) و LST (30m) و وجود پیکسل‌های NoData در لبه‌های شهر.")
    report.append("- **علت FAIL_NO_VALID_LST:** احتمالاً عدم هم‌پوشانی رستر LST با برخی محلات حاشیه‌ای یا خطای ماسک کردن.")
    report.append("- **راه‌حل اعمال شده:** ستون `is_7_problematic` به دیتاست اضافه شد تا این محلات در تحلیل‌های بعدی وزن ویژه بگیرند.")

    with open(QA_REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(report))
        
    print(f"✅ گزارش QA ساخته شد: {QA_REPORT}")

    # --- ذخیره CSV آپدیت شده ---
    df.to_csv(OUT_CSV, index=False)
    print(f"✅ فایل CSV آپدیت شده ساخته شد: {OUT_CSV}")
    print("   (ستون is_7_problematic اضافه شد)")

if __name__ == "__main__":
    main()