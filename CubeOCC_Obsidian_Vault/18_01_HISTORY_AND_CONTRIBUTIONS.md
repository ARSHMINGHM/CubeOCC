---
project: CubeOCC
type: technical
last_reviewed: 2026-11-28
aliases:
  - "مشارکت‌های محسن و روش ردیابی فایل‌ها"
---

# مشارکت‌های محسن و روش ردیابی فایل‌ها

در ممیزی ۲۳ نوامبر، هویت Git محسن با حساب `MohsenSafari83` تطبیق داده شد. چهار سرشاخهٔ remote با اشیای محلی مقایسه شدند و برای هر کامیت، diff، تغییرنام‌ها و مسیرهای آن زمان استخراج شد. برای پیدا کردن کدی که بعداً محسن یا آرمین تغییر داده، مسیر تاریخی را با blame نسخهٔ بررسی‌شده دنبال کنید. [گزارش زمانی و فایل‌های اصلی](../project_knowledge/contributions/REPORT_FA.md)

| دامنه در تاریخ ممیزی | تعداد |
|---|---:|
| کامیت‌های منتسب به محسن در تاریخچهٔ main | ۲۶، شامل یک merge |
| کامیت‌های منتشرشده روی شاخهٔ دیگر و خارج از main | ۲ |
| کامیت‌های منتشرشدهٔ غیرmerge | ۲۷ |
| رکوردهای داخلی stash و کامیت فقط محلی | ۳ و ۱ |
| مسیرهای تاریخی یکتا در تغییرات مستقیم غیرmerge و غیرstash | ۲٬۵۹۰، شامل کد، داده، سند و خروجی ابزار |

کارهای ثبت‌شده از ۲۳ اوت تا ۱۳ اکتبر، مدل رفتاری دوربین و ROI سنسور، رابط‌های I2C و DVP/AXI، پیش‌نویس HLS، تولید الگوی RTL، گردآوری دیتاست، sampler آستانهٔ پویا، replay گیرنده، تحلیل ویژگی و SVM، تبدیل طبقه‌بند به RTL صحیح و کالیبراسیون سفید از START را پوشش می‌دهند. تاریخچه نام نویسندهٔ کامیت را ثبت می‌کند. برای تحلیل باگ‌های امروز، رفتار نسخهٔ متصل به top را در [[18_02_AUDIT_AND_SAVED_RESULTS|ممیزی پروژه]] ببینید.

### دفتر کامیت‌های بررسی‌شده

| تاریخ | کامیت | دامنه | عنوان اصلی |
|---|---|---|---|
| 2026-08-23 | [d4412db](https://github.com/ARSHMINGHM/CubeOCC/commit/d4412dbd4e171b124628e4ee324509cfdca769dc) | main | docs: update obsidian vault for DVP focus and OV5640 sim models |
| 2026-08-25 | [1d51a77](https://github.com/ARSHMINGHM/CubeOCC/commit/1d51a77c27e1f4a732a801551ca3a728663dd240) | main | feat(rtl): add standard I2C master and DVP-to-AXIS bridge |
| 2026-08-25 | [168a4a0](https://github.com/ARSHMINGHM/CubeOCC/commit/168a4a06668e7cad79bb31c9aca0a06c2ca5b374) | main | docs: add camera output bit-width benchmark as V2 optional experiment |
| 2026-08-25 | [a76b59d](https://github.com/ARSHMINGHM/CubeOCC/commit/a76b59d2ba49331f05ddc42d7e58f7bda168a924) | شاخهٔ دیگر GitHub | chore: add vivado project to branch for Armin's review |
| 2026-08-27 | [70d3df1](https://github.com/ARSHMINGHM/CubeOCC/commit/70d3df10a65f6a1fc2b7a578a465ef075894f3f5) | شاخهٔ دیگر GitHub | draft: HLS payload extraction and frame detection logic |
| 2026-08-27 | `1d6ce69` | stash محلی (merge) | WIP on hls-draft: 70d3df1 draft: HLS payload extraction and frame detection logic |
| 2026-08-27 | `cecf415` | stash محلی | untracked files on hls-draft: 70d3df1 draft: HLS payload extraction and frame detection logic |
| 2026-08-27 | `d212eb6` | stash محلی | index on hls-draft: 70d3df1 draft: HLS payload extraction and frame detection logic |
| 2026-08-27 | [76eb2e9](https://github.com/ARSHMINGHM/CubeOCC/commit/76eb2e9b6d86f674633ac20e3449308eba87dfb7) | main | feat(rtl): add CubeOCC transmitter (frame generator) |
| 2026-09-06 | [2484020](https://github.com/ARSHMINGHM/CubeOCC/commit/248402054eed70c64622272365fed8fa705300fc) | main (merge) | Merge branch 'main' of https://github.com/ARSHMINGHM/CubeOCC |
| 2026-09-08 | [12208fb](https://github.com/ARSHMINGHM/CubeOCC/commit/12208fbdf33162790687dc8ba1930a9ad1935f75) | main | chore(dataset): capture ML rows 055-062 and add extraction scripts |
| 2026-09-08 | [5a2d5ee](https://github.com/ARSHMINGHM/CubeOCC/commit/5a2d5eec4f319b440fe70bd15e6dbad8d298dd79) | main | chore(dataset): capture ML rows 055-062 and add extraction scripts |
| 2026-09-09 | [c22e2ae](https://github.com/ARSHMINGHM/CubeOCC/commit/c22e2ae5abda239a9c49038f75c042627777bbc7) | main | chore(dataset): capture ML rows 037 to 054 |
| 2026-09-10 | [063c693](https://github.com/ARSHMINGHM/CubeOCC/commit/063c6930534ef9119e2a98c8fca30763c19fafdc) | main | chore(dataset): capture ML rows 020 to 036 |
| 2026-09-11 | [db4e06c](https://github.com/ARSHMINGHM/CubeOCC/commit/db4e06c0fff36a366e2c25d8d2a1cac6bbb43ef1) | main | chore(dataset): complete 8x8 grayscale ML dataset (rows 001-062) |
| 2026-09-13 | [8323777](https://github.com/ARSHMINGHM/CubeOCC/commit/83237778ae55c15524afcc15ec777189f967bce5) | main | chore(dataset): capture RGB ML rows 058, 060-062 and add RGB extraction script |
| 2026-09-14 | [8e128e9](https://github.com/ARSHMINGHM/CubeOCC/commit/8e128e942c0d5e299997b76e11e48d327f2ec8c5) | main | chore(dataset): capture RGB ML rows up to 026 |
| 2026-09-15 | [38d6232](https://github.com/ARSHMINGHM/CubeOCC/commit/38d62329e833062e7e8dcc1e6102e354f5974e43) | main | chore(dataset): complete RGB ML dataset (rows 001-062) |
| 2026-09-19 | `216e5d3` | شاخهٔ محلی | Archive V1 pipeline: circular_sampler, link_decoder and top integration |
| 2026-09-19 | [72cc050](https://github.com/ARSHMINGHM/CubeOCC/commit/72cc0506d99b89537574ab15e09753f7a9cbcd1d) | main | Add dynamic threshold sampler learning from 4 corners |
| 2026-09-20 | [c91efc5](https://github.com/ARSHMINGHM/CubeOCC/commit/c91efc5063a0713933e27e05836e227bc736f850) | main | Implement dynamic threshold sampler with ROI-gated learning and visual review tooling |
| 2026-10-07 | [be62504](https://github.com/ARSHMINGHM/CubeOCC/commit/be62504283a579c76086027eb8de3bb10863163d) | main | dataset: compile grid_corner_frame_guard in cubeocc_top image sim |
| 2026-10-07 | [076f0f9](https://github.com/ARSHMINGHM/CubeOCC/commit/076f0f9d1aecf5ebf1657e9025c734ccf653af5e) | main | Add cell-level error baseline and guard logging testbench |
| 2026-10-09 | [242d8dd](https://github.com/ARSHMINGHM/CubeOCC/commit/242d8dd2811fd53be10237c7e6fb869439bdec9e) | main | Add SVM cross-validation scripts and fixed cell-error report |
| 2026-10-09 | [b845371](https://github.com/ARSHMINGHM/CubeOCC/commit/b845371a98c3af439c8fa90f03d3a337e5ecd479) | main | docs: add neighbor-feature ablation and paired bootstrap to V2 findings |
| 2026-10-09 | [43a35b9](https://github.com/ARSHMINGHM/CubeOCC/commit/43a35b9e66d62662ae1dee05054755315ffefdb6) | main | rtl: add linear_rule_sampler (frame white reference + neighbour sums, no divider) |
| 2026-10-09 | [f1b3ce1](https://github.com/ARSHMINGHM/CubeOCC/commit/f1b3ce19ef2fb7839a505f142980fd009e006a56) | main | top/tb/runner: use linear_rule_sampler, wire guard flags, log symbols_kind, natural frame sort |
| 2026-10-09 | [e3deac6](https://github.com/ARSHMINGHM/CubeOCC/commit/e3deac66dbfeb76837a1400e2ae13e1639505ed9) | main | dataset: add RTL-vs-integer-model checker and division-free rule exporter |
| 2026-10-09 | [7839f4f](https://github.com/ARSHMINGHM/CubeOCC/commit/7839f4f0f1374876a23afb6d1aac44be78bc28dc) | main | docs: record linear rule RTL result and frame-kind findings |
| 2026-10-10 | [20818a7](https://github.com/ARSHMINGHM/CubeOCC/commit/20818a7b053ff2f12576dec19a28bdafd48fb2ca) | main | rtl: per-cell START white map in linear_rule_sampler (all-cell error 0.63 percent) |
| 2026-10-12 | [78c0785](https://github.com/ARSHMINGHM/CubeOCC/commit/78c07856919fc0188107689ef3182db02e75a6ac) | main | rtl: flag DATA frames with >= 3 uncertain cells as tuser=5 |
| 2026-10-13 | [0a5a0af](https://github.com/ARSHMINGHM/CubeOCC/commit/0a5a0af6b7e4038d7c86e6b856df01d89da5328d) | main | v2: nonlinear SVM exploration, feature analysis, complete documentation |

### پیدا کردن همهٔ فایل‌های یک تغییر

| پرسش | مسیر شاهد در مخزن |
|---|---|
| کدام کامیت، چه زمانی و روی کدام شاخه ثبت شد؟ | [دفتر کامیت‌ها](../project_knowledge/contributions/commits.csv) |
| یک کامیت کدام پوشه‌ها و فایل‌ها را تغییر داد؟ | [فایل‌ها به تفکیک کامیت](../project_knowledge/contributions/FILES_BY_COMMIT.md) |
| نام فایل یا پوشهٔ دیتاست در آن زمان چه بود؟ | [نقشهٔ پوشه‌ها و فایل‌های دیتاست](../project_knowledge/contributions/DATASET_FOLDERS_AND_FILES.md) |
| کدام فایل کد و کدام سطر به نسخهٔ بررسی‌شده رسیده بود؟ | [فایل‌های کد](../project_knowledge/contributions/source_files.csv) · [blame نسخهٔ ممیزی](../project_knowledge/contributions/current_blame.csv) |
| چه ایرادهایی در مرور اولیهٔ کدهای منتسب گزارش شد؟ | [مرور کدهای محسن](../project_knowledge/reviews/MOHSEN_CODE_REVIEW.md) |

برای ادامهٔ بررسی، `project_knowledge/review_ledger.json` دامنهٔ مرور و هش نسخهٔ خوانده‌شده را نگه می‌دارد. `inventory.jsonl` و `catalog/` برای یافتن فایل‌اند. هر بار که منبع عوض شد، از `changes_since_last_scan.json` شروع کنید و کد و وابستگی‌های تغییرکرده را بخوانید. [راهنمای حافظهٔ پروژه](../project_knowledge/README.md)

