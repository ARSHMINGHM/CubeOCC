# طبقه‌بند RTL رنگی و آزمون XSim

ادامهٔ اجرا در ۲۰۲۶-۱۱-۲۸، سامپلر سه‌کاناله به این طبقه‌بند وصل و مسیر تصویر canonical تا فریم نماد آزمایش شد. [نتیجهٔ ۴۲ تصویر و دو خطای marker](PIXEL_TO_SYMBOL_2026-11-28.md)

در ۲۰۲۶-۱۱-۲۷، Vivado XSim 2019.1 طبقه‌بند مستقل RGB را روی تمام **۱۱۶٬۷۵۵ بردار** اجرا کرد. هر **۹۳۴٬۰۴۰ امتیاز signed** و تمام کلاس‌های خروجی، بیت‌به‌بیت با مرجع integer مطابقت داشتند. مجموعه شامل ۱۶۵۲ سلول واقعی، ۳۵۹۳۷ بردار شبکهٔ منظم، ۶۵۵۳۶ بردار تصادفی و ۱۳۶۳۰ بردار نزدیک مرز کلاس‌ها بود. ۴۷ اختلاف شناخته‌شدهٔ float و integer در مجموعهٔ مرزی نیز تابع مرجع integer هستند. [خلاصهٔ اجرا و هش‌ها](../../sim/rgb_rtl_20261127/result.json) · [مرجع عددی](INTEGER_REFERENCE_2026-11-27.md)

## رابط و تأخیر

ماژول در لبهٔ بالارونده با `in_valid && in_ready` سه جمع ۱۵بیتی را می‌پذیرد. هر جمع مربوط به ۸۱ پیکسل یک سلول است و باید در بازهٔ ۰ تا ۲۰۶۵۵ باشد. سه ضرب signed در هر کلاک امتیاز یک کلاس را می‌سازند. مدار با مقایسهٔ signed و به‌روزرسانی فقط در صورت بزرگ‌تر بودن، در تساوی کلاس کوچک‌تر را حفظ می‌کند. فیلد `out_scores[33*k +: 33]` امتیاز مکمل دوی کلاس k را می‌دهد. [ماژول](../../rtl/rgb_svm_classifier.sv) · [ضرایب مرجع SV](../../sim/rgb_integer_20261127/validation/rgb_svm_integer_params.svh)

اگر پذیرش ورودی روی لبهٔ n باشد، `out_valid` بلافاصله بعد از لبهٔ n+8 بالا می‌رود. وقتی مصرف‌کننده آماده است، انتقال خروجی و پذیرش سلول بعدی می‌توانند روی لبهٔ n+9 هم‌زمان رخ دهند. در جریان پیوسته فاصلهٔ پذیرش دو سلول ۹ کلاک است. خروجی تا پذیرش ثابت می‌ماند. reset فعال‌پایین و ناهم‌زمان است و سلول در حال پردازش یا خروجی در انتظار را لغو می‌کند.

## آزمون رفتار مدار

- تست‌بنچ برای هر بردار کلاس و هر هشت امتیاز را بررسی کرد. در ۱۶۱٬۹۷۶ کلاک توقف مصرف‌کننده، خروجی معتبر را در هر کلاک با مقدار مورد انتظار سنجید. ۹۶٬۳۶۴ انتقال هم‌زمان ورودی و خروجی رخ داد. [تست‌بنچ](../../tb/rgb_svm_classifier_tb.sv)
- reset بعد از صفر تا هفت به‌روزرسانی امتیاز و نیز هنگام توقف یک خروجی کامل اجرا شد. پس از هر reset ده لبهٔ بیکار برای تشخیص نتیجهٔ باقی‌مانده بررسی شد.
- برای جمع‌های RGB برابر `(4, 4327, 9859)`، دو کلاس ۰ و ۱ بالاترین امتیاز مشترک ۵۵٬۹۲۵٬۷۸۳ داشتند و خروجی ۰ بود.
- در کنترل منفی، یک بیت از امتیاز مورد انتظار کلاس ۳ در یک کپی از بردار اول تغییر کرد. تست‌بنچ با پیام دقیق همان بردار، کلاس و امتیاز متوقف شد. در این نسخه از XSim حتی این اجرای دارای `Fatal` با exit code صفر تمام شد. معیار قبولی بازتولید، وجود خط کامل `PASS` و فقدان `Fatal` و `ERROR` در لاگ است. [شاهد اجرای مثبت و کنترل منفی](../../sim/rgb_rtl_20261127/result.json)

## بازتولید در PowerShell

از ریشهٔ پروژه اجرا کنید. مسیر `$vivadoBin` برای نصب محلی Vivado قابل تنظیم است. فایل آرگومان از تفسیر علامت مساوی توسط wrapper ویندوز جلوگیری می‌کند.

```powershell
$repo = (Get-Location).Path
$vivadoBin = 'D:/Xilinx/Vivado/2019.1/bin'
$refDir = Join-Path $repo 'sim/rgb_integer_20261127/validation'
$runDir = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
Push-Location $runDir.FullName
try {
    & "$vivadoBin/xvlog.bat" -sv -i "$refDir" "$repo/rtl/rgb_svm_classifier.sv" "$repo/tb/rgb_svm_classifier_tb.sv"
    if ($LASTEXITCODE -ne 0) { throw 'xvlog failed' }
    & "$vivadoBin/xelab.bat" -s rgb_svm_run work.rgb_svm_classifier_tb
    if ($LASTEXITCODE -ne 0) { throw 'xelab failed' }
    Copy-Item -LiteralPath "$refDir/test_vectors.mem" -Destination 'vectors.mem'
    @('-testplusarg VECTORS=vectors.mem','-testplusarg COUNT=116755','-runall') | Set-Content -Encoding ascii run.args
    & "$vivadoBin/xsim.bat" rgb_svm_run -f run.args
    if ($LASTEXITCODE -ne 0) { throw 'xsim failed' }
    $log = Get-Content xsim.log -Raw
    if ($log -match '(Fatal:|ERROR:)' -or $log -notmatch 'PASS rgb_svm_classifier vectors=116755 scores=934040 ') {
        throw 'Full scoreboard did not pass'
    }
} finally { Pop-Location }
```

این اجرا ورودیِ جمع سه کانال تا خروجیِ کلاس و امتیاز را در شبیه‌سازی RTL پوشش می‌دهد. مرحلهٔ اتصال به تصویر، ساخت sampler سه‌کاناله و آزمون `pixel → sum → symbol` است. فرکانس قابل دستیابی و مصرف DSP/LUT به سنتز و پیاده‌سازی نیاز دارند.
