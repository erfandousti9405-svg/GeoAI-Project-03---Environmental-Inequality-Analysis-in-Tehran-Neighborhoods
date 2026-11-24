# بسته یکپارچه تهران — نسخه آزمایشی (DRAFT)

۳۷۵ محله با کلید یکتای `code` و هندسه EPSG:32639.

## منابع
- `master_table_v2.csv`: متغیرهای پایه؛ ستون‌های قدیمی فضای سبز با پسوند v1 حفظ شده‌اند.
- `green_space_union_final_by_code.csv`: مساحت و درصد فضای سبز Union؛ جایگزین داده v1 در ستون‌های جدید.
- `EQI_375_UNION_RECALCULATED.csv`: دو EQI اصلاح‌شده، Disadvantage و رتبه‌ها.
- `EQI_UNION_LISA_375.csv`: Moran محلی و برچسب خوشه FDR، نسخه آزمایشی.
- `priority_for_Ali_CORRECTED.csv`: اولویت‌بندی **پراکسی** سهیل، نه مواجهه گرمایی جمعیت‌وزن‌شده تأییدشده.

## هشدارهای علمی
1. `priority_level` و `priority_score_corrected_proxy` آزمایشی‌اند. `lst_mean_simple` با `lst_mean` اختلاف مقیاس دارد؛ از تفسیر فیزیکی امتیاز اولویت خودداری شود.
2. ستون `heat_exposure_population_weighted_verified` خالی است و نباید به‌عنوان مواجهه جمعیت‌وزن‌شده گزارش شود.
3. ۲۲ محله فاقد LST معتبر در خروجی سهیل باید با رنگ NoData نمایش داده شوند؛ پوشش پایین بسیاری از محلات نیز ذکر شود.
4. روش LISA اصلاح‌شده باید پیش از انتشار علمی با کد ماهان تطبیق داده شود.
5. تاریخ NDVI و QA نهایی Built-up هنوز نیازمند تأییدند.
6. `green_per_capita_m2` و اجزای park/forest/garden/grass از Master v2 هستند؛ **بر اساس Union دوباره محاسبه نشده‌اند** و نباید به‌عنوان نسخه نهایی نمایش داده شوند.
7. این بسته جایگزین گزارش نهایی علمی یا تأیید مستقل محاسبات EQI نیست.

## راهنمای علی
برای نقشه EQI از `eqi_equal_union` یا `eqi_entropy_union` و برای Disadvantage از `disadvantage_equal_union` استفاده کن. برای LISA از `Equal_cluster_fdr` و `Entropy_cluster_fdr` استفاده کن و برچسب DRAFT بگذار. برای نقشه اولویت `priority_level` و هشدار Proxy/Low Coverage/NoData را نمایش بده.
