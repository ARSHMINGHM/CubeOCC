# مرجع و labelهای پایلوت RGB

شش تصویر پایلوت با بررسی دیداری سلول‌ها و مقایسه ۲۴ JSONL رنگی تطبیق داده شدند.
مرجع یکتا: پیام کوتاه `no_ecc` با preset `8x8_rgb_clk_sequence_seq8`.
۳۸۴ نماد دقیقاً برابرند؛ نزدیک‌ترین candidate دیگر ۱۳۹ اختلاف دارد.

ترتیب منطقی: frame_00 START، frame_01 DATA1، frame_02 DATA2، Screenshot DATA3، frame_04 DATA4، frame_05 END.
نام اصل Screenshot تغییر نکرد. timestamp ثبت دوربین وجود ندارد؛ ترتیب منطقی مرجع با زمان‌بندی capture یکی فرض نشد.

[گزارش کامل و فایل‌ها](../../sim/rgb_baseline_pilot_20261127/LABELING.md)

[بازبینی شش capture کنار مرجع](../../sim/rgb_baseline_pilot_20261127/labeling/reference_match_sheet.png)

۳۸۴ label در `cell_labels.json` ثبت شد و CSVهای labeled شامل تمام ۳۸۴ خانه و ۲۳۶ خانه DATA جدا آماده شدند.
هر هشت کلاس در DATA حاضر است. ۷۰۸ بیت فیزیکی به ۳۲ بیت sequence، ۶۰۸ بیت bitstream و ۶۸ بیت padding تفکیک شد.
۷۶ بایت بازسازی‌شده از annotationهای بصری با فایل فرستنده برابر است؛ این تست دقت classifier خودکار یا FPGA نیست.

ابزار [label_rgb_pilot.py](../../dataset/label_rgb_pilot.py) بر مبنای تطابق دقیق یکتا عمل می‌کند، labels غیرخالی را بازنویسی نمی‌کند و backup قالب اولیه را حفظ می‌کند.
شش تست در [test_label_rgb_pilot.py](../../dataset/test_label_rgb_pilot.py) پاس شدند؛ اجرای امن روی کپی خالی، خروجی یکسان ساخت و حفاظت از labelهای موجود هم اجرا شد.

مرحله بعد: گسترش RGB preprocessing و labeling به captureهای بیشتر، ثبت موارد نامعلوم بدون ساختن truth از پیش‌بینی، سپس آموزش/مقایسه گروه‌بندی‌شده مدل رنگی.

به‌روزرسانی: [شش مجموعهٔ بیشتر و جدول مشترک هفت گروه آماده شد](DIVERSE_DATASET_2026-11-27.md). مرحلهٔ مدل هنوز انجام نشده است.
