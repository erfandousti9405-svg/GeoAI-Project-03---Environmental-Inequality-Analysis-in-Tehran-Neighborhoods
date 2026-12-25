# توضیحات Population & Exposure Integration

## ۱. منبع داده جمعیت
- **دیتاست:** WorldPop 2020, Constrained (CN), 100m resolution
- **نام فایل:** `irn_pop_2020_CN_100m_R2025A_v1.tif`
- **CRS اصلی:** EPSG:4326 (WGS84)
- **CRS پروجکت شده:** EPSG:32639 (UTM Zone 39N)
- **NoData:** -99999
- **واحد:** تعداد نفر در هر پیکسل

## ۲. روش Zonal Statistics
- از کتابخانه `rasterstats` با تابع `sum` استفاده شد
- دلیل: هر پیکسل WorldPop نماینده تعداد نفر در آن پیکسل است، پس جمع پیکسل‌های داخل هر محله = جمعیت کل آن محله
- NoData ها حذف شدند (با پارامتر `nodata=-99999`)

## ۳. فرمول‌ها

### جمعیت کل