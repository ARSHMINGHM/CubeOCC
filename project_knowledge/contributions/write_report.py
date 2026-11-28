"""Render the contribution audit into a Persian, evidence-linked text report."""
from pathlib import Path
import collections
import json
import sys

OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT.parent))
from migrate_markdown import format_note
DETAILS={
'd4412db': 'ساخت مدل رفتاری دوربین DVP و MIPI-style، بسته رجیسترها و دو تست‌بنچ دوربین؛ مدل‌سازی ROI سمت سنسور، زمان‌بندی پیکسل و مقایسه پنجره‌های Full/Half/Narrow. مستندات قرارداد دوربین و تصمیم‌های پروژه نیز به‌روز شدند. این مدل رفتاری است، نه پیاده‌سازی PHY واقعی MIPI.',
'1d51a77': 'افزودن I2C master با SDA دوطرفه و رجیسترهای ۱۶بیتی، پل DVP به AXI4-Stream، تست یکپارچه AXI و I2C؛ انتقال دو تست‌بنچ دوربین از camera_sim به tb بدون تغییر محتوا. این کامیت پیدایش این دو ماژول اصلی در تاریخچه است؛ تغییرات بعدی هم‌تیمی جداست.',
'168a4a0': 'ثبت آزمایش اختیاری پهنای داده RAW8/RGB565 در پرسش‌های V2؛ متن این آزمایش ایده را به آرمین نسبت می‌دهد. سهم قابل انتساب تو ثبت و مستندسازی آن است، نه ادعای ابداع ایده.',
'a76b59d': 'آماده‌سازی و ثبت پروژه CubeOCC_Sim برای بررسی آرمین و توضیح جریان streaming. بیشتر مسیرها پروژه، کپی source، cache، log و خروجی شبیه‌سازی‌اند؛ نباید همه آن‌ها کد مستقل تازه حساب شوند. روی شاخه vivado_review موجود است و به main فعلی نرسیده.',
'70d3df1': 'پیش‌نویس HLS برای نگهداری grid، threshold، تشخیص marker/CLK و استخراج بیت‌های payload؛ تغییر تست C++ برای چهار فریم START/DATA0/DATA1/STOP و تغییر top به HLS free-running بدون AXI-Lite. روی hls-draft است؛ نسخه HLS فعلی main همچنان pass-through است. وجود کد آزمایشی و پیام C-SIM PASS، به‌تنهایی تأیید بازیابی payload نیست.',
'76eb2e9': 'نوشتن مولد الگوی RTL فرستنده cubeocc_tx و تست‌بنچ آن؛ تولید START/DATA0/DATA1/STOP و toggle خانه CLK در raster آزمایشی ۱۲۸×۷۲۰. این مولد الگوی تست است و با GUI عمومی فرستنده فایل تفاوت دارد.',
'2484020': 'ادغام main آرمین با شاخه کاری خودت. این فعالیت یکپارچه‌سازی است؛ فایل‌هایی که از طرف دیگر merge وارد شده‌اند به‌عنوان کدنویسی مستقیم تو حساب نشده‌اند.',
'12208fb': 'ثبت مرحله اول تصاویر دیتاست ردیف‌های ۰۵۵ تا ۰۶۲، افزودن اسکریپت استخراج frame از ویدئو و تغییر تنظیمات workspace/graph Obsidian. مسیر اولیه اسکریپت dataset/extract_frames.py بود.',
'5a2d5ee': 'اصلاح نام دو پوشه MLCAP_060_Locked_Bright.mp4 و MLCAP_061_Locked_Angle15.mp4 با حذف پسوند .mp4 از نام پوشه؛ ۲۶ تصویر با محتوای یکسان جابه‌جا شده‌اند و تصویر تازه اضافه نشده است. عنوان تکراری کامیت این جزئیات را نشان نمی‌دهد؛ نتیجه از diff واقعی استخراج شده.',
'c22e2ae': 'ثبت تصاویر شرایط دیتاست ۰۳۷ تا ۰۵۴ در captures. ریز نام تمام تصویرها و پوشه‌ها در file_changes.csv و FILES_BY_COMMIT.md ثبت است.',
'063c693': 'ثبت تصاویر شرایط دیتاست ۰۲۰ تا ۰۳۶ در captures؛ این سهم داده‌برداری/آماده‌سازی داده است، نه افزایش خط کد.',
'db4e06c': 'تکمیل ثبت دیتاست خاکستری ۸×۸ طبق عنوان کامیت تا ردیف‌های ۰۰۱ تا ۰۶۲. تعداد پوشه‌ها و فایل‌های واقعی را از ضمیمه بخوان؛ عنوان کامیت به‌تنهایی صحت همه نمونه‌ها را ثابت نمی‌کند.',
'8323777': 'تفکیک داده خاکستری به captures_grayscale، تغییر نام extract_frames.py به extract_frames_grayscale.py، افزودن extract_frames_rgb.py و شروع ثبت تصاویر RGB شرایط ۰۵۸، ۰۶۰ تا ۰۶۲. جابه‌جایی تصویرها ساخت مجدد همه آن‌ها محسوب نمی‌شود.',
'8e128e9': 'گسترش captureهای RGB طبق عنوان تا ردیف ۰۲۶ و اصلاح اسکریپت استخراج RGB؛ فایل‌ها و تعداد واقعی assetها در ضمیمه آمده‌اند.',
'38d6232': 'مرحله تکمیل ثبت RGB با عنوان ردیف‌های ۰۰۱ تا ۰۶۲. تعداد تصویرهای فعلی RGB را جدا از تعداد شرایط و از ادعای عنوان گزارش می‌کنیم.',
'216e5d3': 'آرشیو V1 روی شاخه محلی v1_dynamic_threshold: sampler دایره‌ای با threshold ثابت، link_decoder با FSM START/DATA/END و استخراج ۵۹ بیت و حذف capture تکراری با CLK؛ تست‌بنچ decoder و اتصال top؛ نسخه HLS نیز به جمع/شمارنده خانه‌ها تغییر کرده. از هیچ‌یک از شاخه‌های فعلی remote قابل دسترسی نیست؛ به‌عنوان کار محلی ثبت شده، نه کار منتشرشده فعلی GitHub.',
'72cc050': 'ساخت dynamic_threshold_sampler بر مبنای نمونه‌برداری دایره‌ای و یادگیری سطح سفید از چهار گوشه؛ اتصال مستقیم ROI/warp/grid به sampler در cubeocc_top و تغییر تست top. منطق ROI/warp/grid موجود را استفاده کردی؛ ایجاد آن‌ها در این کامیت کار تو نبوده.',
'c91efc5': 'گیت‌کردن یادگیری/جمع‌آوری با roi_valid، افزودن runner تصویر تا خروجی symbols، UI مرور و grade و launcher محلی آن، افزودن cubeocc_top_image_tb و اصلاح تست top. این بخش زیرساخت بررسی بصری نتیجه classifier را ایجاد کرده است.',
'be62504': 'رفع فهرست کامپایل runner شبیه‌سازی تصویر با افزودن grid_corner_frame_guard.sv. ساخت خود guard به آرمین تعلق دارد؛ سهم این کامیت اصلاح یکپارچه‌سازی و compile dependency است.',
'076f0f9': 'ساخت گزارش خطای سلولی cell_error_report، ثبت baseline classifier و افزودن logging خروجی guard و state/threshold در تست‌بنچ تصویر برای پیدا کردن علت خطاها.',
'242d8dd': 'افزودن svm_cv_report برای ارزیابی SVM، train_v2_svm و دو ابزار مشاهده preprocessing، اصلاح گزارش خطا و alignment؛ تغییر چند تصویر/label مرور نیز ثبت شده. روش truth مبتنی بر رأی و alignment وابسته به golden محدودیت دارد و مستقل نهایی نیست.',
'b845371': 'مستندسازی ablation ویژگی همسایه و تحلیل paired bootstrap برای توجیه انتخاب ویژگی‌ها و مقایسه مدل؛ این یک کار تحلیل/ثبت نتیجه است.',
'43a35b9': 'نوشتن linear_rule_sampler: classifier خطی تقسیم‌حذف‌شده بر پایه جمع شدت خانه، جمع همسایه‌ها و مرجع سفید؛ FSM برای ارزیابی ترتیبی ۶۴ خانه و نوع فریم مبتنی بر guard.',
'f1b3ce1': 'جایگزینی sampler در top با linear_rule_sampler، اتصال پالس‌های guard، افزودن symbols_kind به خروجی و log تست، تغییر runner برای source جدید و مرتب‌سازی طبیعی فایل‌های frame.',
'e3deac6': 'ساخت exporter قاعده خطی، fold کردن scaler و normalization داخل ضرایب، مقایسه float/int با عرض بیت‌های مختلف، خروجی rule.json؛ ساخت checker برای تطبیق کلمات RTL با مدل محاسبات صحیح.',
'7839f4f': 'ثبت نتیجه RTL قاعده خطی و یافته‌های نوع فریم در گزارش V2؛ اعداد این کامیت تاریخی و مربوط به golden همان تاریخ‌اند.',
'20818a7': 'تبدیل مرجع سفید تخت چهارگوشه به map سفید جداگانه ۶۴ خانه از START؛ افزودن start_sum/start_valid به RTL و پشتیبانی --white-ref start در exporter/checker، ثبت ضرایب جدید و نتیجه مقایسه مرجع سفید.',
'78c0785': 'افزودن تشخیص frame مبهم از تعداد خانه‌های نزدیک مرز تصمیم؛ شمارش uncertain cell و خروجی kind=5 برای حداقل سه خانه؛ ابزار sweep ambiguity_report و تطبیق checker با flag جدید. کلمه بیت‌ها عوض نمی‌شود، برچسب کیفیت فریم اضافه می‌شود.',
'0a5a0af': 'گسترش ارزیابی nonlinear شامل poly2/RBF و Gaussian و اجرای موازی، تحلیل correlation/PCA ویژگی‌ها، ارزیابی precision/recall/FPR پرچم ambiguity، بازآموزی و ثبت ضرایب، اصلاح تست‌بنچ، مستندسازی گسترده V2، ثبت خروجی‌های آزمایش، پاک‌سازی تولیدشدنی‌ها و گسترش gitignore. این تحقیق و تصمیم‌گیری با پیاده‌سازی مدل‌های directional/PCA30 و UART بعدی آرمین یکی نیست.',
'cecf415': 'رکورد داخلی stash برای فایل‌های untracked فرستنده و تست آن؛ همان کار بعداً در کامیت واقعی 76eb2e9 ثبت شده و نباید دوبار شمرده شود.',
'd212eb6': 'رکورد داخلی index در stash؛ کامیت انتشار قابلیت مستقل نیست.',
'1d6ce69': 'رکورد WIP در refs/stash با سه parent؛ snapshot موقت محلی است، نه merge کاری منتشرشده.',
}

def main():
 commits=json.loads((OUT/'commits.json').read_text(encoding='utf-8'))
 files=json.loads((OUT/'files.json').read_text(encoding='utf-8'))
 summary=json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
 blame=json.loads((OUT/'current_blame.json').read_text(encoding='utf-8'))
 activity=json.loads((OUT/'github_activity_summary.json').read_text(encoding='utf-8'))
 scopes={'published_main':'در تاریخچه main روی GitHub','published_other_branch':'روی شاخه دیگر GitHub، خارج از main','local_only_branch':'فقط در شاخه محلی قابل مشاهده','local_stash':'رکورد داخلی stash محلی'}
 lines=['گزارش مستند مشارکت‌های محسن در CubeOCC','تاریخ بررسی: ۲۰۲۶-۱۱-۲۳','',
 'حساب GitHub: MohsenSafari83؛ هویت Git: Mohsen <mohsenn.safari83@gmail.com>.',
 'این تطبیق علاوه بر تنظیمات محلی با پاسخ عمومی API یک کامیت تأیید شد.',
 'چهار سرشاخه فعلی remote با git ls-remote خوانده و با objectهای محلی تطبیق داده شدند.',
 'گزارش بر اساس author کامیت، diff واقعی، تاریخچه تغییر نام و blame نسخه committed HEAD است.',
 'Git ثبت می‌کند چه کسی تغییر را commit کرده؛ اثبات نمی‌کند همه ایده‌ها یا تمام متن کد را تنها همان فرد نوشته است.',
 'Pushکننده با author لزوماً یکی نیست و سابقه push کامل از Git قابل استخراج نیست.',
 '', 'آمار و دامنه']
 for k,v in summary['by_scope'].items():lines.append(f'- {scopes[k]}: {v}')
 lines += [f'- مجموع کامیت‌های غیرmerge منتشرشده تو: {summary["published_nonmerge_commits"]}',
           f'- مسیرهای تاریخی یکتا در تغییرات مستقیم غیرstash/غیرmerge: {len(files)}',
           '- این تعداد مسیر شامل داده، کد، مستند و خروجی ابزار است؛ تعداد فایل کدنویسی‌شده نیست.',
           '- یک merge روی main جدا ثبت شده و محتوای واردشده از آرمین کدنویسی مستقیم تو حساب نشده.',
           '- تاریخ کارهای commitشده تو از ۲۰۲۶-۰۸-۲۳ تا ۲۰۲۶-۱۰-۱۳ است؛ فعالیت issue تا ۲۰۲۶-۱۰-۲۲ هم دیده شد.',
           '- تاریخ‌ها در فهرست کامیت از Git با offset +03:30 نگه داشته شده‌اند.',
           '', 'حوزه‌های نقش تو',
           '۱. مدل‌سازی رفتاری دوربین، ROI سمت سنسور و تست جریان پیکسل.',
           '۲. زیرساخت RTL رابط I2C و DVP/AXI و تست‌های اتصال.',
           '۳. پیش‌نویس HLS و مولد الگوی فرستنده RTL.',
           '۴. ثبت دیتاست خاکستری/RGB و استخراج فریم از ویدئو و برچسب‌گذاری شرایط.',
           '۵. sampler آستانه پویا و ابزار replay/مرور بصری خروجی گیرنده.',
           '۶. baseline خطا، تحلیل ویژگی، cross-validation، SVM و مقایسه preprocessing.',
           '۷. تبدیل classifier خطی به منطق integer در RTL و تطبیق bit-exact.',
           '۸. کالیبراسیون سفید هر خانه از START و تشخیص فریم مبهم.',
           '۹. مستندسازی نتایج، تصمیم‌ها، روش بازتولید و نگهداری مخزن.',
           '', 'فهرست زمانی کامل کارها و فایل‌های اصلی']
 for c in commits:
  if c['scope']=='local_stash':continue
  lines += ['',f'{c["author_date"]} | {c["short"]} | {scopes[c["scope"]]}',c['title'],DETAILS.get(c['short'],'کامیت تازه: توضیح معنایی هنوز نوشته نشده؛ فایل‌ها و diff را بررسی کن.')]
  if c['github_url']:lines.append('شاهد: '+c['github_url'])
  lines.append('شاخه‌های remote حاوی کامیت: '+(', '.join(c['branches']) or 'هیچ‌کدام از چهار شاخه فعلی'))
  if c['is_merge']:
   lines.append('محتوای merge برای انتساب کدنویسی مستقیم استفاده نشده است.');continue
  main=[e for e in c['files'] if e['category'] in {'authored_source_or_test','documentation','build_or_maintenance'}]
  for e in main:lines.append(f'  {e["status"]}: '+(e['old_path']+' -> ' if e['old_path'] else '')+e['path'])
  other=[e for e in c['files'] if e not in main]
  if other:
   counts=collections.Counter(e['category'] for e in other)
   lines.append('  سایر مسیرها، با ریزنام در ضمیمه: '+', '.join(f'{k}={v}' for k,v in counts.items()))
 lines += ['', 'کدهای تو که هنوز در main فعلی خط باقی‌مانده دارند',
           'این شمارش خط فیزیکی با comment/blank است؛ درصد مالکیت، کیفیت یا زمان کار نیست.']
 for r in blame:
  if r['category']=='authored_source_or_test' and r['mohsen_lines']:
   lines.append(f'{r["path"]}: {r["mohsen_lines"]} از {r["total_lines"]} خط؛ کامیت‌های مؤثر: '+', '.join(r['mohsen_commit_lines']))
 lines += ['', 'کارهای تاریخی که نباید به وضعیت فعلی main تعمیم داد',
           '- کد HLS استخراج payload روی hls-draft؛ نسخه فعلی main pass-through است.',
           '- circular_sampler_8x8.sv و link_decoder.sv و تست decoder در آرشیو محلی 216e5d3؛ در main فعلی نیستند.',
           '- پروژه CubeOCC_Sim روی vivado_review شامل sourceهای کپی‌شده و خروجی ابزار است.',
           '- START map و ambiguity خطی به تو قابل انتساب‌اند؛ ضرایب فعلی بعداً توسط آرمین بازآموزی شده‌اند.',
           '- roi_start_detector، projective warp، grid و guard عمدتاً از کامیت‌های آرمین وارد مسیر تو شده‌اند.',
           '- فرستنده GUI/ECC عمومی، frame mapper/player و مدل directional/PCA30/UART در تاریخچه با author آرمین ثبت شده‌اند؛ به تو نسبت داده نشده‌اند.',
           '', 'فعالیت issueها در GitHub',
           f'همه {activity["all_issues_read"]} issue و {activity["issue_comments_read"]} comment موجود خوانده شدند. Pull request ثبت‌شده‌ای دیده نشد.',
           f'تو {activity["issues_created_by_mohsen"]} issue ایجاد کرده‌ای، به {activity["issues_assigned_to_mohsen"]} issue اختصاص داشته‌ای و {activity["issues_closed_by_mohsen"]} issue را بسته‌ای.',
           'بسته‌شدن issue به‌تنهایی اثبات انجام تمام آن توسط تو نیست؛ issue مشترک مشترک گزارش شده است.']
 for r in activity['related_issues']:
  lines += [f'#{r["number"]} | {r["state"]} | {r["title"]}',
            '  سازنده: '+r['created_by']+'؛ مسئول‌ها: '+(', '.join(r['assignees']) or 'بدون مسئول')+'؛ بسته‌شده توسط: '+str(r['closed_by']),
            '  '+r['url']]
 lines += ['', 'stashهای محلی، خارج از آمار قابلیت‌های منتشرشده']
 for c in commits:
  if c['scope']=='local_stash':lines.append(c['short']+': '+DETAILS[c['short']])
 lines += ['', 'راهنمای ضمیمه‌ها',
           'FILES_BY_COMMIT.md: نام کامل تک‌تک فایل‌های هر کامیت، حتی فایل‌های باینری و تولیدی.',
           'all_files.csv: همه مسیرهای تاریخی یکتا، مسیر فعلی پس از rename، کامیت‌ها و اضافه/حذف خطوط.',
           'source_files.csv: فقط مسیرهای کد/تست، جدا از تصویرها و خروجی‌های تولیدی.',
           'DATASET_FOLDERS_AND_FILES.md: نام پوشه و تک‌تک فایل‌های capture در HEAD ثبت‌شده.',
           'file_changes.csv: هر رویداد A/M/D/R/C همراه کامیت، مسیر قبلی/جدید و دسته فایل.',
           'commits.csv و commits.json: کل ۳۲ object با نویسنده تو، شاخه، تاریخ، parent و متن پیام.',
           'current_blame.csv: سهم خطوط باقی‌مانده در کد/مستند فعلی، جدا از کارهای حذف‌شده یا آرشیوی.',
           'patches/: diff هر کامیت؛ بدنه فایل‌های تولیدی سه پوشه ابزار کنار گذاشته شده ولی نام و وضعیت همه در inventory است.',
           'github_activity_summary.json و github_*page1.json: شواهد زنده issue/PR/comment؛ صفحه اول با page-size=100 همه ۸۴ issue و ۱۲ comment را پوشش داده است.',
           '', 'حدود قطعیت',
           'کدها و داده‌های بدون commit، کامیت‌های حذف‌شده و شاخه‌های حذف‌شده remote خارج از تاریخچه قابل مشاهده‌اند.',
           'برای اثبات اجرای موفق تست، این بررسی به شواهد تاریخی/کد استناد می‌کند؛ شبیه‌سازی FPGA دوباره اجرا نشده.',
           'اعداد دقت هر مرحله متعلق به golden و روش همان تاریخ‌اند؛ آمار آموزش، CV و داده مستقل با هم یکی نیستند.',
           'کارهای این جلسه دستیار (گزارش و project_knowledge) در سابقه مشارکت تو حساب نشده‌اند.',
           'گزارش همه فعالیت قابل مشاهده را پوشش می‌دهد؛ درباره همکاری حضوری یا ایده‌های ثبت‌نشده حکم نمی‌دهد.']
 (OUT/'REPORT_FA.md').write_text(format_note('\n'.join(lines)),encoding='utf-8')
 full=[]
 for c in commits:
  full += ['',c['short']+' | '+c['author_date']+' | '+c['scope'],c['title']]
  if c['is_merge']:full.append('MERGE: diff against first parent, NOT direct authorship.')
  for e in c['files']:
   full.append(f'{e["status"]}\t'+(e['old_path']+' -> ' if e['old_path'] else '')+e['path']+f'\t[{e["category"]}]')
 (OUT/'FILES_BY_COMMIT.md').write_text('# تمام فایل‌ها به تفکیک کامیت\n\n```text\n'+'\n'.join(full)+'\n```\n',encoding='utf-8')
 import subprocess
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','HEAD'],cwd=OUT.parents[1],text=True).splitlines()
 groups=collections.defaultdict(list)
 for path in paths:
  if path.startswith(('captures_grayscale/','captures_rgb/')):groups[path.rsplit('/',1)[0]].append(path)
 dataset=[]
 for folder,ps in sorted(groups.items()):
  dataset += [folder+' ('+str(len(ps))+' files)']+['  '+p.rsplit('/',1)[-1] for p in ps]
 (OUT/'DATASET_FOLDERS_AND_FILES.md').write_text('# پوشه‌ها و فایل‌های دیتاست\n\n```text\n'+'\n'.join(dataset)+'\n```\n',encoding='utf-8')
 print('Wrote Persian report and exhaustive per-commit file appendix.')

if __name__=='__main__':main()
