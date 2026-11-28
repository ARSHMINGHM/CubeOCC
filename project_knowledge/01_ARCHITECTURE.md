# نقشه فنی و قراردادهای اصلی

```mermaid
flowchart LR
  Input[متن یا فایل] --> ECC[کدگذاری فرستنده]
  ECC --> Frames[فریم نوری]
  Frames --> Camera[تصویر دوربین]
  Camera --> ROI[تشخیص ROI]
  ROI --> Warp[تصحیح projective]
  Warp --> Grid[شبکه ۸ در ۸]
  Grid --> Linear[مسیر فعلی خطی]
  Grid --> Poly[مسیر جایگزین directional]
  Poly --> UART[خروجی UART]
  Linear --> Symbols[۶۴ بیت و نوع فریم]
  UART --> External[decoder و ECC بیرون FPGA]
```

مسیر top پیش‌فرض `cubeocc_top` خطی است؛ `cubeocc_uart_stream_top` از classifier دوگانه با انتخاب مدل استفاده می‌کند. یکپارچه‌سازی فیزیکی دو دوربین هنوز کامل نیست.



## ماهیت پروژه

ارتباط نوری دوربین‌محور روی FPGA، ساخته‌شده توسط محسن و آرمین؛ ابتدا
شبیه‌سازی و تصاویر واقعی ثبت‌شده از مانیتور، سپس سخت‌افزار فیزیکی.
مدل‌های یادگیری آفلاین‌اند. روی FPGA پایتون یا شبکه عصبی اجرا نمی‌شود.


## پروتکل تأییدشده

شبکه V1 برابر ۸×۸: ۴ گوشه سفید + یک CLK + ۵۹ بیت کدشده payload/ECC.
CLK پیش‌فرض ردیف صفر ستون یک است و با هر DATA جدید تغییر می‌کند.
START همه ۶۴ خانه سفید؛ END فقط TL/TR/BL سفید و BR/CLK/بقیه خاموش.
در V1.5 هر خانه RGB سه بیت با R=bit2، G=bit1، B=bit0 دارد: ۱۷۷ بیت.
خانه‌های سفید/سیاه داخل DATA قانونی‌اند؛ الگوی کامل فریم معنای کنترلی دارد.
چند capture با CLK یکسان باید یک فریم نوری محسوب شود؛ این کار را با
packet_sequence خروجی UART اشتباه نگیر. شماره UART شماره نتیجه طبقه‌بندی است.
حذف فریم‌ها یک‌طرفه و بدون درخواست ارسال مجدد است. Sequence نوری توسعه بعدی است.


## فرستنده

cubeocc_sender_gui.py ورودی متن UTF-8 یا فایل خام می‌گیرد؛ بیت‌ها MSB-first.
۱۲ حالت شامل بدون ECC، Hamming و Extended Hamming و پنج BCH دارد.
پیش‌فرض CLI/GUI مجموعه v1 شامل no_ecc و hamming_15_11 با خروجی bin است.
خروجی bin با صفر تا مرز بایت پر می‌شود؛ output_bits متادیتا طول واقعی را می‌گوید.
padding_bits در متادیتای ECC با padding_payload_bits فریم‌ساز متفاوت است.
فریم‌ساز در JSONL خانه‌ها را row-major ذخیره می‌کند؛ RGB با نماد ۰ تا ۷.
ترتیب کلمه خروجی RTL با نمایش رشته‌ای یکسان نیست: cell i برابر bit i است؛
در رشته binary چاپ‌شده باید char[63-i] را بخوانی.
فریم‌ساز از شبکه بزرگ‌تر، CLK قابل تنظیم و sequence نیز پشتیبانی آزمایشی می‌کند؛
وجود این گزینه‌ها به معنی پشتیبانی گیرنده RTL ثابت ۸×۸ از آن‌ها نیست.
image-mode=preview فقط نمونه تصاویر را می‌سازد، all کل انتقال را می‌سازد.
FramePlayer نمایش Tk دارد؛ FPS یک زمان‌بندی تقریبی است، قفل‌شده به refresh نیست.


## گیرنده فعلی

cubeocc_top -> roi_warp_grid_pipeline -> linear_rule_sampler
cubeocc_dual_classifier_top -> همان front-end -> directional_dual_polynomial_sampler
cubeocc_uart_stream_top -> مدل انتخابی dual -> packetizer -> uart_tx_byte
پارامتر مدل: ۰ هر دو، ۱ old_poly، ۲ pca30_fused در dual؛ UART پیش‌فرض ۲.
vivado_create_project.tcl به‌صورت پیش‌فرض cubeocc_top را انتخاب می‌کند؛
پس اجرای پیش‌فرض پروژه لزوماً مدل PCA/UART نیست.


## ROI

roi_start_detector بدون بافر تصویر با runهای روشن شروع را پیدا می‌کند.
لبه چپ/راست مستقل دنبال می‌شوند؛ در tracking چهار ناحیه اطراف anchorهای
START جست‌وجو می‌شوند. threshold ورودی top=180 است اما marginهای داخلی
آستانه مؤثر را کاهش می‌دهند: START margin=68، tracking margin=32.
حرکت مجاز به anchor اولیه محدود است؛ به دنبال‌کننده حرکت آزاد تعبیر نشود.
tracking با فریم کاملاً تاریک و full_off_max_pixels از دست می‌رود.
اگر marker جدید plausible نباشد ممکن است ROI قبلی نگه داشته شود؛ نبود به‌روزرسانی
و معتبر بودن هندسه همان فریم را جدا بررسی کن.


## Warp و grid

projective_warp_160x120 فعلی، inverse homography ثابت‌نقطه Q16 دارد.
یک تصویر ۱۹۲۰۰ بایتی و یک سطر ۱۶۰ بایتی نگه می‌دارد. این استثنای مستندشده
برای قاعده streaming است. دو تقسیم‌کننده iterative مختصات خروجی را می‌سازند.
perspective_warp_160x120 و grayscale_perspective_grid_8x8 نسخه‌های bilinear
قدیمی/مقایسه‌ای هستند؛ با projective فعلی یکی نیستند.
خروجی ۱۶۰×۱۲۰ با شبکه ۸×۸، هر خانه ۲۰×۱۵ و ۳۰۰ پیکسل است.
grayscale_grid_8x8 با phase accumulator پیکسل را به خانه نگاشت می‌کند.
pipeline پیکسل دوربین را یک کلاک تأخیر می‌دهد تا ROI جدید در پایان فریم
پیش از شروع پردازش warp منتشر شود.


## Guard و classifier

guard میانگین کل فریم و گوشه‌ها را بررسی می‌کند؛ START حداقل میانگین ۹۶،
آستانه سفید DATA برابر ۵/۸ ضعیف‌ترین گوشه START با کف ۴۸ است.
END با میانگین تاریک و BR خاموش و سه گوشه روشن تشخیص داده می‌شود؛
این یک تشخیص مقاوم تقریبی است، نه برابری دقیق هر ۶۴ بیت با الگوی END.
samplerها دایره شعاع ۵، مرکز محلی (۱۰،۷)، با ۸۱ پیکسل را جمع می‌زنند.
linear: مرکز، میانگین همسایه‌های عمودی/افقی و سفید START همان خانه.
ضرایب ۱۲بیتی WC=2047, WN2=-255, WN3=-170, WN4=-127, WW=-1168.
تقسیم normalization با جبر حذف شده است؛ map سفید وزن مدل نیست.
نوع خروجی linear: ۰ ignored، ۱ START، ۲ DATA، ۳ END، ۴ discard، ۵ ambiguous.
ambiguous در کد فعلی حداقل ۳ خانه با abs(score)<abs(prod_w)/8 است.
dual: هفت ویژگی center,N,SE,S,SW,W,NW؛ همسایه خارج شبکه = خود خانه.
۳۵ جمله polynomial به‌اضافه bias => ۳۶ ضریب. ضرایب ۱۸بیتی، value_shift=3.
PCA30 در آموزش استفاده و در ضرایب نهایی ادغام می‌شود؛ بلوک PCA سی‌خروجی در RTL نیست.
dual نوع ambiguous=5 را پیاده نمی‌کند؛ این قابلیت مخصوص مسیر linear است.


## UART

۱۵ بایت: A5 5A version model sequence kind symbols[63:0] checksum.
version=1، checksum XOR بایت‌های ۲ تا ۱۳، symbols به‌ترتیب بایت پرارزش اول.
UART برابر 8N1 و پیش‌فرض 115200، CLOCK_HZ باید فرکانس واقعی pclk باشد.
یک packet pending دارد، FIFO چندفریمی ندارد؛ overflow چسبنده داخلی است.
در نرخ عادی ۳۰/۶۰ فریم، ظرفیت حدود ۷۶۸ packet/s کافی است؛ burst جداست.
decoder/ECC/file reconstruction بیرون FPGA است؛ تست‌بنچ نقش گیرنده خارجی دارد.


## مرزهای پیاده‌سازی

طرح مطلوب دو دوربین است اما top فعلی یک ورودی خاکستری دارد.
Camera2 ROI programmer، کالیبراسیون مختصات دو دوربین و I2C باید یکپارچه شوند.
رجیسترهای camera_regs_pkg یک قرارداد مدل هستند، درایور قطعی سنسور نیستند.
MIPI مدل byte-serial رفتاری است؛ وجود آن معادل CSI-2/D-PHY فیزیکی نیست.
HLS موجود فقط pass-through یک pixel است؛ مسیر classifier فعلی RTL مستقیم است.
پین‌بندی برد، سنسور هدف، timing implementation و انتقال فایل واقعی تأیید نشده‌اند.
