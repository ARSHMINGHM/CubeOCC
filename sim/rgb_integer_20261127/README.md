# مرجع integer مدل RGB — ۲۰۲۶-۱۱-۲۷

**مدل integer با `F=28` آماده شد.** روی هر ۱۶۵۲ خانهٔ DATA واقعی، تصمیم آن با مدل float نهایی یکسان است. ضرایب ۱۷بیتی signed، bias سی‌ویک‌بیتی و حاصل ضرب/accumulator سی‌وسه‌بیتی هستند. **۴۷ اختلاف روی probeهای مصنوعیِ نزدیک مرز کلاس‌ها** نیز ثبت شد؛ این مدل تضمین برابری برای تمام ورودی‌های ممکن ندارد.

این مرحله مدل یادگیری را تغییر نداد و آموزش تازه‌ای انجام نشد. ورودی همان [مدل ثابت هشت‌کلاسهٔ خطی](../rgb_models_20261127/README.md) با raw RGB و C=0.1 است. [طرح انتخاب دقت](EXPERIMENT_PLAN.md) پیش از sweep ثبت شد.

## قرارداد محاسبات

سه ورودی `sum_R, sum_G, sum_B` از ۸۱ پیکسل ۸بیتی می‌آیند: هر کدام unsigned با محدودهٔ `0..20655` و عرض ۱۵ بیت. ترتیب کانال‌ها R/G/B است. ورودی خارج از این محدوده، شکل اشتباه و مقدار غیرصحیح در reference رد می‌شود.

```text
mean = sum / 81
score_float[k] = W[k] dot ((mean - mu) / sigma) + b[k]

A[k] = W[k] / (81 * sigma)
B[k] = b[k] - W[k] dot (mu / sigma)
score_folded[k] = A[k] dot sum + B[k]

Wq[k] = round_ties_to_even(A[k] * 2^28)
Bq[k] = round_ties_to_even(B[k] * 2^28)
score_integer[k] = Wq[k] dot sum + Bq[k]
symbol = argmax_k(score_integer[k])
```

هشت score مقیاس مشترک دارند؛ در اجرا تقسیم بر ۸۱، scaler، shift و rounding خروجی لازم نیست. در تساوی score، کلاس کوچک‌تر انتخاب می‌شود؛ هنگام پیمایش کلاس‌ها best فقط با `>` به‌روز شود. خروجی کلاس ۰..۷ با mapping برابر `4*R + 2*G + B` است؛ تعیین START/END وظیفهٔ این classifier نیست.

## انتخاب دقت و حدود خطا

F از ۸ تا ۳۲ sweep شد. انتخاب فقط بر اساس ۱۱۸۰ DATA توسعه و بودجهٔ ازپیش‌ثبت‌شدهٔ `max absolute score error <= 1e-4` در **کل مکعب ورودی** انجام شد. نخستین F با صفر اختلاف روی توسعه و رعایت این بودجه، ۲۸ بود. بودجهٔ 1e-4 انتخاب مهندسی این آزمایش است؛ الزام قطعی پروژه یا حد SER نیست.

| F | اختلاف تصمیم با float در توسعه | کران بیشینهٔ خطای score | عرض ضریب / bias / accumulator | واجد معیار |
|---|---|---|---|---|
| ۲۶ | ۰ | 2.61956e-4 | ۱۵ / ۲۹ / ۳۱ | خیر |
| ۲۷ | ۰ | 1.91926e-4 | ۱۶ / ۳۰ / ۳۲ | خیر |
| **۲۸** | **۰** | **7.09229e-5** | **۱۷ / ۳۱ / ۳۳** | **بله؛ منتخب** |
| ۲۹ | ۰ | 3.52526e-5 | ۱۸ / ۳۲ / ۳۴ | بله |
| ۳۲ | ۰ | 4.08544e-6 | ۲۱ / ۳۵ / ۳۷ | بله |

[تمام sweep](selection/precision_sweep.csv). گروه‌های Far/Angle30 و probeهای مصنوعی در انتخاب F مصرف نشدند. این دو گروه در مرحلهٔ قبل دیده شده‌اند و در اینجا regression هستند.

تفاضل مدل quantized با folded float تابع خطیِ سه جمع است. کران‌های پایین/بالای آن با کسرهای دقیقِ ضرایب float64 در رأس‌های مکعب `[0,20655]^3` به دست آمد؛ برای replay عددی، حاشیهٔ محافظه‌کارانهٔ 1e-12 نیز اضافه شد. بیشینهٔ کران مطلق score برابر `7.092282831284005e-5` است. اگر فاصلهٔ بهترین و دومین score float بیشتر از `1.418456566256801e-4` باشد، این کران یکسانی تصمیم را تضمین می‌کند.

کمترین margin در ۱۶۵۲ نمونهٔ واقعی `0.11505318` بود؛ همهٔ آن‌ها از این معیار عبور کردند. نزدیک مرز، تضمین وجود ندارد و اختلاف‌های مصنوعی نیز دقیقاً در همان محدوده رخ دادند؛ هیچ نمونه‌ای برای پنهان‌کردن اختلاف حذف نشد.

## آزمون تطابق و truth

| ورودی‌ها | تعداد | اختلاف تصمیم integer/float | خارج از محدودهٔ تضمین margin |
|---|---|---|---|
| DATA واقعی | ۱۶۵۲ | **۰** | ۰ |
| شبکهٔ ۳۳×۳۳×۳۳ جمع‌ها | ۳۵۹۳۷ | ۰ | ۷ |
| تصادفی، seed=42 | ۶۵۵۳۶ | ۰ | ۴ |
| floor/ceil نزدیک تقاطع scoreهای کلاس‌ها | ۱۳۶۳۰ | **۴۷** | ۷۴۴ |

در هیچ ورودیِ دارای تضمین margin اختلاف تصمیم رخ نداد. ۴۷ اختلاف مصنوعی مقایسه با float هستند، نه خطای اندازه‌گیری‌شده در برابر truth رنگی؛ این probeها label فرستنده ندارند. [همهٔ اختلاف‌ها و marginها](validation/all_float_integer_disagreements.csv).

خطای float و integer در برابر truth مدل نهایی روی توسعه ۰/۱۱۸۰ و روی دو گروه regression برابر ۰/۴۷۲ بود. **توسعه در این جدول دادهٔ دیده‌شدهٔ مدل نهایی است.** این عدد جایگزین ۹/۱۱۸۰ خطای OOF آزمایش قبلی نیست؛ آن ۹ خطا با مدل‌های جداگانه‌ای به دست آمدند که هر بار یک گروه را در آموزش ندیده بودند. OOF integer در این مرحله اجرا نشده است.

BER پیام روی دو گروه قبلی ۰/۱۲۱۶ بود؛ sequence و padding هم خطا نداشتند. فایل integer هر گروه ۷۶ بایت و بایت‌به‌بایت برابر raw فرستنده است. ترتیب DATA و نقش بیت‌ها از metadata معلوم بوده؛ این آزمون تشخیص CLK/کنترل‌فریم یا بازیابی ترتیب دریافت نیست.

## عرض‌ها، signed بودن و سرریز

| مقدار | عرض و قرارداد |
|---|---|
| sum | unsigned ۱۵ بیت، حداکثر ۲۰۶۵۵ |
| ورودی ضرب signed | ۱۶ بیت، با صفر اضافه در بالا: `$signed({1'b0, sum})` |
| ضریب | signed ۱۷ بیت |
| bias | signed ۳۱ بیت؛ پیش از جمع تا عرض accumulator sign-extend شود |
| حاصل ضرب | signed ۳۳ بیت؛ پیش از مقایسه/جمع truncate نشود |
| accumulator/score | signed ۳۳ بیت؛ مقایسه‌ها signed باشند |

حداقل و حداکثر تمام prefixهای `bias → +R → +G → +B` در کل دامنه به‌ترتیب `-1972162158` و `1211331027` است. حاصل ضرب ۱۶×۱۷ به‌صورت کامل ۳۳ بیت نگه داشته می‌شود و accumulator نیز محافظه‌کارانه ۳۳ بیت دارد. حدود هر کلاس و هر prefix در مدل ذخیره‌اند و مستقل در همهٔ رأس‌ها دوباره محاسبه شدند. wrap و saturation بخشی از قرارداد نیستند. این تحلیل اثبات محدودهٔ arithmetic است؛ مصرف واقعی DSP/LUT و timing با سنتز سنجیده نشده است.

## فایل‌های قابل استفاده

- [مدل integer و حدود](selection/integer_model.json)، [ضرایب folded float](selection/folded_float.json)، [انتخاب ثابت و hashها](selection/frozen_integer_selection.json).
- [پارامتر SystemVerilog](validation/rgb_svm_integer_params.svh): ۲۴ ضریب و ۸ bias همراه عرض‌ها. فقط فایل پارامتر تولید شده؛ هنوز در شبیه‌ساز HDL کامپایل نشده است.
- [بردارهای آزمون](validation/test_vectors.mem) و [قرارداد آن‌ها](validation/vector_schema.json): **۱۱۶۷۵۵ بردار**، شامل تمام ورودی‌های جدول بالا. هر خط hex به‌ترتیب سه sum، symbol سه‌بیتی و هشت score کامل دارد. scoreها مکمل دو با عرض دقیق ۳۳ بیت‌اند؛ padding بالای رقم hex صفر است. این بردارها ورودی classifier هستند، نه stream پیکسل دوربین.
- [پیش‌بینی‌های واقعی و تمام scoreها](validation/real_predictions.csv)، [خلاصهٔ معیارها و bit roleها](validation/summary.json)، [بازیابی پیام](validation/payload_recovery.json).
- [نتایج تست‌ها](tests.json)، [کنترل مستقل بردارها و پارامترها](validation_checks.json)، [hash تمام artifactها](artifact_manifest.json).

## اعتبارسنجی و بازتولید

۳۴ تست RGB پاس شد، شامل ۱۰ تست جدید برای folding، ties-to-even، scalar integer، تمام حدود prefix، ورودی نامعتبر، تغییر قرارداد، argmax در تساوی، کران خطا و عدم استفاده از regression در انتخاب دقت. تمام ۱۱۶۷۵۵ خط فایل بردار، مستقل از NumPy با Python integer و decode مکمل دو دوباره محاسبه شد؛ scoreها و symbolها برابر بودند. مقدار و عرض تمام ۳۲ literal در فایل پارامتر نیز مستقل بررسی شد. این بررسی به معنی تست RTL نیست.

ابزار [export_rgb_integer.py](../../dataset/export_rgb_integer.py) دو مرحله دارد و خروجی موجود را بازنویسی نمی‌کند. برای بازتولید، ابتدا طرح را در یک پوشهٔ تازه ثبت و سپس از ریشه اجرا کن:

```powershell
python -m unittest discover -s dataset -p 'test_*rgb*.py' -v
python dataset/export_rgb_integer.py select --float-experiment sim/rgb_models_20261127 --registry sim/rgb_diverse_20261127/registry.json --combined sim/rgb_diverse_20261127/combined --out sim/rgb_integer_replay
python dataset/export_rgb_integer.py validate --float-experiment sim/rgb_models_20261127 --registry sim/rgb_diverse_20261127/registry.json --combined sim/rgb_diverse_20261127/combined --out sim/rgb_integer_replay
```

کد/طرح، مدل float، داده، ضرایب integer و انتخاب با hash کنترل می‌شوند. تغییر بعد از انتخاب در همان نسخه رد می‌شود.

**قدم بعد:** ساخت ماژول RTL هشت score و argmax با رعایت signed/عرض‌ها، اجرای همین ۱۱۶۷۵۵ بردار و سنجش backpressure/reset/latency؛ سپس اتصال به sampler سه‌کاناله و مسیر تصویر. دوربین، guard، RTL رنگی، timing و برد فیزیکی هنوز با این مرحله تأیید نشده‌اند. ۵۳ capture دیگر و پیام/session تازه همچنان برای ارزیابی مستقل باقی‌اند.
