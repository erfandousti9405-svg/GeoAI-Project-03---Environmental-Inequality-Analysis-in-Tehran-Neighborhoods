# Population & Heat Exposure (Validated)

شاخص مواجهه گرمایی وزن‌دار با جمعیت برای **۳۷۵ محله تهران**.

## 📌 روش محاسبه
برای هر محله $i$:
- `pop_valid_under_lst` = مجموع جمعیت پیکسل‌های معتبر (WorldPop ∩ LST)
- `lst_weighted_mean` = $\frac{\sum (LST_j \cdot Pop_j)}{\sum Pop_j}$ روی پیکسل‌های معتبر
- `coverage_ratio` = پیکسل‌های معتبر / کل پیکسل‌های محله

## ⚙️ قواعد
1. **NoData حذف:** `-99999` (جمعیت) و `-9999` (دما) نه در صورت و نه در مخرج.
2. **اتصال فقط با `code`** (نه نام یا جمعیت).
3. **CRS:** تبدیل همه رسترها به `EPSG:32639`.
4. **هم‌ترازی:** Pop با nearest به شبکه LST resample می‌شود.

## 🔥 تعریف Hotspot
سه تعریف تست می‌شود و بهترین تطابق با جدول حسین انتخاب می‌شود:
- **A:** `lst_weighted_mean >= P90`
- **B:** `lst_weighted_mean >= mean + 1.5·std`
- **C:** `lst >= P75 AND pop >= P75`

## 📊 خروجی‌ها
- `heat_exposure_validated.csv`
- `inconsistent_neighborhoods.csv`
- `hotspot_diff.csv`
- `hotspot_diff_report.md`
- `qa_report_7_neighborhoods.md`

## ⚠️ محدودیت‌ها
- WorldPop بدون تفکیک سن/جنس
- LST میانگین یک بازه زمانی
- رزولوشن متفاوت (۱۰۰m و ۳۰m) با وزن‌دهی سطح محله مدیریت شده