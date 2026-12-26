import os
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IN_DIR = os.path.join(BASE_DIR, "Output_Inequality")
OUT_DIR = os.path.join(BASE_DIR, "Output_Final")

os.makedirs(OUT_DIR, exist_ok=True)

def main():
    print(">>> 1. بررسی وابستگی بخش‌های مواجهه گرمایی به Built-up/EQI...")
    
    dep_report = [
        "# گزارش بررسی وابستگی (Dependency Check)",
        "",
        "طبق بررسی کدهای تولیدشده:",
        "- **بخش محاسبه LST و Heat Exposure (تسک اول):** کاملاً مستقل است و فقط از رستر WorldPop و LST استفاده کرده است. هیچ وابستگی به Built-up یا EQI ندارد.",
        "- **بخش تحلیل نابرابری و تراکم (تسک دوم):** تراکم جمعیت بر اساس مساحت محلات محاسبه شده و اولویت‌بندی اولیه فقط بر اساس LST و جمعیت است. این بخش نیز مستقل از Built-up و EQI است.",
        "",
        "**نتیجه‌گیری برای پوریا:** تا زمان دریافت خروجی اصلاح‌شده عرفان (Built-up/EQI)، هیچ‌کدام از شاخص‌های ما نیازی به محاسبه مجدد ندارند و مقادیر فعلی معتبر هستند. پس از دریافت خروجی عرفان، می‌توانیم وزن Built-up را به فرمول اولویت‌بندی اضافه کنیم."
    ]
    
    with open(os.path.join(OUT_DIR, "dependency_check.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(dep_report))
    print("✅ گزارش وابستگی ساخته شد (dependency_check.md)")

    print("\n>>> 2. آماده‌سازی فایل نهایی اولویت‌بندی برای علی...")
    
    df = pd.read_csv(os.path.join(IN_DIR, "population_exposure_analysis.csv"))
    
    # انتخاب ۳ ستون اصلی
    df_ali = df[["code", "neighborhood_name", "lst_weighted_mean", "priority_score"]].copy()
    
    # تعریف سطح اولویت (High/Medium/Low) بر اساس صدک‌های نمره اولویت
    p75 = df_ali["priority_score"].quantile(0.75)
    p25 = df_ali["priority_score"].quantile(0.25)
    
    def get_priority_level(score):
        if score >= p75: return "High"
        if score <= p25: return "Low"
        return "Medium"
        
    df_ali["priority_level"] = df_ali["priority_score"].apply(get_priority_level)
    
    # تغییر نام ستون مواجهه برای خوانایی علی
    df_ali.rename(columns={"lst_weighted_mean": "Heat_Exposure_Index"}, inplace=True)
    
    # مرتب‌سازی بر اساس اولویت
    df_ali = df_ali.sort_values("priority_score", ascending=False)
    
    # ذخیره فایل نهایی
    final_path = os.path.join(OUT_DIR, "priority_for_Ali.csv")
    df_ali.to_csv(final_path, index=False)
    print(f"✅ فایل اولویت‌بندی علی ساخته شد: {final_path}")
    print(f"   (تعداد ردیف: {len(df_ali)} | ستون‌ها: code, neighborhood_name, Heat_Exposure_Index, priority_level)")

if __name__ == "__main__":
    main()