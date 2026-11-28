# شبیه‌سازی کل دیتاست RGB

تمام **۳۶۰ تصویر از ۶۰ پوشه** در Vivado XSim 2019.1 از رستر RGB تا سامپلر، هشت score، کلاس هر خانه و کلمهٔ ۱۹۲بیتی فریم اجرا شدند. همهٔ **۲۳٬۰۴۰ خانه و ۱۸۴٬۳۲۰ score** بیت‌به‌بیت با مرجع integer برابر بودند. replay مدل float نیز روی تمام این خانه‌ها اختلاف تصمیم صفر داشت. [نتیجهٔ اجرا](../../sim/rgb_full_20261128/checked/result.json) · [مقایسهٔ float](../../sim/rgb_full_20261128/checked/float_replay.json)

در مقایسه با مرجع مرتبط فرستنده، **۴۵۳ اختلاف نماد** ثبت شد. از این تعداد، ۴۱۱ مورد در ۵۹ جایگاه DATA است. پیام **۳۶ مجموعه از ۶۰ مجموعه** دقیقاً برابر raw فرستنده بازیابی شد. برای ۳۱۸ تصویر تازه، labelها از مرجع منتقل شده‌اند و هنوز annotation مستقلِ تک‌تک خانه‌ها ندارند؛ اعداد مربوط به آن‌ها موقت‌اند.

## دامنهٔ واقعی اجرا

| بررسی | نتیجه |
|---|---|
| تصاویر روی دیسک / تصاویر شبیه‌سازی‌شده | ۳۶۰ / ۳۶۰؛ حذف صفر |
| پیکسل پذیرفته‌شده | ۶٬۹۱۲٬۰۰۰ |
| جمع‌های سه کانال | ۶۹٬۱۲۰ مقایسه؛ اختلاف صفر |
| score signed | ۱۸۴٬۳۲۰ مقایسه؛ اختلاف صفر |
| کلاس خانه / بسته‌بندی فریم | اختلاف صفر با مرجع integer |
| توقف خروجی | ۱۳٬۳۲۰ کلاک |
| ورودی معتبر در حالت مسدود | ۲۴۳٬۴۰۲ کلاک |
| فاصلهٔ منبع در حالت آماده | ۴۰۰٬۶۱۴ کلاک |

آزمون‌های reset هنگام جمع‌آوری تصویر، طبقه‌بندی و نگه‌داری خروجی، همراه بررسی شمار ۸۱ نمونهٔ هر خانه و ترتیب مختصات، در همان تست‌بنچ اجرا شدند. ظرفیت آرایه‌های تست‌بنچ از ۶۴ به ۵۱۲ فریم افزایش یافت. کد سامپلر و طبقه‌بند همان مدل مرحلهٔ قبل است. [تست‌بنچ](../../tb/rgb_frame_sampler_tb.sv) · [خروجی واقعی خانه‌ها](../../sim/rgb_full_20261128/rtl_cells.csv) · [خروجی فریم‌ها](../../sim/rgb_full_20261128/rtl_frames.csv)

ورودی RTL در این اجرا، تصویر صاف‌شدهٔ ۱۶۰×۱۲۰ است. ROI و warp رنگی با Python انجام شدند. فرکانس فیزیکی دوربین، سنجش FPS، guard، CLK و warp روی FPGA در این آزمون پوشش داده نمی‌شوند. نام‌های Cam60/Opt60 اطلاعات نام پوشه‌اند و نتیجهٔ اندازه‌گیری نرخ دریافت در این اجرا نیستند.

## آماده‌سازی هندسه و پوشش دیداری

برای هر تصویر، هندسه در آستانه‌های ۱۸۰، ۱۲۰ و ۸۰ بررسی شد. هر ۳۶۰ تصویر حداقل یک candidate داشت. ۴۲ تصویر قبلی با هندسهٔ بازبینی‌شدهٔ خودشان استفاده شدند. در انتخاب اولیهٔ کمترین آستانه، بازبینی دیداری **۳۲ هندسهٔ نامناسب** یافت؛ حاشیهٔ نمایشگر، صفحه‌کلید و انعکاس باعث جابه‌جایی چهارگوش شده بودند.

پانل‌های source-overlay و شبکهٔ صاف‌شدهٔ هر شش تصویر در تمام ۵۳ گروه تازه دیده شدند. برای ۲۸ مورد، گزینهٔ آستانهٔ ۱۸۰ پس از مقایسهٔ پانل‌ها انتخاب شد. چهار مورد ویژه به بازبینی منبع کامل نیاز داشتند. در `StrongReflection/frame_05` لکهٔ مرکزی فقط از محاسبهٔ هندسه کنار گذاشته شد و سه marker سفید برای برآورد BR به کار رفتند. در `Near_Angle30/frame_03` آستانهٔ ۶۰، در `Locked_Angle30/frame_03` آستانهٔ ۴۰ و در `Locked_Bright/frame_03` آستانهٔ ۲۰۰ انتخاب شد. warp در همهٔ موارد از RGB اصلی ساخته شد.

تلاش‌های اولیه حفظ شده‌اند. نتیجهٔ نهایی از هندسهٔ بازبینی‌شده استفاده می‌کند؛ این انتخاب‌های دستی بخشی از آماده‌سازی آفلاین‌اند. [ردهای اولیه](../../sim/rgb_full_20261128/geometry_rejections.json) · [هندسه‌های جایگزین](../../sim/rgb_full_20261128/geometry_overrides.json) · [manifest نهایی](../../sim/rgb_full_20261128/final/manifest.json) · [دامنهٔ بازبینی دیداری](../../sim/rgb_full_20261128/visual_review.json)

همخوانی کلی الگوی فریم‌ها با Short/no_ecc/clk_sequence/seq8 دیده شد. این بررسی با annotation مستقل ۶۴ خانهٔ هر تصویر تفاوت دارد. `Dark_Screen100` تمایز برخی رنگ‌ها را بر اثر اشباع از دست می‌دهد و `Locked_Angle30/frame_03` اثر رنگی شبیه ghost/transition دارد. برای تصاویر جدید، truth همچنان `provisional_reference_transfer` ثبت شده است و برای آموزش تازه به بازبینی مستقل نیاز دارد.

سه Screenshot نیز ترتیب متفاوت دارند. Screenshot پایه DATA3، Screenshot مجموعهٔ Near برابر END و Screenshot مجموعهٔ Screen100 برابر DATA4 است. این نگاشت‌ها پس از مشاهدهٔ الگو ثبت شدند. زمان واقعی ثبت فریم‌ها تأیید نشده است.

## آمار خطای مرجع

| دامنه | خانهٔ DATA | اختلاف نماد | خطای بیت پیام |
|---|---|---|---|
| هفت گروه با label مستقل قبلی | ۱۶۵۲ | ۰ | ۰/۴۲۵۶ |
| ۵۳ گروه با مرجع منتقل‌شده | ۱۲۵۰۸ | ۴۱۱ | ۵۲۰/۳۲۲۲۴ |
| مجموع، با قید موقت‌بودن مرجع تازه | ۱۴۱۶۰ | ۴۱۱؛ SER=۲٫۹۰٪ | ۵۲۰/۳۶۴۸۰؛ BER=۱٫۴۳٪ |

sequence برابر ۱۳/۱۹۲۰ و padding برابر ۱۰/۴۰۸۰ اختلاف بیتی داشت. از ۲۴۰ DATA، تعداد ۴۸ فریم حداقل یک اختلاف در جایگاه‌های DATA داشتند. تعدادهای marker، CLK و کنترل‌فریم خارج از SER پنجاه‌ونه‌خانه‌ای نگه داشته شدند.

۴۵۳ اختلاف کل شامل ۴۱۱ payload، ۱۹ marker و ۹ CLK در DATA، همچنین ۹ خانه در START و ۵ خانه در END است. پیش‌بینی همان SVM روی همهٔ خانه‌ها ثبت شده است. تشخیص نقش فریم و حذف capture تکراری با CLK هنوز از metadata مرجع انجام می‌شود.

| مجموعه | اختلاف DATA از ۲۳۶ | اختلاف بیت پیام از ۶۰۸ |
|---|---|---|
| 026 Dark_Screen100 | ۱۳۸ | ۱۴۵ |
| 030 Dim_Angle15 | ۴۶ | ۴۶ |
| 050 Cam60_Angle30_Opt60 | ۴۴ | ۸۱ |
| 054 Cam60_Screen100_Opt60 | ۳۷ | ۳۷ |
| 024 Far_Angle15 | ۳۱ | ۳۲ |
| 016 Screen100_30fps | ۲۳ | ۴۱ |
| 062 Locked_Angle30 | ۱۹ | ۳۵ |

در مجموعهٔ ۰۲۶، عمدهٔ تبدیل‌ها yellow→white، cyan→white و blue→cyan هستند. در مجموعهٔ ۰۵۰، تبدیل رنگ‌های روشن به black غالب است. این شواهد، همراه مشاهدهٔ اشباع و اختلاف روشنایی در تصاویر، بررسی کالیبراسیون رنگ/نوردهی را در اولویت قرار می‌دهند. [تمام ۶۰ مجموعه](../../sim/rgb_full_20261128/checked/per_capture.csv) · [تمام اختلاف‌ها با شمارهٔ خانه](../../sim/rgb_full_20261128/checked/reference_differences.csv)

![اختلاف‌های مجموعه‌های ناموفق نسبت به مرجع موقت](../../sim/rgb_full_20261128/checked/capture_errors.png)

برای هر ۶۰ مجموعه فایل ۷۶بایتی از نمادهای واقعی RTL ساخته شد. ۳۶ فایل برابر raw مرتبط بودند؛ فایل‌های ناموفق نیز با hash و تعداد خطای sequence/padding/message حفظ شدند. [گزارش پیام‌ها](../../sim/rgb_full_20261128/checked/payload_recovery.json)

## بازتولید با هندسهٔ ثبت‌شده

ابزار fixture، تطابق دقیق فهرست sourceها با کل پوشهٔ captures_rgb و hash فایل‌ها را کنترل می‌کند. ابزار verify تمام CSVهای واقعی RTL، scoreهای signed، ترتیب خانه‌ها و کلمات ۱۹۲بیتی را بررسی می‌کند. برای بازتولید در پوشهٔ تازه، از ریشهٔ پروژه اجرا شود. [ابزار اجرا و ارزیابی](../../dataset/rgb_corpus_sim.py)

```powershell
python dataset/rgb_corpus_sim.py prepare --prepared sim/rgb_full_20261128/final/manifest.json --out sim/rgb_full_replay
$repo = (Get-Location).Path
$vivadoBin = 'D:/Xilinx/Vivado/2019.1/bin'
$runDir = New-Item -ItemType Directory -Path "$repo/sim/rgb_full_replay/build"
Push-Location $runDir.FullName
try {
    & "$vivadoBin/xvlog.bat" -sv -i "$repo/sim/rgb_integer_20261127/validation" "$repo/rtl/rgb_svm_classifier.sv" "$repo/rtl/rgb_frame_sampler.sv" "$repo/tb/rgb_frame_sampler_tb.sv"
    if ($LASTEXITCODE -ne 0) { throw 'xvlog failed' }
    & "$vivadoBin/xelab.bat" -s rgb_full_run work.rgb_frame_sampler_tb
    if ($LASTEXITCODE -ne 0) { throw 'xelab failed' }
    Copy-Item -LiteralPath "$repo/sim/rgb_full_replay/vectors/pixels.mem" -Destination pixels.mem
    Copy-Item -LiteralPath "$repo/sim/rgb_full_replay/vectors/cells.mem" -Destination cells.mem
    @('-testplusarg PIXELS=pixels.mem','-testplusarg CELLS=cells.mem','-testplusarg FRAMES=360','-runall','-log full_run.log') | Set-Content -Encoding ascii run.args
    & "$vivadoBin/xsim.bat" rgb_full_run -f run.args
    if ($LASTEXITCODE -ne 0) { throw 'xsim failed' }
} finally { Pop-Location }
python dataset/rgb_corpus_sim.py verify --prepared sim/rgb_full_20261128/final/manifest.json --out sim/rgb_full_replay --run-dir sim/rgb_full_replay/build
```

XSim در این محیط بیرون sandbox اجرا شد. وجود PASS و فقدان Fatal/ERROR در لاگ علاوه بر شمار کامل فریم‌ها بررسی می‌شود. فایل‌های اصلی تصاویر و مدل ثابت تغییر نکردند.

## قدم بعد

اول، reference انتقالیِ ۲۴ مجموعهٔ دارای اختلاف پیام، به‌خصوص 026،030،050،054،024،016 و062، با annotation مستقل تأیید شود. سپس کالیبراسیون روشنایی/رنگ با START و اثر کف سیاه و اشباع آزمایش و مدل با گروه‌های متنوع بازآموزی شود. انتخاب پارامتر باید با validation گروهی انجام شود. تمام دادهٔ حاضر اکنون دیده شده است و ارزیابی نهایی به پیام و session تازه نیاز دارد.

برای اتصال نهایی RGB، انتخاب مطمئن ROI، guard رنگی و رفتار CLK نیز باید در RTL تکمیل شوند؛ ۳۲ اصلاح هندسه و ۹ اختلاف CLK نشان می‌دهند این مسیرها به آزمون جدا نیاز دارند. پس از بهبود این بخش‌ها، زنجیرهٔ RGB از warp سخت‌افزاری تا بازیابی پیام آزمایش شود.
