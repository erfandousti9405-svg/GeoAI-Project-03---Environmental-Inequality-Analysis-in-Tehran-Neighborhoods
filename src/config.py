# ============================================================
# تنظیمات پروژه — فقط این بخش رو پر کن
# ============================================================

PATHS = {
    # رستر جمعیت WorldPop 2020
    "worldpop": r"/data/worldpop_2020.tif",
    # رستر دمای سطح زمین (LST)
    "lst": r"/data/lst.tif",
    # مرز ۳۷۵ محله (GeoPackage یا Shapefile)
    "neighborhoods": r"/data/neighborhoods_375.gpkg",
    # جدول Master حسین (CSV یا Excel)
    "hossein_master": r"/data/hossein_master.csv",
    # پوشه خروجی
    "output_dir": r"./output",
}

# ---- نام ستون‌ها (اگه توی جدول حسین فرق داره عوض کن) ----
COLS = {
    "code": "code",                    # شناسه محله
    "name": "neighborhood_name",       # نام محله
    "pop": "pop_total_worldpop",       # جمعیت کل
    "hotspot": "hotspot_flag",         # پرچم Hotspot در جدول حسین
}

# ---- مقادیر NoData ----
NODATA_POP = -99999
NODATA_LST = -9999

# ---- CRS متریک ----
TARGET_CRS = "EPSG:32639"

# ---- تعریف Hotspot پیش‌فرض ----
# هر سه تعریف تست می‌شود و بهترین تطابق با جدول حسین انتخاب می‌شود
HOTSPOT_METHODS = {
    "A_percentile90": {"type": "percentile", "value": 90},
    "B_mean_1.5std":  {"type": "mean_std",  "value": 1.5},
    "C_combined":     {"type": "combined",  "lst_pct": 75, "pop_pct": 75},
}