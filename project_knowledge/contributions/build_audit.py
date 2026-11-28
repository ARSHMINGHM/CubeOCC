"""Rebuild Mohsen's contribution evidence from local Git objects; no source edits."""
from __future__ import annotations
import collections
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
EMAIL='mohsenn.safari83@gmail.com'
REPO='https://github.com/ARSHMINGHM/CubeOCC'
# Confirmed with live git ls-remote --heads origin on 2026-11-23.
REMOTE_HEADS={
 'hls-draft':'70d3df10a65f6a1fc2b7a578a465ef075894f3f5',
 'main':'f3d20ac8832d0637b5581f9b03bb2bd42d21149f',
 'v2/threshold-baseline-debug':'0a5a0af6b7e4038d7c86e6b856df01d89da5328d',
 'vivado_review':'a76b59d2ba49331f05ddc42d7e58f7bda168a924',
}

def git(*args):
 return subprocess.check_output(['git','-c','core.quotepath=false',*args],cwd=ROOT)

def save(name,obj):
 (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')

def csvout(name,rows,fields):
 with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader()
  for r in rows:
   writer.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in r.items()})

def category(path):
 p=path.lower();ext=Path(p).suffix
 if p.startswith(('cubeocc_sim/','hls/cubeocc_hls_prj/','vivado/cubeocc/')):return 'tool_project_or_generated'
 if p.startswith('cubeocc_obsidian_vault/.obsidian/'):return 'editor_settings'
 if ext in {'.png','.jpg','.jpeg','.bmp','.mp4','.avi','.mov'}:return 'image_or_video_data'
 if p.startswith(('rtl/','tb/','camera_sim/','sender/','dataset/')) and ext in {'.py','.sv','.v','.svh','.cpp','.h','.html'}:return 'authored_source_or_test'
 if p in {'hls/cubeocc_hls.cpp','hls/cubeocc_hls.h','hls/cubeocc_hls_tb.cpp'}:return 'authored_source_or_test'
 if ext=='.md':return 'documentation'
 if p.startswith(('sim/','feature_analysis','svm_cv','linear_rule')):return 'analysis_or_simulation_output'
 if ext in {'.bat','.ps1','.tcl','.sh'} or p=='.gitignore':return 'build_or_maintenance'
 return 'other'

EXCLUDE_GENERATED=[':(exclude)CubeOCC_Sim/**',':(exclude)hls/cubeocc_hls_prj/**',':(exclude)vivado/CubeOCC/**']

def changed(parent,commit,with_stats=True):
 raw=git('diff','--name-status','-z','-M','-l200',parent,commit).decode('utf-8','replace').split('\0')
 entries=[];i=0
 while i<len(raw) and raw[i]:
  status=raw[i];i+=1;old='';path=raw[i];i+=1
  if status.startswith(('R','C')):old=path;path=raw[i];i+=1
  entries.append({'status':status,'path':path,'old_path':old,'category':category(path)})
 if not with_stats:return entries
 stats=git('diff','--numstat','-z','-M','-l200',parent,commit,'--','.',*EXCLUDE_GENERATED).decode('utf-8','replace').split('\0');i=0;nums={}
 while i<len(stats) and stats[i]:
  added,deleted,path=stats[i].split('\t',2);i+=1
  if not path:old=stats[i];path=stats[i+1];i+=2
  nums[path]=(None if added=='-' else int(added),None if deleted=='-' else int(deleted))
 for e in entries:
  e['insertions'],e['deletions']=nums.get(e['path'],(None,None))
 return entries

def main():
 OUT.mkdir(exist_ok=True);(OUT/'patches').mkdir(exist_ok=True)
 all_hashes=git('rev-list','--all','--reverse').decode().splitlines()
 refsets={branch:set(git('rev-list',h).decode().splitlines()) for branch,h in REMOTE_HEADS.items()}
 empty=git('hash-object','-t','tree','--stdin').decode().strip()
 commits=[];events=[];renames={}
 for h in all_hashes:
  vals=git('show','-s','--format=%H%x00%an%x00%ae%x00%aI%x00%cn%x00%ce%x00%cI%x00%P%x00%B',h).decode('utf-8','replace').split('\0',8)
  sha,author,email,date,committer,committer_email,commit_date,parents,message=vals
  parents=parents.split();message=message.strip()
  print('Indexing',h[:7],author,flush=True)
  changes=changed(parents[0] if parents else empty,h,email.lower()==EMAIL)
  for e in changes:
   if e['status'].startswith('R'):renames[e['old_path']]=e['path']
  if email.lower()!=EMAIL:continue
  branches=[r for r,hs in refsets.items() if h in hs]
  stash=bool(re.match(r'^(WIP on |index on |untracked files on )',message))
  scope='local_stash' if stash else ('published_main' if 'main'in branches else ('published_other_branch' if branches else 'local_only_branch'))
  rec=dict(sha=h,short=h[:7],author=author,email=email,author_date=date,committer=committer,
           committer_email=committer_email,commit_date=commit_date,parents=parents,message=message,
           title=message.splitlines()[0],branches=branches,scope=scope,is_merge=len(parents)>1,
           github_url=f'{REPO}/commit/{h}' if branches else None,files=changes)
  commits.append(rec)
  for e in changes:events.append(dict(commit=h,short=h[:7],date=date,scope=scope,is_merge=rec['is_merge'],**e))
  # Patch archive retains every tracked filename, including binary notices.
  patch=git('show','--format=fuller','--find-renames','--no-ext-diff','--no-textconv','--diff-merges=first-parent',h,'--','.',*EXCLUDE_GENERATED)
  (OUT/'patches'/f'{h[:7]}.patch').write_bytes(patch)
 commits.sort(key=lambda c:(c['author_date'],c['sha']))
 tracked=git('ls-tree','-r','--name-only','HEAD').decode('utf-8','replace').splitlines();current=set(tracked)
 perpath=collections.defaultdict(list)
 for e in events:
  if e['scope']=='local_stash' or e['is_merge']:continue
  perpath[e['path']].append(e)
 files=[]
 for path,history in sorted(perpath.items()):
  p=path;seen=set()
  while p in renames and p not in seen:seen.add(p);p=renames[p]
  if p not in current:p=''
  history.sort(key=lambda e:e['date'])
  files.append(dict(path=path,current_path=p,category=category(path),commits=[e['short'] for e in history],
                    scopes=sorted({e['scope'] for e in history}),first_date=history[0]['date'],last_date=history[-1]['date'],
                    added_by_mohsen=any(e['status']=='A' for e in history),
                    insertions=sum(e['insertions'] or 0 for e in history),deletions=sum(e['deletions'] or 0 for e in history),
                    github_current_url=f'{REPO}/blob/{REMOTE_HEADS["main"]}/{p}' if p else None))
 blame_rows=[]
 for path in tracked:
  if category(path) not in {'authored_source_or_test','documentation','build_or_maintenance'}:continue
  out=git('blame','--line-porcelain','HEAD','--',path).decode('utf-8','replace')
  counts=collections.Counter();bycommit=collections.Counter();author='';email='';commit=''
  for line in out.splitlines():
   if re.match(r'^[0-9a-f]{40} ',line):commit=line.split()[0]
   elif line.startswith('author '):author=line[7:]
   elif line.startswith('author-mail '):email=line[12:].strip('<>')
   elif line.startswith('\t'):
    counts[email]+=1
    if email.lower()==EMAIL:bycommit[commit[:7]]+=1
  total=sum(counts.values());mine=counts.get(EMAIL,0)
  blame_rows.append(dict(path=path,total_lines=total,mohsen_lines=mine,other_lines=total-mine,
                         mohsen_percent=round(100*mine/total,2) if total else 0,author_line_counts=dict(counts),
                         mohsen_commit_lines=dict(bycommit),category=category(path)))
 save('commits.json',commits);save('file_changes.json',events);save('files.json',files);save('current_blame.json',blame_rows)
 csvout('commits.csv',commits,['short','sha','author_date','scope','is_merge','title','branches','github_url'])
 csvout('file_changes.csv',events,['short','commit','date','scope','is_merge','status','old_path','path','category','insertions','deletions'])
 csvout('all_files.csv',files,['path','current_path','category','added_by_mohsen','commits','scopes','first_date','last_date','insertions','deletions','github_current_url'])
 csvout('source_files.csv',[r for r in files if r['category']=='authored_source_or_test'],['path','current_path','added_by_mohsen','commits','scopes','insertions','deletions'])
 csvout('current_blame.csv',blame_rows,['path','total_lines','mohsen_lines','other_lines','mohsen_percent','mohsen_commit_lines','category'])
 nonstash=[c for c in commits if c['scope']!='local_stash']
 direct=[c for c in nonstash if not c['is_merge']]
 summary={'generated_utc':datetime.now(timezone.utc).isoformat(),'repository':REPO,'github_login':'MohsenSafari83',
          'identity_email':EMAIL,'identity_note':'Git author identity matches local user config; GitHub public commit API maps 0a5a0af author to MohsenSafari83.',
          'remote_heads_verified_2026_11_23':REMOTE_HEADS,'local_head':git('rev-parse','HEAD').decode().strip(),
          'all_reachable_commits':len(all_hashes),'mohsen_objects':len(commits),
          'by_scope':dict(collections.Counter(c['scope'] for c in commits)),
          'published_nonmerge_commits':sum(c['scope'].startswith('published') and not c['is_merge'] for c in commits),
          'unique_historical_paths_nonmerge_nonstash':len(files),
          'unique_paths_by_category':dict(collections.Counter(r['category'] for r in files)),
          'direct_nonstash_file_events_by_status':dict(collections.Counter(e['status'][0] for e in events if e['scope']!='local_stash' and not e['is_merge'])),
          'source_files_with_surviving_mohsen_lines':[r for r in blame_rows if r['category']=='authored_source_or_test' and r['mohsen_lines']],
          'method':'All reachable refs; unique commit SHA deduplication; author attribution, not push activity. Merge first-parent patches stored but excluded from direct-authorship totals. Blame counts physical surviving lines including comments/blank lines, not effort or ownership. Tool-generated directories retain complete path/status inventories but their line statistics and patch bodies are intentionally omitted.',
          'limitations':['Deleted remote branches, unreachable/deleted commits and work never committed cannot be recovered from this history.',
                         'A commit author is evidence of submitted changes, not proof of sole intellectual or manual authorship.',
                         'Generated files, copied source and dataset assets are separately categorized; line counts are not productivity scores.',
                         'Current working-tree changes made during the review are excluded; blame uses committed HEAD.']}
 save('summary.json',summary)
 print(json.dumps({k:v for k,v in summary.items() if k!='source_files_with_surviving_mohsen_lines'},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
