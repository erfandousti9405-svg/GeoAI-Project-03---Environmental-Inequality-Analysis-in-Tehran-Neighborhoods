# GeoAI Tehran — Methodology & Provenance (DRAFT)

## Spatial unit and join
۳۷۵ محله تهران؛ اتصال بر اساس شناسه یکتای `code`. هندسه مرجع EPSG:32639 در بسته‌های GIS پروژه است.

## Base variables
- NDVI: شاخص پوشش گیاهی؛ تاریخ تصویربرداری هنوز از منبع اصلی قطعی نشده است.
- LST: دمای سطح زمین؛ ستون `lst_mean` در EQI و Master مرجع فعلی است. `lst_mean_simple_soheil` به‌طور قابل‌توجهی متفاوت است و بدون تأیید جایگزین نمی‌شود.
- Built-up: داده GHSL 2020؛ صحت تبدیل رستر و نسبت `builtup_pct` نیازمند QA ماهان است. GHSL built-up معادل NDBI نیست.
- Green-space: `green_space_pct` در EQI چهارشاخصه؛ تعریف و سال لایه باید تأیید شود.
- Population: برآورد WorldPop؛ `pop_density_corrected` با مساحت واقعی محله محاسبه شده است.

## EQI
EQI چهارشاخصه شامل NDVI، LST، Built-up و فضای سبز است. سناریوهای `eqi_equal` و `eqi_entropy` از فایل مقایسه عرفان دریافت شده‌اند؛ وزن‌دهی و جهت نرمال‌سازی باید در نسخه نهایی به اسکریپت اصلی ارجاع داده شوند. `disadvantage_*_draft = 1 - EQI` تنها تبدیل ریاضی است، نه اعتبارسنجی مستقل.

## Spatial autocorrelation
بسته ماهان Global Moran's I و Local Moran (LISA) را با Queen/KNN و آزمون‌های جایگشتی ارائه کرده است. EQI اولیه ماهان سه‌شاخصه بود و نباید به‌عنوان Moran EQI چهارشاخصه گزارش شود. بسته اصلاح‌شده EQI در دو سناریو موجود است اما تطبیق روش permutation و FDR هنوز باز است؛ اعداد نهایی Moran/LISA پس از تأیید ثبت شوند.

## Heat exposure and prioritization
نسخه سهیل برای ۲۲ محله NoData دارد. امتیاز اولویت اصلاحی یک proxy از ۰.۶ LST ساده نرمال‌شده و ۰.۴ تراکم واقعی نرمال‌شده است، نه مواجهه جمعیت‌وزن در سطح پیکسل. `lst_weighted_mean` موجود در خروجی اولیه تأیید مستقلی ندارد.

## Release gates
۱. تأیید Built-up؛ ۲. تأیید نسخه Master و EQI؛ ۳. رفع یا توضیح اختلاف LST؛ ۴. ثبت provenance سال NDVI؛ ۵. اعتبارسنجی روش LISA؛ ۶. خروجی نهایی علی.

**Status: DRAFT — not for final scientific claims until release gates are satisfied.**
