"""Generate and audit full-corpus pixel-to-symbol RTL simulation evidence.

Only the original seven groups have independent cell annotations. Other groups
retain explicitly provisional reference transfer based on visual frame patterns.
"""
import argparse
import csv
from pathlib import Path
import re

import numpy as np
from PIL import Image

from rgb.build_rgb_dataset import ROOT, digest, read, save_csv, write_json
from rtl_validation.export_rgb_integer import integer_scores
from labeling.label_rgb_pilot import bit_roles
from rtl_validation.prepare_rgb_frame_vectors import sample_sums
from rgb.train_rgb_models import metrics, payload_recovery


def inputs(args):
    prepared = read(args.prepared)
    model_dir = ROOT/'sim/rgb_integer_20261127'
    model_path = model_dir/'selection/integer_model.json'
    artifact = read(model_dir/'artifact_manifest.json')['sha256']
    if digest(model_path) != artifact['selection/integer_model.json']:
        raise ValueError('Integer model changed')
    params=model_dir/'validation/rgb_svm_integer_params.svh'
    if digest(params) != artifact['validation/rgb_svm_integer_params.svh']:
        raise ValueError('RTL parameters changed')
    known = {}
    for group in read(ROOT/'sim/rgb_diverse_20261127/registry.json')['groups']:
        labels = read(ROOT/group['pilot']/'cell_labels.json')
        known.update(labels['frames'])
    truth = read(ROOT/'sim/rgb_baseline_pilot_20261127/cell_labels.json')['truth_source']
    ref_path=ROOT/truth['reference_file'];meta_path=ROOT/truth['reference_manifest_file']
    if digest(ref_path)!=truth['reference_sha256'] or digest(meta_path)!=truth['reference_manifest_sha256']:
        raise ValueError('Sender reference changed')
    import json
    reference={r['index']:r for r in map(json.loads,ref_path.read_text().splitlines())}
    return prepared,read(model_path),known,reference,read(meta_path),truth


def prepare(args):
    out=args.out/'vectors'
    if out.exists():raise ValueError('Vectors exist; use a new output directory')
    prepared,model,known,reference,metadata,truth=inputs(args)
    original={p.parent.name+'/'+p.name for p in (ROOT/'captures_rgb').glob('*/*') if p.suffix.lower() in ('.jpg','.jpeg','.png')}
    if original!={r['source_key'] for r in prepared['frames']} or len(prepared['frames'])!=len(original):
        raise ValueError('Corpus coverage is incomplete or duplicated')
    out.mkdir(parents=True)
    frames=[];rows=[]
    screenshot_indices={'Screenshot_20260915_224837_Studio.jpg':3,'Screenshot_20260915_224541_Studio.jpg':5,
                        'Screenshot_20260915_211701_Studio.jpg':4}
    with (out/'pixels.mem').open('w',encoding='ascii') as pixels_file,(out/'cells.mem').open('w',encoding='ascii') as cells_file:
        for index,frame in enumerate(prepared['frames']):
            if digest(frame['source_file'])!=frame['source_sha256'] or digest(ROOT/frame['canonical_file'])!=frame['canonical_sha256']:
                raise ValueError('Image changed after geometry review')
            key=frame['source_key'];filename=Path(key).name
            ref_index=screenshot_indices[filename] if filename in screenshot_indices else int(Path(filename).stem.split('_')[1])
            ref=reference[ref_index]
            status='independent_cell_review' if key in known else 'provisional_reference_transfer'
            if key in known and (known[key]['optical_frame_index']!=ref_index or
                                 [c['true_symbol'] for c in known[key]['cells']]!=list(map(int,ref['cells']))):
                raise ValueError('Reference index contradicts prior independent labels')
            with Image.open(ROOT/frame['canonical_file']) as im:
                if im.mode!='RGB' or im.size!=(160,120):raise ValueError('Invalid canonical image')
                pixels=np.array(im)
            sums=sample_sums(pixels);scores=integer_scores(model,sums);predicted=scores.argmax(1)
            packed=sum(int(v)<<(3*cell) for cell,v in enumerate(predicted))
            frames.append({**frame,'index':index,'reference_frame_index':ref_index,'frame_role':ref['type'],
                           'truth_status':status,'reference_pattern_review':'global frame-pattern compatibility; not independent cell reannotation',
                           'packed_symbols_hex':f'{packed:048x}'})
            rgb=pixels.astype(np.uint32).reshape(-1,3)
            packed_pixels=(rgb[:,0]<<16)|(rgb[:,1]<<8)|rgb[:,2]
            pixels_file.write(''.join(f'{int(v):06x}\n' for v in packed_pixels))
            for cell in range(64):
                fields=[*(f'{int(v):04x}' for v in sums[cell]),f'{int(predicted[cell]):x}',
                        *(f'{int(v)&((1<<33)-1):09x}' for v in scores[cell])]
                cells_file.write(' '.join(fields)+'\n')
                rows.append({'frame':index,'source_key':key,'capture_group':key.split('/')[0],
                    'cell':cell,'frame_role':ref['type'],'reference_frame_index':ref_index,
                    'role':'marker' if cell in (0,7,56,63) else ('CLK' if cell==1 else 'payload'),
                    'truth_status':status,'true_symbol':int(ref['cells'][cell]),
                    'bit_roles_RGB':'|'.join(bit_roles(ref,cell,metadata)),
                    'sum_R':int(sums[cell,0]),'sum_G':int(sums[cell,1]),'sum_B':int(sums[cell,2]),
                    'integer_symbol':int(predicted[cell])})
            if index%30==29:print('prepared',index+1,flush=True)
    save_csv(out/'reference_cells.csv',rows)
    write_json(out/'manifest.json',{'frames':frames,'frames_count':len(frames),'truth_source':truth,
        'prepared_sha256':digest(args.prepared),'integer_model_sha256':digest(ROOT/'sim/rgb_integer_20261127/selection/integer_model.json'),
        'script_sha256':digest(__file__),'pixels_sha256':digest(out/'pixels.mem'),'cells_sha256':digest(out/'cells.mem'),
        'reference_cells_sha256':digest(out/'reference_cells.csv')})
    print('vectors complete',len(frames),flush=True)


def verify(args):
    out=args.out/'checked';vectors=args.out/'vectors'
    if out.exists():raise ValueError('Checked results exist')
    manifest=read(vectors/'manifest.json')
    for filename,field in [('pixels.mem','pixels_sha256'),('cells.mem','cells_sha256'),('reference_cells.csv','reference_cells_sha256')]:
        if digest(vectors/filename)!=manifest[field]:raise ValueError('Vector artifact changed')
    log=(args.run_dir/'full_run.log').read_text(errors='replace')
    match=re.search(r'PASS rgb_frame_sampler frames=(\d+) pixels=(\d+) cells=(\d+) scores=(\d+) output_stalls=(\d+) input_blocked=(\d+) source_bubbles=(\d+)',log)
    if not match or re.search(r'Fatal:|ERROR:',log):raise ValueError('RTL simulation did not pass')
    coverage=dict(zip(['frames','pixels','cells','scores','output_stalls','input_blocked','source_bubbles'],map(int,match.groups())))
    count=manifest['frames_count']
    if any(coverage[k]!=count*v for k,v in [('frames',1),('pixels',19200),('cells',64),('scores',512)]):raise ValueError('Incomplete RTL count')
    actual=list(csv.DictReader((args.run_dir/'rtl_cells.csv').open()))
    reference=list(csv.DictReader((vectors/'reference_cells.csv').open()))
    expected=[list(map(lambda v:int(v,16),line.split())) for line in (vectors/'cells.mem').read_text().splitlines()]
    if len(actual)!=len(reference) or len(actual)!=count*64:raise ValueError('Cell count mismatch')
    for i,(row,ref,wanted) in enumerate(zip(actual,reference,expected)):
        if (int(row['frame']),int(row['cell']))!=divmod(i,64):raise ValueError('Cell order mismatch')
        expected_scores=[v-(1<<33) if v&(1<<32) else v for v in wanted[4:]]
        values=[int(row[c]) for c in ['sum_R','sum_G','sum_B','symbol']+[f'score_{k}' for k in range(8)]]
        if values!=wanted[:4]+expected_scores:raise ValueError('RTL sum/score/symbol mismatch at '+str(i))
        ref['rtl_symbol']=int(row['symbol'])
    frames=list(csv.DictReader((args.run_dir/'rtl_frames.csv').open()))
    if len(frames)!=count:raise ValueError('Frame count mismatch')
    for i,(row,ref) in enumerate(zip(frames,manifest['frames'])):
        packed=sum(int(actual[i*64+cell]['symbol'])<<(3*cell) for cell in range(64))
        if int(row['frame'])!=i or int(row['symbols_hex'],16)!=packed or packed!=int(ref['packed_symbols_hex'],16):
            raise ValueError('192-bit frame mismatch')
    out.mkdir()
    errors=[r for r in reference if int(r['true_symbol'])!=r['rtl_symbol']]
    if errors:save_csv(out/'reference_differences.csv',errors)
    data=[r for r in reference if r['frame_role']=='DATA' and r['role']=='payload']
    prediction=np.array([r['rtl_symbol'] for r in data])
    payload_dir=out/'recovered_payloads';payload_dir.mkdir()
    recovery=payload_recovery(data,prediction,'rgb_corpus_rtl',payload_dir)
    raw=(ROOT/manifest['truth_source']['source_bitstream_file']).read_bytes()
    for r in recovery:
        r['payload_matches_associated_sender']=(payload_dir/r['file']).read_bytes()==raw
        r.pop('payload_matches_reviewed_sender',None)
    per_group=[]
    for group in sorted({r['capture_group'] for r in reference}):
        subset=[r for r in data if r['capture_group']==group]
        result=metrics(subset,[r['rtl_symbol'] for r in subset])
        per_group.append({'capture_group':group,'truth_status':subset[0]['truth_status'],
            'DATA_cells':len(subset),'DATA_symbol_errors':result['symbol_errors'],'SER':result['SER'],
            'message_bit_errors':result['bit_roles']['bitstream']['errors'],'message_bits':result['bit_roles']['bitstream']['bits'],
            'all_cell_reference_differences':sum(r['capture_group']==group for r in errors),
            'payload_matches_associated_sender':next(r['payload_matches_associated_sender'] for r in recovery if r['capture_group']==group)})
    save_csv(out/'per_capture.csv',per_group);write_json(out/'payload_recovery.json',recovery)
    result={'date':'2026-11-28','coverage':coverage,'RTL_integer_differences':0,
        'reference_metric_scope':'Only 42 frames have independent cell annotations; transferred reference metrics for other frames are provisional.',
        'all_reference_differences':len(errors),'all_DATA_reference_metrics':metrics(data,prediction),
        'by_truth_status':{status:metrics([r for r in data if r['truth_status']==status],
            [r['rtl_symbol'] for r in data if r['truth_status']==status]) for status in sorted({r['truth_status'] for r in data})},
        'message_matches':sum(r['payload_matches_associated_sender'] for r in recovery),'capture_groups':len(per_group),
        'manifest_sha256':digest(vectors/'manifest.json'),'source_sha256':{p:digest(ROOT/p) for p in
            ['rtl/rgb_frame_sampler.sv','rtl/rgb_svm_classifier.sv','tb/rgb_frame_sampler_tb.sv','dataset/rtl_validation/rgb_corpus_sim.py']}}
    write_json(out/'result.json',result)
    print({k:result[k] for k in ['coverage','all_reference_differences','message_matches','capture_groups']})


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',choices=['prepare','verify'])
    p.add_argument('--prepared',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--run-dir',type=Path)
    args=p.parse_args()
    if args.stage=='prepare':prepare(args)
    else:verify(args)


if __name__=='__main__':main()
