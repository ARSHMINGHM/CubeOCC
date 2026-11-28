# نتایج تست‌های تکمیلی CubeOCC

تاریخ: ۲۰۲۶-۱۱-۲۳. مبنا: HEAD برابر `f3d20ac8832d0637b5581f9b03bb2bd42d21149f`.
دامنه: رفتار نسخه فعلی، مستقل از نویسنده یا ویرایش‌کننده. هیچ منطق اجرایی پروژه برای پاس‌کردن تست‌ها تغییر نکرد.

جمع‌بندی شبیه‌سازی: **۲۵ تست RTL؛ ۱۴ اجرای موفق، ۱۰ تست منفی با بازتولید باگ و یک smoke صرفاً دیداری.**
دو تست منفی B13 مربوط به دو sampler هستند؛ تعداد تست‌های شکست‌خورده با تعداد باگ‌های مستقل یکسان نیست.

این گزارش جایگزین عبارت «HDL اجرا نشده» در بررسی اولیه است. Vivado 2019.1 در
`D:/Xilinx/Vivado/2019.1/bin` پیدا شد و تست‌ها واقعاً با xvlog، xelab و xsim اجرا شدند.
کامپایلر همراه Vivado داخل sandbox خطای DLL می‌داد؛ همان ابزار بیرون sandbox کار کرد.
گزارش‌ها و buildها در همین پوشه بررسی قرار دارند؛ ورودی‌های اصلی فقط خوانده شدند.

## تست‌های نرم‌افزار

| تست | نتیجه | پوشش واقعی |
|---|---|---|
| نحو Python | PASS | ۴۰ فایل sender/dataset/camera_sim؛ فقط نحو، نه صحت اجرا |
| شش حالت Hamming | PASS | ۸۲۲۴ کلمه و ۱۹۲٬۷۵۲ تزریق خطای تک‌بیتی؛ decoder مستقل آزمون |
| پنج حالت BCH | PASS | ۳۲۷۱ کلمه؛ ریشه‌ها در GF با ضرب مستقل و بررسی systematic بودن |
| حداقل فاصله BCH | PASS | بررسی همه پیام‌های (15,7)، (15,5)، (31,11)؛ فاصله به‌ترتیب ۵، ۷، ۱۱ |
| encoder جریانی | PASS | ۱۲ حالت ECC × ۱۱ طول ورودی؛ خروجی فایل با encoder مرجع تطبیق داده شد |
| mapper و checker | PASS | ۵۲۸ رفت‌وبرگشت؛ grayscale/RGB و CLK/sequence، ورودی خالی و طول‌های مرزی |

طول‌های بایتی: `0,1,2,7,8,11,26,59,60,177,256`. seed ثابت: `20261123`.
برای Hamming با k=4 و k=11 همه پیام‌ها بررسی شدند؛ برای k=26 در هر حالت ۲۰۴۸ پیام تصادفی.
برای BCH با k بزرگ‌تر، صفر، بردارهای پایه و ۵۱۲ پیام تصادفی بررسی شدند؛ ادعای پوشش exhaustive برای آن‌ها نداریم.
تست BCH، decoder تصحیح خطای BCH یا عملکرد کانال دوربین را اثبات نمی‌کند.

شواهد: [JSON نرم‌افزار](software_validation_results.json)، [اسکریپت](run_software_validation.py).

## تست‌های مثبت RTL و سازگاری inference

| تست | نتیجه مشاهده‌شده |
|---|---|
| ROI protocol tracker و START زاویه‌دار | PASS در تست‌بنچ موجود |
| guard: START، DATA، گوشه تاریک، END | PASS در سناریوهای عادی موجود |
| Camera2 ROI programmer | PASS؛ پنج register write مورد انتظار؛ master واقعی در این تست mock است |
| UART پایه | سه packet، متن CubeOCC و checksum درست |
| sampler دوگانه | ۸۰۶ فریم، صفر اختلاف با بردارهای integer ذخیره‌شده |
| مسیر کامل top خطی | ۱۳ تصویر baseline، ۱۳ خروجی؛ همه کلمات و ambiguity با محاسبه Python روی پیکسل‌های warp واقعی برابر |
| مسیر کامل top دوگانه | ۱۳ تصویر baseline؛ PCA با کلمات frozen تست UART برابر |
| تصویر تا UART | ۱۳ packet؛ صفر اختلاف در word، kind، sequence، header و checksum |
| UART stress | ۲۶۱ packet درست؛ عبور sequence از ۲۵۵ و reset در میانه packet |
| تقسیم‌کننده‌ها | ۴۰۶ حالت signed و ۴۰۰ حالت coordinate درست |
| warp با transform همانی | هر ۱۹٬۲۰۰ پیکسل الگوی مستقل دقیقاً درست |
| یکپارچه‌سازی legacy I2C→camera و DVP→AXI | هر دو PASS با ۹۲۱۶۰ پیکسل؛ حالت بدون stall و slave مدل‌شده |
| cubeocc_tx_tb | فقط smoke دیداری و پایان اجرا؛ assertion صحت عددی ندارد و PASS قوی شمرده نمی‌شود |

تصاویر ورودی تازه فیلم‌برداری نشده‌اند: همان ۱۳ فایل `MLCAP_001_Baseline_30fps` از corpus موجود هستند.
این تطبیق‌ها صحت regression و محاسبات integer را می‌سنجند؛ دقت مدل روی دوربین یا session جدید نیستند.
تست ۸۰۶ بردار هم training/CV مستقل یا ارزیابی دوباره همه تصاویر از ورودی دوربین نیست.

دو تست legacy با وجود پاس‌شدن تعداد پیکسل، B05/B06/B07 را رد نمی‌کنند:
slave مدل‌شده لزوماً contention الکتریکی را به failure تست تبدیل نمی‌کند و در تست AXI، stall هدفمند اعمال نمی‌شود.

## انتقال فایل تازه در کانال ایده‌آل شبیه‌سازی‌شده

sender فعلی برای پیام `CUBE` دو انتقال تازه تولید کرد: بدون ECC و Hamming (15,11).
mapper واقعی شش فریم START/DATA/END ساخت. raster ایده‌آل ۱۶۰×۱۲۰ همین فریم‌ها
به ورودی دوربین `cubeocc_uart_stream_top` با PCA30 داده شد؛ هر شش packet با word، kind و sequence دقیقاً برابر فرستنده دریافت شدند.
در postprocess، سلول‌های payload از کلمات UART استخراج، padding حذف و داده Hamming در بیرون FPGA decode شد.
بایت‌های بازیابی‌شده در هر دو حالت `43554245` بودند؛ هر دو تطابق با ورودی `true` است.
نتیجه در `inference_consistency_results.json` و فایل‌های `recovered_no_ecc.bin` و `recovered_hamming_15_11.bin`
زیر `rtl_validation/ideal_file_link_tb/` ثبت شده است.
این تست، کانال بدون نویز شبیه‌سازی‌شده است؛ با capture تازه یا آزمایش برد و تصحیح خطای کانال واقعی یکسان نیست.

شواهد: [جمع‌بندی RTL](rtl_validation_results.json)، [سازگاری inference](inference_consistency_results.json)،
[هش نسخه‌های تست‌شده](tested_source_hashes.json). مسیر لاگ هر تست در JSON آمده است.

## باگ‌های تأییدشده با شبیه‌سازی واقعی

تست‌های منفی انتظار رفتار صحیح دارند و روی کد فعلی با assertion شکست خورده‌اند.
عبارت `bug_reproduced` یعنی باگ تأیید شد، نه اینکه تست محصول پاس شده یا اصلاح انجام شده باشد.

| یافته | تست | رفتار مشاهده‌شده |
|---|---|---|
| G01 | `warp_stream_negative_tb` | EOF فریم B، warp مجدد تصویر A را راه انداخت؛ پیکسل ۴۰ به‌جای ۲۰۰ |
| G03 | `guard_start_negative_tb` | DATA ترکیبی قبل از START، transfer را فعال کرد |
| G04 | `guard_end_negative_tb` | الگوی END نامعتبر با CLK روشن، transfer را تمام کرد |
| G10 | `warp_sof_negative_tb` | اولین پیکسل هم‌زمان SOF گم شد؛ آدرس نهایی ۱۹۱۹۹ و busy=0 |
| G14 | `blackout_recovery_negative_tb` | START پس از blackout در top خطی، kind=2 و active=1 داشت |
| B05 | `i2c_ack_negative_tb` | در ACK، master همچنان SDA را drive کرد؛ sda=X در حضور slave ACK |
| B06 | `i2c_frequency_negative_tb` | دوره SCL برابر ۱۲۴۰ns، حدود ۸۰۶٫۴۵kHz؛ انتظار ۲۵۰۰ns برای ۴۰۰kHz |
| B07 | `axis_stall_negative_tb` | با valid=1 و ready=0، داده از 0x12 به 0x34 تغییر کرد |
| B13، خطی | `linear_stall_negative_tb` | خروجی START خوانده‌نشده با END جایگزین شد، درحالی‌که ready=0 بود |
| B13، دوگانه | `dual_stall_negative_tb` | همان overwrite خروجی pending در sampler دوگانه |

G01 و G10 مشروط به زمان‌بندی توضیح‌داده‌شده‌اند؛ تضمین blanking کافی در top وجود ندارد.
I2C و DVP→AXI مسیر legacy هستند؛ در top مستقیم فعلی classifier استفاده نمی‌شوند.
topهای فعلی sampler ready را ۱ می‌کنند؛ B13 قرارداد مؤلفه را نقض می‌کند اما stall در این اتصال فعلی تحریک نمی‌شود.
G14 روی top خطی از ورودی تصویر تا خروجی symbol اجرا شد؛ روی top دوگانه جدا تکرار نشده است.

**B08 نیز در خروجی واقعی دیده شد:** در هر ۱۳ سطر تست خطی، pulseهای ثبت‌شده START/DATA/END صفر بودند،
درحالی‌که `symbols_kind` توالی `1,2×11,3` داشت. لاگر pulseها را دیر می‌خواند؛ این خطای گزارش است، نه صفر بودن خروجی classifier.

## بازتولید باگ‌های ابزارها

سه harness قبلی دوباره اجرا شدند؛ هر سه با بازتولید رفتار موردنظر پایان یافتند:

- G05: پس از تولید دوباره پیام کوتاه‌تر، manifest سه فریم داشت و player هشت PNG پیدا کرد.
- G06: دو مختصات CLK متفاوت روی نام فایل مشترک نوشته شدند.
- G13: checker، خرابی parity کلی Extended Hamming را پذیرفت.
- B02/B03: FPR نادرست و ناسازگاری white-reference exporter طبق دامنه mock ثبت‌شده تکرار شدند.
- B01/B04: ناسازگاری format و درخواست حذف پوشه labels با JavaScript واقعی و filesystem mock تکرار شدند؛ labels کاربر حذف نشد.
- B11/B14: از‌دست‌رفتن اختلاف chroma و IndexError segment انتهایی با mock و عملیات واقعی مرتبط تکرار شدند.
- B10 فقط counterexample شاخه HLS تاریخی است؛ اجرای HLS یا باگ مسیر فعال محسوب نمی‌شود.

[جزئیات عمومی](general_reproduction_results.json)، [Python قبلی](reproduction_results.json)، [JS](ui_reproduction_results.json).

## سنتز و timing تازه

طراحی: `cubeocc_uart_stream_top`، مدل PCA30 با `CLASSIFIER_MODEL=2`، تراشه `xc7a35tcpg236-1`، clock برابر ۱۰ns.
سنتز واقعاً اجرا شد: صفر error و صفر critical warning، ۱۳ warning. WNS سنتز تازه `-11.808ns` است؛
۴۸۱ endpoint شکست setup و TNS برابر `-2295.887ns`. پس G02 فقط تکرار گزارش قدیمی نیست.

**جای‌گذاری، بهینه‌سازی فیزیکی و مسیریابی کامل شدند. نتیجه نهایی: FAIL برای setup در 100MHz.**

| معیار پس از route | نتیجه |
|---|---|
| WNS setup | `-12.167ns` |
| TNS setup | `-9839.541ns` |
| endpointهای ناقض setup | `4393` |
| بدترین slack hold | `+0.098ns`؛ بدون endpoint ناقض hold |
| مسیر بحرانی | `warp/a_q_reg[0]_replica` → `warp/a_step_q_reg[31]` |
| تأخیر مسیر داده بحرانی | `22.114ns` با ۴۰ سطح منطق |
| LUT / register / BRAM / DSP | `9686 / 5412 / 8 / 16` |

اجرای موفق فرمان route به معنی PASS timing نیست. طرح Fully Routed است، ولی برای clock هدف timing closure ندارد.
DRC اجرا شد و ۱۴۴ مورد با severity Warning ثبت کرد، شامل pipeline ورودی/خروجی DSP، reset غیرهم‌زمان،
کنترل غیرهم‌زمان BRAM و تنظیم‌نشدن ولتاژ configuration. قانون `REQP-1839` در سقف گزارش ۲۰ مورد متوقف شده،
پس ۱۴۴ را شمارش جامع تمام محل‌های بالقوه همان هشدار ندان.
این هشدارها همگی باگ محاسباتی اثبات‌شده نیستند؛ در کنار مسیر بحرانی، مبنای بازبینی pipeline و سیاست reset هستند.
به‌طور مشخص DPOR-1 می‌گوید reset غیرهم‌زمان registerها مانع جذب آن‌ها در DSP می‌شود.

شواهد نهایی: [timing پس از route](hardware_validation/routed_timing.rpt)،
[منابع پس از route](hardware_validation/routed_utilization.rpt)، [DRC](hardware_validation/routed_drc.rpt).

شواهد: [timing سنتز](hardware_validation/synthesized_timing.rpt)،
[منابع سنتز](hardware_validation/synthesized_utilization.rpt)، [بررسی clock](hardware_validation/clock_checks.rpt)،
[لاگ Vivado](validation.log)، [دستور Tcl](validate_hardware.tcl).
این اجرای OOC فقط clock داخلی را constrain می‌کند؛ input/output delay و pinout برد واقعی تعریف نشده‌اند.
نتیجه آن جای signoff طراحی فیزیکی دوربین، CDC/reset و تست برد را نمی‌گیرد.
ابزار همچنین unset بودن `HD.CLK_SRC` در ورودی OOC، ۱۱ input بدون input-delay و یک output بدون output-delay را گزارش کرده است.

## اشکال‌های ابزار و خود تست که از باگ پروژه جدا شدند

- نخستین اجرای RTL داخل sandbox به DLL relocation در gcc همراه Vivado خورد؛ با اجرای همان ابزار بیرون sandbox حل شد.
- یک اجرای مسیر خطی به سقف ۱۸۰ ثانیه wrapper خورد، با اینکه لاگ شبیه‌ساز پایان ۱۳ فریم را داشت.
  با سقف ۹۰۰ ثانیه و همان snapshot تکرار شد و کامل پایان یافت؛ timeout به‌عنوان باگ RTL شمرده نشد.
- oracle تقسیم `INT_MIN/-1` در XSim 2019.1 باعث crash kernel شد. oracle برای این حالت overflow صریح شد؛
  تست تازه هر ۸۰۶ حالت را پاس کرد. منطق divider پروژه تغییر نکرد.
- دو تست legacy ابتدا به نبود timescale در یک module در elaboration خوردند؛ default timescale صریح `1ns/1ps`
  به runner اضافه شد. این تنظیم ابزار است و از اصلاح منطق I2C جداست.
- به exit-code شبیه‌ساز به‌تنهایی اعتماد نشد: runner متن Fatal/FAIL، پایان اجرا و خروجی‌ها را نیز کنترل می‌کند.

## بازتولید

از ریشه مخزن:

```powershell
python project_knowledge/reviews/run_software_validation.py
python project_knowledge/reviews/reproduce_general_findings.py
python project_knowledge/reviews/reproduce_findings.py
node project_knowledge/reviews/reproduce_ui.cjs
python project_knowledge/reviews/run_rtl_validation.py
python project_knowledge/reviews/run_rtl_validation.py cubeocc_top_image_tb cubeocc_dual_classifier_image_tb cubeocc_uart_image_chain_tb
python project_knowledge/reviews/run_rtl_validation.py guard_start_negative_tb guard_end_negative_tb warp_stream_negative_tb warp_sof_negative_tb blackout_recovery_negative_tb
python project_knowledge/reviews/run_rtl_validation.py i2c_ack_negative_tb i2c_frequency_negative_tb axis_stall_negative_tb linear_stall_negative_tb dual_stall_negative_tb
python project_knowledge/reviews/run_rtl_validation.py uart_stress_tb divider_validation_tb warp_identity_tb
python project_knowledge/reviews/run_rtl_validation.py i2c_cam_tb axis_cam_tb
python project_knowledge/reviews/prepare_ideal_link_fixture.py
python project_knowledge/reviews/run_rtl_validation.py ideal_file_link_tb
python project_knowledge/reviews/summarize_validation.py
D:/Xilinx/Vivado/2019.1/bin/vivado.bat -mode batch -source project_knowledge/reviews/validate_hardware.tcl
```

برای خروجی منفی، exit-code غیرصفر runner انتظار می‌رود چون assertion رفتار صحیح شکست می‌خورد.
سنتز و مسیریابی زمان‌برند. برای اجرای دوباره، خروجی قبلی همین تست‌ها بازنویسی می‌شود؛ ورودی corpus و source اصلی تغییر نمی‌کنند.

## حدود نتیجه

تست برد/دوربین فیزیکی، سنسور واقعی I2C، capture تازه، GUI تعاملی، decoder تصحیح BCH و بازیابی فایل انتهابه‌انتها
از کانال واقعی دوربین انجام نشده‌اند؛ انتقال تازه ایده‌آل بالا واقعاً شبیه‌سازی شده است. آموزش دوباره همه مدل‌های پژوهشی جای آزمون مستقل را نمی‌گیرد و در این نوبت انجام نشد.
تست‌های جدید قرارداد و شرایط مرزی مشخص را می‌سنجند؛ نبودن باگ دیگر یا پوشش خط‌به‌خط کل مخزن ادعا نمی‌شود.
