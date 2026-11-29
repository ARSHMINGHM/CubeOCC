"""Small read-only repros of review findings; generated fixtures stay in this folder.

No project implementation is changed. Python findings invoke real project code.
RTL findings below are not simulated by this script.
"""
from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'dataset'))

def module(name):
 spec=importlib.util.spec_from_file_location(name,(ROOT/'dataset'/name.replace('.', '/')).with_suffix('.py'))
 obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj

def main():
 import numpy as np
 import pandas as pd
 results=[]
 with tempfile.TemporaryDirectory(prefix='repro_',dir=OUT) as tmp:
  tmp=Path(tmp)
  # Actual CLI: guard-discarded clean frames must not disappear from the FPR.
  sim=tmp/'metrics';(sim/'xsim_build').mkdir(parents=True)
  frames=[{'frame':i,'relative_path':f'CASE/frame_{i:02}.png'} for i in range(3)]
  (sim/'results.json').write_text(json.dumps({'frames':frames}),encoding='utf-8')
  pd.DataFrame({'frame':[0,1,2],'symbols_kind':[4,2,5]}).to_csv(sim/'xsim_build/symbols_results.csv',index=False)
  err=tmp/'errors.csv'
  pd.DataFrame({'set':['CASE']*3,'key':[f['relative_path'] for f in frames],
                'cell_errors':[0,0,4]}).to_csv(err,index=False)
  actual=subprocess.run([sys.executable,str(ROOT/'dataset/legacy/evaluate_ambiguous_flag.py'),
                         '--errors',str(err),'--sim-dir',str(sim),'--exclude',''],
                        capture_output=True,text=True,check=True)
  assert 'False Positive Rate (Good DATA frames lost): 0 / 1 = 0.0%' in actual.stdout
  results.append({'id':'B02','observed':'Guard FPR=0/1=0%, although 1 of 2 clean payload captures is discarded.',
                  'expected':'1/2=50% for the clean payload population, including guard-discarded captures.',
                  'kind':'actual Python CLI','stdout':actual.stdout})
  # Actual exporter main, controlled fitting only: wrong white-reference export.
  ex=module('rtl_validation.export_linear_rule')
  df=pd.DataFrame([dict(set=s,mean=40.,nb=0.,white=25.,S=40*81,Snb=0,n=4,
                        Scorn=260*81,Sstart=0,y=1,samp=1) for s in ('A','B')])
  stdout=io.StringIO();destination=tmp/'export'
  with patch.object(ex,'build',return_value=df),patch.object(ex,'fit',return_value=(None,None,(1.,0.,-1.))),\
       patch.object(ex,'float_predict_sklearn',side_effect=lambda c,s,d:ex.rule_float((1.,0.,-1.),d)),\
       patch.object(sys,'argv',['export_linear_rule.py','--frames','unused','--image-dir','unused',
                                '--white-ref','median4','--out',str(destination)]),redirect_stdout(stdout):
   ex.main()
  exported=json.loads((destination/'rule.json').read_text())
  float_bit=int(ex.rule_float((1.,0.,-1.),df).iloc[0])
  integer_bit=int(ex.rule_int(exported['int_constants'],df,'mean4').iloc[0])
  assert exported['white_ref']=='median4' and float_bit==1 and integer_bit==0
  results.append({'id':'B03','kind':'actual exporter with deterministic mocked fitter',
                  'corners':[10,20,30,200],'cell':40,'median_reference':25,'mean_reference':65,
                  'observed':{'metadata':exported['white_ref'],'float_bit':float_bit,'exported_integer_bit':integer_bit},
                  'expected':'Refuse unsupported integer export or preserve the selected white reference.',
                  'stdout':stdout.getvalue()})
  # Chroma change can be invisible after conversion to grayscale.
  import cv2
  red=np.full((12,16,3),(0,0,97),dtype=np.uint8)
  blue=np.full((12,16,3),(255,0,0),dtype=np.uint8)
  gr=cv2.cvtColor(red,cv2.COLOR_BGR2GRAY);gb=cv2.cvtColor(blue,cv2.COLOR_BGR2GRAY)
  diff=float(cv2.mean(cv2.absdiff(cv2.GaussianBlur(gr,(5,5),0),cv2.GaussianBlur(gb,(5,5),0)))[0])
  assert diff==0 and np.any(red!=blue)
  results.append({'id':'B11','kind':'actual OpenCV operations used by RGB extractor; no real-video regression',
                  'observed':{'gray_red':int(gr[0,0]),'gray_blue':int(gb[0,0]),'gray_transition_diff':diff},
                  'expected':'Use a color-sensitive transition signal for chromatic payload changes.'})
  rgb=module('preprocessing.extract_frames_rgb')
  class Capture:
   def __init__(self):self.index=0
   def isOpened(self):return True
   def read(self):
    if self.index==12:return False,None
    frame=np.full((12,16,3),255 if self.index==11 else 0,dtype=np.uint8)
    self.index+=1;return True,frame
   def release(self):pass
  stdout=io.StringIO();crash=None
  with patch.object(rgb,'CAPTURES_DIR',str(tmp/'rgb')),patch.object(rgb.cv2,'VideoCapture',return_value=Capture()),\
       patch.object(rgb.cv2,'imwrite',return_value=True),redirect_stdout(stdout):
   try:rgb.extract_frames('valid_12_frame_clip.mp4')
   except IndexError as error:crash=str(error)
  assert crash is not None
  results.append({'id':'B14','kind':'actual RGB extractor with mocked video capture and writes',
                  'observed':crash,'video_frames':12,'transition_frame':11,
                  'expected':'Choose a valid frame inside [start,end), including a one-frame final segment.',
                  'stdout':stdout.getvalue()})
 # Exact archive control condition, not an HLS simulation.
 src=subprocess.check_output(['git','show','70d3df1:hls/cubeocc_hls.cpp'],cwd=ROOT,text=True)
 assert 'if (tl && tr && bl && br)' in src and 'else if (frame_active)' in src
 cases=[dict(tl=True,tr=True,bl=True,br=True,clk=c) for c in [False,True]]
 branches=['START branch' if all(f[k] for k in ('tl','tr','bl','br')) else 'other' for f in cases]
 assert branches==['START branch','START branch']
 results.append({'id':'B10','kind':'Boolean control-flow counterexample, NOT HLS execution',
                 'observed':branches,'expected':'Ordinary corner-valid DATA must reach the DATA/CLK branch.'})
 (OUT/'reproduction_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
 for r in results:print(r['id'],r['kind'],': reproduced')

if __name__=='__main__':main()
