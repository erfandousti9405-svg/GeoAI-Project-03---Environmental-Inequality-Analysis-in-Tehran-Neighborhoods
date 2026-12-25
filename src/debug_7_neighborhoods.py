import os
import pandas as pd
import numpy as np

# مسیر پوشه (همون جایی که اسکریپت هست)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "heat_exposure_validated.csv")

TARGETS = ["گلاب‌دره", "چیذر", "مرادآباد", "شهرک کوهسار",
           "المهدی", "بیمه", "نازی‌آباد"]

print(f"مسیر CSV: {CSV_PATH}\n")

if not os.path.exists(CSV_PATH):
    print("❌ فایل CSV پیدا نشد! مطمئن شو توی پوشه T-P هست.")
    exit()

# بارگذاری فایل
df = pd.read_csv(CSV_PATH)
print(f"✅ فایل CSV بارگذاری شد.")
print(f"تعداد کل محلات: {len(df)}")
print(f"ستون‌ها: {list(df.columns)}\n")

# چک ستون‌های لازم
required = ["code", "neighborhood_name", "lst_weighted_mean",
            "lst_mean_simple", "coverage_ratio", "n_valid_pixels", "qa_status"]
missing = [c for c in required if c not in df.columns]
if missing:
    print(f"⚠️ ستون‌های غایب: {missing}")
    print("لطفاً اسم ستون‌ها رو با فایل خودت تطبیق بده.")
    exit()

print("=" * 60)
print("بررسی ۷ محله مغایرت")
print("=" * 60)

found = 0
for name in TARGETS:
    # جستجو بر اساس بخشی از نام
    match = df[df["neighborhood_name"].astype(str).str.contains(name, na=False)]
    if match.empty:
        print(f"\n❌ «{name}» — پیدا نشد")
    else:
        found += 1
        for _, r in match.iterrows():
            print(f"\n✅ {r['neighborhood_name']} (code={r['code']})")
            print(f"   lst_weighted_mean : {r['lst_weighted_mean']:.3f}")
            print(f"   lst_mean_simple   : {r['lst_mean_simple']:.3f}")
            print(f"   coverage_ratio    : {r['coverage_ratio']:.3f}")
            print(f"   n_valid_pixels    : {r['n_valid_pixels']}")
            print(f"   qa_status         : {r['qa_status']}")

print("\n" + "=" * 60)
print(f"نتیجه: {found} از {len(TARGETS)} محله پیدا شد")

# آمار کلی QA
print("\n" + "=" * 60)
print("آمار کلی QA")
print("=" * 60)
print(df["qa_status"].value_counts().to_string())

# آمار پوشش
print(f"\nمیانگین coverage_ratio: {df['coverage_ratio'].mean():.3f}")
print(f"تعداد محلات با coverage < 0.5: {(df['coverage_ratio'] < 0.5).sum()}")

# ذخیره گزارش
report_path = os.path.join(BASE_DIR, "inconsistent_neighborhoods.csv")
targets_df = df[df["neighborhood_name"].astype(str).str.contains('|'.join(TARGETS), na=False)]
targets_df.to_csv(report_path, index=False)
print(f"\n[✓] فایل گزارش ذخیره شد: {report_path}")