# دامنه بررسی کدهای محسن

این جدول ۳۱ فایل فعلی دارای خطوط منتسب به محسن را فهرست می‌کند؛ همه ۴۰ مسیر تاریخی فایل مستقل نیستند. بررسی شامل خواندن source و بررسی هدفمند قراردادها/سناریوهاست، نه اثبات صحت تک‌تک خطوط. خالی‌بودن ستون یافته به معنی بدون‌باگ‌بودن فایل نیست.

| فایل فعلی | یافته مرتبط | دامنه شاهد |
|---|---|---|
| `camera_sim/camera_regs_pkg.sv` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `camera_sim/dvp_camera_model.sv` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `camera_sim/mipi_camera_model.sv` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `dataset/ambiguity_report.py` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `dataset/cell_error_report.py` | B09 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `dataset/check_linear_rule_rtl.py` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `dataset/evaluate_ambiguous_flag.py` | B02 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `dataset/export_linear_rule.py` | B03, B09 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `dataset/extract_frames_grayscale.py` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `dataset/extract_frames_rgb.py` | B11, B14 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `dataset/feature_correlation_pca.py` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `dataset/preprocess_dashboard.py` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `dataset/preprocess_visualize.py` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `dataset/run_cubeocc_top_image_sim.py` | B01 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `dataset/serve_symbols_review.py` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `dataset/svm_cv_report.py` | B09 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `dataset/symbols_review.html` | B01, B04 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `dataset/train_v2_svm.py` | B09 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `rtl/cubeocc_top.sv` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `rtl/cubeocc_tx.sv` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `rtl/dvp_to_axis.sv` | B07 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `rtl/dynamic_threshold_sampler.sv` | یافته مشخص تازه ثبت نشد | source/ساختار و ارتباط با مسیر؛ بدون اجرای جامع |
| `rtl/i2c_master.sv` | B05, B06 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `rtl/linear_rule_sampler.sv` | B13 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `tb/axis_cam_tb.sv` | B12 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `tb/cubeocc_top_image_tb.sv` | B08 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `tb/cubeocc_top_tb.sv` | B12 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `tb/cubeocc_tx_tb.sv` | B12 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `tb/dvp_camera_tb.sv` | B12 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `tb/i2c_cam_tb.sv` | B12 | source، قرارداد پروژه و سناریوهای گزارش‌شده |
| `tb/mipi_camera_tb.sv` | B12 | source، قرارداد پروژه و سناریوهای گزارش‌شده |

## شاخه‌ها و فایل‌های تاریخی

- `hls-draft/70d3df1`: سه فایل HLS و تغییر top؛ B10 از شرط دقیق همان نسخه است. فایل فعلی main جایگزین این الگوریتم نیست.
- `216e5d3` محلی: sampler دایره‌ای، link_decoder، تست decoder و نسخه‌های top/HLS؛ برای تشخیص وضعیت تاریخی خوانده شدند و در main فعلی فعال نیستند. هیچ شبیه‌سازی HLS یا decoder آرشیوی اجرا نشده است.

## ورودی‌های بیرون از انتساب مستقیم

guard، warp، قرارداد فریم و انتخاب top برای سنجش یکپارچه‌سازی خوانده شدند. باگ کلی این ماژول‌ها خودبه‌خود به محسن منتسب نشده است.

## اجرای واقعی و حدود آن

- B02: اجرای واقعی CLI با سه سطر fixture.
- B03: اجرای واقعی main exporter با fitter و داده کنترل‌شده.
- B01/B04: اجرای script واقعی HTML در Node با DOM/فایل‌سیستم mock.
- B14: اجرای تابع واقعی extractor با video capture و imwrite mock.
- B11: همان عملیات واقعی OpenCV روی دو تصویر مصنوعی؛ آزمون ویدئوی واقعی نیست.
- B10: مثال شرطی روی source؛ اجرای HLS نیست.
- سایر موارد: تحلیل ایستا؛ ابزار HDL موجود نبود.

جزئیات و پیشنهادها در [گزارش باگ‌ها](MOHSEN_CODE_REVIEW.md) است.
