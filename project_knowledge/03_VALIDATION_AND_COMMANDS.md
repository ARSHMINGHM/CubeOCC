# تست‌ها، ابزارها و بازتولید

## اجرای تکمیلی پس از بررسی اولیه

Vivado 2019.1 در `D:/Xilinx/Vivado/2019.1/bin` پیدا شد. نبودن آن روی PATH
به معنی نصب‌نبودن ابزار نبود. شبیه‌سازی واقعی RTL و سنتز تازه اکنون انجام شده‌اند؛
[گزارش تست‌های تازه](reviews/TEST_RESULTS_2026-11-23.md) بر شرح اجرای اولیه زیر مقدم است.
فرمان‌های بازتولید و محدودیت نتایج در همان گزارش ثبت شده‌اند.



## کار انجام‌شده در این بررسی

پایتون ۳.۱۱ در دسترس بود. هر ۴۰ فایل Python شامل فایل‌های ignored قدیمی،
در sender/dataset/camera_sim با ast.parse خوانده و از نظر نحو پاس شدند.
این آزمون وابستگی‌ها یا اجرای کامل فایل‌ها را تأیید نمی‌کند.
نمونه متن CubeOCC review test با no_ecc و hamming_15_11 تولید شد.
checker بدون ECC تطابق کامل، Hamming تعداد ۱۴ codeword سالم، و mapper
چهار DATA و ۲۱۰ بیت رفت‌وبرگشت صحیح گزارش کردند.
خروجی‌ها: sim/review_checks؛ گزارش قبلی: docs/PROJECT_REVIEW_2026-11-23.md.
تست تزریق خطا، GUI و مسیرهای BCH در این نوبت اجرا نشده‌اند.


## ابزار FPGA

نتایج جدید آماده‌سازی RGB، مستقل از تست‌های قدیمی FPGA: [۷ گروه و ۱۵ تست](rgb/DIVERSE_DATASET_2026-11-27.md). فرمان‌ها و محدودیت‌های تجمیع در [گزارش dataset](../sim/rgb_diverse_20261127/README.md) ثبت‌اند.

Vivado/xvlog/xelab/xsim/iverilog/verilator روی PATH پیدا نشد و مسیر قدیمی
X:/xilinx/Vivado/2019.1/bin موجود نبود. این فقط بررسی همین مسیرهاست؛
ادعا نمی‌کند هیچ نسخه نصب‌شده‌ای در کل دیسک وجود ندارد.
نتایج PASS قدیمی مستندات را به اجرای تازه نسبت نده.


## مجموعه فرمان فرستنده (از ریشه مخزن)

python sender/cubeocc_sender_gui.py --text "hello cubeocc" sim/sender_bitstreams --modes v1 --format bin
python sender/cubeocc_frame_mapper.py --bitstream <generated.bin> --out sim/sender_frames --image-mode all
python sender/Testing/check_sender_bitstream.py --input <original-file> --bitstream <generated.bin>
python sender/Testing/check_frame_mapping.py --bitstream <generated.bin> --frames <frames.jsonl>
python sender/cubeocc_frame_player.py --folder <images-folder>
برای checker متن، فایل اصلی باید دقیقاً همان بایت‌های ورودی، بدون newline اضافی باشد.


## ورودی شبیه‌سازی واقعی

run_roi_rtl_sim.py تصاویر را letterbox به ۱۶۰×۱۲۰ خاکستری می‌کند و mem می‌سازد.
run_roi_warp_grid_rtl_sim.py detector/warp/grid را مستقیماً به هم متصل می‌کند.
run_cubeocc_top_image_sim.py classifier خطی را نیز در مسیر دارد.
این اسکریپت‌ها --help دارند؛ قبل از اجرا input/output و --vivado-bin را تعیین کن.
بعضی prepare_outputها پوشه نتیجه قبلی را پس از بررسی marker حذف می‌کنند؛
برای تست تازه مسیر خروجی جدا بده و داده اصلی را output قرار نده.


## اعتبارسنجی مدل و RTL

check_linear_rule_rtl.py --sim-dir <run> کلمه و ambiguity را با مدل integer می‌سنجد.
cell_error_report.py خطای سلولی را با alignment می‌سنجد؛ محدودیت truth را بخوان.
audit_svm_pipeline.py ریسک leakage، duplicate و grouped CV را گزارش می‌دهد.
export_directional_dual_rtl.py ضرایب svh و vectors و JSON مدل را تولید می‌کند.
برای کامپایل sampler دوگانه include directory برابر rtl لازم است.


## تست‌بنچ‌های اصلی

tb/roi_start_detector_tb.sv: START/DATA/missing-marker/full-off و هندسه.
tb/grid_corner_frame_guard_tb.sv: حالات guard.
tb/directional_dual_polynomial_sampler_tb.sv: بردارهای integer و دو مدل.
tb/cubeocc_dual_classifier_image_tb.sv: تصاویر از ورودی تا دو خروجی.
tb/cubeocc_uart_stream_tb.sv: packet و waveform UART و بازسازی CubeOCC.
tb/cubeocc_uart_image_chain_tb.sv: مسیر تصویر تا UART با کلمات مرجع از قبل.
تست‌بنچ image که منتظر خروجی می‌ماند، آزمون streaming پیوسته نیست.


## مدیریت مدل در Vivado

vivado_create_project.tcl ایجاد پروژه با xc7a35tcpg236-1؛ پیش‌فرض top=cubeocc_top.
vivado/use_both_directional_models.tcl، use_old_poly_model.tcl و
use_pca30_fused_model.tcl انتخاب compile-time مدل در top دوگانه.
vivado/use_uart_old_poly.tcl و use_uart_pca30_fused.tcl انتخاب UART top.
report_*_resources.tcl سنتز OOC و گزارش منابع/تایمینگ می‌سازند.
بعد از تغییر generic باید synthesis مجدداً اجرا شود؛ netlist قدیمی عوض نمی‌شود.


## وابستگی‌های قابل مشاهده از imports

Pillow برای تصویر/GUI؛ numpy/pandas/scikit-learn برای تحلیل؛ matplotlib برای نمودار؛
OpenCV برای استخراج ویدئو؛ scipy در بعضی تحلیل‌ها؛ streamlit برای dashboard؛
tkinter و tkinterdnd2 اختیاری برای drag/drop. نسخه lockشده مشترک در مخزن دیده نشد.
فهرست دقیق import و CLI هر فایل در catalog/dataset.json و catalog/sender.json است.


## تست نهایی موردنیاز

پیام تصادفی جدید با JSONL دقیق، session جدید، مدل ثابت، هم‌ترازی مستقل از
پیش‌بینی، گزارش همه reject/dropها، BER پیش/پس ECC و تطابق فایل بازیابی‌شده.
پذیرش پیوسته دوربین و تایمینگ واقعی نیز باید جداگانه اثبات شوند.
