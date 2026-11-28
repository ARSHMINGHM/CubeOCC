"""Read workspace files and refresh an honest, content-hashed knowledge index.

Run: python project_knowledge/refresh_index.py
Does not execute project code, alter sources, or claim semantic/visual review.
"""
from __future__ import annotations
import ast
import collections
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'project_knowledge'
SKIP = {'.git', '__pycache__', 'project_knowledge'}
TEXT_EXT = {'.py','.sv','.svh','.v','.vhd','.vhdl','.cpp','.c','.h','.hpp',
            '.tcl','.xdc','.md','.txt','.json','.jsonl','.csv','.tsv','.xml',
            '.html','.css','.js','.bat','.ps1','.sh','.do','.ini','.cfg','.prj',
            '.rpt','.log','.jou','.mdd','.mld','.xpr','.xci','.coe','.mem','.bits',
            '.f','.opt','.dep','.d','.make','.mk','.sln','.vcxproj','.filters',
            '.gitignore','.gitkeep','.lst','.str','.settings','.adb','.rst',
            '.hex','.bak','.info','.rlx','.wcfg','.yml','.yaml'}

def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')

def profile_text(path, text):
    ext = path.suffix.lower()
    lines = text.splitlines()
    info = {'lines': len(lines), 'inspection': 'full text decoded; structural extraction only'}
    if ext == '.py':
        try:
            tree = ast.parse(text)
            info['syntax'] = 'valid'
            info['purpose'] = ast.get_docstring(tree)
            info['imports'] = sorted({n.module or '' for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)} |
                                     {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names})
            info['definitions'] = [{'name': n.name, 'line': n.lineno, 'end_line': n.end_lineno,
                                    'doc': ast.get_docstring(n)} for n in ast.walk(tree)
                                   if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
            info['cli_arguments'] = re.findall(r'add_argument\([\s\n]*[\'"]([^\'"]+)', text)
        except (SyntaxError, ValueError) as error:
            info['parse_error'] = str(error)
    elif ext in {'.sv','.svh','.v','.vhd','.vhdl','.cpp','.c','.h','.tcl','.xdc','.bat','.ps1','.sh'}:
        info['declarations'] = [{'line': i, 'text': line.strip()[:250]} for i,line in enumerate(lines,1)
                                if re.search(r'^\s*(module|entity|architecture|function|task|proc|#include|`include)\b', line)]
        info['checks_and_failures'] = [{'line':i,'text':line.strip()[:250]} for i,line in enumerate(lines,1)
                                       if re.search(r'\$(fatal|error)|assert\s*\(|PASS|FAIL|RESULT', line)][:100]
        info['absolute_path_literals'] = sorted(set(re.findall(r'[A-Za-z]:[/\\][^\s\"\'<>]+', text)))[:30]
    elif ext == '.md':
        info['headings'] = [line for line in lines if line.startswith('#')]
        info['open_tasks'] = [line.strip() for line in lines if re.match(r'\s*- \[ \]',line)]
        info['links'] = sorted(set(re.findall(r'\[\[([^\]]+)\]\]',text)))
    elif ext == '.json':
        try:
            obj = json.loads(text)
            info['json_type'] = type(obj).__name__
            info['top_keys'] = list(obj)[:100] if isinstance(obj,dict) else None
            info['entries'] = len(obj) if isinstance(obj,(dict,list)) else None
            # Full compact summaries are retained; large tables get schema information.
            if len(text) <= 20000:
                info['content'] = obj
        except Exception as error:
            info['parse_error'] = str(error)
    elif ext == '.jsonl':
        records=0; kinds=collections.Counter(); keys=collections.Counter()
        try:
            for line in lines:
                if not line.strip(): continue
                obj=json.loads(line);records+=1
                if isinstance(obj,dict):
                    keys.update(obj.keys()); kinds[str(obj.get('type','unspecified'))]+=1
            info.update(records=records, key_counts=dict(keys), frame_kinds=dict(kinds))
        except Exception as error:
            info['parse_error']=str(error)
    elif ext in {'.csv','.tsv'}:
        try:
            reader=csv.reader(io.StringIO(text),delimiter='\t' if ext=='.tsv' else ',')
            info['header']=next(reader,[]);info['data_rows']=sum(1 for _ in reader)
        except Exception as error: info['parse_error']=str(error)
    elif ext in {'.xml','.xpr','.xci'}:
        try:
            doc=ET.fromstring(text);info['xml_root']=doc.tag
        except Exception as error: info['parse_error']=str(error)
    else:
        info['first_nonempty_lines']=[line[:240] for line in lines if line.strip()][:8]
    return info

def main():
    OUT.mkdir(exist_ok=True)
    (OUT/'catalog').mkdir(exist_ok=True)
    (OUT/'text_archive').mkdir(exist_ok=True)
    previous={}
    old_details={}
    if (OUT/'inventory.jsonl').exists():
        previous={r['path']:r for r in map(json.loads,(OUT/'inventory.jsonl').read_text(encoding='utf-8').splitlines())}
        for catalog_path in (OUT/'catalog').glob('*.json'):
            for detail in json.loads(catalog_path.read_text(encoding='utf-8')):
                old_details[detail['path']]=detail
    tracked=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode('utf-8').split('\0'))
    review={}
    if (OUT/'review_ledger.json').exists():
        review=json.loads((OUT/'review_ledger.json').read_text(encoding='utf-8'))
    try:
        from PIL import Image
    except ImportError:
        Image=None
    records=[]; catalogs=collections.defaultdict(list); errors=[]
    for dp,dirs,files in os.walk(ROOT,followlinks=False):
        dirs[:]=sorted(d for d in dirs if d not in SKIP)
        for name in sorted(files):
            path=Path(dp)/name; rel=path.relative_to(ROOT).as_posix()
            item={'path':rel, 'tracked':rel in tracked}
            try:
                if path.is_symlink():
                    item.update(status='symlink_not_followed',target=os.readlink(path));records.append(item);continue
                raw=path.read_bytes()
                item.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),status='bytes_read')
                if (rel in previous and rel in old_details
                    and previous[rel].get('sha256')==item['sha256']
                    and not (previous[rel].get('kind')=='binary' and path.suffix.lower() in TEXT_EXT)
                    and previous[rel].get('kind') in {'text','image','binary'}):
                    item={**previous[rel],**item,'status':previous[rel]['status']}
                    details=dict(old_details[rel]);details.pop('path',None)
                    if rel in review:
                        entry=review[rel]
                        item['semantic_review']=entry['status'] if entry.get('sha256')==item['sha256'] else 'stale_review_source_changed'
                    else: item['semantic_review']='not_recorded'
                    group=rel.split('/')[0] if '/' in rel else '_root'
                    catalogs[group].append({'path':rel,**details});records.append(item);continue
                ext=path.suffix.lower();text=None
                if ext in TEXT_EXT or (b'\0' not in raw[:8192] and (not ext or ext in {'.out','.dat'})):
                    for encoding in ('utf-8-sig','utf-16','cp1252'):
                        try:
                            text=raw.decode(encoding);item['encoding']=encoding;break
                        except UnicodeError: pass
                if text is not None:
                    item['kind']='text';item['status']='text_indexed'
                    details=profile_text(path,text)
                    # A searchable exact copy of every decoded textual file.
                    archive=OUT/'text_archive'/Path(rel+'.txt');archive.parent.mkdir(parents=True,exist_ok=True)
                    archive.write_text(text,encoding='utf-8')
                    item['archive']='text_archive/'+rel+'.txt'
                elif ext in {'.png','.jpg','.jpeg','.bmp','.gif','.webp'}:
                    item['kind']='image';details={'inspection':'decoded and integrity checked; not visually reviewed'}
                    if Image:
                        try:
                            with Image.open(io.BytesIO(raw)) as im:
                                details.update(format=im.format,width=im.width,height=im.height,mode=im.mode)
                                im.load()
                                details['pixel_sha256']=hashlib.sha256(im.tobytes()).hexdigest()
                            item['status']='image_decoded'
                        except Exception as error: details['image_error']=str(error)
                    else: details['limitation']='Pillow unavailable'
                else:
                    item['kind']='binary';details={'inspection':'full bytes hashed; binary semantics not inspected','magic_hex':raw[:16].hex()}
                if rel in review:
                    entry=review[rel]
                    item['semantic_review']=entry['status'] if entry.get('sha256')==item['sha256'] else 'stale_review_source_changed'
                else: item['semantic_review']='not_recorded'
                group=rel.split('/')[0] if '/' in rel else '_root'
                catalogs[group].append({'path':rel,**details})
            except Exception as error:
                item.update(status='read_error',error=str(error));errors.append({'path':rel,'error':str(error)})
            records.append(item)
    records.sort(key=lambda r:r['path'])
    with (OUT/'inventory.jsonl').open('w',encoding='utf-8') as handle:
        for item in records: handle.write(json.dumps(item,ensure_ascii=False)+'\n')
    with (OUT/'inventory.csv').open('w',encoding='utf-8-sig',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=['path','bytes','sha256','tracked','kind','status','semantic_review'],extrasaction='ignore')
        writer.writeheader();writer.writerows(records)
    for group,items in catalogs.items(): dump(OUT/'catalog'/f'{group}.json',items)
    byhash=collections.defaultdict(list)
    for r in records:
        if r.get('bytes',0):byhash[r.get('sha256')].append(r['path'])
    dump(OUT/'duplicates.json',[v for v in byhash.values() if len(v)>1])
    current={r['path']:r for r in records}
    changes={'added':[p for p in current if p not in previous],
             'changed':[p for p in current if p in previous and current[p].get('sha256')!=previous[p].get('sha256')],
             'deleted':[p for p in previous if p not in current]}
    dump(OUT/'changes_since_last_scan.json',changes)
    summary={'scan_completed_utc':datetime.now(timezone.utc).isoformat(),
             'git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
             'indexer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             'files':len(records),'bytes':sum(r.get('bytes',0) for r in records),
             'by_kind':dict(collections.Counter(r.get('kind','unknown') for r in records)),
             'by_status':dict(collections.Counter(r['status'] for r in records)),
             'semantic_review':dict(collections.Counter(r['semantic_review'] for r in records if 'semantic_review'in r)),
             'errors':errors,
             'format_issues':[{'path':d['path'],'error':d.get('parse_error',d.get('image_error'))}
                              for ds in catalogs.values() for d in ds if 'parse_error' in d or 'image_error' in d],
             'excluded_directory_names':sorted(SKIP),
             'note':'Inventory/extraction is not line-by-line semantic or visual review. Git internals and knowledge output are excluded.'}
    dump(OUT/'coverage.json',summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
