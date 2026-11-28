# تطبیق مرجع و برچسب‌گذاری پایلوت RGB

تاریخ: ۲۰۲۶-۱۱-۲۷. شش تصویر پایلوت با JSONL فرستنده تطبیق داده و **۳۸۴ label سلولی** ثبت شدند.
این مرحله annotation و تطبیق هویت مرجع است؛ آزمون دقت یک classifier خودکار یا SVM نیست.

## مرجع پیدا‌شده

```text
sim/sender_frames_Text_01_Short/8x8_rgb_clk_sequence_seq8/
typed_text_20260831_192859_no_ecc_8x8_rgb_clk_sequence_seq8_frames.jsonl
```

از بین **۲۴ JSONL رنگی** موجود، فقط همین مرجع برای هر شش تصویر تطابق دقیق دارد.
در مجموع ۳۸۴/۳۸۴ نماد برابرند؛ مرجع رتبه بعدی ۱۳۹ اختلاف نماد دارد.
تصاویر با الگوی کامل تطبیق داده شدند، نه ترتیب الفبایی فایل و نه میانگین رنگ به‌عنوان truth.

| ورودی اصلی | index در مرجع | نقش | sequence | CLK |
|---|---:|---|---:|---:|
| `frame_00.jpg` | ۰ | START | — | — |
| `frame_01.jpg` | ۱ | DATA | ۰ | ۰ |
| `frame_02.jpg` | ۲ | DATA | ۱ | ۱ |
| `Screenshot_20260915_224837_Studio.jpg` | ۳ | DATA | ۲ | ۰ |
| `frame_04.jpg` | ۴ | DATA | ۳ | ۱ |
| `frame_05.jpg` | ۵ | END | — | ۰ |

نام Screenshot در source تغییر نکرد؛ فقط ارتباطش با index=3 در metadata ذخیره شد.
ترتیب منطقی مرجع تأیید شده است، ولی timestamp اصلی ثبت دوربین یا ویدئو در دسترس نیست.
به همین دلیل `reference_order_verified=true` است و ادعای تأیید زمان‌بندی واقعی capture نداریم.

## روش و معنای label

هر شش تصویر، grid overlay و تصویر rectified دیده شدند؛ چهار الگوی DATA به‌صورت خانه‌به‌خانه در
[visual_observations.json](visual_observations.json) بازخوانی شدند. START/END نیز از روی الگوی کامل بررسی شدند.
تطبیق این annotationها با تمام candidateهای sender، مرجع یکتای دقیق را تعیین کرد؛ ترتیب ورودی فایل‌ها وارد تصمیم alignment نشد.
تصاویر ثبت‌شده و الگوهای ایده‌آل مرجع دوباره کنار هم دیده شدند.

label نهایی از JSONL شناسایی‌شده می‌آید و پشتوانه بازبینی دیداری دارد. خروجی threshold، clustering یا پیش‌بینی SVM به‌عنوان label ذخیره نشده است.
در هر خانه، `true_symbol` از ۰ تا ۷ و بیت‌های `true_R/true_G/true_B` ثبت شده‌اند؛ ترتیب R=bit2، G=bit1، B=bit0 است.
منشأ، هش JSONL، هش manifest فرستنده، هش captureها و روش بازبینی همراه annotationها ذخیره شده‌اند.

## فایل‌های آماده

| فایل | محتوا |
|---|---|
| [cell_labels.json](cell_labels.json) | ۳۸۴ کلاس واقعی با وضعیت `sender_reference_visual_reviewed` |
| [labeled_cells.csv](labeling/labeled_cells.csv) | هر ۳۸۴ خانه با ویژگی RGB، نقش فریم، شماره مرجع و label |
| [data_cells.csv](labeling/data_cells.csv) | **۲۳۶ خانه DATA**؛ ۴×۵۹، بدون چهار marker و CLK |
| [reference_alignment.json](labeling/reference_alignment.json) | association تصاویر، انتخاب مرجع و آمار کامل |
| [candidate_scores.csv](labeling/candidate_scores.csv) | نتیجه مقایسه همه ۲۴ candidate |
| [validation.json](labeling/validation.json) | تست‌ها، کنترل شمارش بیت‌ها و حفاظت labelها |
| [recovered_reviewed_payload.bin](labeling/recovered_reviewed_payload.bin) | بازسازی بایت‌ها از نمادهای بازخوانی‌شده تصاویر |

`cell_rgb_samples.csv` خروجی خام مرحله preprocessing باقی مانده؛ برای labelها از CSVهای داخل `labeling/` استفاده شود.
نسخه قبل از تغییر `cell_labels.json` و `manifest.json` در `labeling/backups/` نگه داشته شده است.
validation اولیه preprocessing مربوط به مرحله قبل است؛ validation جدید این مرحله زیر `labeling/` قرار دارد.

## بیت‌های واقعی این preset

در هر DATA، ظرفیت فیزیکی ۵۹×۳=۱۷۷ بیت است؛ هشت بیت sequence رزرو شده و ۱۶۹ بیت برای bitstream می‌ماند.
برای این چهار DATA:

```text
708 physical bits = 32 sequence + 608 original bitstream + 68 final padding
```

sequence می‌تواند از وسط یک خانه RGB عبور کند؛ برای نمونه، در خانه ۴، R/G جزو sequence و B جزو bitstream است.
این تفکیک در `bit_roles_RGB` ثبت شده است؛ آن خانه به‌اشتباه کامل از payload حذف نشده است.
بعد از حذف sequence و padding، **۷۶ بایت** بازسازی شد و دقیقاً با `.bin` فرستنده برابر بود.
این بازسازی از annotation بازخوانی تصویر انجام شده است؛ به‌معنی دریافت خودکار ۷۶ بایت توسط مدل رنگی یا FPGA نیست.

## توزیع کلاس در خانه‌های DATA

| کلاس | رنگ | تعداد |
|---:|---|---:|
| ۰ | سیاه | ۵۸ |
| ۱ | آبی | ۲۴ |
| ۲ | سبز | ۲۲ |
| ۳ | cyan | ۲۸ |
| ۴ | قرمز | ۲۸ |
| ۵ | magenta | ۲۸ |
| ۶ | زرد | ۳۲ |
| ۷ | سفید | ۱۶ |

هر هشت کلاس حاضرند. START/END و markerها برای پرکردن مصنوعی تعداد نمونه‌های آموزش در این جدول وارد نشده‌اند.
یک مجموعه capture، مبنای برآورد تعمیم SVM نیست؛ این داده pilot برای ساخت و کنترل pipeline بعدی است.

## کنترل‌ها و تست‌ها

شش تست مستقل association پاس شدند: جابه‌جایی ترتیب فایل، جلوگیری از استفاده دوباره یک فریم مرجع، رد مرجع مبهم یا غیر دقیق،
رد annotation نامعتبر، مرز sequence داخل RGB و بسته‌بندی بیت‌استریم غیر مضرب هشت.
کنترل کامل ۳۸۴ annotation، ۲۳۶ ردیف DATA و همه bit-roleها انجام شد.
اجرای دوباره روی labels غیرخالی قبل از تغییر رد شد؛ یک replay امن روی کپی قالب خالی هم دقیقاً همان annotationها و CSV را تولید کرد.
هش تصاویر اصلی ثابت ماند. نسخه script نهایی پس از افزودن پشتیبانی file-padding با replay یکسان تأیید شد؛ هش اجرای اولیه هم در alignment محفوظ است.

## بازبینی و بازتولید

[تصویر کنارهم capture و مرجع برای شش فریم](labeling/reference_match_sheet.png)

از ریشه مخزن، برای ساخت یک pilot جدید و سپس تطبیق:

```powershell
python dataset/prepare_rgb_pilot.py --input-dir captures_rgb/MLCAP_001_Baseline_30fps_rgb --out sim/rgb_baseline_labeled_replay
python dataset/label_rgb_pilot.py --pilot sim/rgb_baseline_labeled_replay --observations sim/rgb_baseline_pilot_20261127/visual_observations.json
python -m unittest discover -s dataset -p test_label_rgb_pilot.py -v
```

review بصری این فایل فقط متعلق به همین شش تصویر است؛ برای captureهای دیگر نباید بدون بازبینی کپی شود.
ابزار روی labelهای موجود دوباره نمی‌نویسد و اگر مرجع یکتا و دقیق نباشد، به‌جای پرکردن labelها خطا می‌دهد.

قدم بعد: گسترش همین جریان RGB به مجموعه‌های بیشتر با بازبینی موارد نامعلوم، سپس baseline و ارزیابی گروه‌بندی‌شده SVM.
