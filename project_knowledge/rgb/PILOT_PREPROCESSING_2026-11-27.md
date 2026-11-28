# اجرای ROI و preprocessing پایلوت RGB

**مرحله تکمیلی:** [مرجع شناسایی و ۳۸۴ label ثبت شد](PILOT_LABELING_2026-11-27.md).
عبارت خالی‌بودن labelها در متن زیر مربوط به پایان مرحله اولیه preprocessing است.

شش تصویر مجموعه `MLCAP_001_Baseline_30fps_rgb` به‌صورت نرم‌افزاری آماده شدند.
نتیجه: شش raster رنگی ۱۶۰×۱۲۰، شش تصویر صاف‌شده ۵۱۲×۵۱۲، شبکه ۸×۸،
۳۸۴ برش خانه و ۳۸۴ ردیف sum/mean RGB با ۸۱ نمونه در هر خانه.

[راهنما و نتیجه اعتبارسنجی](../../sim/rgb_baseline_pilot_20261127/README.md)

[شش ROI روی اصل تصاویر](../../sim/rgb_baseline_pilot_20261127/qa/source_overlays_contact_sheet.png)

[شش شبکه RGB پس از warp](../../sim/rgb_baseline_pilot_20261127/qa/grid_overlays_contact_sheet.png)

ابزار: [prepare_rgb_pilot.py](../../dataset/prepare_rgb_pilot.py).
از warp RGB موجود `prepare_monitor_capture.py` استفاده می‌کند؛ هندسه جدید، نقاط بیرونی صفحه را از white support می‌گیرد، نه centroid نشانگرها.
اجزای باریک حاشیه نمایشگر حذف شدند. برای تصویر با سه marker، دوازده vertex سه مربع، مدل projective مشترک می‌سازند و BR سیاه را استنتاج می‌کنند.
چهار تست مصنوعی در [test_prepare_rgb_pilot.py](../../dataset/test_prepare_rgb_pilot.py) پاس شدند؛ همه هشت رنگ، جهت grid، حفظ تمام START، استنتاج BR در END و رد ورودی فاقد white support را پوشش می‌دهند.

تمام شش منبع و شش overlay خروجی از نظر geometry دیده شدند. رنگ اصلی در سه کانال با یک homography یکسان resample شد.
هیچ threshold برای پیش‌بینی کلاس، white balance، gamma، denoise یا sharpening اعمال نشد.
اصل تصاویر ثابت ماند؛ برنامه از بازنویسی pilot دارای manifest یا labels جلوگیری می‌کند و این حفاظت نیز اجرا و تأیید شد.

نام Screenshot به frame_03 تبدیل نشد. ترتیب زمانی، optical frame index و JSONL فرستنده هنوز تأیید نشده‌اند.
همه `true_symbol`ها در `cell_labels.json` مقدار null دارند؛ mean RGB ویژگی است، نه ground truth.
استنتاج BR در تصویر پایانی با RMS حدود ۱٫۰۲ پیکسل برای نقاط سفید سازگار است؛ مختصات واقعی مستقل BR اندازه‌گیری نشده است.

مرحله بعد: تطبیق این captureها با JSONL دقیق فرستنده و بازبینی label واقعی ۰ تا ۷ برای سلول‌ها.
تعمیم تشخیص خودکار به تمام ۶۰ مجموعه، آموزش SVM و پیاده‌سازی RGB در RTL در این نوبت انجام نشده‌اند.
