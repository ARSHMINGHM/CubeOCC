# گزارش مشارکت‌های محسن — ورودی مطالعه: REPORT_FA.md



## فایل‌های قابل استفاده

REPORT_FA.md: توضیح فارسی تمام مراحل، ۲۹ کامیت غیرstash و سه رکورد stash.
source_files.csv: ۴۰ مسیر تاریخی کد/تست؛ بعضی rename هستند و بعضی فقط روی شاخه دیگرند.
all_files.csv: ۲۵۹۰ مسیر تاریخی در تغییرات مستقیم؛ شامل کد، داده و خروجی ابزار.
FILES_BY_COMMIT.md: تمام نام فایل‌ها و وضعیت تغییر آن‌ها، بدون خلاصه‌کردن اسم‌ها.
DATASET_FOLDERS_AND_FILES.md: نام کامل پوشه‌ها و تصویرهای دیتاست در HEAD فعلی.
commits.csv/json: هویت، زمان، SHA، parent، پیام کامل و شاخه‌های هر کامیت تو.
file_changes.csv/json: تمام رخدادهای فایل با A/M/D/R/C؛ mergeها برچسب جدا دارند.
current_blame.csv/json: attribution خطوط باقی‌مانده در main، نه سنجش مالکیت یا تلاش.
patches: diff بدنه تغییرات authored؛ سه پوشه بزرگ تولیدی ابزار exclude شده‌اند.
summary.json: روش محاسبه، چهار head تأییدشده remote و آمار خروجی.
github_identity.json: تطبیق هویت با GitHub API.
github_activity_summary.json: خلاصه issueها و روابط انتساب/بستن.
github_issues_page1.json: همه ۸۴ issue (صفحه ۱ با per_page=100).
github_comments_page1.json: همه ۱۲ کامنت عمومی، که نویسنده همگی آرمین است.
github_pulls_page1.json: آرایه خالی؛ PR موجود دیده نشد.
VALIDATION.md: کنترل‌های انجام‌شده روی سازگاری گزارش.


## بازتولید

از ریشه: python project_knowledge/contributions/build_audit.py
سپس: python project_knowledge/contributions/write_report.py
داده GitHub API و REMOTE_HEADS snapshot هستند؛ این دو اسکریپت به‌تنهایی
به GitHub وصل نمی‌شوند. برای گزارش آینده ابتدا remote/API را تازه کن.
این اسکریپت‌ها checkout، reset، commit، push یا تغییر source انجام نمی‌دهند.


## حدود تفسیر

Author ثبت تغییر را مشخص می‌کند؛ نویسندگی انفرادی ایده و کد از آن اثبات نمی‌شود.
یک کار می‌تواند با کمک ابزار یا همکاری انجام شده و با نام یکی commit شده باشد.
مسیرهای renamed را تصویر/کد تازه دوباره حساب نکن؛ generated output کد دست‌نویس نیست.
Merge محسن به معنی نوشتن تمام محتوای آرمین که وارد merge شده نیست.
فایل‌های گزارش این جلسه سهم توسعه تاریخی محسن محسوب نشده‌اند.
