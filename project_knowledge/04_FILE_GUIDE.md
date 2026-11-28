# راهنمای فایل‌ها و محل ادامه بررسی


تمام فایل‌ها در inventory.csv شماره‌گذاری ضمنی و با مسیر کامل نسبی ثبت شده‌اند.
برای اطلاعات ساختاری تک‌تک فایل‌ها catalog/<top-level-directory>.json را باز کن.
موارد زیر نقشه معنایی کاربردهاست؛ وضعیت خواندن را از review_ledger بگیر.


## rtl — ماژول‌های اصلی و قدیمی

cubeocc_top: مسیر linear فعلی؛ cubeocc_dual_classifier_top: مسیر مدل‌های پژوهشی.
cubeocc_uart_stream_top: انتخاب مدل و ارسال نتیجه به یک پین.
roi_start_detector: تشخیص START و دنبال‌کردن چهار marker با runها.
roi_warp_grid_pipeline: اتصال detector/warp/grid/guard با تأخیر ورودی.
projective_warp_160x120: homography و dividerهای iterative؛ مسیر فعلی.
perspective_warp_160x120: warp چهارضلعی bilinear قدیمی.
grayscale_perspective_grid_8x8: نسخه قدیمی warp و grid ادغام‌شده.
grayscale_grid_8x8: grid streaming با phase accumulator.
grid_corner_frame_guard: تشخیص نوع فریم و threshold کالیبره‌شده از START.
linear_rule_sampler: جمع دایره، classifier خطی و ambiguity.
directional_dual_polynomial_sampler: هفت ویژگی و دو score polynomial.
dynamic_threshold_sampler: baseline تاریخی با threshold گوشه‌ها.
camera2_roi_programmer: تبدیل چهار نقطه به پنجره سنسور و فرمان‌های رجیستر.
i2c_master: کنترل سریال دوربین؛ اشکال ACK/divider در یافته‌ها ثبت شده.
dvp_to_axis: پل legacy دوربین به AXI؛ stall را پشتیبانی نمی‌کند.
cubeocc_tx: مولد الگوی ثابت آزمایشی؛ فرستنده عمومی فایل نیست.
uart_tx_byte: ارسال یک بایت 8N1؛ cubeocc_uart_frame_streamer: packet پانزده‌بایتی.
generated/dual_directional_coefficients.svh: توابع ضرایب مدل، با دست تغییر نده.
generated/dual_directional_models.json: ضرایب float/fixed و خطای in-sample.
generated/dual_sampler_vectors.txt: ورودی‌های آزمون parity RTL، نه دیتاست آموزش جدید.
generated/*resource_summary.json: خلاصه گزارش‌های سنتز تاریخی.


## sender

cubeocc_sender_gui.py: ECC و خروجی streaming؛ BitReader و writerهای bin/bits.
cubeocc_frame_mapper.py: تنظیمات شبکه، نگاشت payload، sequence، batch، PNG و GUI.
cubeocc_frame_player.py: کشف تصاویر، نمایش fullscreen و کنترل دستی/زمانی.
Testing/check_sender_bitstream.py: بررسی no-ECC و Hamming تمیز؛ BCH decode ندارد.
Testing/check_frame_mapping.py: START/END/CLK/sequence و بازسازی بیت‌های فریم.
READMEها راهنمای استفاده‌اند، بعضی مسیرهای نمونه متعلق به سیستم قبلی‌اند.


## dataset — دریافت، هندسه و مرور

extract_frames_grayscale.py: از ویدئو نقاط تغییر و تصویر پایدار استخراج می‌کند.
extract_frames_rgb.py: استخراج نسخه RGB ویدئوها.
prepare_monitor_capture.py: انتخاب گوشه دستی/خودکار، warp و blur/downsample آفلاین.
roi_start_detector_model.py: مرجع پایتونی tracker؛ صحت آن جایگزین RTL نیست.
roi_corner_labeler.py: ابزار Tk برای true/mid/false هندسه و نقاط annotate.
compare_roi_reference.py: مرجع robust بر پایه component/edge fitting برای مقایسه ROI.
run_roi_rtl_sim.py: تصاویر اصلی -> mem -> XSim detector -> نتایج مرور.
run_grayscale_grid_rtl_sim.py: آزمایش warp/grid با ROI از قبل مشخص.
run_roi_warp_grid_rtl_sim.py: هندسه زنده RTL از ابتدا تا grid.
run_cubeocc_top_image_sim.py: مسیر کامل linear و manifest مرور خروجی.
serve_roi_rtl_review.py، serve_roi_comparison_review.py، serve_grayscale_grid_review.py،
serve_symbols_review.py: راه‌اندازی HTTP محلی برای فایل HTML متناظر.
roi_rtl_review.html: مرور ROI و نگهداری gradeها.
roi_comparison_review.html: مقایسه مرجع و RTL.
grayscale_grid_review.html: مرور warp/cellها و کیفیت هندسه.
symbols_review.html: مرور کلمات و خروجی classifier.


## dataset — خطا، مدل، ویژگی و export

cell_error_report.py: load_frames، truth، alignment DP و خطای بیت/خانه.
svm_cv_report.py: روش‌های ویژگی مختلف، linear/poly/RBF، grouped CV و cost.
export_linear_rule.py: fit، حذف تقسیم، quantization و rule.json.
check_linear_rule_rtl.py: integer reference و بررسی mismatch کلمه و kind.
ambiguity_report.py: sweep دلتا و تعداد سلول نامطمئن، tradeoff خطا/حذف خوب‌ها.
evaluate_ambiguous_flag.py: precision/recall/FPR برچسب‌های kind=4/5.
audit_svm_pipeline.py: ممیزی truth/alignment/duplicates و مقایسه PCA/LDA.
feature_correlation_pca.py: همبستگی و PCA توصیفی ویژگی‌های اولیه.
compare_feature_reduction.py: subset/PCA/LDA با validation گروهی.
explore_hardware_features.py: maskهای مختلف و ویژگی‌های کم‌هزینه.
explore_directional_neighbors.py: جست‌وجوی ۲۵۵ subset از هشت جهت و مدل‌های تجمیعی.
compare_directional_pca_lda.py: PCA/LDA روی هفت ویژگی منتخب و polynomial.
export_directional_dual_rtl.py: fit نهایی، ادغام PCA، ضرایب fixed و بردار آزمون.
visualize_directional_pca30.py: اطلس و برش مرز تصمیم صرفاً برای نمایش.
train_v2_svm.py: آزمایش قدیمی آموزش؛ با grouped evaluator فعلی خلط نشود.
test_svm_eval.py، export_svm_weights.py، find_missed_bads.py: فایل‌های قدیمی ignored
که روی دیسک موجودند و در فهرست آمده‌اند؛ صرف git ls-files آن‌ها را نشان نمی‌دهد.
preprocess_visualize.py و preprocess_dashboard.py: مقایسه بصری فیلترها آفلاین.


## camera_sim

camera_regs_pkg.sv: قرارداد رجیسترهای generic، نه رجیستر واقعی آماده برد.
dvp_camera_model.sv: سنسور رفتاری با cropping، H/V blanking و mem/test pattern.
mipi_camera_model.sv: مدل byte stream و packet header رفتاری؛ PHY نیست.
image_to_mem.py: تصویر به grayscale hex، هر خط یک پیکسل row-major.


## tb

catalog/tb.json نام module/task و محل check/fatal/result هر تست را ثبت می‌کند.
تست‌ها شامل DVP/MIPI، I2C، AXI، ROI، camera2 programmer، guard، grid، top،
دو classifier و UART هستند. عبور یک تست فقط قرارداد همان تست را پوشش می‌دهد.


## داده و خروجی‌ها

captures_grayscale: ۶۲ مجموعه شرایط ثبت تصویر؛ frame_00 معمولاً START است.
captures_rgb: داده‌های RGB، به معنی وجود گیرنده RGB کامل نیست.
sim/cubeocc_top_all*: نتایج geometry، symbols، تصاویر و gradeهای دستی تاریخی.
sim/sender_bitstreams_* و sender_frames_*: خروجی encode/map پیام‌های کوتاه/بلند.
sim/warp_*: آزمایش‌های crop/threshold/warp؛ از ورودی تولیدشده با camera capture فرق دارد.
directional_neighbor_latest: جست‌وجوی جهت‌ها و prediction/paired analysis.
directional_reduction_latest: مقایسه PCA/LDA و مدل PCA30.
feature_reduction_latest، hardware_feature_exploration_latest: مقایسه‌های feature.
feature_analysis_none/opt4 و svm_cv_*: خروجی‌های شرایط preprocessing مختلف.
linear_rule، linear_rule_bilinear، linear_rule_start: ضرایب تنظیمات سفید متفاوت.


## hls و vivado

hls/cubeocc_hls.cpp/.h/.tb.cpp: prototype عبور AXI pixel و تست C++.
hls/cubeocc_hls_prj: کد تولیدی HLS، گزارش‌ها، IP و build؛ مرجع اصلی cpp بالاست.
vivado_create_project.tcl و hls_create_project.tcl: ایجاد پروژه ابزارها.
fix_hls_export.bat/.ps1: اصلاح/بسته‌بندی export قدیمی؛ قبل از اجرا مسیرها بررسی شوند.
vivado/select_*.tcl و use_*.tcl: انتخاب top/model و افزودن sourceهای لازم.
vivado/report_*.tcl: ساخت گزارش منابع/زمان‌بندی.
vivado/CubeOCC: پروژه/کَش/درایور/netlist تولیدی؛ دستی توسعه داده نشود.
repomix-output.xml: snapshot تجمیعی تاریخی؛ فایل اصلی زنده مرجع است.
docs PDF و تصاویر طراحی: آرشیو توضیح؛ فعلاً فقط ثبت بایتی/تصویری شده‌اند.
CubeOCC_Obsidian_Vault.rar: آرشیو موجود کاربر، باز/استخراج/تغییر داده نشده.


## مستندات Obsidian

01 الزامات، 03 پروتکل، 04 دو دوربین، 05 streaming، 06 parallel اختیاری،
07 خانواده ECC و ابزار فرستنده، 08 دوربین رفتاری، 09 پردازش‌های آزمایشی،
10 تطبیق اختیاری، 11 checklist، 12 تصمیم‌ها، 13 برنامه تاریخی، 14 واژه‌نامه،
15_01 تا 15_08 دیتاست/هندسه، 15_09 تا 15_18 تاریخ classifier اولیه،
15_19 ممیزی leakage، 15_20 تا 15_23 feature/PCA/LDA، 15_24 مدل دوگانه،
15_25 UART، 16 roadmap و 17 پاسخ‌های فنی محسن.
وضعیت checkbox و hubهای قدیمی الزاماً با implementation فعلی به‌روز نیست.
