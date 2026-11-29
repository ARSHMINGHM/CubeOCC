"""Verify recorded RTL pixel-to-symbol results and report reviewed-label errors."""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

import numpy as np

from rgb.build_rgb_dataset import ROOT, assemble, digest, read, save_csv, write_json
from rgb.train_rgb_models import metrics, payload_recovery


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', type=Path, required=True)
    parser.add_argument('--vectors', type=Path, required=True)
    parser.add_argument('--run-dir', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise ValueError('Checked results exist; choose a fresh result directory')
    manifest = read(args.vectors/'manifest.json')
    for filename, field in [('pixels.mem', 'pixels_sha256'), ('cells.mem', 'cells_sha256')]:
        if digest(args.vectors/filename) != manifest[field]:
            raise ValueError('Vector artifact changed: '+filename)
    rows, _, integrity, _ = assemble(args.registry.resolve())
    if integrity['input_sha256'] != manifest['input_sha256']:
        raise ValueError('Reviewed dataset changed after fixture generation')
    log = (args.run_dir/'full_run.log').read_text(errors='replace')
    match = re.search(r'PASS rgb_frame_sampler frames=(\d+) pixels=(\d+) cells=(\d+) scores=(\d+) output_stalls=(\d+) input_blocked=(\d+) source_bubbles=(\d+)', log)
    if not match or re.search(r'(Fatal:|ERROR:)', log):
        raise ValueError('Full simulation did not pass')
    names = ['frames', 'pixels', 'cells', 'scores', 'output_stalls', 'input_blocked', 'source_bubbles']
    coverage = dict(zip(names, map(int, match.groups())))
    count = len(manifest['frames'])
    if any(coverage[k] != count*v for k, v in [('frames', 1), ('pixels', 19200), ('cells', 64), ('scores', 512)]):
        raise ValueError('Incomplete simulation counts')
    with (args.run_dir/'rtl_cells.csv').open(newline='') as handle:
        actual = list(csv.DictReader(handle))
    with (args.vectors/'cells.mem').open() as handle:
        expected = [list(map(lambda s: int(s, 16), line.split())) for line in handle]
    if len(actual) != count*64 or len(expected) != len(actual):
        raise ValueError('Missing/duplicate cell rows')
    predictions = {}
    for index, (record, reference) in enumerate(zip(actual, expected)):
        if (int(record['frame']), int(record['cell'])) != divmod(index, 64):
            raise ValueError('Cell row ordering differs')
        signed_scores = [value-(1 << 33) if value & (1 << 32) else value for value in reference[4:]]
        observed = [int(record[c]) for c in ['sum_R', 'sum_G', 'sum_B', 'symbol']+[f'score_{i}' for i in range(8)]]
        if observed != reference[:4]+signed_scores:
            raise ValueError('Recorded sums, class or scores differ at row '+str(index))
        source = manifest['frames'][index//64]['source_key']
        predictions[(source, index%64)] = observed[3]
    with (args.run_dir/'rtl_frames.csv').open(newline='') as handle:
        frames = list(csv.DictReader(handle))
    if len(frames) != count:
        raise ValueError('Frame result count differs')
    for index, (record, reference) in enumerate(zip(frames, manifest['frames'])):
        if int(record['frame']) != index or int(record['symbols_hex'], 16) != int(reference['packed_symbols_hex'], 16):
            raise ValueError('Frame result packing differs')
        packed = int(record['symbols_hex'], 16)
        for cell in range(64):
            if (packed >> (3*cell)) & 7 != predictions[(reference['source_key'], cell)]:
                raise ValueError('Packed word differs from recorded cell class')
    errors = []
    role_counts = {}
    for row in rows:
        got = predictions[(row['source_key'], int(row['cell']))]
        frame_role = row['frame_role']
        role_counts.setdefault(frame_role, {'cells': 0, 'symbol_errors': 0})
        role_counts[frame_role]['cells'] += 1
        role_counts[frame_role]['symbol_errors'] += int(got != int(row['true_symbol']))
        if got != int(row['true_symbol']):
            errors.append({'source_key': row['source_key'], 'frame_role': frame_role, 'cell': row['cell'],
                           'true_symbol': row['true_symbol'], 'rtl_symbol': got,
                           **{c: row[c] for c in ['sum_R', 'sum_G', 'sum_B']}})
    data_rows = [r for r in rows if r['frame_role'] == 'DATA' and r['role'] == 'payload']
    data_pred = np.array([predictions[(r['source_key'], int(r['cell']))] for r in data_rows])
    synthetic = {}
    for record in manifest['frames']:
        key = record['source_key']
        if record['synthetic']:
            got = [predictions[(key, cell)] for cell in range(64)]
            if key.endswith('/black') and got != [0]*64:
                raise ValueError('Black endpoint failed')
            if key.endswith('/white') and got != [7]*64:
                raise ValueError('White endpoint failed')
            if key.endswith('/eight_colors') and got != [(cell//8+cell%8)%8 for cell in range(64)]:
                raise ValueError('Binary RGB palette/packing failed')
            synthetic[key] = {'cells': 64, 'symbol_counts': {str(v): got.count(v) for v in sorted(set(got))}}
    args.out.mkdir(parents=True)
    if errors:
        save_csv(args.out/'label_errors.csv', errors)
    payload_dir = args.out/'recovered_payloads';payload_dir.mkdir()
    recovery = payload_recovery(data_rows, data_pred, 'rtl_frame', payload_dir)
    expected_raw = None
    for group in read(args.registry)['groups']:
        truth = read(ROOT/group['pilot']/'cell_labels.json')['truth_source']
        raw = (ROOT/truth['source_bitstream_file']).read_bytes()
        record = next(r for r in recovery if r['capture_group'] == group['capture_group'])
        if (payload_dir/record['file']).read_bytes() != raw:
            raise ValueError('RTL message differs from sender: '+group['capture_group'])
        expected_raw = len(raw)
    write_json(args.out/'payload_recovery.json', recovery)
    sources = [ROOT/'rtl/rgb_frame_sampler.sv', ROOT/'rtl/rgb_svm_classifier.sv',
               ROOT/'tb/rgb_frame_sampler_tb.sv', Path(__file__), ROOT/'dataset/rtl_validation/prepare_rgb_frame_vectors.py']
    result = {'date': '2026-11-28', 'simulator': 'Vivado XSim 2019.1', 'result': 'PASS',
        'coverage': coverage, 'real_frames': manifest['real_frames'], 'synthetic_frames': synthetic,
        'RTL_integer_sum_score_symbol_differences': 0, 'all_real_label_errors': len(errors),
        'label_counts_by_frame_role': role_counts, 'real_DATA_metrics': metrics(data_rows, data_pred),
        'recovered_groups': len(recovery), 'payload_bytes_per_group': expected_raw,
        'reset_coverage': ['partial raster at pixel 1131', 'classification in progress', 'completed stalled output'],
        'packing': manifest['frame_encoding'], 'source_sha256': {p.relative_to(ROOT).as_posix(): digest(p) for p in sources},
        'fixture_manifest_sha256': digest(args.vectors/'manifest.json'),
        'result_file_sha256': {name: digest(args.run_dir/name) for name in ['full_run.log', 'rtl_cells.csv', 'rtl_frames.csv']}}
    write_json(args.out/'result.json', result)
    print({k: result[k] for k in ['result', 'coverage', 'all_real_label_errors', 'label_counts_by_frame_role', 'recovered_groups']})


if __name__ == '__main__':
    main()
