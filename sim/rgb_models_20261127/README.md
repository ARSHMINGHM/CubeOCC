# مقایسهٔ مدل‌های RGB — ۲۰۲۶-۱۱-۲۷

**مدل پیشنهادی این آزمایش، SVM خطی هشت‌کلاسه با سه میانگین خام RGB و `C=0.1` است.** انتخاب فقط روی پنج گروه توسعه انجام شد: ۹ خطا از ۱۱۸۰ خانهٔ DATA. روی دو گروه آزمون، هر سه روش صفر خطا از ۴۷۲ خانه داشتند؛ این آزمون برتری یکی از آن‌ها را نشان نمی‌دهد. مدل منتخب float ذخیره شد؛ مدل integer و RTL هنوز ساخته نشده‌اند.

ادامهٔ اجرا: [تبدیل integer، حدود خطا/سرریز و بردارهای آزمون آماده شد](../rgb_integer_20261127/README.md). متن حاضر snapshot مرحلهٔ آموزش float است؛ مدل و انتخاب ثابت آن تغییر نکردند.

## نتایج

| روش منتخب هر خانواده | ویژگی و مدل | خطای OOF توسعه / ۱۱۸۰ | SER توسعه | BER بیت‌های پیام در توسعه | خطای آزمون / ۴۷۲ |
|---|---|---|---|---|---|
| سه threshold | نسبت به سفید START | ۸۰ | ۶٫۷۸٪ | ۱۰۱/۳۰۴۰ = ۳٫۳۲٪ | ۰ |
| سه SVM بیتی | RGB خام، درجهٔ ۲، C=0.1 | ۳۸ | ۳٫۲۲٪ | ۴۲/۳۰۴۰ = ۱٫۳۸٪ | ۰ |
| SVM هشت‌کلاسه | RGB خام، خطی، C=0.1 | ۹ | ۰٫۷۶٪ | ۱۲/۳۰۴۰ = ۰٫۳۹٪ | ۰ |

OOF یعنی هر گروه با مدلی پیش‌بینی شده که آن گروه را در train ندیده است. همین خروجی‌ها برای انتخاب ویژگی/پارامتر مصرف شدند؛ بنابراین عدد OOF منتخب تخمین مستقل و بی‌طرفانهٔ دقت نهایی نیست.

روی Far و Angle30، برای هر سه روش: SER برابر ۰/۴۷۲، BER پیام ۰/۱۲۱۶، خطای کانال‌های R/G/B هرکدام ۰/۴۷۲، sequence برابر ۰/۶۴ و padding برابر ۰/۱۳۶ است. هر دو گروه چهار DATA دارند و هیچ‌یک از هشت DATA آزمون خطای نماد نداشت.

هر روش برای هر گروه آزمون فایل ۷۶ بایتی ساخت؛ هر شش فایل **بایت‌به‌بایت با raw فرستنده برابرند**. ترتیب DATA، هندسه و نقش بیت‌ها از metadata بازبینی‌شده معلوم بود؛ این نتیجه شامل تشخیص خودکار START/END، خواندن CLK، افت فریم یا زمان‌بندی دوربین نیست. ECC این پیام `no_ecc` است؛ نتیجهٔ post-ECC اندازه‌گیری نشده است.

![خطای گروه‌های توسعه](figures/development_group_errors.png)

![ماتریس خطای مدل پیشنهادی](figures/svm_confusion_matrices.png)

## روش انتخاب و داده

[طرح ثبت‌شده پیش از اجرا](EXPERIMENT_PLAN.md)؛ [دیتاست ورودی](../rgb_diverse_20261127/README.md).

پنج گروه Baseline، Near، DarkRoom، Screen40 و SlightDefocus مجموعاً ۱۱۸۰ DATA برای توسعه دارند. Far و Angle30 با ۴۷۲ DATA از قبل برای آزمون جدا بودند. leave-one-group-out روی توسعه اجرا شد؛ در هر fold چهار گروه/۹۴۴ خانه train و یک گروه/۲۳۶ خانه validation داشت. استانداردسازی فقط روی همان ۹۴۴ خانه fit شد. تمام variantهای یک capture باید در گروه خود بمانند؛ split تصادفی سلولی استفاده نشد.

دو baseline و ۳۲ SVM، جمعاً **۳۴ candidate و ۱۷۰ fold** مقایسه شدند. ویژگی‌ها فقط سه mean خام یا سه نسبت mean به START همان خانه بودند. مدل‌های بیتی هر سه کانال را می‌بینند و به استقلال فیزیکی رنگ‌ها متکی نیستند. مدل هشت‌کلاسه one-vs-rest است. درجهٔ دو با بسط صریح polynomial، پس از استانداردسازی train، پیاده شد؛ RBF، PCA، همسایه‌ها و variance در این آزمایش نیستند.

معیار انتخاب به‌ترتیب میانگین SER گروه‌ها، بدترین SER گروه، BER پیام، درجهٔ کمتر، ویژگی خام و C کوچک‌تر بود؛ خانوادهٔ بیتی در تساوی کامل ترجیح داشت. انتخاب و مدل‌های fit‌شده روی کل توسعه، **پیش از آزمون** در `selection/frozen_selection.json` با hash ذخیره شدند. آزمون سپس در فرمان جدا اجرا شد و انتخاب تغییر نکرد.

نام capture، cell/row/col، شمارهٔ فریم، sequence، نقش بیت و label به classifier داده نشدند. این احتیاط ضروری است چون تمام گروه‌ها یک پیام یکسان دارند. مدل پیشنهادی به normalization سفید START نیاز ندارد؛ نیازهای START در پروتکل/guard همچنان جدا هستند.

## خطاهای توسعهٔ مدل پیشنهادی

| گروه | فریم و شمارهٔ cell | truth → prediction |
|---|---|---|
| DarkRoom | frame_01: 27,35؛ frame_02: 36,44؛ frame_03: 45 | cyan ۳ → white ۷؛ پنج خطا |
| SlightDefocus | frame_01: 10؛ frame_03: 54 | black ۰ → blue ۱؛ دو خطا |
| SlightDefocus | frame_01: 26 | black ۰ → magenta ۵ |
| SlightDefocus | frame_03: 25 | black ۰ → white ۷ |

شمارهٔ cell صفرمبنا و row-major است. هر ۱۲ خطای بیتی این ۹ خانه در bitstream بود؛ sequence و padding مدل پیشنهادی در OOF خطا نداشتند. فهرست قابل پردازش در [preferred_oof_errors.csv](selection/preferred_oof_errors.csv) است. این خانه‌ها به علت خطای مدل از داده حذف یا دوباره label نشدند.

## فایل‌های مدل و شواهد

- [مدل SVM منتخب برای Python](selection/svm_8class.joblib) و [ضرایب و قرارداد float](selection/svm_8class_float.json): scaler، سه ویژگی، هشت score خطی، ۲۴ وزن و ۸ bias، سپس argmax کلاس‌های ۰..۷. این شمارش شکل محاسباتی است، نه برآورد DSP/LUT یا timing.
- [انتخاب ثابت](selection/frozen_selection.json)، [رتبهٔ همه candidateها](selection/candidate_scores.csv)، [جزئیات معیارها](selection/candidate_details.json)، [foldها و شمار fit](selection/folds.csv).
- [پیش‌بینی‌های OOF](selection/development_oof_predictions.csv)، [پیش‌بینی‌های آزمون](evaluation/heldout_predictions.csv)، [معیارها و confusion هر گروه](evaluation/metrics.json).
- [بازیابی پیام‌ها](evaluation/payload_recovery.json)، [فایل‌های بازیابی](evaluation/recovered_payloads)، [تست‌ها](tests.json)، [کنترل‌های مستقل](validation_checks.json).

thresholdهای fit‌شده روی کل توسعه، به‌ترتیب R/G/B، برابر `0.5954573, 0.7578526, 0.5872132` ضرب در سفید START همان خانه‌اند. این عددها خروجی دادهٔ این آزمایش‌اند و تنظیم قطعی production نیستند.

## اعتبارسنجی

۲۴ تست مرتبط RGB پاس شدند: ۱۵ تست قبلی و ۹ تست جدید برای ترتیب بیت‌ها، threshold، تفکیک BER، group leakage، عدم ورود metadata، scaler train-only، replay float و حفاظت از خروجی قبلی.

قبل از آموزش و آزمون، دیتاست دوباره از تصاویر و مرجع assemble شد و با CSV و hash ورودی‌ها برابر بود. هر ۱۷۰ fold از نظر جدایی گروه‌ها و شمار fit بررسی شد. confusion و خطای بیتی تمام CSVهای OOF/آزمون با کد مستقل و XOR دوباره محاسبه و برابر شد. ضرایب JSON هر سه مدل روی ۱۶۵۲ خانهٔ واقعی و ۴۰۹۶ ورودی رنگی مصنوعی، تصمیم یکسان با مدل ذخیره‌شده دادند؛ این تأیید **تصمیم float** است و تأیید quantization نیست.

روی کپی موقت، دستکاری مدل ثابت، تغییر طرح آزمایش و تغییر fingerprint داده همگی پیش از آزمون رد شدند. hash مدل‌های واقعی دست‌نخورده ماند. نمودارها نیز دیداری بازبینی شدند.

## بازتولید و حدود نتیجه

نسخه‌ها در frozen selection ثبت‌اند: Python محلی، scikit-learn 1.9.1، NumPy 2.4.6، SciPy 1.17.1، joblib 1.5.3. از کد/دادهٔ hash‌شده و یک پوشهٔ تازه با نسخه‌ای از طرح آزمایش استفاده شود؛ خروجی موجود بازنویسی نمی‌شود:

```powershell
python -m unittest discover -s dataset -p 'test_*rgb*.py' -v
python dataset/train_rgb_models.py select --registry sim/rgb_diverse_20261127/registry.json --combined sim/rgb_diverse_20261127/combined --out sim/rgb_models_replay
python dataset/train_rgb_models.py evaluate --registry sim/rgb_diverse_20261127/registry.json --combined sim/rgb_diverse_20261127/combined --out sim/rgb_models_replay
```

قبل از select، `EXPERIMENT_PLAN.md` باید در پوشهٔ تازه ثبت شود. اگر طرح یا کد آموزش پس از انتخاب عوض شود، evaluate رد می‌شود. این سازوکار مانع تغییر ثبت‌نشدهٔ مدل در همان آزمایش است؛ از تبدیل آزمون دیده‌شده به دادهٔ validation در آزمایش بعدی جلوگیری مفهومی نمی‌کند.

صفر خطای دو گروه کوچک، خطای صفر روی ۵۳ گروه باقی‌مانده، پیام تازه یا session تازه را ثابت نمی‌کند. تصاویر آزمون قبلاً برای هندسه و annotation دیده شده‌اند. این مدل فقط DATA را با ROI معلوم طبقه‌بندی می‌کند؛ ریسک‌های detector، guard، CLK و RTL پروژه با این آزمایش رفع نشده‌اند.

**قدم بعد:** ادغام scaler در وزن‌های خطی، ساخت reference صحیح integer روی sumهای ۸۱ پیکسلی، انتخاب عرض بیت با sweep و ثبت تمام اختلاف‌ها با float؛ سپس بردار تست و RTL. پس از این آزمون، Far/Angle30 دیگر برای توسعهٔ بعدی آزمون نادیده نیستند؛ تأیید نهایی باید روی capture/session و پیام تازه انجام شود.
