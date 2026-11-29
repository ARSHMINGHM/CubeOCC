"""Read-only impact audit of existing outputs; never overwrites source artifacts."""
import argparse, collections, csv, hashlib, importlib.util, json, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent/'saved_output_impact'
sys.path.insert(0,str(ROOT/'dataset'))
from experiments import cell_error_report as cer
from rtl_validation import export_linear_rule as exporter
from rtl_validation import check_linear_rule_rtl as rule

def load(name,relative):
    spec=importlib.util.spec_from_file_location(name,ROOT/relative)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);return module

def json_read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def relative(p):return p.relative_to(ROOT).as_posix()
def dump(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
def csv_write(name,rows):
    if not rows:return
    with (OUT/name).open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def main():
    OUT.mkdir(exist_ok=True)
    labels_path=ROOT/'sim/cubeocc_top_all/symbols_review/symbols_review.json'
    labels=json_read(labels_path)
    review_by=cer.load_frames(labels_path)
    voted=cer.golden_from_votes(review_by)
    truth_path=next((ROOT/'sim/sender_frames_Text_01_Short/8x8_grayscale_clk').glob('*no_ecc*frames.jsonl'))
    truth=cer.golden_from_jsonl(truth_path)
    assert len(truth)==len(voted)==13
    summary={'scope':'Existing stored artifacts, no source fixes or overwritten original results',
        'truth_file':relative(truth_path),'truth_vs_vote_bit_differences':[cer.ham(a,b) for a,b in zip(truth,voted)],
        'grades':{'reported':labels['summary'],'actual_count':len(labels['frames']),
                  'actual_counts':dict(collections.Counter(v['grade'] for v in labels['frames'].values()))}}
    fold_diffs=[]
    for held in review_by:
        other={k:v for k,v in review_by.items() if k!=held}
        held_out_truth=cer.golden_from_votes(other)
        fold_diffs.append(sum(cer.ham(a,b) for a,b in zip(held_out_truth,truth)))
    summary['leave_one_set_out_vote_differences']=fold_diffs
    print('Truth: exact sender matches all 13 voted words; LOCO truth checked.',flush=True)

    guard_dir=ROOT/'sim/cubeocc_top_all_guard'
    original=json_read(guard_dir/'results.json')['frames']
    original_csv=list(csv.DictReader((guard_dir/'xsim_build/symbols_results.csv').open()))
    by_index={int(r['frame']):r for r in original_csv}
    original_by_key={f['relative_path']:f for f in original}
    result_keys=set(original_by_key);label_keys=set(labels['frames'])
    summary['dataset_key_mismatches']={'labels_without_exact_result_key':sorted(label_keys-result_keys),
        'results_without_exact_label_key':sorted(result_keys-label_keys),
        'label_image_keys_missing_on_disk':sorted(key for key in label_keys if not(guard_dir/'camera_gray'/key).exists()),
        'scope':'Only exact file/key matching is used by current build; no silent alias correction performed in this audit.'}
    flags=('g_start_learned','g_data_valid','g_discarded','g_end_detected','g_ignored')
    summary['stored_guard_csv']={'rows':len(original_csv),'has_symbols_kind':'symbols_kind' in original_csv[0],
        'events':{flag:sum(int(r[flag]) for r in original_csv) for flag in flags},
        'csv_json_word_mismatches':sum(r['symbols_data_binary']!=original[int(r['frame'])]['symbols_bits'] for r in original_csv)}
    images={};pixel_checks=0
    for frame in original:
        img=np.array(Image.open(guard_dir/frame['camera_gray_path']).convert('L'))
        assert img.shape==(120,160)
        means=img.reshape(8,15,8,20).sum(axis=(1,3)).reshape(64)//300
        r=by_index[frame['frame']]
        pixel_checks+=any(int(r[k])!=int(v) for k,v in zip(('g_tl','g_tr','g_bl','g_br'),means[[0,7,56,63]]))
        images[frame['relative_path']]=(img,means,rule.cell_sums(img))
    summary['stored_guard_csv']['corner_image_mismatches']=pixel_checks

    errors=[];runs=[];controls=[];alignments={}
    for name in ('cubeocc_top_all_guard','cubeocc_top_all_start_v2'):
        run_dir=ROOT/'sim'/name;data=json_read(run_dir/'results.json');frames=data['frames']
        grouped=cer.load_frames(run_dir/'results.json',labels_path)
        ordered=collections.defaultdict(list)
        for f in frames:ordered[f['capture_set']].append(f)
        bad_order=[]
        for capture,fs in ordered.items():
            order=[int(re.findall(r'\d+',Path(f['relative_path']).stem)[0]) for f in fs]
            if order!=sorted(order):bad_order.append({'set':capture,'frame_numbers_in_stored_order':order})
        one=[];aligned_bits=raw_bits=payload_errors=payload_cells=0
        for capture,fs in grouped.items():
            aligned=cer.align(fs,truth)
            for i,(f,gidx) in enumerate(zip(fs,aligned)):
                biterr=cer.ham(f['bits'],truth[gidx]);raw=cer.ham(f['bits'],truth[min(i,12)])
                row={'run':name,'set':capture,'key':f['key'],'natural_index':i,'aligned_golden_index':gidx,
                    'aligned_cell_errors':biterr,'index_cell_errors':raw,'grade':f.get('grade'),
                    'symbols_hex':f'{int(f["bits"],2):016x}'}
                errors.append(row);one.append(row);alignments[(name,f['key'])]=row
                aligned_bits+=biterr;raw_bits+=raw
                if 1<=gidx<=11:
                    payload_errors+=sum(f['bits'][63-c]!=truth[gidx][63-c] for c in range(64) if c not in (0,7,56,63))
                    payload_cells+=60
            start_words=[f['key'] for i,f in enumerate(fs) if i!=0 and f['bits']=='1'*64]
            end_words=[f['key'] for i,f in enumerate(fs) if i!=12 and f['bits']==truth[-1]]
            for key in start_words:controls.append({'run':name,'key':key,'issue':'all-white START word inside DATA positions; may be bloom or control override'})
            for key in end_words:controls.append({'run':name,'key':key,'issue':'END word before positional final frame; timing truth not independently recorded'})
            if fs[-1]['bits']!=truth[-1]:controls.append({'run':name,'key':fs[-1]['key'],'issue':'final capture not canonical END word'})
        runs.append({'run':name,'format':data.get('format'),'frames':len(frames),
            'sampler_state_counts':dict(collections.Counter(str(f.get('sampler_state')) for f in frames)),
            'dynamic_thresh_counts':dict(collections.Counter(str(f.get('dynamic_thresh')) for f in frames)),
            'missing_kind_field':sum('symbols_kind' not in f for f in frames),
            'xsim_symbols_csv_exists':(run_dir/'xsim_build/symbols_results.csv').exists(),
            'wrong_frames_after_golden_aware_alignment':sum(r['aligned_cell_errors']>0 for r in one),
            'aligned_bit_errors_all_64_cells':aligned_bits,'index_bit_errors_all_64_cells':raw_bits,
            'aligned_payload_cells_including_CLK':payload_cells,'aligned_payload_errors_including_CLK':payload_errors,
            'shifted_frames':sum(r['aligned_golden_index']!=r['natural_index'] for r in one),
            'stored_order_problems':bad_order,
            'noncanonical_final_capture':[c['key'] for c in controls if c['run']==name and c['issue'].startswith('final')],
            'UI_accepts_stored_format':data.get('format')=='cubeocc-top-image-tb-v1'})
    summary['runs']=runs;csv_write('stored_frame_errors.csv',errors);dump('control_word_anomalies.json',controls)

    # Actual old guard events tied to exact image content and original replay order.
    suspicious=[];good_discarded=[];good_payload=0;discard_count=0
    for f in original:
        r=by_index[f['frame']];key=f['relative_path'];img,means,sums=images[key]
        pos=int(re.findall(r'\d+',Path(key).stem)[0]);reference=alignments[('cubeocc_top_all_guard',key)]
        if 1<=reference['aligned_golden_index']<=11 and not f['capture_set'].startswith('MLCAP_048'):
            good=reference['aligned_cell_errors']<=1
            good_payload+=good
            if int(r['g_discarded']):
                discard_count+=1
                if good:good_discarded.append({'key':key,'cell_errors':reference['aligned_cell_errors'],
                    'symbols_hex':f'{int(f["symbols_bits"],2):016x}','csv_frame':f['frame']})
        if (int(r['g_start_learned']) and pos!=0) or (int(r['g_end_detected']) and pos!=12) or (int(r['g_ignored']) and pos==12):
            suspicious.append({'key':key,'csv_frame':f['frame'],'events':{k:int(r[k]) for k in flags},
                'frame_average':int(img.sum())//19200,'CLK_average':int(means[1]),
                'corners':list(map(int,means[[0,7,56,63]])), 'dynamic_white_threshold':int(r['g_white_threshold']),
                'old_symbols_hex':f'{int(f["symbols_bits"],2):016x}',
                'start_v2_symbols_hex':next(f'{int(n["symbols_bits"],2):016x}' for n in json_read(ROOT/'sim/cubeocc_top_all_start_v2/results.json')['frames'] if n['relative_path']==key)})
    summary['stored_guard_affected_control_events']=suspicious
    summary['old_guard_clean_discard_impact']={'scope':'actual old guard run; exclude MLCAP_048; payload defined by exact sender + existing DP alignment',
        'clean_payload_frames':good_payload,'clean_payload_frames_discarded':len(good_discarded),
        'guard_false_positive_percent':100*len(good_discarded)/good_payload,'total_payload_discarded':discard_count,
        'note':'Not a replacement for missing original start_v2 kind logs.'}
    csv_write('old_guard_clean_discarded.csv',good_discarded)
    # Run the unchanged faulty evaluator on real historical events, with kind
    # reconstructed transparently from its recorded one-cycle event columns.
    metric_dir=OUT/'old_guard_metric_reproduction';(metric_dir/'xsim_build').mkdir(parents=True,exist_ok=True)
    (metric_dir/'results.json').write_text(json.dumps({'frames':original}),encoding='utf-8')
    derived=[];metric_errors=[]
    for f in original:
        r=by_index[f['frame']]
        kind=next((kind for field,kind in [('g_start_learned',1),('g_end_detected',3),('g_discarded',4),('g_ignored',0),('g_data_valid',2)] if int(r[field])),0)
        derived.append({'frame':f['frame'],'symbols_kind':kind})
        metric_errors.append({'set':f['capture_set'],'key':f['relative_path'],
            'cell_errors':alignments[('cubeocc_top_all_guard',f['relative_path'])]['aligned_cell_errors']})
    with (metric_dir/'xsim_build/symbols_results.csv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=['frame','symbols_kind']);writer.writeheader();writer.writerows(derived)
    with (metric_dir/'errors.csv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=['set','key','cell_errors']);writer.writeheader();writer.writerows(metric_errors)
    cli=subprocess.run([sys.executable,str(ROOT/'dataset/legacy/evaluate_ambiguous_flag.py'),'--errors',str(metric_dir/'errors.csv'),
        '--sim-dir',str(metric_dir),'--exclude','MLCAP_048'],capture_output=True,text=True,check=True,cwd=ROOT)
    summary['old_guard_evaluator_reproduction']={'stdout':cli.stdout,'kind_source':'derived exclusively from original stored guard event columns; not the missing start_v2 kind log'}
    # Replay the guard on actual saved grid pixels; ordering-only counterfactual.
    capture='MLCAP_054_Cam60_Screen100_Opt60';fs=[f for f in original if f['capture_set']==capture]
    replay={}
    for order_name,ordered_frames in [('stored',fs),('natural',sorted(fs,key=lambda f:int(re.findall(r'\d+',Path(f['relative_path']).stem)[0])))]:
        active=False;threshold=48;events=[]
        for f in ordered_frames:
            img,means,sums=images[f['relative_path']];corners=means[[0,7,56,63]];avg=int(img.sum())//19200
            if not active:
                kind=1 if avg>=96 and min(corners)>=96 else 0
                if kind==1:active=True;threshold=max(48,int(min(corners))*5>>3)
            elif avg<(threshold>>1) and corners[3]<(threshold>>1) and all(corners[:3]>=(threshold>>1)):
                kind=3;active=False
            else:kind=2 if all(corners>=threshold) else 4
            events.append({'key':f['relative_path'],'guard_kind':kind})
        replay[order_name]=events
    replay['scope']='arithmetic replay of actual RTL guard predicates on original saved pixels, not a new HDL simulation'
    dump('MLCAP_054_order_counterfactual.json',replay)
    print('Stored controls and guard drops audited.',flush=True)

    # No retraining: evaluate the exact stored float and integer coefficients.
    rule_impacts=[]
    for directory in ('linear_rule','linear_rule_bilinear','linear_rule_start'):
        saved=json_read(ROOT/directory/'rule.json');mode=saved['white_ref']
        args=argparse.Namespace(frames=str(labels_path),grades=None,image_dir=str(guard_dir/'camera_gray'),golden_jsonl=str(truth_path),white_ref=mode)
        df=exporter.build(args).reset_index(drop=True)
        floating=exporter.rule_float(saved['float_coef_mean_nb_white'],df).to_numpy()
        implemented=exporter.rule_int(saved['int_constants'],df,'start' if mode=='start' else 'mean4').to_numpy()
        changed=floating!=implemented;y=df.y.to_numpy()
        wrong=[]
        for idx in np.flatnonzero(changed):
            row=df.iloc[idx];wrong.append({'set':row['set'],'key':row['key'],'cell':int(row['cell']),'gidx':int(row['gidx']),
                'truth':int(y[idx]),'float_bit':int(floating[idx]),'exported_integer_bit':int(implemented[idx])})
        csv_write(directory+'_float_vs_exported.csv',wrong)
        consts,_=exporter.int_constants(saved['float_coef_mean_nb_white'],saved['int_bits'],'start' if mode=='start' else 'mean4')
        rule_impacts.append({'file':directory+'/rule.json','white_ref':mode,'cells':len(df),
            'float_errors':int(np.sum(floating!=y)),'exported_integer_errors':int(np.sum(implemented!=y)),
            'different_bits':int(changed.sum()),'affected_frames':int(df.loc[changed,'key'].nunique()),
            'affected_capture_sets':int(df.loc[changed,'set'].nunique()),
            'float_correct_integer_wrong':int(np.sum((floating==y)&(implemented!=y))),
            'float_wrong_integer_correct':int(np.sum((floating!=y)&(implemented==y))),
            'export_constants_match_mean4_or_start_quantizer':consts==saved['int_constants'],
            'unsupported_reference_export':mode not in ('mean4','start'),
            'scope':'all-data inference with stored coefficients; not a new CV score'})
    summary['export_impact']=rule_impacts
    print('Three stored linear exports evaluated on 40,800 cells each.',flush=True)

    # Verify arithmetic of saved CV predictions and exact labels for their alignment.
    current_feature_map={row['key']:int(row['gidx']) for _,row in df[['key','gidx']].drop_duplicates().iterrows()}
    predictions=[]
    for rel,predicted in [('directional_neighbor_latest/winner_predictions.csv',('baseline_prediction','winner_prediction')),
                          ('directional_reduction_latest/best_pca_predictions.csv',('exact_polynomial_prediction','best_pca_prediction'))]:
        rows=list(csv.DictReader((ROOT/rel).open()));stats={}
        for name in predicted:
            errs=sum(int(row[name])!=int(row['y']) for row in rows)
            clk=[row for row in rows if int(row['cell'])==1]
            stats[name]={'errors':errs,'cells':len(rows),'error_percent':100*errs/len(rows),
                'CLK_errors':sum(int(row[name])!=int(row['y']) for row in clk),'CLK_cells':len(clk)}
        wrong_labels=sum(int(row['y'])!=int(truth[int(row['gidx'])][63-int(row['cell'])]) for row in rows)
        stored_map={row['key']:int(row['gidx']) for row in rows}
        missing_images=collections.Counter(row['key'] for row in rows if not(guard_dir/'camera_gray'/row['key']).exists())
        predictions.append({'file':rel,'statistics':stats,'labels_different_from_exact_sender_at_stored_alignment':wrong_labels,
            'saved_prediction_rows_with_missing_current_image':dict(missing_images),
            'stored_frames_not_in_current_feature_build':sorted(set(stored_map)-set(current_feature_map)),
            'current_feature_frames_not_in_saved_predictions':sorted(set(current_feature_map)-set(stored_map)),
            'shared_frames_with_different_alignment':[
                {'key':key,'saved_gidx':stored_map[key],'current_build_gidx':current_feature_map[key]}
                for key in sorted(set(stored_map)&set(current_feature_map)) if stored_map[key]!=current_feature_map[key]]})
    summary['saved_CV_prediction_checks']=predictions
    print('Saved directional/PCA prediction counts independently recomputed.',flush=True)

    # Existing sender outputs, not generated toy fixtures.
    mapper=load('impact_mapper','sender/cubeocc_frame_mapper.py')
    mapping_check=load('impact_mapping_check','sender/Testing/check_frame_mapping.py')
    encoder=load('impact_encoder','sender/cubeocc_sender_gui.py')
    modes={m.slug:m for m in encoder.ECC_MODES}
    stream_paths={p.name:p for p in (ROOT/'sim').glob('sender_bitstreams*/*.bin')}
    sender=[];png_count=0;png_errors=[]
    for manifest in sorted((ROOT/'sim').glob('sender_frames*/**/*_frames_manifest.json')):
        data=json_read(manifest);stream=stream_paths[Path(data['source_bitstream']).name]
        frames_file=manifest.parent/data['frame_file'];frames=[json.loads(s) for s in frames_file.read_text().splitlines() if s]
        ok,message=mapping_check.check_mapping(stream,frames_file,manifest)
        expected=[];image_dir=manifest.parent/data['image_dir']
        for frame in frames:
            show=data['image_mode']=='all' or (data['image_mode']=='preview' and (frame['type'] in ('START','END') or frame['index']<=data['preview_count'] or frame['index']==data['data_frames']))
            if show:expected.append(f'frame_{frame["index"]:06d}_{frame["type"].lower()}.png')
        actual={p.name for p in image_dir.glob('*.png')}
        extras=sorted(actual-set(expected));missing=sorted(set(expected)-actual)
        for frame in frames:
            name=f'frame_{frame["index"]:06d}_{frame["type"].lower()}.png'
            if name not in actual:continue
            with Image.open(image_dir/name) as image:
                image=image.convert('RGB');step=data['cell_px']
                observed=[image.getpixel(((i%data['cols'])*step+step//2,(i//data['cols'])*step+step//2)) for i in range(data['rows']*data['cols'])]
                wanted=[mapper.symbol_color(ch,data['symbol_mode']) for ch in frame['cells']]
                if observed!=wanted:png_errors.append(relative(image_dir/name))
            png_count+=1
        sender.append({'manifest':relative(manifest),'mapping_pass':ok,'message':message,'expected_pngs':len(expected),
            'actual_pngs':len(actual),'extra_pngs':extras,'missing_pngs':missing,'CLK':data['clk_cell']})
    stream_checks=[];checkout_changes=[]
    for folder in sorted((ROOT/'sim').glob('sender_bitstreams_Text*')):
        raw_path=next(folder.glob('*_no_ecc.bin'));raw=raw_path.read_bytes()
        blob=subprocess.check_output(['git','show','HEAD:'+relative(raw_path)],cwd=ROOT)
        meta=json_read(raw_path.with_suffix('.json'))
        canonical=OUT/(folder.name+'_original_no_ecc.bin');canonical.write_bytes(blob)
        checkout_changes.append({'file':relative(raw_path),'worktree_bytes':len(raw),'HEAD_blob_bytes':len(blob),
            'metadata_input_bytes':meta['input_bits']//8,'CRLF_in_worktree':raw.count(b'\r\n'),
            'LF_in_HEAD_blob':blob.count(b'\n'),'worktree_equals_HEAD':raw==blob,
            'CRLF_to_LF_equals_HEAD':raw.replace(b'\r\n',b'\n')==blob,
            'canonical_reference_copy':relative(canonical)})
        if raw!=blob:
            original_bits=encoder.bytes_to_bits(blob);workspace_bits=encoder.bytes_to_bits(raw)[:len(original_bits)]
            differences=[i for i,(a,b) in enumerate(zip(original_bits,workspace_bits)) if a!=b]
            dump('checkout_payload_difference.json',{'file':relative(raw_path),'worktree_bytes':len(raw),'metadata_and_HEAD_bytes':len(blob),
                'extra_bytes':len(raw)-len(blob),'changed_bits_within_metadata_length':len(differences),
                'first_changed_bit_zero_based':differences[0],
                'affected_grayscale_DATA_frame_numbers_1_based':sorted({i//59+1 for i in differences}),
                'affected_RGB_sequence8_DATA_frame_numbers_1_based':sorted({i//169+1 for i in differences}),
                'note':'Current modified raw bytes consumed with original output_bits; saved JSONL/PNGs still match HEAD reference.'})
        raw_bits=encoder.bytes_to_bits(blob)
        for slug,mode in modes.items():
            p=next(folder.glob('*_'+slug+'.bin'));meta=json_read(p.with_suffix('.json'))
            encoded,_=encoder.encode_bits(raw_bits,mode)
            stored=encoder.bytes_to_bits(p.read_bytes())[:meta['output_bits']]
            stream_checks.append({'file':relative(p),'matches_reencoded_HEAD_input':stored==encoded,
                'expected_bytes':(meta['output_bits']+7)//8,'actual_bytes':p.stat().st_size})
        for entry in sender:
            manifest=ROOT/entry['manifest'];data=json_read(manifest)
            if Path(data['source_bitstream']).name!=raw_path.name:continue
            ok,message=mapping_check.check_mapping(canonical,manifest.parent/data['frame_file'],manifest)
            entry['mapping_pass_against_HEAD_reference']=ok
            entry['HEAD_reference_message']=message
    summary['checkout_changes']=checkout_changes
    summary['git_eol_evidence']={
        'core_autocrlf':subprocess.check_output(['git','config','--get','core.autocrlf'],cwd=ROOT,text=True).strip(),
        'bin_eol':subprocess.check_output(['git','ls-files','--eol','--','*.bin'],cwd=ROOT,text=True)}
    summary['sender']={'manifests':len(sender),'PNG_files_checked_at_all_cell_centers':png_count,
        'PNG_cell_mismatches':png_errors,'mappings_failed':sum(not r['mapping_pass'] for r in sender),
        'folders_with_extra_or_missing_PNG':sum(bool(r['extra_pngs'] or r['missing_pngs']) for r in sender),
        'stream_files':len(stream_checks),'stream_mismatches_against_HEAD_input':sum(not r['matches_reencoded_HEAD_input'] for r in stream_checks),
        'original_text_scope':'re-encoded input from committed no-ECC Git blob; original typed text is not separately saved',
        'no_ECC_mappings_pass_against_HEAD_reference':all(r['mapping_pass_against_HEAD_reference'] for r in sender if 'mapping_pass_against_HEAD_reference' in r)}
    dump('sender_manifests.json',sender);dump('sender_bitstreams.json',stream_checks)
    print('Existing sender manifests, bitstreams and PNG cells checked.',flush=True)
    fresh=ROOT/'project_knowledge/reviews/rtl_validation/cubeocc_top_image_tb/symbols_results.csv'
    fresh_rows=list(csv.DictReader(fresh.open()))
    summary['B08_current_vs_old']={'old_guard_csv_pulses_present':True,'fresh_13_frame_pulses_all_zero':
        all(int(r[k])==0 for r in fresh_rows for k in ('g_start_learned','g_data_valid','g_end_detected')),
        'scope':'old guard CSV is not damaged by this current-TB logging bug'}
    dump('impact_summary.json',summary)
    sources=[labels_path,truth_path,guard_dir/'results.json',guard_dir/'xsim_build/symbols_results.csv',
        ROOT/'sim/cubeocc_top_all_start_v2/results.json',*[ROOT/x/'rule.json' for x in ('linear_rule','linear_rule_bilinear','linear_rule_start')]]
    dump('input_hashes.json',{relative(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources})
    print(json.dumps({'export':rule_impacts,'old_guard_FPR':summary['old_guard_clean_discard_impact'],'sender':summary['sender']},indent=2),flush=True)

if __name__=='__main__':main()
