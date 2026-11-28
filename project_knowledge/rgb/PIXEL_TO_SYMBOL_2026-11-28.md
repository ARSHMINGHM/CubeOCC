# مسیر RTL از پیکسل RGB تا نمادهای فریم

سامپلر سه‌کاناله به طبقه‌بند RGB وصل شد و در Vivado XSim 2019.1 روی **۴۲ تصویر واقعی و چهار تصویر مصنوعی** اجرا شد. همهٔ جمع‌های R/G/B، هشت score هر خانه، کلاس هر خانه و کلمهٔ ۱۹۲بیتی هر فریم با مرجع integer برابر بودند. **در مقایسه با labelها، دو گوشهٔ سفید در یک تصویر Near به‌صورت سیاه تشخیص داده شدند.** تمام ۱۶۵۲ جایگاه داده درست تشخیص داده شد. [نتیجهٔ قابل پردازش](../../sim/rgb_frame_20261128/checked/result.json)

## کد و قرارداد ورودی

[rgb_frame_sampler.sv](../../rtl/rgb_frame_sampler.sv) جریان RGB888 را می‌گیرد. پیکسل به شکل `{R,G,B}` است و تنها در لبهٔ بالارونده با `pixel_valid && pixel_ready` مصرف می‌شود. من برای این مرحله، ورودی را رستر ثابت ۱۶۰×۱۲۰ در نظر گرفتم. شمارش هر فریم از اولین پیکسل پس از reset یا تحویل خروجی قبلی آغاز می‌شود و پس از ۱۹٬۲۰۰ پیکسل پذیرفته‌شده پایان می‌یابد. فرستنده هنگام پایین‌بودن ready باید پیکسل معتبر را نگه دارد. بعد از reset، فرستنده از پیکسل (۰،۰) یک فریم تازه شروع می‌کند.

هر خانه ۲۰×۱۵ پیکسل است. ماسک دایرهٔ شعاع ۵ و مرکز محلی (۱۰،۷) دقیقاً ۸۱ پیکسل دارد. سامپلر برای هر یک از ۶۴ خانه سه جمع ۱۵بیتی نگه می‌دارد. به‌روزرسانی مختصات و جمع‌ها به پذیرش پیکسل وابسته است، بنابراین فاصله‌های valid یا توقف ready مختصات را جابه‌جا نمی‌کنند.

پس از آخرین پیکسل، ۶۴ خانه به‌ترتیب row-major وارد [طبقه‌بند](../../rtl/rgb_svm_classifier.sv) می‌شوند. خروجی خانهٔ k در `symbols[3*k +: 3]` قرار می‌گیرد و mapping آن `4*R + 2*G + B` است. در نمایش hex، خانهٔ صفر سه بیت کم‌ارزش کلمه را دارد. ترتیب خانه‌ها با ترتیب چاپ چپ‌به‌راست hex متفاوت است.

مدار هنگام طبقه‌بندی و انتظار برای مصرف فریم، ready ورودی را پایین نگه می‌دارد. `frame_valid` و کلمهٔ خروجی تا پذیرش با `frame_ready` ثابت می‌مانند. پس از پذیرش خروجی، جمع‌ها پاک و جمع‌آوری فریم بعد آغاز می‌شود. reset فعال‌پایین و ناهم‌زمان، کار جاری را لغو می‌کند. این انتخاب رابط، نیازمند منبع پیکسل دارای backpressure و قاب‌بندی ثابت است. اتصال به خروجی warp باید این قرارداد را رعایت کند.

## شواهد شبیه‌سازی

| بررسی | تعداد / نتیجه |
|---|---|
| تصویر واقعی | ۴۲؛ از هفت capture آماده‌شده |
| تصویر مصنوعی | سیاه، سفید، پالت هشت رنگ و ramp وابسته به مختصات هر پیکسل |
| پیکسل پذیرفته‌شده | ۸۸۳٬۲۰۰ |
| خانه | ۲۹۴۴ |
| جمع سه کانال | ۸۸۳۲ مقایسه؛ اختلاف صفر |
| score signed | ۲۳٬۵۵۲ مقایسه؛ اختلاف صفر |
| کلاس خانه و بسته‌بندی ۱۹۲بیتی | اختلاف صفر با integer |
| توقف خروجی | ۱۷۰۲ کلاک؛ ۳۷ کلاک برای هر فریم |
| valid ورودی در حالت مسدود | ۳۰٬۵۱۰ کلاک |
| فاصلهٔ منبع در حالت ready | ۵۱٬۱۹۰ کلاک |

تست‌بنچ در هر پذیرش پیکسل، مختصات خانه و عضویت در دایره را با محاسبهٔ مستقل از شمارهٔ پیکسل مقایسه کرد. پیش از پذیرش جمع هر خانه توسط classifier، شمار نمونه‌ها برابر ۸۱ و هر سه جمع برابر مرجع بود. سپس کلاس و هشت امتیاز و در نهایت کلمهٔ کامل فریم بررسی شد. نتیجه‌های RTL در CSV ذخیره و پس از اجرای شبیه‌ساز دوباره با fixture و labelهای بازبینی‌شده تطبیق داده شدند. [تست‌بنچ](../../tb/rgb_frame_sampler_tb.sv) · [جمع‌ها، scoreها و کلاس‌های RTL](../../sim/rgb_frame_20261128/rtl_cells.csv) · [کلمات فریم](../../sim/rgb_frame_20261128/rtl_frames.csv)

reset در سه وضعیت اجرا شد؛ پس از ۱۱۳۱ پیکسل از یک رستر سفید، هنگام ارزیابی امتیازهای یک فریم کامل و هنگام نگه‌داری خروجی کامل زیر stall. پس از reset، ۷۰۰ کلاک برای بررسی آمادگی ورودی و نبود خروجی باقی‌مانده کنترل شد. رستر سفید کامل نیز خروجی شامل ۶۴ نماد ۷ ساخت.

در کنترل منفی، یک بیت از کانال B پیکسل (۱۰،۷) در کپی تصویر اول تغییر کرد. تست‌بنچ با `Cell sums mismatch frame 0 cell 0` متوقف شد. XSim در این حالت exit code صفر برگرداند، بنابراین ابزار بررسی نتیجه وجود خط کامل PASS و نبود Fatal/ERROR را در لاگ بررسی می‌کند. [کنترل منفی و محافظت از خروجی‌ها](../../sim/rgb_frame_20261128/validation_checks.json)

## نتیجه در برابر label و پیام فرستنده

| خانه‌های تصاویر واقعی | تعداد | خطای نماد |
|---|---|---|
| START | ۴۴۸ | ۰ |
| DATA، شامل marker و CLK | ۱۷۹۲ | ۲ |
| END | ۴۴۸ | ۰ |
| فقط ۵۹ جایگاه DATA در هر فریم داده | ۱۶۵۲ | ۰ |

دو اختلاف در `MLCAP_002_Near_30fps_rgb/frame_01.jpg` هستند. خانه‌های ۷ و ۶۳ با truth برابر ۷، خروجی صفر دارند. جمع‌های RGB به‌ترتیب `(9627,9589,9288)` و `(9631,9661,9646)` است. RTL و مدل integer در این خانه‌ها یک خروجی دارند. این دو marker باید در آزمون guard و کالیبراسیون روشنایی پوشش داده شوند. label و خروجی مدل در گزارش حفظ شده‌اند. [فهرست خطاها](../../sim/rgb_frame_20261128/checked/label_errors.csv)

BER بیت‌های پیام برابر ۰/۴۲۵۶ بود و sequence و padding نیز خطا نداشتند. از نمادهای واقعی RTL برای هر هفت capture، پیام ۷۶بایتی بازسازی و بایت‌به‌بایت با raw فرستنده برابر شد. استخراج پیام از ترتیب و نقش فریم‌های بازبینی‌شده استفاده می‌کند. همهٔ captureها در مراحل قبلی دیده شده‌اند و یک پیام مشترک دارند. [بازیابی پیام‌ها](../../sim/rgb_frame_20261128/checked/payload_recovery.json)

## بازتولید

ابزار آماده‌سازی، تصاویر canonical و labelهای ثبت‌شده را دوباره اعتبارسنجی می‌کند. خروجی آن stream پیکسل RGB و مرجع جمع/نماد/score همهٔ خانه‌ها است. سپس تست‌بنچ XSim روی همین فایل‌ها اجرا می‌شود و ابزار بررسی، CSV واقعی شبیه‌ساز را با مرجع، کلمهٔ فریم، labelها و raw فرستنده می‌سنجد. مسیر خروجی تازه برای بازتولید انتخاب شود. [آماده‌سازی](../../dataset/prepare_rgb_frame_vectors.py) · [بررسی نتیجه](../../dataset/check_rgb_frame_results.py)

```powershell
python dataset/prepare_rgb_frame_vectors.py --registry sim/rgb_diverse_20261127/registry.json --integer-dir sim/rgb_integer_20261127 --out sim/rgb_frame_replay/vectors

$repo = (Get-Location).Path
$vivadoBin = 'D:/Xilinx/Vivado/2019.1/bin'
$runDir = New-Item -ItemType Directory -Path "$repo/sim/rgb_frame_replay/build"
Push-Location $runDir.FullName
try {
    & "$vivadoBin/xvlog.bat" -sv -i "$repo/sim/rgb_integer_20261127/validation" "$repo/rtl/rgb_svm_classifier.sv" "$repo/rtl/rgb_frame_sampler.sv" "$repo/tb/rgb_frame_sampler_tb.sv"
    if ($LASTEXITCODE -ne 0) { throw 'xvlog failed' }
    & "$vivadoBin/xelab.bat" -s rgb_frame_run work.rgb_frame_sampler_tb
    if ($LASTEXITCODE -ne 0) { throw 'xelab failed' }
    Copy-Item -LiteralPath "$repo/sim/rgb_frame_replay/vectors/pixels.mem" -Destination pixels.mem
    Copy-Item -LiteralPath "$repo/sim/rgb_frame_replay/vectors/cells.mem" -Destination cells.mem
    @('-testplusarg PIXELS=pixels.mem','-testplusarg CELLS=cells.mem','-testplusarg FRAMES=46','-runall','-log full_run.log') | Set-Content -Encoding ascii run.args
    & "$vivadoBin/xsim.bat" rgb_frame_run -f run.args
    if ($LASTEXITCODE -ne 0) { throw 'xsim failed' }
} finally { Pop-Location }

python dataset/check_rgb_frame_results.py --registry sim/rgb_diverse_20261127/registry.json --vectors sim/rgb_frame_replay/vectors --run-dir sim/rgb_frame_replay/build --out sim/rgb_frame_replay/checked
```

XSim و کامپایلر داخلی آن در این محیط بیرون sandbox اجرا شدند. هش منبع، تصاویر، fixture و CSVها در manifest و نتیجه ثبت شده‌اند. تست این مرحله از تصاویر RGB قبلاً warp‌شده شروع می‌شود. ROI و warp داخل FPGA، guard، CLK، سنسور فیزیکی، منابع و timing برای اتصال کامل RGB باقی‌اند.
