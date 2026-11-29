"""Consolidate transcripts, current-source hashes, and inference consistency."""
import csv, hashlib, importlib.util, json, re, sys
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
OUT=HERE/'rtl_validation'

def main():
    records=[]
    for folder in sorted(p for p in OUT.iterdir() if p.is_dir()):
        log=folder/'simulate.log'
        if not log.exists():continue
        text=log.read_text(errors='replace')
        markers=[s.strip() for s in text.splitlines() if re.search(r'PASS|FAIL|RESULT|REPRODUCED|Fatal:|DONE:|\$finish',s)]
        if re.search('Fatal:.*REPRODUCED',text):status='bug_reproduced'
        elif re.search(r'Fatal:|FATAL_ERROR:|\bFAIL\b|HARNESS_TIMEOUT',text):status='failed_or_timeout'
        elif '$finish' not in text:status='incomplete'
        elif folder.name=='cubeocc_tx_tb':status='visual_smoke_only'
        else:status='completed'
        source=folder/(folder.name+'.sv')
        records.append(dict(top=folder.name,status=status,markers=markers,
            compiled_tb_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            log=log.relative_to(ROOT).as_posix()))
    (HERE/'rtl_validation_results.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
    evidence={}
    linear=OUT/'cubeocc_top_image_tb'
    if (linear/'symbols_results.csv').exists():
        rows=list(csv.DictReader((linear/'symbols_results.csv').open()))
        pixels=np.array([int(s,16) for s in (linear/'warped_pixels.hex').read_text().split()],dtype=np.uint8)
        assert pixels.size==len(rows)*19200,(pixels.size,len(rows))
        spec=importlib.util.spec_from_file_location('reference_rule',ROOT/'dataset/rtl_validation/check_linear_rule_rtl.py')
        rule=importlib.util.module_from_spec(spec);spec.loader.exec_module(rule)
        mismatches=[];white=None
        for i,(row,image) in enumerate(zip(rows,pixels.reshape(-1,120,160))):
            kind=int(row['symbols_kind']);sums=rule.cell_sums(image)
            if kind==1:expected=(1<<64)-1;white=sums.copy()
            elif kind==3:expected=rule.END_WORD
            elif kind in (2,5):
                expected,uncertain=rule.rule_word(sums,rule.DEFAULT,white,True)
                if kind!=(5 if uncertain>=3 else 2):mismatches.append({'frame':i,'ambiguity_kind':kind,'uncertain_cells':uncertain})
            else:continue
            actual=int(row['symbols_data_binary'],2)
            if actual!=expected:mismatches.append({'frame':i,'actual':hex(actual),'expected':hex(expected)})
        evidence['linear_from_actual_warp_pixels']={'frames':len(rows),'mismatches':mismatches,
            'scope':'RTL vs existing independent Python arithmetic; not accuracy on unseen captures'}
        pulse_fields=('g_start_learned','g_data_valid','g_end_detected')
        evidence['B08_logged_guard_pulses']={'all_zero':all(int(row[k])==0 for row in rows for k in pulse_fields),
            'emitted_kinds':[int(r['symbols_kind']) for r in rows]}
    dual=OUT/'cubeocc_dual_classifier_image_tb/dual_top_results.csv'
    if dual.exists():
        rows=list(csv.DictReader(dual.open()))
        # UART full-chain TB provides frozen regression words for exactly this baseline.
        source=(ROOT/'tb/cubeocc_uart_image_chain_tb.sv').read_text()
        expected={int(n):int(word.replace('_',''),16) for n,word in re.findall(r"(\d+): expected_word = 64'h([0-9a-fA-F_]+)",source)}
        expected[12]=0x0100000000000081
        mismatches=[int(r['frame']) for r in rows if int(r['pca30'],16)!=expected[int(r['frame'])]]
        evidence['dual_PCA_vs_frozen_UART_words']={'frames':len(rows),'mismatches':mismatches}
    ideal=OUT/'ideal_file_link_tb/decoded_words.csv'
    if ideal.exists() and ideal.stat().st_size:
        received=[(int(index),int(kind),int(word,16)) for index,kind,word in csv.reader(ideal.open())]
        transfers=json.loads((HERE/'ideal_link_fixture/transfers.json').read_text())
        decoded=[]
        for transfer in transfers:
            meta=transfer['metadata'];first=transfer['first_frame'];last=first+transfer['frames']
            bits=[(word>>cell)&1 for index,kind,word in received if first<=index<last and kind==2
                for cell in range(64) if cell not in (0,1,7,56,63)][:meta['output_bits']]
            if transfer['mode']=='hamming_15_11':
                bits=[bits[offset+pos-1] for offset in range(0,len(bits),15)
                    for pos in range(1,16) if pos&(pos-1)]
            bits=bits[:meta['input_bits']]
            recovered=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
            (ideal.parent/('recovered_'+transfer['mode']+'.bin')).write_bytes(recovered)
            decoded.append({'mode':transfer['mode'],'recovered_hex':recovered.hex(),
                'expected_hex':transfer['original_hex'],'match':recovered.hex()==transfer['original_hex'],
                'scope':'fresh mapper-generated ideal DVP -> PCA UART -> external clean Hamming extraction; no noisy channel'})
        evidence['ideal_file_recovery']=decoded
    (HERE/'inference_consistency_results.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
    sources=sorted(set(list((ROOT/'rtl').glob('*.sv'))+list((ROOT/'rtl/generated').glob('*.svh'))+
        list((ROOT/'camera_sim').glob('*.sv'))+[ROOT/'tb/i2c_camera_slave_model.sv']+
        list((HERE/'rtl_tests').glob('*.sv'))+[ROOT/'tb'/f'{r["top"]}.sv' for r in records if (ROOT/'tb'/f'{r["top"]}.sv').exists()]))
    hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    (HERE/'tested_source_hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
    inputs=sorted((ROOT/'sim/cubeocc_top_all_guard/mem/MLCAP_001_Baseline_30fps').glob('*.mem'))
    inputs += sorted((HERE/'ideal_link_fixture').glob('*.mem'))
    inputs += [ROOT/'rtl/generated/dual_sampler_vectors.txt']
    (HERE/'tested_input_hashes.json').write_text(json.dumps({p.relative_to(ROOT).as_posix():
        hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},indent=2),encoding='utf-8')
    print(json.dumps({'RTL':[(r['top'],r['status']) for r in records],'inference':evidence},indent=2))

if __name__=='__main__':main()
