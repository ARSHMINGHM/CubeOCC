# گزارش مستند مشارکت‌های محسن در CubeOCC

تاریخ بررسی: ۲۰۲۶-۱۱-۲۳

حساب GitHub: MohsenSafari83؛ هویت Git: Mohsen <mohsenn.safari83@gmail.com>.
این تطبیق علاوه بر تنظیمات محلی با پاسخ عمومی API یک کامیت تأیید شد.
چهار سرشاخه فعلی remote با git ls-remote خوانده و با objectهای محلی تطبیق داده شدند.
گزارش بر اساس author کامیت، diff واقعی، تاریخچه تغییر نام و blame نسخه committed HEAD است.
Git ثبت می‌کند چه کسی تغییر را commit کرده؛ اثبات نمی‌کند همه ایده‌ها یا تمام متن کد را تنها همان فرد نوشته است.
Pushکننده با author لزوماً یکی نیست و سابقه push کامل از Git قابل استخراج نیست.


## آمار و دامنه

- در تاریخچه main روی GitHub: 26
- روی شاخه دیگر GitHub، خارج از main: 2
- رکورد داخلی stash محلی: 3
- فقط در شاخه محلی قابل مشاهده: 1
- مجموع کامیت‌های غیرmerge منتشرشده تو: 27
- مسیرهای تاریخی یکتا در تغییرات مستقیم غیرstash/غیرmerge: 2590
- این تعداد مسیر شامل داده، کد، مستند و خروجی ابزار است؛ تعداد فایل کدنویسی‌شده نیست.
- یک merge روی main جدا ثبت شده و محتوای واردشده از آرمین کدنویسی مستقیم تو حساب نشده.
- تاریخ کارهای commitشده تو از ۲۰۲۶-۰۸-۲۳ تا ۲۰۲۶-۱۰-۱۳ است؛ فعالیت issue تا ۲۰۲۶-۱۰-۲۲ هم دیده شد.
- تاریخ‌ها در فهرست کامیت از Git با offset +03:30 نگه داشته شده‌اند.


## حوزه‌های نقش تو

۱. مدل‌سازی رفتاری دوربین، ROI سمت سنسور و تست جریان پیکسل.
۲. زیرساخت RTL رابط I2C و DVP/AXI و تست‌های اتصال.
۳. پیش‌نویس HLS و مولد الگوی فرستنده RTL.
۴. ثبت دیتاست خاکستری/RGB و استخراج فریم از ویدئو و برچسب‌گذاری شرایط.
۵. sampler آستانه پویا و ابزار replay/مرور بصری خروجی گیرنده.
۶. baseline خطا، تحلیل ویژگی، cross-validation، SVM و مقایسه preprocessing.
۷. تبدیل classifier خطی به منطق integer در RTL و تطبیق bit-exact.
۸. کالیبراسیون سفید هر خانه از START و تشخیص فریم مبهم.
۹. مستندسازی نتایج، تصمیم‌ها، روش بازتولید و نگهداری مخزن.


## فهرست زمانی کامل کارها و فایل‌های اصلی



### 2026-08-23T22:29:03+03:30 | d4412db | در تاریخچه main روی GitHub

docs: update obsidian vault for DVP focus and OV5640 sim models
ساخت مدل رفتاری دوربین DVP و MIPI-style، بسته رجیسترها و دو تست‌بنچ دوربین؛ مدل‌سازی ROI سمت سنسور، زمان‌بندی پیکسل و مقایسه پنجره‌های Full/Half/Narrow. مستندات قرارداد دوربین و تصمیم‌های پروژه نیز به‌روز شدند. این مدل رفتاری است، نه پیاده‌سازی PHY واقعی MIPI.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/d4412dbd4e171b124628e4ee324509cfdca769dc
شاخه‌های remote حاوی کامیت: hls-draft, main, v2/threshold-baseline-debug, vivado_review
- `M: CubeOCC_Obsidian_Vault/08_SIMULATION_CAMERA_MODEL.md`
- `M: CubeOCC_Obsidian_Vault/12_DECISION_LOG.md`
- `A: camera_sim/camera_regs_pkg.sv`
- `A: camera_sim/dvp_camera_model.sv`
- `A: camera_sim/dvp_camera_tb.sv`
- `A: camera_sim/mipi_camera_model.sv`
- `A: camera_sim/mipi_camera_tb.sv`


### 2026-08-25T00:26:02+03:30 | 1d51a77 | در تاریخچه main روی GitHub

feat(rtl): add standard I2C master and DVP-to-AXIS bridge
افزودن I2C master با SDA دوطرفه و رجیسترهای ۱۶بیتی، پل DVP به AXI4-Stream، تست یکپارچه AXI و I2C؛ انتقال دو تست‌بنچ دوربین از camera_sim به tb بدون تغییر محتوا. این کامیت پیدایش این دو ماژول اصلی در تاریخچه است؛ تغییرات بعدی هم‌تیمی جداست.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/1d51a77c27e1f4a732a801551ca3a728663dd240
شاخه‌های remote حاوی کامیت: hls-draft, main, v2/threshold-baseline-debug, vivado_review
- `M: CubeOCC_Obsidian_Vault/12_DECISION_LOG.md`
- `A: rtl/dvp_to_axis.sv`
- `A: rtl/i2c_master.sv`
- `A: tb/axis_cam_tb.sv`
- `R100: camera_sim/dvp_camera_tb.sv -> tb/dvp_camera_tb.sv`
- `A: tb/i2c_cam_tb.sv`
- `R100: camera_sim/mipi_camera_tb.sv -> tb/mipi_camera_tb.sv`


### 2026-08-25T00:43:15+03:30 | 168a4a0 | در تاریخچه main روی GitHub

docs: add camera output bit-width benchmark as V2 optional experiment
ثبت آزمایش اختیاری پهنای داده RAW8/RGB565 در پرسش‌های V2؛ متن این آزمایش ایده را به آرمین نسبت می‌دهد. سهم قابل انتساب تو ثبت و مستندسازی آن است، نه ادعای ابداع ایده.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/168a4a06668e7cad79bb31c9aca0a06c2ca5b374
شاخه‌های remote حاوی کامیت: hls-draft, main, v2/threshold-baseline-debug, vivado_review
- `M: CubeOCC_Obsidian_Vault/02_OPEN_QUESTIONS.md`


### 2026-08-25T23:47:39+03:30 | a76b59d | روی شاخه دیگر GitHub، خارج از main

chore: add vivado project to branch for Armin's review
آماده‌سازی و ثبت پروژه CubeOCC_Sim برای بررسی آرمین و توضیح جریان streaming. بیشتر مسیرها پروژه، کپی source، cache، log و خروجی شبیه‌سازی‌اند؛ نباید همه آن‌ها کد مستقل تازه حساب شوند. روی شاخه vivado_review موجود است و به main فعلی نرسیده.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/a76b59d2ba49331f05ddc42d7e58f7bda168a924
شاخه‌های remote حاوی کامیت: vivado_review
- `M: CubeOCC_Obsidian_Vault/05_V1_STREAMING_PIPELINE.md`
  سایر مسیرها، با ریزنام در ضمیمه: tool_project_or_generated=93


### 2026-08-27T18:16:02+03:30 | 70d3df1 | روی شاخه دیگر GitHub، خارج از main

draft: HLS payload extraction and frame detection logic
پیش‌نویس HLS برای نگهداری grid، threshold، تشخیص marker/CLK و استخراج بیت‌های payload؛ تغییر تست C++ برای چهار فریم START/DATA0/DATA1/STOP و تغییر top به HLS free-running بدون AXI-Lite. روی hls-draft است؛ نسخه HLS فعلی main همچنان pass-through است. وجود کد آزمایشی و پیام C-SIM PASS، به‌تنهایی تأیید بازیابی payload نیست.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/70d3df10a65f6a1fc2b7a578a465ef075894f3f5
شاخه‌های remote حاوی کامیت: hls-draft
- `M: hls/cubeocc_hls.cpp`
- `M: hls/cubeocc_hls.h`
- `M: hls/cubeocc_hls_tb.cpp`
- `M: rtl/cubeocc_top.sv`
  سایر مسیرها، با ریزنام در ضمیمه: tool_project_or_generated=424, other=1


### 2026-08-27T20:05:53+03:30 | 76eb2e9 | در تاریخچه main روی GitHub

feat(rtl): add CubeOCC transmitter (frame generator)
نوشتن مولد الگوی RTL فرستنده cubeocc_tx و تست‌بنچ آن؛ تولید START/DATA0/DATA1/STOP و toggle خانه CLK در raster آزمایشی ۱۲۸×۷۲۰. این مولد الگوی تست است و با GUI عمومی فرستنده فایل تفاوت دارد.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/76eb2e9b6d86f674633ac20e3449308eba87dfb7
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `A: rtl/cubeocc_tx.sv`
- `A: tb/cubeocc_tx_tb.sv`


### 2026-09-06T17:59:29+03:30 | 2484020 | در تاریخچه main روی GitHub

Merge branch 'main' of https://github.com/ARSHMINGHM/CubeOCC
ادغام main آرمین با شاخه کاری خودت. این فعالیت یکپارچه‌سازی است؛ فایل‌هایی که از طرف دیگر merge وارد شده‌اند به‌عنوان کدنویسی مستقیم تو حساب نشده‌اند.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/248402054eed70c64622272365fed8fa705300fc
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
محتوای merge برای انتساب کدنویسی مستقیم استفاده نشده است.


### 2026-09-08T23:06:19+03:30 | 12208fb | در تاریخچه main روی GitHub

chore(dataset): capture ML rows 055-062 and add extraction scripts
ثبت مرحله اول تصاویر دیتاست ردیف‌های ۰۵۵ تا ۰۶۲، افزودن اسکریپت استخراج frame از ویدئو و تغییر تنظیمات workspace/graph Obsidian. مسیر اولیه اسکریپت dataset/extract_frames.py بود.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/12208fbdf33162790687dc8ba1930a9ad1935f75
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `A: dataset/extract_frames.py`
  سایر مسیرها، با ریزنام در ضمیمه: editor_settings=2, image_or_video_data=105


### 2026-09-08T23:15:10+03:30 | 5a2d5ee | در تاریخچه main روی GitHub

chore(dataset): capture ML rows 055-062 and add extraction scripts
اصلاح نام دو پوشه MLCAP_060_Locked_Bright.mp4 و MLCAP_061_Locked_Angle15.mp4 با حذف پسوند .mp4 از نام پوشه؛ ۲۶ تصویر با محتوای یکسان جابه‌جا شده‌اند و تصویر تازه اضافه نشده است. عنوان تکراری کامیت این جزئیات را نشان نمی‌دهد؛ نتیجه از diff واقعی استخراج شده.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/5a2d5eec4f319b440fe70bd15e6dbad8d298dd79
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
  سایر مسیرها، با ریزنام در ضمیمه: image_or_video_data=26


### 2026-09-09T22:58:59+03:30 | c22e2ae | در تاریخچه main روی GitHub

chore(dataset): capture ML rows 037 to 054
ثبت تصاویر شرایط دیتاست ۰۳۷ تا ۰۵۴ در captures. ریز نام تمام تصویرها و پوشه‌ها در file_changes.csv و FILES_BY_COMMIT.md ثبت است.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/c22e2ae5abda239a9c49038f75c042627777bbc7
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
  سایر مسیرها، با ریزنام در ضمیمه: image_or_video_data=235


### 2026-09-10T21:27:21+03:30 | 063c693 | در تاریخچه main روی GitHub

chore(dataset): capture ML rows 020 to 036
ثبت تصاویر شرایط دیتاست ۰۲۰ تا ۰۳۶ در captures؛ این سهم داده‌برداری/آماده‌سازی داده است، نه افزایش خط کد.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/063c6930534ef9119e2a98c8fca30763c19fafdc
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
  سایر مسیرها، با ریزنام در ضمیمه: image_or_video_data=221


### 2026-09-11T16:54:42+03:30 | db4e06c | در تاریخچه main روی GitHub

chore(dataset): complete 8x8 grayscale ML dataset (rows 001-062)
تکمیل ثبت دیتاست خاکستری ۸×۸ طبق عنوان کامیت تا ردیف‌های ۰۰۱ تا ۰۶۲. تعداد پوشه‌ها و فایل‌های واقعی را از ضمیمه بخوان؛ عنوان کامیت به‌تنهایی صحت همه نمونه‌ها را ثابت نمی‌کند.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/db4e06c0fff36a366e2c25d8d2a1cac6bbb43ef1
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
  سایر مسیرها، با ریزنام در ضمیمه: image_or_video_data=247


### 2026-09-13T17:11:19+03:30 | 8323777 | در تاریخچه main روی GitHub

chore(dataset): capture RGB ML rows 058, 060-062 and add RGB extraction script
تفکیک داده خاکستری به captures_grayscale، تغییر نام extract_frames.py به extract_frames_grayscale.py، افزودن extract_frames_rgb.py و شروع ثبت تصاویر RGB شرایط ۰۵۸، ۰۶۰ تا ۰۶۲. جابه‌جایی تصویرها ساخت مجدد همه آن‌ها محسوب نمی‌شود.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/83237778ae55c15524afcc15ec777189f967bce5
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `R100: dataset/extract_frames.py -> dataset/extract_frames_grayscale.py`
- `A: dataset/extract_frames_rgb.py`
  سایر مسیرها، با ریزنام در ضمیمه: image_or_video_data=832


### 2026-09-14T20:11:53+03:30 | 8e128e9 | در تاریخچه main روی GitHub

chore(dataset): capture RGB ML rows up to 026
گسترش captureهای RGB طبق عنوان تا ردیف ۰۲۶ و اصلاح اسکریپت استخراج RGB؛ فایل‌ها و تعداد واقعی assetها در ضمیمه آمده‌اند.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/8e128e942c0d5e299997b76e11e48d327f2ec8c5
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `M: dataset/extract_frames_rgb.py`
  سایر مسیرها، با ریزنام در ضمیمه: image_or_video_data=186


### 2026-09-15T22:56:13+03:30 | 38d6232 | در تاریخچه main روی GitHub

chore(dataset): complete RGB ML dataset (rows 001-062)
مرحله تکمیل ثبت RGB با عنوان ردیف‌های ۰۰۱ تا ۰۶۲. تعداد تصویرهای فعلی RGB را جدا از تعداد شرایط و از ادعای عنوان گزارش می‌کنیم.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/38d62329e833062e7e8dcc1e6102e354f5974e43
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
  سایر مسیرها، با ریزنام در ضمیمه: image_or_video_data=150


### 2026-09-19T22:43:32+03:30 | 216e5d3 | فقط در شاخه محلی قابل مشاهده

Archive V1 pipeline: circular_sampler, link_decoder and top integration
آرشیو V1 روی شاخه محلی v1_dynamic_threshold: sampler دایره‌ای با threshold ثابت، link_decoder با FSM START/DATA/END و استخراج ۵۹ بیت و حذف capture تکراری با CLK؛ تست‌بنچ decoder و اتصال top؛ نسخه HLS نیز به جمع/شمارنده خانه‌ها تغییر کرده. از هیچ‌یک از شاخه‌های فعلی remote قابل دسترسی نیست؛ به‌عنوان کار محلی ثبت شده، نه کار منتشرشده فعلی GitHub.
شاخه‌های remote حاوی کامیت: هیچ‌کدام از چهار شاخه فعلی
- `M: .gitignore`
- `M: hls/cubeocc_hls.cpp`
- `M: hls/cubeocc_hls.h`
- `A: rtl/circular_sampler_8x8.sv`
- `M: rtl/cubeocc_top.sv`
- `A: rtl/link_decoder.sv`
- `M: tb/cubeocc_top_tb.sv`
- `A: tb/link_decoder_tb.sv`


### 2026-09-19T23:47:06+03:30 | 72cc050 | در تاریخچه main روی GitHub

Add dynamic threshold sampler learning from 4 corners
ساخت dynamic_threshold_sampler بر مبنای نمونه‌برداری دایره‌ای و یادگیری سطح سفید از چهار گوشه؛ اتصال مستقیم ROI/warp/grid به sampler در cubeocc_top و تغییر تست top. منطق ROI/warp/grid موجود را استفاده کردی؛ ایجاد آن‌ها در این کامیت کار تو نبوده.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/72cc0506d99b89537574ab15e09753f7a9cbcd1d
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `M: rtl/cubeocc_top.sv`
- `A: rtl/dynamic_threshold_sampler.sv`
- `M: tb/cubeocc_top_tb.sv`


### 2026-09-20T12:21:18+03:30 | c91efc5 | در تاریخچه main روی GitHub

Implement dynamic threshold sampler with ROI-gated learning and visual review tooling
گیت‌کردن یادگیری/جمع‌آوری با roi_valid، افزودن runner تصویر تا خروجی symbols، UI مرور و grade و launcher محلی آن، افزودن cubeocc_top_image_tb و اصلاح تست top. این بخش زیرساخت بررسی بصری نتیجه classifier را ایجاد کرده است.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/c91efc5063a0713933e27e05836e227bc736f850
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `A: dataset/run_cubeocc_top_image_sim.py`
- `A: dataset/serve_symbols_review.py`
- `A: dataset/symbols_review.html`
- `M: rtl/cubeocc_top.sv`
- `M: rtl/dynamic_threshold_sampler.sv`
- `A: tb/cubeocc_top_image_tb.sv`
- `M: tb/cubeocc_top_tb.sv`


### 2026-10-07T20:05:53+03:30 | be62504 | در تاریخچه main روی GitHub

dataset: compile grid_corner_frame_guard in cubeocc_top image sim
رفع فهرست کامپایل runner شبیه‌سازی تصویر با افزودن grid_corner_frame_guard.sv. ساخت خود guard به آرمین تعلق دارد؛ سهم این کامیت اصلاح یکپارچه‌سازی و compile dependency است.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/be62504283a579c76086027eb8de3bb10863163d
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `M: dataset/run_cubeocc_top_image_sim.py`


### 2026-10-07T20:48:26+03:30 | 076f0f9 | در تاریخچه main روی GitHub

Add cell-level error baseline and guard logging testbench
ساخت گزارش خطای سلولی cell_error_report، ثبت baseline classifier و افزودن logging خروجی guard و state/threshold در تست‌بنچ تصویر برای پیدا کردن علت خطاها.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/076f0f9d1aecf5ebf1657e9025c734ccf653af5e
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `A: CubeOCC_Obsidian_Vault/15_09_V2_DYNAMIC_THRESHOLD_BASELINE_FINDINGS.md`
- `A: dataset/cell_error_report.py`
- `M: tb/cubeocc_top_image_tb.sv`


### 2026-10-09T03:13:31+03:30 | 242d8dd | در تاریخچه main روی GitHub

Add SVM cross-validation scripts and fixed cell-error report
افزودن svm_cv_report برای ارزیابی SVM، train_v2_svm و دو ابزار مشاهده preprocessing، اصلاح گزارش خطا و alignment؛ تغییر چند تصویر/label مرور نیز ثبت شده. روش truth مبتنی بر رأی و alignment وابسته به golden محدودیت دارد و مستقل نهایی نیست.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/242d8dd2811fd53be10237c7e6fb869439bdec9e
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `M: dataset/cell_error_report.py`
- `A: dataset/preprocess_dashboard.py`
- `A: dataset/preprocess_visualize.py`
- `A: dataset/svm_cv_report.py`
- `A: dataset/train_v2_svm.py`
  سایر مسیرها، با ریزنام در ضمیمه: image_or_video_data=6, analysis_or_simulation_output=1


### 2026-10-09T12:21:31+03:30 | b845371 | در تاریخچه main روی GitHub

docs: add neighbor-feature ablation and paired bootstrap to V2 findings
مستندسازی ablation ویژگی همسایه و تحلیل paired bootstrap برای توجیه انتخاب ویژگی‌ها و مقایسه مدل؛ این یک کار تحلیل/ثبت نتیجه است.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/b845371a98c3af439c8fa90f03d3a337e5ecd479
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `M: CubeOCC_Obsidian_Vault/15_09_V2_DYNAMIC_THRESHOLD_BASELINE_FINDINGS.md`


### 2026-10-09T23:08:35+03:30 | 43a35b9 | در تاریخچه main روی GitHub

rtl: add linear_rule_sampler (frame white reference + neighbour sums, no divider)
نوشتن linear_rule_sampler: classifier خطی تقسیم‌حذف‌شده بر پایه جمع شدت خانه، جمع همسایه‌ها و مرجع سفید؛ FSM برای ارزیابی ترتیبی ۶۴ خانه و نوع فریم مبتنی بر guard.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/43a35b9e66d62662ae1dee05054755315ffefdb6
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `A: rtl/linear_rule_sampler.sv`


### 2026-10-09T23:08:59+03:30 | f1b3ce1 | در تاریخچه main روی GitHub

top/tb/runner: use linear_rule_sampler, wire guard flags, log symbols_kind, natural frame sort
جایگزینی sampler در top با linear_rule_sampler، اتصال پالس‌های guard، افزودن symbols_kind به خروجی و log تست، تغییر runner برای source جدید و مرتب‌سازی طبیعی فایل‌های frame.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/f1b3ce19ef2fb7839a505f142980fd009e006a56
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `M: dataset/run_cubeocc_top_image_sim.py`
- `M: rtl/cubeocc_top.sv`
- `M: tb/cubeocc_top_image_tb.sv`


### 2026-10-09T23:09:24+03:30 | e3deac6 | در تاریخچه main روی GitHub

dataset: add RTL-vs-integer-model checker and division-free rule exporter
ساخت exporter قاعده خطی، fold کردن scaler و normalization داخل ضرایب، مقایسه float/int با عرض بیت‌های مختلف، خروجی rule.json؛ ساخت checker برای تطبیق کلمات RTL با مدل محاسبات صحیح.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/e3deac66dbfeb76837a1400e2ae13e1639505ed9
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `A: dataset/check_linear_rule_rtl.py`
- `A: dataset/export_linear_rule.py`
  سایر مسیرها، با ریزنام در ضمیمه: analysis_or_simulation_output=1


### 2026-10-09T23:09:36+03:30 | 7839f4f | در تاریخچه main روی GitHub

docs: record linear rule RTL result and frame-kind findings
ثبت نتیجه RTL قاعده خطی و یافته‌های نوع فریم در گزارش V2؛ اعداد این کامیت تاریخی و مربوط به golden همان تاریخ‌اند.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/7839f4f0f1374876a23afb6d1aac44be78bc28dc
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `M: CubeOCC_Obsidian_Vault/15_09_V2_DYNAMIC_THRESHOLD_BASELINE_FINDINGS.md`


### 2026-10-10T18:05:35+03:30 | 20818a7 | در تاریخچه main روی GitHub

rtl: per-cell START white map in linear_rule_sampler (all-cell error 0.63 percent)
تبدیل مرجع سفید تخت چهارگوشه به map سفید جداگانه ۶۴ خانه از START؛ افزودن start_sum/start_valid به RTL و پشتیبانی --white-ref start در exporter/checker، ثبت ضرایب جدید و نتیجه مقایسه مرجع سفید.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/20818a7b053ff2f12576dec19a28bdafd48fb2ca
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `M: CubeOCC_Obsidian_Vault/15_09_V2_DYNAMIC_THRESHOLD_BASELINE_FINDINGS.md`
- `M: dataset/check_linear_rule_rtl.py`
- `M: dataset/export_linear_rule.py`
- `M: rtl/linear_rule_sampler.sv`
  سایر مسیرها، با ریزنام در ضمیمه: analysis_or_simulation_output=1


### 2026-10-12T07:24:52+03:30 | 78c0785 | در تاریخچه main روی GitHub

rtl: flag DATA frames with >= 3 uncertain cells as tuser=5
افزودن تشخیص frame مبهم از تعداد خانه‌های نزدیک مرز تصمیم؛ شمارش uncertain cell و خروجی kind=5 برای حداقل سه خانه؛ ابزار sweep ambiguity_report و تطبیق checker با flag جدید. کلمه بیت‌ها عوض نمی‌شود، برچسب کیفیت فریم اضافه می‌شود.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/78c07856919fc0188107689ef3182db02e75a6ac
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `M: CubeOCC_Obsidian_Vault/15_09_V2_DYNAMIC_THRESHOLD_BASELINE_FINDINGS.md`
- `A: dataset/ambiguity_report.py`
- `M: dataset/check_linear_rule_rtl.py`
- `M: dataset/export_linear_rule.py`
- `M: rtl/linear_rule_sampler.sv`


### 2026-10-13T18:59:08+03:30 | 0a5a0af | در تاریخچه main روی GitHub

v2: nonlinear SVM exploration, feature analysis, complete documentation
گسترش ارزیابی nonlinear شامل poly2/RBF و Gaussian و اجرای موازی، تحلیل correlation/PCA ویژگی‌ها، ارزیابی precision/recall/FPR پرچم ambiguity، بازآموزی و ثبت ضرایب، اصلاح تست‌بنچ، مستندسازی گسترده V2، ثبت خروجی‌های آزمایش، پاک‌سازی تولیدشدنی‌ها و گسترش gitignore. این تحقیق و تصمیم‌گیری با پیاده‌سازی مدل‌های directional/PCA30 و UART بعدی آرمین یکی نیست.
شاهد: https://github.com/ARSHMINGHM/CubeOCC/commit/0a5a0af6b7e4038d7c86e6b856df01d89da5328d
شاخه‌های remote حاوی کامیت: main, v2/threshold-baseline-debug
- `M: .gitignore`
- `M: CubeOCC_Obsidian_Vault/00_HOME.md`
- `M: CubeOCC_Obsidian_Vault/15_04_MANUAL_ROI_CORNER_REVIEW.md`
- `M: CubeOCC_Obsidian_Vault/15_09_V2_DYNAMIC_THRESHOLD_BASELINE_FINDINGS.md`
- `A: CubeOCC_Obsidian_Vault/15_10_V2_CLASSIFIER_PIPELINE_ARCHITECTURE.md`
- `A: CubeOCC_Obsidian_Vault/15_11_V2_TRAINING_VALIDATION_COMMANDS.md`
- `A: CubeOCC_Obsidian_Vault/15_12_V2_WORK_LOG_DECISIONS_AND_REJECTIONS.md`
- `A: CubeOCC_Obsidian_Vault/15_13_V2_TASK_CHECKLIST.md`
- `A: CubeOCC_Obsidian_Vault/15_14_V2_SCRIPT_OUTPUTS_LOG.md`
- `A: CubeOCC_Obsidian_Vault/15_15_V2_NONLINEAR_SVM_SESSION.md`
- `A: CubeOCC_Obsidian_Vault/15_16_FEATURE_CORRELATION_PCA.md`
- `A: cleanup_sim.sh`
- `M: dataset/ambiguity_report.py`
- `A: dataset/evaluate_ambiguous_flag.py`
- `A: dataset/feature_correlation_pca.py`
- `M: dataset/svm_cv_report.py`
- `M: rtl/linear_rule_sampler.sv`
- `M: tb/cubeocc_top_image_tb.sv`
  سایر مسیرها، با ریزنام در ضمیمه: analysis_or_simulation_output=12


## کدهای تو که هنوز در main فعلی خط باقی‌مانده دارند

این شمارش خط فیزیکی با comment/blank است؛ درصد مالکیت، کیفیت یا زمان کار نیست.
camera_sim/camera_regs_pkg.sv: 26 از 26 خط؛ کامیت‌های مؤثر: d4412db
camera_sim/dvp_camera_model.sv: 114 از 153 خط؛ کامیت‌های مؤثر: d4412db
camera_sim/mipi_camera_model.sv: 160 از 160 خط؛ کامیت‌های مؤثر: d4412db
dataset/ambiguity_report.py: 525 از 525 خط؛ کامیت‌های مؤثر: 78c0785, 0a5a0af
dataset/cell_error_report.py: 190 از 190 خط؛ کامیت‌های مؤثر: 076f0f9, 242d8dd
dataset/check_linear_rule_rtl.py: 128 از 130 خط؛ کامیت‌های مؤثر: e3deac6, 78c0785, 20818a7
dataset/evaluate_ambiguous_flag.py: 109 از 109 خط؛ کامیت‌های مؤثر: 0a5a0af
dataset/export_linear_rule.py: 196 از 196 خط؛ کامیت‌های مؤثر: e3deac6, 20818a7, 78c0785
dataset/extract_frames_grayscale.py: 136 از 136 خط؛ کامیت‌های مؤثر: 12208fb
dataset/extract_frames_rgb.py: 85 از 85 خط؛ کامیت‌های مؤثر: 12208fb, 8323777, 8e128e9
dataset/feature_correlation_pca.py: 204 از 204 خط؛ کامیت‌های مؤثر: 0a5a0af
dataset/preprocess_dashboard.py: 111 از 111 خط؛ کامیت‌های مؤثر: 242d8dd
dataset/preprocess_visualize.py: 55 از 55 خط؛ کامیت‌های مؤثر: 242d8dd
dataset/run_cubeocc_top_image_sim.py: 237 از 271 خط؛ کامیت‌های مؤثر: c91efc5, be62504, f1b3ce1
dataset/serve_symbols_review.py: 28 از 28 خط؛ کامیت‌های مؤثر: c91efc5
dataset/svm_cv_report.py: 342 از 342 خط؛ کامیت‌های مؤثر: 242d8dd, 0a5a0af
dataset/symbols_review.html: 96 از 96 خط؛ کامیت‌های مؤثر: c91efc5
dataset/train_v2_svm.py: 206 از 206 خط؛ کامیت‌های مؤثر: 242d8dd
rtl/cubeocc_top.sv: 49 از 80 خط؛ کامیت‌های مؤثر: 72cc050, f1b3ce1, c91efc5
rtl/cubeocc_tx.sv: 95 از 95 خط؛ کامیت‌های مؤثر: 76eb2e9
rtl/dvp_to_axis.sv: 63 از 63 خط؛ کامیت‌های مؤثر: 1d51a77
rtl/dynamic_threshold_sampler.sv: 114 از 114 خط؛ کامیت‌های مؤثر: 72cc050, c91efc5
rtl/i2c_master.sv: 162 از 178 خط؛ کامیت‌های مؤثر: 1d51a77
rtl/linear_rule_sampler.sv: 291 از 296 خط؛ کامیت‌های مؤثر: 43a35b9, 20818a7, 78c0785
tb/axis_cam_tb.sv: 159 از 176 خط؛ کامیت‌های مؤثر: 1d51a77
tb/cubeocc_top_image_tb.sv: 157 از 161 خط؛ کامیت‌های مؤثر: c91efc5, f1b3ce1, 0a5a0af, 076f0f9
tb/cubeocc_top_tb.sv: 52 از 98 خط؛ کامیت‌های مؤثر: 72cc050, c91efc5
tb/cubeocc_tx_tb.sv: 79 از 79 خط؛ کامیت‌های مؤثر: 76eb2e9
tb/dvp_camera_tb.sv: 122 از 122 خط؛ کامیت‌های مؤثر: d4412db
tb/i2c_cam_tb.sv: 117 از 134 خط؛ کامیت‌های مؤثر: 1d51a77
tb/mipi_camera_tb.sv: 123 از 123 خط؛ کامیت‌های مؤثر: d4412db


## کارهای تاریخی که نباید به وضعیت فعلی main تعمیم داد

- کد HLS استخراج payload روی hls-draft؛ نسخه فعلی main pass-through است.
- circular_sampler_8x8.sv و link_decoder.sv و تست decoder در آرشیو محلی 216e5d3؛ در main فعلی نیستند.
- پروژه CubeOCC_Sim روی vivado_review شامل sourceهای کپی‌شده و خروجی ابزار است.
- START map و ambiguity خطی به تو قابل انتساب‌اند؛ ضرایب فعلی بعداً توسط آرمین بازآموزی شده‌اند.
- roi_start_detector، projective warp، grid و guard عمدتاً از کامیت‌های آرمین وارد مسیر تو شده‌اند.
- فرستنده GUI/ECC عمومی، frame mapper/player و مدل directional/PCA30/UART در تاریخچه با author آرمین ثبت شده‌اند؛ به تو نسبت داده نشده‌اند.


## فعالیت issueها در GitHub

همه 84 issue و 12 comment موجود خوانده شدند. Pull request ثبت‌شده‌ای دیده نشد.
تو 2 issue ایجاد کرده‌ای، به 10 issue اختصاص داشته‌ای و 11 issue را بسته‌ای.
بسته‌شدن issue به‌تنهایی اثبات انجام تمام آن توسط تو نیست؛ issue مشترک مشترک گزارش شده است.
#44 | closed | [Circular sampling and averaging] Report image-processing metrics: pixels, lines, cells, symbols, errors, and recovered bits.
  سازنده: ARSHMINGHM؛ مسئول‌ها: بدون مسئول؛ بسته‌شده توسط: MohsenSafari83
  https://github.com/ARSHMINGHM/CubeOCC/issues/44
#43 | closed | [Circular sampling and averaging] Recover grayscale/on-off DATA symbols from per-cell averages.
  سازنده: ARSHMINGHM؛ مسئول‌ها: بدون مسئول؛ بسته‌شده توسط: MohsenSafari83
  https://github.com/ARSHMINGHM/CubeOCC/issues/43
#40 | closed | [Input and geometry] Find each cell center and estimate average cell size.
  سازنده: ARSHMINGHM؛ مسئول‌ها: بدون مسئول؛ بسته‌شده توسط: MohsenSafari83
  https://github.com/ARSHMINGHM/CubeOCC/issues/40
#35 | closed | Label each monitor-capture image set with grid size, camera FPS, and optical frame rate.
  سازنده: ARSHMINGHM؛ مسئول‌ها: MohsenSafari83؛ بسته‌شده توسط: MohsenSafari83
  https://github.com/ARSHMINGHM/CubeOCC/issues/35
#34 | closed | Label each monitor-capture image set with blur, glare/reflection, and exposure.
  سازنده: ARSHMINGHM؛ مسئول‌ها: MohsenSafari83؛ بسته‌شده توسط: MohsenSafari83
  https://github.com/ARSHMINGHM/CubeOCC/issues/34
#33 | closed | Label each monitor-capture image set with brightness and screen brightness.
  سازنده: ARSHMINGHM؛ مسئول‌ها: MohsenSafari83؛ بسته‌شده توسط: MohsenSafari83
  https://github.com/ARSHMINGHM/CubeOCC/issues/33
#32 | closed | Label each monitor-capture image set with viewing angle.
  سازنده: ARSHMINGHM؛ مسئول‌ها: MohsenSafari83؛ بسته‌شده توسط: MohsenSafari83
  https://github.com/ARSHMINGHM/CubeOCC/issues/32
#31 | closed | Label each monitor-capture image set with distance.
  سازنده: ARSHMINGHM؛ مسئول‌ها: MohsenSafari83؛ بسته‌شده توسط: MohsenSafari83
  https://github.com/ARSHMINGHM/CubeOCC/issues/31
#21 | closed | [Camera 1 unit - ROI / tracking camera] Capture real monitor photos with another camera for ROI/tracking tests.
  سازنده: ARSHMINGHM؛ مسئول‌ها: MohsenSafari83؛ بسته‌شده توسط: ARSHMINGHM
  https://github.com/ARSHMINGHM/CubeOCC/issues/21
#16 | closed | [Shared camera model] Stream image-backed pixels through the camera model using camera timing signals.
  سازنده: ARSHMINGHM؛ مسئول‌ها: بدون مسئول؛ بسته‌شده توسط: MohsenSafari83
  https://github.com/ARSHMINGHM/CubeOCC/issues/16
#14 | closed | [Shared camera model] Add image-folder input for V1 grayscale sender frames.
  سازنده: ARSHMINGHM؛ مسئول‌ها: ARSHMINGHM, MohsenSafari83؛ بسته‌شده توسط: ARSHMINGHM
  https://github.com/ARSHMINGHM/CubeOCC/issues/14
#13 | closed | [Shared camera model] Build V1 simulation camera model behavior close to physical hardware.
  سازنده: ARSHMINGHM؛ مسئول‌ها: ARSHMINGHM, MohsenSafari83؛ بسته‌شده توسط: ARSHMINGHM
  https://github.com/ARSHMINGHM/CubeOCC/issues/13
#2 | closed | Implement FPGA RTL: I2C Master & DVP-to-AXI4-Stream Interface
  سازنده: MohsenSafari83؛ مسئول‌ها: MohsenSafari83؛ بسته‌شده توسط: MohsenSafari83
  https://github.com/ARSHMINGHM/CubeOCC/issues/2
#1 | closed | Milestone: OV5640 Behavioral Simulation & Obsidian Vault Update
  سازنده: MohsenSafari83؛ مسئول‌ها: MohsenSafari83؛ بسته‌شده توسط: MohsenSafari83
  https://github.com/ARSHMINGHM/CubeOCC/issues/1


## stashهای محلی، خارج از آمار قابلیت‌های منتشرشده

1d6ce69: رکورد WIP در refs/stash با سه parent؛ snapshot موقت محلی است، نه merge کاری منتشرشده.
cecf415: رکورد داخلی stash برای فایل‌های untracked فرستنده و تست آن؛ همان کار بعداً در کامیت واقعی 76eb2e9 ثبت شده و نباید دوبار شمرده شود.
d212eb6: رکورد داخلی index در stash؛ کامیت انتشار قابلیت مستقل نیست.


## راهنمای ضمیمه‌ها

FILES_BY_COMMIT.md: نام کامل تک‌تک فایل‌های هر کامیت، حتی فایل‌های باینری و تولیدی.
all_files.csv: همه مسیرهای تاریخی یکتا، مسیر فعلی پس از rename، کامیت‌ها و اضافه/حذف خطوط.
source_files.csv: فقط مسیرهای کد/تست، جدا از تصویرها و خروجی‌های تولیدی.
DATASET_FOLDERS_AND_FILES.md: نام پوشه و تک‌تک فایل‌های capture در HEAD ثبت‌شده.
file_changes.csv: هر رویداد A/M/D/R/C همراه کامیت، مسیر قبلی/جدید و دسته فایل.
commits.csv و commits.json: کل ۳۲ object با نویسنده تو، شاخه، تاریخ، parent و متن پیام.
current_blame.csv: سهم خطوط باقی‌مانده در کد/مستند فعلی، جدا از کارهای حذف‌شده یا آرشیوی.
patches/: diff هر کامیت؛ بدنه فایل‌های تولیدی سه پوشه ابزار کنار گذاشته شده ولی نام و وضعیت همه در inventory است.
github_activity_summary.json و github_*page1.json: شواهد زنده issue/PR/comment؛ صفحه اول با page-size=100 همه ۸۴ issue و ۱۲ comment را پوشش داده است.


## حدود قطعیت

کدها و داده‌های بدون commit، کامیت‌های حذف‌شده و شاخه‌های حذف‌شده remote خارج از تاریخچه قابل مشاهده‌اند.
برای اثبات اجرای موفق تست، این بررسی به شواهد تاریخی/کد استناد می‌کند؛ شبیه‌سازی FPGA دوباره اجرا نشده.
اعداد دقت هر مرحله متعلق به golden و روش همان تاریخ‌اند؛ آمار آموزش، CV و داده مستقل با هم یکی نیستند.
کارهای این جلسه دستیار (گزارش و project_knowledge) در سابقه مشارکت تو حساب نشده‌اند.
گزارش همه فعالیت قابل مشاهده را پوشش می‌دهد؛ درباره همکاری حضوری یا ایده‌های ثبت‌نشده حکم نمی‌دهد.
