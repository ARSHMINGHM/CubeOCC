# دیتاست RGB متنوع — ۲۰۲۶-۱۱-۲۷

شش مجموعهٔ جدید به پایلوت پایه اضافه شد: **۷ گروه capture، ۴۲ تصویر، ۲۶۸۸ label سلولی و ۱۶۵۲ نمونهٔ DATA**. هر هشت کلاس در هر گروه حاضر است. هنوز classifier آموزش داده نشده است.

ادامهٔ مرحلهٔ بعد: [مقایسهٔ مدل‌ها و مدل float RGB آماده شد](../rgb_models_20261127/README.md). وضعیت آموزش در متن حاضر، snapshot پایان آماده‌سازی dataset است؛ داده و split این پوشه پس از آزمون تغییر نکردند.

## خروجی‌ها و گروه‌ها

- [ویژگی‌های DATA](combined/data_features.csv): چهار DATA در هر گروه، هر کدام ۵۹ خانه به‌جز marker و CLK؛ جمعاً ۱۶۵۲ ردیف.
- [تمام خانه‌ها](combined/all_cells.csv): شامل کنترل‌فریم‌ها، marker و CLK؛ ۲۶۸۸ ردیف.
- [قرارداد ویژگی‌ها](combined/feature_schema.json)، [split گروهی](combined/group_split.json)، [اعتبارسنجی و هش ورودی‌ها](combined/validation.json)، [هویت تصاویر](combined/image_provenance.json).
- [انتخاب صریح تلاش‌ها](registry.json)، [نتیجهٔ labeling](labeling_runs.json)، [تست‌های یکپارچگی روی کپی موقت](integrity_checks.json).

| مجموعهٔ اصلی | شرایط از نام پوشه | جایگاه | خروجی پذیرفته‌شده و QA |
|---|---|---|---|
| MLCAP_001_Baseline_30fps_rgb | پایه | توسعه | [پایلوت قبلی](../rgb_baseline_pilot_20261127/LABELING.md) |
| MLCAP_002_Near_30fps_rgb | نزدیک | توسعه | [آستانهٔ ROI برابر ۸۰](MLCAP_002_Near_30fps_rgb_t80/qa/grid_overlays_contact_sheet.png) |
| MLCAP_005_Far_30fps_rgb | دور | آزمون جدا | [QA](MLCAP_005_Far_30fps_rgb/qa/grid_overlays_contact_sheet.png) |
| MLCAP_009_Angle30_30fps_rgb | زاویهٔ ۳۰ | آزمون جدا | [ROI اصلاح‌شده](MLCAP_009_Angle30_30fps_rgb_reviewed/qa/grid_overlays_contact_sheet.png) |
| MLCAP_010_DarkRoom_30fps_rgb | اتاق تاریک | توسعه | [QA](MLCAP_010_DarkRoom_30fps_rgb/qa/grid_overlays_contact_sheet.png) |
| MLCAP_013_Screen40_30fps_rgb | روشنایی نمایشگر ۴۰ | توسعه | [آستانهٔ ROI برابر ۱۲۰](MLCAP_013_Screen40_30fps_rgb_t120/qa/grid_overlays_contact_sheet.png) |
| MLCAP_017_SlightDefocus_30fps_rgb | کمی خارج از فوکوس | توسعه | [QA](MLCAP_017_SlightDefocus_30fps_rgb/qa/grid_overlays_contact_sheet.png) |

هر گروه ۶ تصویر و ۲۳۶ نمونهٔ DATA دارد. اعداد زاویه، FPS و تنظیم نمایشگر از نام پوشه آمده‌اند؛ اندازه‌گیری فیزیکی یا تأیید timestamp جدید انجام نشده و استقلال session این پوشه‌ها مستند نیست.

هر خروجی نهایی `manifest.json` با هندسه و hash اصل تصویر، `visual_observations.json` با هشت ردیف مشاهدهٔ هر تصویر، `cell_labels.json` و `labeling/` دارد. در `labeling/reference_match_sheet.png` capture کنار مرجع آمده است. هر ۳۶ تصویر جدید از نظر overlay هندسهٔ source، شبکه و الگوی رنگی دیداری بررسی شد؛ شش تصویر پایه سابقهٔ جدا دارند.

## اصلاح ROI و تلاش‌های ردشده

آستانهٔ سفید ۱۸۰ در Near و Screen40 کافی نبود. Near در آستانهٔ ۱۲۰ نیز مرز راست frame_01 را بریده بود و با وجود اتمام اسکریپت رد شد. آستانه‌های ۸۰ و ۱۲۰ به‌ترتیب Near و Screen40 را آماده کردند. این عدد فقط برای یافتن ROI است؛ شدت RGB ویژگی‌ها تغییر نکرد.

در Angle30، حاشیهٔ روشن عکس و انعکاس باریک صفحه‌کلید hull را منحرف می‌کردند. ابزار اکنون component متصل به مرز عکس و component بسیار کم‌تراکم را کنار می‌گذارد. تست مصنوعی همین وضعیت همراه END با BR سیاه پاس شد. این روش آفلاین فرض می‌کند برد از لبهٔ عکس فاصله دارد؛ عکس بریده‌شده یا چرخش شدید ممکن است به `--corners` بازبینی‌شده نیاز داشته باشد. این تغییر، پیاده‌سازی جبران glare یا تغییر RTL دوربین نیست.

تلاش‌های قبلی حذف نشدند و در registry دلیل دارند؛ وارد CSV مشترک نمی‌شوند. ترکیب به‌جای پیمایش همهٔ پوشه‌ها، یک تلاش صریحاً پذیرفته‌شده برای هر گروه می‌گیرد. بعضی خروجی‌های صحیح پیش از اصلاح detector ساخته شده‌اند؛ hash واقعی تولیدکننده در manifest خودشان باقی مانده و هندسهٔ آن‌ها دیداری تأیید شده است.

## مرجع و معنی labelها

مشاهدهٔ تمام ۳۸۴ نماد هر مجموعه با مقایسهٔ ۲۴ مرجع به یک JSONL یکتا رسید: Short/no_ecc با preset `8x8_rgb_clk_sequence_seq8`. تطبیق کامل است؛ candidate بعدی ۱۳۹ اختلاف دارد. label از SVM یا threshold رنگ ساخته نشده است.

در Near، فایل `Screenshot_20260915_224541_Studio.jpg` نقش END دارد؛ Screenshot پایلوت پایه DATA3 بود. تطبیق، ترتیب نوری را از نام فایل تعیین نمی‌کند. ترتیب منطقی مرجع تأیید شد؛ زمان‌بندی capture تأیید نشده است.

بازسازی از رشته‌های annotation هر گروه همان ۷۶ بایت فرستنده با SHA-256 برابر `ab56b20214f7d75f2d03870cee458075bb11763e7870b6aefd78afa21f12bdb0` را می‌دهد. این شاهد هویت مرجع و annotation است، نه دقت گیرندهٔ خودکار.

| کلاس | ۰ | ۱ | ۲ | ۳ | ۴ | ۵ | ۶ | ۷ |
|---|---|---|---|---|---|---|---|---|
| تعداد DATA | ۴۰۶ | ۱۶۸ | ۱۵۴ | ۱۹۶ | ۱۹۶ | ۱۹۶ | ۲۲۴ | ۱۱۲ |

۴۹۵۶ بیت فیزیکی DATA به **۲۲۴ sequence، ۴۲۵۶ bitstream و ۴۷۶ padding** تفکیک شده است. برای BER پیام فقط بیت‌های `bitstream` محاسبه شود؛ نقش هر بیت در `bit_roles_RGB` آمده است. مرز sequence ممکن است وسط یک خانه باشد؛ SER تمام ۵۹ خانه با BER پیام یکی نیست.

## ویژگی‌ها و تفکیک آزمون

warp رنگی با homography مشترک و bicubic انجام شد: ۱۶۰×۱۲۰، خانهٔ ۲۰×۱۵ و دایرهٔ شعاع ۵ در مرکز محلی (۱۰،۷)، شامل ۸۱ نمونه. `sum_R/G/B` و `mean_R/G/B` حفظ شده‌اند. فیلتر نویز و اصلاح رنگ اعمال نشده؛ بافت و bloom سلول‌های سیاه باقی مانده‌اند.

`START_mean_R/G/B` سفید همان خانه در START همان capture است. `ratio_to_START_R/G/B` ویژگی اختیاریِ میانگین تقسیم بر همان سفید، بدون clipping یا fit بین گروه‌ها است. سود این normalization هنوز آزمایش نشده است.

۵ گروه توسعه **۱۱۸۰** نمونه دارند؛ Far و Angle30 با **۴۷۲** نمونه برای آزمون جدا هستند. scaler/PCA و پارامترها فقط در توسعه انتخاب شوند؛ اعتبارسنجی داخل توسعه نیز با `capture_group` باشد. split تصادفی سلول/تصویر مجاز نیست و نسخه‌های blur/resize یک capture باید هم‌گروه بمانند. مدل پس از تثبیت روی دو گروه کنارگذاشته‌شده ارزیابی شود.

فقط ستون‌های ویژگیِ schema ورودی مدل باشند. شناسه، row/col/cell، شمارهٔ فریم، sequence، role، label و مسیر مرجع ممکن است الگوی ثابت پیام را لو بدهند. همهٔ گروه‌ها **یک پیام یکسان** دارند؛ split فعلی تغییر شرایط را می‌سنجد، نه پیام تازه یا session مستقل. تصاویر آزمون برای QA و annotation دیده شده‌اند و تصاویر دست‌نخوردهٔ نادیده محسوب نمی‌شوند.

## اعتبارسنجی و بازتولید

- ۱۵ تست پاس: هندسه ۵، تطبیق مرجع ۶، یکپارچگی/جلوگیری از تکرار گروه ۴.
- هر ۲۶۸۸ خانه: sum/mean از PNG فعلی دوباره محاسبه و با CSV برابر شد؛ هویت، نقش، label، بیت‌ها، مرجع، payload و hash تصاویر کنترل شد.
- تکرار دقیق اصل تصویر یا پیکسل rectified بین گروه‌ها پیدا نشد. شباهت تقریبی یا استقلال session با این تست اثبات نمی‌شود.
- روی کپی موقت، هندسهٔ pending، hash منبع تغییرکرده، CSV با sum خراب و label pending رد شدند؛ pilot سالم ۲۳۶ نمونه را بازسازی کرد.
- اجرای دوباره روی خروجی ترکیب موجود رد شد و hash فایل‌های آن ثابت ماند.

بازتولید تجمیع از ریشهٔ پروژه، در پوشهٔ تازه:

```powershell
python -m unittest discover -s dataset -p 'test_*rgb*.py' -v
python dataset/build_rgb_dataset.py --registry sim/rgb_diverse_20261127/registry.json --out sim/rgb_diverse_replay/combined
```

برای آماده‌سازی مجدد خام: `dataset/prepare_rgb_pilot.py --input-dir ... --out <new-pilot> --white-threshold ...`، سپس بازبینی واقعی هندسه و سلول‌ها و اجرای `dataset/label_rgb_pilot.py --pilot ... --observations ...`. annotation تصویر قبلی بدون دیدن تصویر تازه منتقل نشود.

در ۴۲ تصویر انتخاب‌شده ابهام حل‌نشده باقی نماند. **۵۳ گروه/۳۱۸ تصویر دیگر هنوز وارد بازبینی دیداری و labeling نشده‌اند.** قدم بعد baseline سه threshold و مقایسهٔ سه classifier دودویی با classifier هشت‌کلاسه، با grouped validation داخل توسعه و سپس confusion matrix، SER و BER آزمون جدا است. برای نتیجهٔ نهایی پیام تازه و session مستقل لازم است. مدل integer، RTL RGB، timing و برد/دوربین فیزیکی در این مرحله انجام نشده‌اند.
