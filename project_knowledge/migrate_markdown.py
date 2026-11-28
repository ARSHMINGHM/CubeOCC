"""One-time migration of our human-readable notes; machine data is untouched."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
KNOW=ROOT/'project_knowledge'
FILES=[*(KNOW/n for n in ['00_START_HERE.txt','01_ARCHITECTURE.txt','02_FINDINGS.txt',
 '03_VALIDATION_AND_COMMANDS.txt','04_FILE_GUIDE.txt','05_REVIEW_LOG.txt']),
 *(KNOW/'contributions'/n for n in ['README.txt','REPORT_FA.txt','FILES_BY_COMMIT.txt',
 'DATASET_FOLDERS_AND_FILES.txt','VALIDATION.txt']),ROOT/'docs/PROJECT_REVIEW_2026-11-23.txt']
HEADINGS={
 'هدف این پوشه','ترتیب استفاده در مراجعه بعدی','معنی پوشش بررسی','استثناهای فهرست‌برداری','مرجع تصمیم','سابقه مشارکت محسن',
 'ماهیت پروژه','پروتکل تأییدشده','فرستنده','گیرنده فعلی','ROI','Warp و grid','Guard و classifier','UART','مرزهای پیاده‌سازی',
 'کار انجام‌شده در این بررسی','ابزار FPGA','مجموعه فرمان فرستنده (از ریشه مخزن)','ورودی شبیه‌سازی واقعی','اعتبارسنجی مدل و RTL',
 'تست‌بنچ‌های اصلی','مدیریت مدل در Vivado','وابستگی‌های قابل مشاهده از imports','تست نهایی موردنیاز',
 'rtl — ماژول‌های اصلی و قدیمی','sender','dataset — دریافت، هندسه و مرور','dataset — خطا، مدل، ویژگی و export',
 'camera_sim','tb','داده و خروجی‌ها','hls و vivado','مستندات Obsidian','درخواست کاربر','انجام‌شده','تغییرات کد',
 'یافته تازه درباره خروجی‌ها','مواردی که هنوز کامل انجام نشده‌اند','ادامه بررسی','فایل‌های قابل استفاده','بازتولید','حدود تفسیر',
 'آمار و دامنه','حوزه‌های نقش تو','فهرست زمانی کامل کارها و فایل‌های اصلی','کدهای تو که هنوز در main فعلی خط باقی‌مانده دارند',
 'کارهای تاریخی که نباید به وضعیت فعلی main تعمیم داد','فعالیت issueها در GitHub','stashهای محلی، خارج از آمار قابلیت‌های منتشرشده',
 'راهنمای ضمیمه‌ها','حدود قطعیت','قاعده ثبت یافته جدید',
 'Scope and evidence','Architecture','Findings, ordered by impact','Verification performed in this review','Recommended order',
}

def format_note(text):
 lines=text.splitlines();out=[]
 for i,line in enumerate(lines):
  if i and re.fullmatch(r'-{3,}',line):continue
  if not i:out+=['# '+line,''];continue
  if line in HEADINGS or (i+1<len(lines) and re.fullmatch(r'-{3,}',lines[i+1])):
   out+=['','## '+line,'']
  elif re.match(r'^20\d\d-.*\| [0-9a-f]{7} \|',line):out+=['','### '+line,'']
  elif line.startswith(('I2C —','دریافت پیوسته —','تایمینگ —','ارزیابی ML —','مرز پروتکل و نمایش','مسیر legacy AXI','وابستگی ابزار و مستندات')):
   out+=['','## '+line,'']
  elif re.match(r'^  [AMDRC][0-9]*: ',line):out.append('- `'+line.strip()+'`')
  else:out.append(line)
 return '\n'.join(out).strip()+'\n'

def main():
 replacements={p.name:p.with_suffix('.md').name for p in FILES}
 for source in FILES:
  if not source.exists():continue
  destination=source.with_suffix('.md')
  if destination.exists():raise RuntimeError(f'Refusing to replace existing document: {destination}')
  text=source.read_text(encoding='utf-8-sig')
  for old,new in replacements.items():text=text.replace(old,new)
  if source.name in {'FILES_BY_COMMIT.txt','DATASET_FOLDERS_AND_FILES.txt'}:
   # Long filename appendices remain exact and preserve tabs/path punctuation.
   text='# '+('تمام فایل‌ها به تفکیک کامیت' if source.name.startswith('FILES') else 'پوشه‌ها و فایل‌های دیتاست')+'\n\n```text\n'+text.strip()+'\n```\n'
  elif source.name=='VALIDATION.txt':text='# کنترل سازگاری گزارش مشارکت‌ها\n\n```text\n'+text.strip()+'\n```\n'
  else:text=format_note(text)
  destination.write_text(text,encoding='utf-8')
  source.unlink()
  print(source.relative_to(ROOT),'->',destination.relative_to(ROOT))
 # Update our own instructions and report generators; historical raw evidence stays intact.
 for p in [ROOT/'AGENTS.md',KNOW/'refresh_index.py',KNOW/'contributions/build_audit.py',KNOW/'contributions/write_report.py']:
  text=p.read_text(encoding='utf-8')
  for old,new in replacements.items():text=text.replace(old,new)
  p.write_text(text,encoding='utf-8')

if __name__=='__main__':main()
