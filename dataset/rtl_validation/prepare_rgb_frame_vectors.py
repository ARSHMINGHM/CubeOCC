"""Prepare RGB888 rasters and cell-level integer references for RTL simulation."""
from __future__ import annotations

import argparse
import collections
from pathlib import Path

import numpy as np
from PIL import Image

from rgb.build_rgb_dataset import ROOT, assemble, digest, read, write_json
from rtl_validation.export_rgb_integer import integer_scores
from rgb.train_rgb_models import metrics


def sample_sums(pixels):
    # Direct coordinate test, independent of the sampler's counters and RTL mask.
    sums = []
    for row in range(8):
        for col in range(8):
            selected = [pixels[row*15+y, col*20+x].astype(np.int64)
                        for y in range(15) for x in range(20) if (x-10)**2+(y-7)**2 <= 25]
            if len(selected) != 81:
                raise ValueError('Sample geometry changed')
            sums.append(np.sum(selected, axis=0))
    return np.array(sums, dtype=np.int64)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', type=Path, required=True)
    parser.add_argument('--integer-dir', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise ValueError('Output exists; choose a fresh vector directory')
    manifest = read(args.integer_dir/'artifact_manifest.json')['sha256']
    model_path = args.integer_dir/'selection/integer_model.json'
    if digest(model_path) != manifest['selection/integer_model.json']:
        raise ValueError('Integer reference model hash changed')
    param_path = args.integer_dir/'validation/rgb_svm_integer_params.svh'
    if digest(param_path) != manifest['validation/rgb_svm_integer_params.svh']:
        raise ValueError('RTL parameters hash changed')
    model = read(model_path)
    rows, _, integrity, _ = assemble(args.registry.resolve())
    lookup = collections.defaultdict(dict)
    for row in rows:
        lookup[row['source_key']][int(row['cell'])] = row
    items = []
    for group in read(args.registry)['groups']:
        pilot = ROOT/group['pilot']
        for frame in read(pilot/'manifest.json')['frames']:
            key = frame['source_key']
            path = pilot/'rgb_160x120'/(frame['output_id']+'.png')
            with Image.open(path) as image:
                if image.mode != 'RGB' or image.size != (160, 120):
                    raise ValueError('Expected canonical RGB 160x120 input')
                pixels = np.array(image)
            sums = sample_sums(pixels)
            for cell in range(64):
                if sums[cell].tolist() != [int(lookup[key][cell]['sum_'+c]) for c in 'RGB']:
                    raise ValueError('Pixel sampling disagrees with reviewed cell table')
            items.append({'source_key': key, 'pixels': pixels, 'source_png': path.relative_to(ROOT).as_posix(),
                          'source_sha256': digest(path), 'sums': sums, 'synthetic': False})
    y, x = np.indices((120, 160))
    colors = ((x//20+y//15)%8).astype(np.uint8)
    synthetic = {'black': np.zeros((120, 160, 3), dtype=np.uint8),
                 'white': np.full((120, 160, 3), 255, dtype=np.uint8),
                 'eight_colors': np.stack([((colors >> bit)&1)*255 for bit in (2, 1, 0)], axis=2),
                 'pixel_ramp': np.stack([(17*x+13*y)%256, (5*x+29*y+64)%256, (3*x)^(7*y)], axis=2).astype(np.uint8)}
    for name, pixels in synthetic.items():
        items.append({'source_key': 'synthetic/'+name, 'pixels': pixels, 'sums': sample_sums(pixels), 'synthetic': True})
    args.out.mkdir(parents=True)
    records = []
    counts = collections.Counter()
    real_predictions = {}
    with (args.out/'pixels.mem').open('w', encoding='ascii') as raster, (args.out/'cells.mem').open('w', encoding='ascii') as cells:
        for item in items:
            sums = item.pop('sums');pixels = item.pop('pixels')
            scores = integer_scores(model, sums);predicted = scores.argmax(axis=1)
            packed = sum(int(value) << (3*cell) for cell, value in enumerate(predicted))
            records.append({**item, 'index': len(records), 'packed_symbols_hex': f'{packed:048x}'})
            for red, green, blue in pixels.reshape(-1, 3):
                raster.write(f'{int(red):02x}{int(green):02x}{int(blue):02x}\n')
            for cell in range(64):
                fields = [*(f'{int(v):04x}' for v in sums[cell]), f'{int(predicted[cell]):x}',
                          *(f'{int(v)&((1<<33)-1):09x}' for v in scores[cell])]
                cells.write(' '.join(fields)+'\n')
                if not item['synthetic']:
                    truth = int(lookup[item['source_key']][cell]['true_symbol'])
                    counts['real_cells'] += 1
                    counts['real_truth_errors'] += int(truth != predicted[cell])
                    real_predictions[(item['source_key'], cell)] = int(predicted[cell])
    data_rows = [r for r in rows if r['frame_role'] == 'DATA' and r['role'] == 'payload']
    data_prediction = np.array([real_predictions[(r['source_key'], int(r['cell']))] for r in data_rows])
    write_json(args.out/'manifest.json', {'format': 'cubeocc-rgb-frame-vectors-v1', 'frames': records,
        'real_frames': sum(not r['synthetic'] for r in records), 'counts': dict(counts),
        'real_DATA_metrics': metrics(data_rows, data_prediction), 'pixels_per_frame': 19200,
        'pixel_encoding': '24-bit RRGGBB, raster row-major',
        'cell_encoding': 'sum_R sum_G sum_B symbol score_0..7, hex, signed scores=33-bit two complement',
        'frame_encoding': 'cell k occupies bits 3*k +:3 in a 192-bit word',
        'input_sha256': integrity['input_sha256'], 'script_sha256': digest(__file__),
        'model_sha256': digest(model_path), 'param_sha256': digest(param_path),
        'pixels_sha256': digest(args.out/'pixels.mem'), 'cells_sha256': digest(args.out/'cells.mem')})
    print({'real_frames': sum(not r['synthetic'] for r in records), 'total_frames': len(records),
           **dict(counts), 'DATA_truth_errors': metrics(data_rows, data_prediction)['symbol_errors']})


if __name__ == '__main__':
    main()
