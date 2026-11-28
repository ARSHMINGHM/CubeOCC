# مرجع integer RGB — ۲۰۲۶-۱۱-۲۷

مدل خطی هشت‌کلاسهٔ ثابت از مرحلهٔ قبل به جمع‌های RGB منتقل شد؛ mean/81 و scaler در ضرایب ادغام شدند. **F=28، ضریب signed ۱۷بیتی، bias سی‌ویک‌بیتی، محصول/accumulator سی‌وسه‌بیتی** انتخاب شد. یادگیری و labelها تغییر نکردند.

[گزارش کامل](../../sim/rgb_integer_20261127/README.md)؛ [مدل integer و حدود](../../sim/rgb_integer_20261127/selection/integer_model.json)؛ [پارامتر SV](../../sim/rgb_integer_20261127/validation/rgb_svm_integer_params.svh)؛ [بردارهای آزمون](../../sim/rgb_integer_20261127/validation/test_vectors.mem).

## انتخاب و نتیجه

F=8..32 فقط با ۱۱۸۰ DATA توسعه و کران خطای score در کل مکعب ورودی sweep شد. نخستین گزینه با صفر اختلاف توسعه و کران <=1e-4، F=28 بود؛ کران واقعی `7.092282831284005e-5` است. 1e-4 انتخاب مهندسی این آزمایش است، نه requirement پروژه. دو گروه regression و probeهای مصنوعی در انتخاب دقت دخالت نداشتند.

- **۱۶۵۲ DATA واقعی: صفر اختلاف تصمیم با float**؛ همه margin کافی برای تضمین مبتنی بر کران داشتند.
- grid ۳۵۹۳۷ و تصادفی ۶۵۵۳۶: صفر اختلاف.
- probe نزدیک مرز ۱۳۶۳۰: **۴۷ اختلاف**، همگی در محدودهٔ فاقد تضمین margin؛ [جزئیات کامل](../../sim/rgb_integer_20261127/validation/all_float_integer_disagreements.csv). این probeها truth ندارند و اختلاف با float، SER محسوب نمی‌شود.
- پیام هر دو گروه Far/Angle30 با integer همان ۷۶ بایت فرستنده را بازسازی کرد؛ این گروه‌ها از مرحلهٔ قبل دیده‌شده‌اند و آزمون مستقل تازه نیستند.

مدل نهایی روی توسعه در برابر truth خطای ۰/۱۱۸۰ دارد؛ این نتیجهٔ in-sample است و جایگزین خطای OOF قبلی ۹/۱۱۸۰ نیست. OOF integer در این مرحله اجرا نشده است. دو گروه regression در برابر truth خطای ۰/۴۷۲ و BER پیام ۰/۱۲۱۶ داشتند.

## قرارداد اجرا و تست

ورودی سه sum صحیح unsigned با ۸۱ نمونه و محدودهٔ ۰..۲۰۶۵۵ است. پیش از ضرب، sum پانزده‌بیتی به signed شانزده‌بیتی با leading zero تبدیل شود. bias تا عرض accumulator sign-extend شود؛ حاصل ضرب کامل حفظ و مقایسه signed باشد. در اجرا تقسیم، shift، saturation یا wrap نداریم؛ هشت score مقیاس مشترک دارند. argmax در تساوی کلاس کوچک‌تر را می‌گیرد.

حدود تمام prefixهای bias/+R/+G/+B با integer دقیق در کل مکعب محاسبه شدند؛ min/max برابر -1972162158 و 1211331027 است. مرجع با scalar Python integer و NumPy یکسان بود. کران خطای quantization با کسرهای دقیق ضرایب folded float در رأس‌های مکعب محاسبه شد؛ حاشیهٔ 1e-12 برای replay float لحاظ شد.

۳۴ تست RGB پاس شد؛ ۱۰ تست جدید در [test_export_rgb_integer.py](../../dataset/test_export_rgb_integer.py). هر **۱۱۶۷۵۵ بردار**، شامل هشت score، مستقلاً از hex مکمل دو decode و با scalar integer برابر شد. تمام literalهای پارامتر SV هم از نظر مقدار و عرض کنترل شدند؛ **HDL کامپایل/اجرا نشده است**.

ابزار [export_rgb_integer.py](../../dataset/export_rgb_integer.py) مراحل select/validate دارد و مدل/داده/طرح را hash و خروجی قبلی را حفظ می‌کند. توضیح مرز عددی و تمام اختلاف‌ها در گزارش آمده؛ برابری عمومی float/integer ادعا نشده است.

## قدم بعد

به‌روزرسانی پس از مرحلهٔ عددی — طبقه‌بند مستقل RTL ساخته شد و تمام بردارها را در XSim پاس کرد. [نتیجهٔ اجرا و قرارداد رابط](RTL_CLASSIFIER_2026-11-27.md)

ساخت RTL مستقل برای هشت score و argmax، تست تمام بردارها و reset/handshake، سپس sampler سه‌کاناله و اتصال به مسیر RGB. timing، منابع، guard/CLK، دوربین و برد واقعی در این مرحله بررسی نشده‌اند. ارزیابی نهایی همچنان پیام و session مستقل لازم دارد.
