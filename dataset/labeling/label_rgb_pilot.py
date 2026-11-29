"""Match reviewed RGB patterns to sender truth, with explicit provenance.

Reference selection is an exact full-pattern association, not SVM inference.
Do not use this visual-review workflow to claim automatic receiver accuracy.
"""
from __future__ import annotations
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment
from PIL import Image, ImageDraw

from preprocessing.prepare_rgb_pilot import contact_sheet

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'sender/Testing'))
from check_frame_mapping import reconstruct_payload, check_mapping


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def review_records(observations):
    records = []
    for filename, value in observations['frames'].items():
        rows = value['rows']
        if len(rows) != 8 or any(len(row) != 8 or set(row)-set('01234567') for row in rows):
            raise ValueError('Visual review must contain exactly 8x8 symbols 0..7: '+filename)
        if value['visual_role'] not in ('START', 'DATA', 'END'):
            raise ValueError('Unknown reviewed frame role')
        records.append({'filename': filename, 'type': value['visual_role'], 'cells': ''.join(rows)})
    return records


def score_candidate(observed, reference):
    if len(reference) < len(observed):
        return None
    costs = np.array([[sum(a!=b for a,b in zip(o['cells'], r['cells']))
                       if o['type']==r['type'] and len(r['cells'])==64 else 10000
                       for r in reference] for o in observed])
    left, right = linear_sum_assignment(costs)
    matches = [{'filename': observed[i]['filename'], 'reference_index': int(reference[j]['index']),
                'type': reference[j]['type'], 'symbol_differences': int(costs[i,j])}
               for i,j in zip(left,right)]
    return {'symbol_differences': int(costs[left,right].sum()), 'matches': matches}


def select_exact_candidate(candidates):
    exact = [c for c in candidates if c['symbol_differences']==0]
    if len(exact) != 1:
        raise ValueError(f'Need one unique exact reference; found {len(exact)}. Keep labels unchanged.')
    return exact[0]


def rgb_color(value):
    return tuple(255 if value & bit else 0 for bit in (4,2,1))


def render_reference(frame, destination):
    image = Image.new('RGB', (512,512))
    draw = ImageDraw.Draw(image)
    for cell, symbol in enumerate(frame['cells']):
        x,y = (cell%8)*64, (cell//8)*64
        draw.rectangle((x,y,x+63,y+63), fill=rgb_color(int(symbol)))
        draw.text((x+3,y+3), f'{cell}:{symbol}', fill='white', stroke_width=1, stroke_fill='black')
    image.save(destination)


def bit_roles(reference_frame, cell, metadata):
    if reference_frame['type'] != 'DATA':
        return ['control']*3
    corners = {p['row']*8+p['col'] for p in metadata['corner_markers']}
    clk = metadata['clk_cell']['row']*8+metadata['clk_cell']['col']
    if cell in corners: return ['marker']*3
    if cell == clk: return ['CLK']*3
    positions = [p['row']*8+p['col'] for p in metadata['payload_cells']]
    offset = positions.index(cell)*3
    sequence_bits = metadata['metadata_bits_per_data_frame']
    valid_bits = reference_frame['valid_payload_bits']
    return ['sequence' if offset+i < sequence_bits else
            ('bitstream' if offset+i-sequence_bits < valid_bits else 'padding') for i in range(3)]


def csv_save(path, rows):
    with Path(path).open('w',encoding='utf-8',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def pack_bits(bits):
    padded = list(bits)+[0]*((-len(bits))%8)
    return bytes(sum(padded[i+j]<<(7-j) for j in range(8)) for i in range(0,len(padded),8))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',type=Path,required=True)
    parser.add_argument('--observations',type=Path,required=True)
    args = parser.parse_args()
    pilot = args.pilot.resolve()
    manifest_path, labels_path = pilot/'manifest.json', pilot/'cell_labels.json'
    manifest, labels = read(manifest_path), read(labels_path)
    if any(cell['true_symbol'] is not None for f in labels['frames'].values() for cell in f['cells']):
        raise ValueError('Existing labels are not empty; refusing to overwrite reviewed work')
    observations = read(args.observations);observed = review_records(observations)
    source_frames = {Path(f['source_file']).name:f for f in manifest['frames']}
    if set(source_frames) != {r['filename'] for r in observed}:
        raise ValueError('Visual review and pilot input identities differ')
    for f in manifest['frames']:
        if digest(f['source_file']) != f['source_sha256']:
            raise ValueError('Capture changed after preprocessing')
    candidates = []
    for path in sorted((ROOT/'sim').glob('sender_frames*/**/*_frames.jsonl')):
        metadata_path = path.with_name(path.name.replace('_frames.jsonl','_frames_manifest.json'))
        metadata = read(metadata_path)
        if metadata.get('symbol_mode')!='rgb' or (metadata['rows'],metadata['cols'])!=(8,8):
            continue
        reference = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        score = score_candidate(observed,reference)
        if score is not None:
            candidates.append({'reference_file':path.relative_to(ROOT).as_posix(), 'manifest_file':metadata_path.relative_to(ROOT).as_posix(),
                               'reference_frames':len(reference),**score})
    candidates.sort(key=lambda c:(c['symbol_differences'],c['reference_file']))
    selected = select_exact_candidate(candidates)
    reference_path = ROOT/selected['reference_file'];metadata_path = ROOT/selected['manifest_file']
    metadata = read(metadata_path)
    reference = {int(r['index']):r for r in map(json.loads,reference_path.read_text().splitlines())}
    # Reconstruct bits from the independently reviewed capture-symbol strings,
    # not from the candidate's reference cells.
    observed_by_name = {o['filename']:o for o in observed}
    observed_reference_order = []
    for match in sorted(selected['matches'],key=lambda m:m['reference_index']):
        r = dict(reference[match['reference_index']]);r['cells']=observed_by_name[match['filename']]['cells']
        observed_reference_order.append(r)
    data_frames = [r for r in observed_reference_order if r['type']=='DATA']
    ok,message,bits = reconstruct_payload(data_frames,metadata)
    if not ok: raise ValueError(message)
    useful_bits = bits[:metadata['input_bitstream_bits']]
    if any(bits[metadata['input_bitstream_bits']:]): raise ValueError('Nonzero final frame padding')
    recovered = pack_bits(useful_bits)
    raw_name = Path(metadata['source_bitstream']).name
    streams = list((ROOT/'sim').glob('sender_bitstreams*/'+raw_name))
    if len(streams)!=1:raise ValueError('Cannot uniquely locate sender raw stream')
    stream = streams[0]
    if recovered != stream.read_bytes():raise ValueError('Reviewed capture bits differ from raw bitstream')
    ok,message = check_mapping(stream,reference_path,metadata_path)
    if not ok:raise ValueError(message)
    output = pilot/'labeling';(output/'reference_images').mkdir(parents=True,exist_ok=True)
    backups = output/'backups';backups.mkdir(exist_ok=True)
    for path in (manifest_path,labels_path):
        backup = backups/(path.stem+'.before_reference'+path.suffix)
        if backup.exists():raise ValueError('Previous labeling backup already exists; refusing overwrite')
        backup.write_bytes(path.read_bytes())
    source_info = {'reference_file':selected['reference_file'],'reference_sha256':digest(reference_path),
        'reference_manifest_file':selected['manifest_file'],'reference_manifest_sha256':digest(metadata_path),
        'source_bitstream_file':stream.relative_to(ROOT).as_posix(),'source_bitstream_sha256':digest(stream),
        'observations_file':args.observations.resolve().relative_to(ROOT).as_posix(),'observations_sha256':digest(args.observations),
        'method':'Unique exact sender-pattern match plus assistant visual review of all cells',
        'capture_timestamps_available':False}
    labels['ground_truth_status']='sender_reference_and_visual_review'
    labels['truth_source']=source_info
    samples = list(csv.DictReader((pilot/'cell_rgb_samples.csv').open()))
    sample_lookup = {(r['source_key'],int(r['cell'])):r for r in samples}
    labeled_rows=[];mapping=[];review_paths=[]
    for match in sorted(selected['matches'],key=lambda m:m['reference_index']):
        frame=source_frames[match['filename']];key=frame['source_key'];r=reference[match['reference_index']]
        entry=labels['frames'][key]
        entry.update({'optical_frame_index':r['index'],'frame_role':r['type'],'reference_sequence':r['sequence'],
            'reference_clk':r['clk'],'reference_pattern_exact_match':True})
        frame.update({'reference_frame_index':r['index'],'reference_frame_role':r['type'],'reference_pattern_match':'64/64 reviewed symbols'})
        for label in entry['cells']:
            cell=label['cell'];value=int(r['cells'][cell]);roles=bit_roles(r,cell,metadata)
            label.update({'true_symbol':value,'status':'sender_reference_visual_reviewed','observed_visual_symbol':value,
                'true_R':(value>>2)&1,'true_G':(value>>1)&1,'true_B':value&1,'bit_roles_RGB':roles})
            row=dict(sample_lookup[(key,cell)])
            row.update({'true_symbol':value,'label_status':label['status'],'true_R':label['true_R'],'true_G':label['true_G'],
                'true_B':label['true_B'],'reference_frame_index':r['index'],'frame_role':r['type'],
                'reference_sequence':r['sequence'],'bit_roles_RGB':'|'.join(roles)})
            labeled_rows.append(row)
        mapping.append({'source_key':key,**match,'sequence':r['sequence'],'clk':r['clk']})
        ref_image=output/'reference_images'/f'frame_{r["index"]:02d}.png';render_reference(r,ref_image)
        with Image.open(pilot/'rectified_512'/(frame['output_id']+'.png')) as image:
            observed_image=image.convert('RGB').resize((384,384))
        with Image.open(ref_image) as image: expected=image.resize((384,384),Image.Resampling.NEAREST)
        panel=Image.new('RGB',(768,420),'#19202a');draw=ImageDraw.Draw(panel)
        draw.text((8,8),f'Capture: {match["filename"]}',fill='white')
        draw.text((392,8),f'Sender {r["index"]}: {r["type"]} / 64 matches',fill='white')
        panel.paste(observed_image,(0,36));panel.paste(expected,(384,36))
        panel_path=output/f'match_{r["index"]:02d}.png';panel.save(panel_path);review_paths.append(panel_path)
    contact_sheet(review_paths,[f'Optical reference frame {i}' for i in range(len(review_paths))],output/'reference_match_sheet.png',size=(768,420))
    data_rows=[r for r in labeled_rows if r['frame_role']=='DATA' and r['role']=='payload']
    csv_save(output/'labeled_cells.csv',labeled_rows);csv_save(output/'data_cells.csv',data_rows)
    csv_save(output/'candidate_scores.csv',[{k:c[k] for k in ('reference_file','reference_frames','symbol_differences')} for c in candidates])
    (output/'recovered_reviewed_payload.bin').write_bytes(recovered)
    write_json(output/'candidate_alignment_details.json',candidates)
    alignment={'format':'cubeocc-rgb-reference-alignment-v1','truth_source':source_info,'frames':mapping,
        'candidate_count':len(candidates),'exact_candidate_count':1,'matched_symbols':64*len(mapping),
        'runner_up_symbol_differences':candidates[1]['symbol_differences'],
        'logical_order_verified':True,'capture_timestamps_verified':False,
        'recovered_payload_bytes':len(recovered),'recovered_sha256':hashlib.sha256(recovered).hexdigest(),
        'recovered_matches_sender':True,'frame_payload_bits':metadata['payload_symbol_bits_per_data_frame'],
        'sequence_bits_per_DATA':metadata['metadata_bits_per_data_frame'],
        'bitstream_bits_per_DATA':metadata['bitstream_bits_per_data_frame'],
        'bitstream_bits_total':metadata['input_bitstream_bits'],'DATA_padding_bits':metadata['padding_payload_bits'],
        'all_cell_label_counts':dict(sorted(collections.Counter(r['true_symbol'] for r in labeled_rows).items())),
        'data_cell_label_counts':dict(sorted(collections.Counter(r['true_symbol'] for r in data_rows).items())),
        'scope':'Annotations and reference identity; not automatic color classification or an independent performance test',
        'script_sha256':digest(__file__)}
    write_json(output/'reference_alignment.json',alignment)
    manifest['truth_source']=source_info;manifest['reference_order_verified']=True
    manifest['capture_timestamps_available']=False;manifest['reference_order']=[m['source_key'] for m in mapping]
    manifest['labeling_report']='labeling/reference_alignment.json'
    # Labels are committed only after every identity, role, payload and review check succeeds.
    write_json(labels_path,labels);write_json(manifest_path,manifest)
    print(json.dumps({'candidate_count':len(candidates),'matched_symbols':alignment['matched_symbols'],
        'runner_up_differences':alignment['runner_up_symbol_differences'],'DATA_cells':len(data_rows),
        'recovered_payload_bytes':len(recovered),'reference':selected['reference_file']},indent=2))


if __name__=='__main__':
    main()
