"""Run current RTL with installed Vivado; isolate build/log files from source.

Exit zero means all selected regressions passed, not that known bugs are fixed.
Each case is independently classified from both process status and transcript.
"""
import argparse, hashlib, json, re, subprocess, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'project_knowledge/reviews/rtl_validation'
BIN=Path('D:/Xilinx/Vivado/2019.1/bin')

def command(args, cwd, label, timeout=900):
    start=time.monotonic()
    try:
        proc=subprocess.run(['cmd.exe','/d','/c',str(BIN/args[0]),*args[1:]],cwd=cwd,
                            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
        text=proc.stdout.decode(errors='replace'); code=proc.returncode
    except subprocess.TimeoutExpired as exc:
        text=(exc.stdout or b'').decode(errors='replace')+'\nHARNESS_TIMEOUT';code=-1
    (cwd/(label+'.log')).write_text(text,encoding='utf-8')
    return {'command':args,'exit_code':code,'seconds':round(time.monotonic()-start,2),
            'log':str((cwd/(label+'.log')).relative_to(ROOT)), 'text':text}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--simulate-only',action='store_true');parser.add_argument('tops',nargs='*');a=parser.parse_args()
    OUT.mkdir(exist_ok=True)
    tops=a.tops or ['roi_start_detector_tb','grid_corner_frame_guard_tb',
        'camera2_roi_programmer_tb','cubeocc_uart_stream_tb',
        'directional_dual_polynomial_sampler_tb','cubeocc_tx_tb']
    sources=[ROOT/'camera_sim/camera_regs_pkg.sv',*sorted((ROOT/'rtl').glob('*.sv')),
             ROOT/'camera_sim/dvp_camera_model.sv',ROOT/'camera_sim/mipi_camera_model.sv',
             ROOT/'tb/i2c_camera_slave_model.sv']
    records=[]
    for top in tops:
        folder=OUT/top;folder.mkdir(exist_ok=True)
        src=ROOT/'tb'/f'{top}.sv'
        if not src.exists():src=ROOT/'project_knowledge/reviews/rtl_tests'/f'{top}.sv'
        text=src.read_text()
        text=text.replace('"rtl/generated/','"'+(ROOT/'rtl/generated').as_posix()+'/')
        if top in ('cubeocc_top_image_tb','cubeocc_dual_classifier_image_tb','cubeocc_uart_image_chain_tb'):
            frames=sorted((ROOT/'sim/cubeocc_top_all_guard/mem/MLCAP_001_Baseline_30fps').glob('*.mem'))
            assert len(frames)==13, 'Baseline fixture missing'
            (folder/'frame_list.txt').write_text(''.join(p.as_posix()+'\n' for p in frames))
            text=text.replace('sim/dual_classifier_top_smoke/frame_list.txt','frame_list.txt')
        copy=folder/f'{top}.sv';copy.write_text(text)
        # Bounded simulated runtime also detects testbenches that wait forever.
        (folder/'run.tcl').write_text('run 200 ms\nquit\n')
        record={'top':top,'source':str(src.relative_to(ROOT)),
                'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'steps':[]}
        steps=[
            ('compile',['xvlog.bat','-sv','-i',str(ROOT/'rtl'),*[str(p) for p in sources],str(copy)]),
            ('elaborate',['xelab.bat',top,'-timescale','1ns/1ps','-s','review_snapshot']),
            ('simulate',['xsim.bat','review_snapshot','-tclbatch','run.tcl'])]
        if a.simulate_only:steps=steps[-1:]
        for label,args in steps:
            result=command(args,folder,label)
            transcript=result.pop('text');record['steps'].append(result)
            if result['exit_code'] or re.search(r'(^|\n)(?:ERROR|FATAL):|FATAL_ERROR:',transcript):
                record['status']=label+'_failed';break
            if label=='simulate':
                record['markers']=[line.strip() for line in transcript.splitlines()
                    if re.search(r'PASS|FAIL|RESULT|REPRODUCED|\$finish',line)]
                if re.search(r'\bFAIL(?:ED)?\b|Fatal:|failures=[1-9]|mismatches=[1-9]',transcript,re.I):
                    record['status']='assertion_failed'
                elif '$finish' not in transcript:
                    record['status']='incomplete_no_finish'
                else:record['status']='completed_check_markers'
        records.append(record)
        (folder/'result.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
        print(top,record['status'],record.get('markers',[]),flush=True)
        (OUT/'results.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
        (OUT/('batch_'+tops[0]+'.json')).write_text(json.dumps(records,indent=2),encoding='utf-8')
    return int(any(r['status']!='completed_check_markers' for r in records))

if __name__=='__main__':raise SystemExit(main())
