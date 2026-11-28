"""Assemble reviewed RGB captures without fitting or evaluating a classifier.

The registry explicitly selects one reviewed attempt per original capture group.
Keep provenance/labels separate from the declared input feature columns.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

from prepare_rgb_pilot import MASK
from label_rgb_pilot import bit_roles

ROOT = Path(__file__).resolve().parents[1]
CHANNELS = ('R', 'G', 'B')
FEATURES = [f'mean_{c}' for c in CHANNELS]
CALIBRATED_FEATURES = [f'ratio_to_START_{c}' for c in CHANNELS]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def validate_groups(groups, root=ROOT):
    if not groups:
        raise ValueError('No capture groups')
    names, pilots = set(), set()
    for group in groups:
        name = group['capture_group']
        pilot = str((Path(root)/group['pilot']).resolve())
        if name in names or pilot in pilots:
            raise ValueError('Duplicate capture group or pilot; variants must stay in one group')
        if group['split'] not in ('development', 'heldout'):
            raise ValueError('Unknown group split')
        names.add(name)
        pilots.add(pilot)


def register_image(seen, fingerprint, group, kind):
    previous = seen.get((kind, fingerprint))
    if previous is not None and previous != group:
        raise ValueError(f'Duplicate {kind} image across capture groups: {previous}, {group}')
    seen[(kind, fingerprint)] = group


def checked_measurements(row, pixels):
    cell = int(row['cell'])
    r, c = divmod(cell, 8)
    if not 0 <= cell < 64 or (int(row['row']), int(row['col'])) != (r, c):
        raise ValueError('Invalid cell coordinates')
    sample = pixels[r*15:(r+1)*15, c*20:(c+1)*20][MASK].astype(np.int64)
    if int(row['sample_count']) != len(sample):
        raise ValueError('Sampling count changed')
    for i, channel in enumerate(CHANNELS):
        if int(row[f'sum_{channel}']) != int(sample[:, i].sum()):
            raise ValueError('Stored sum differs from current rectified RGB image')
        if abs(float(row[f'mean_{channel}']) - float(sample[:, i].mean())) > 1e-9:
            raise ValueError('Stored mean differs from current rectified RGB image')


def assemble(registry_path, root=ROOT):
    registry_path, root = Path(registry_path), Path(root)
    registry = read(registry_path)
    groups = registry['groups']
    validate_groups(groups, root)
    rows, group_stats, image_records, inputs = [], [], [], {}
    seen_images, identities = {}, set()

    def track(path):
        path = Path(path)
        value = digest(path)
        inputs[path.relative_to(root).as_posix()] = value
        return value

    track(registry_path)
    for group in groups:
        name = group['capture_group']
        pilot = root/group['pilot']
        manifest = read(pilot/'manifest.json')
        labels = read(pilot/'cell_labels.json')
        alignment = read(pilot/'labeling/reference_alignment.json')
        if manifest['errors'] or labels['ground_truth_status'] != 'sender_reference_and_visual_review':
            raise ValueError('Incomplete preprocessing or unreviewed labels: '+name)
        if Path(manifest['input_dir']).name != name:
            raise ValueError('Capture group does not match source directory')
        if manifest['output_size'] != [160, 120] or manifest['channel_order'] != 'RGB':
            raise ValueError('Incompatible feature geometry')
        if manifest['color_correction'] != 'none' or manifest['denoise'] != 'bypass':
            raise ValueError('Unexpected photometric preprocessing')
        if alignment['exact_candidate_count'] != 1 or not alignment['recovered_matches_sender']:
            raise ValueError('Missing unique exact reference or recovered payload')
        truth = labels['truth_source']
        if truth != manifest['truth_source'] or truth != alignment['truth_source']:
            raise ValueError('Conflicting truth provenance')
        for field in ('reference', 'reference_manifest', 'source_bitstream', 'observations'):
            if track(root/truth[field+'_file']) != truth[field+'_sha256']:
                raise ValueError('Changed truth input: '+field)
        for filename in ('manifest.json', 'cell_labels.json', 'cell_rgb_samples.csv',
                         'labeling/labeled_cells.csv', 'labeling/reference_alignment.json'):
            track(pilot/filename)
        recovered = pilot/'labeling/recovered_reviewed_payload.bin'
        if track(recovered) != truth['source_bitstream_sha256']:
            raise ValueError('Recovered payload changed')
        reference = {int(f['index']): f for f in
                     map(json.loads, (root/truth['reference_file']).read_text().splitlines())}
        metadata = read(root/truth['reference_manifest_file'])
        with (pilot/'labeling/labeled_cells.csv').open(newline='', encoding='utf-8') as handle:
            samples = list(csv.DictReader(handle))
        by_key = collections.defaultdict(list)
        for sample in samples:
            by_key[sample['source_key']].append(sample)
        frame_keys = {f['source_key'] for f in manifest['frames']}
        if set(by_key) != frame_keys or set(labels['frames']) != frame_keys:
            raise ValueError('CSV, labels and manifest frame identities differ')
        starts = [f for f in labels['frames'].values() if f['frame_role'] == 'START']
        if len(starts) != 1:
            raise ValueError('Need exactly one reviewed START for per-capture calibration')
        white = {}
        for key, frame in labels['frames'].items():
            if frame['frame_role'] == 'START':
                white = {int(s['cell']): {c: float(s[f'mean_{c}']) for c in CHANNELS} for s in by_key[key]}
        if any(value <= 0 for cell in white.values() for value in cell.values()):
            raise ValueError('Zero START reference')
        before = len(rows)
        for frame in manifest['frames']:
            key = frame['source_key']
            if frame['geometry_review'] not in ('assistant_visual_checked', 'assistant_visual_checked_inferred_BR',
                                               'assistant_visual_reviewed_source_and_grid'):
                raise ValueError('Geometry review pending: '+key)
            if track(frame['source_file']) != frame['source_sha256']:
                raise ValueError('Source image changed after review')
            if not key.startswith(name+'/'):
                raise ValueError('Invalid source key')
            canonical = pilot/'rgb_160x120'/(frame['output_id']+'.png')
            canonical_sha = track(canonical)
            with Image.open(canonical) as image:
                if image.mode != 'RGB' or image.size != (160, 120):
                    raise ValueError('Rectified image contract changed')
                pixels = np.asarray(image)
            pixel_sha = hashlib.sha256(pixels.tobytes()).hexdigest()
            register_image(seen_images, frame['source_sha256'], name, 'source_bytes')
            register_image(seen_images, pixel_sha, name, 'rectified_pixels')
            image_records.append({'source_key': key, 'capture_group': name, 'split': group['split'],
                                  'source_sha256': frame['source_sha256'],
                                  'rectified_file_sha256': canonical_sha, 'rectified_pixel_sha256': pixel_sha})
            entry = labels['frames'][key]
            if entry['source_sha256'] != frame['source_sha256']:
                raise ValueError('Label source hash differs from manifest')
            truth_cells = {c['cell']: c for c in entry['cells']}
            frame_rows = by_key[key]
            if len(frame_rows) != 64 or {int(s['cell']) for s in frame_rows} != set(range(64)):
                raise ValueError('Missing or duplicated cell')
            if len(truth_cells) != 64:
                raise ValueError('Incomplete cell truth')
            expected = reference[int(entry['optical_frame_index'])]
            if expected['type'] != entry['frame_role']:
                raise ValueError('Reference role mismatch')
            for sample in frame_rows:
                checked_measurements(sample, pixels)
                cell = int(sample['cell'])
                label = truth_cells[cell]
                value = label['true_symbol']
                if label['status'] != 'sender_reference_visual_reviewed' or value not in range(8):
                    raise ValueError('Pending/invalid cell label')
                if int(sample['true_symbol']) != value or int(expected['cells'][cell]) != value:
                    raise ValueError('CSV truth differs from labels/reference')
                if sample['label_status'] != label['status'] or sample['frame_role'] != entry['frame_role']:
                    raise ValueError('CSV review/role differs from labels')
                if int(sample['reference_frame_index']) != expected['index']:
                    raise ValueError('CSV reference index differs from label')
                for channel, bit in zip(CHANNELS, (2, 1, 0)):
                    if int(sample[f'true_{channel}']) != ((value >> bit) & 1):
                        raise ValueError('CSV binary target differs from symbol')
                if label['bit_roles_RGB'] != bit_roles(expected, cell, metadata):
                    raise ValueError('Label bit roles differ from sender metadata')
                roles = '|'.join(label['bit_roles_RGB'])
                expected_role = 'marker' if cell in (0, 7, 56, 63) else ('CLK' if cell == 1 else 'payload')
                if sample['bit_roles_RGB'] != roles or sample['role'] != expected_role:
                    raise ValueError('Bit or geometric role mismatch')
                identity = key+f':{cell:02d}'
                if identity in identities:
                    raise ValueError('Duplicate sample identity')
                identities.add(identity)
                row = {'sample_id': identity, 'capture_group': name, 'split': group['split'],
                       'condition': group['condition'], 'source_sha256': frame['source_sha256'],
                       'rectified_sha256': canonical_sha, **sample,
                       'reference_file': truth['reference_file'], 'reference_sha256': truth['reference_sha256']}
                for channel in CHANNELS:
                    row[f'START_mean_{channel}'] = white[cell][channel]
                    row[f'ratio_to_START_{channel}'] = float(sample[f'mean_{channel}'])/white[cell][channel]
                rows.append(row)
        selected = [r for r in rows[before:] if r['frame_role'] == 'DATA' and r['role'] == 'payload']
        group_stats.append({**group, 'frames': len(manifest['frames']), 'all_cells': len(rows)-before,
                            'DATA_cells': len(selected),
                            'DATA_class_counts': dict(sorted(collections.Counter(int(r['true_symbol']) for r in selected).items()))})
    data = [r for r in rows if r['frame_role'] == 'DATA' and r['role'] == 'payload']
    stats = {'format': 'cubeocc-rgb-combined-v1', 'capture_groups': len(groups),
             'images': len(image_records), 'all_cells': len(rows), 'DATA_cells': len(data),
             'groups': group_stats, 'pending_images': registry.get('pending_images', []),
             'excluded_attempts': registry.get('excluded_attempts', []),
             'DATA_class_counts': dict(sorted(collections.Counter(int(r['true_symbol']) for r in data).items())),
             'DATA_bit_role_counts': dict(collections.Counter(role for r in data for role in r['bit_roles_RGB'].split('|'))),
             'split_DATA_cells': dict(collections.Counter(r['split'] for r in data)),
             'source_and_rectified_exact_duplicates_across_groups': 0,
             'scope': 'Reviewed dataset integrity; no automatic classifier accuracy, new payload, timestamp or hardware claim',
             'script_sha256': digest(__file__), 'input_sha256': inputs}
    return rows, data, stats, image_records


def save_csv(path, rows):
    if not rows:
        raise ValueError('No rows')
    with Path(path).open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists() and any(args.out.iterdir()):
        raise ValueError('Output is not empty; preserve existing dataset version')
    rows, data, stats, images = assemble(args.registry.resolve())
    args.out.mkdir(parents=True, exist_ok=True)
    save_csv(args.out/'all_cells.csv', rows)
    save_csv(args.out/'data_features.csv', data)
    write_json(args.out/'validation.json', stats)
    write_json(args.out/'image_provenance.json', images)
    write_json(args.out/'group_split.json', {'groups': [
        {k: g[k] for k in ('capture_group', 'split', 'condition')} for g in stats['groups']],
        'policy': read(args.registry)['split_policy'],
        'within_development_validation': 'Use capture_group as the validation group; never random cells/images.',
        'heldout_use': 'Evaluate only after feature/model/parameter selection within development groups.'})
    write_json(args.out/'feature_schema.json', {
        'raw_feature_columns': FEATURES, 'optional_START_ratio_columns': CALIBRATED_FEATURES,
        'raw_integer_columns': [f'sum_{c}' for c in CHANNELS],
        'sum_contract': '81 samples, center (10,7), radius 5 in each 20x15 cell; three shared RGB coordinates.',
        'calibration_contract': 'Same capture START, same cell, per-channel mean; no clipping or fit across groups.',
        'target': 'true_symbol', 'binary_targets': ['true_R', 'true_G', 'true_B'],
        'group_column': 'capture_group', 'split_column': 'split',
        'metadata_warning': 'Use only declared features. IDs, cell/row/col, frame index, sequence, roles, labels and reference fields must not be classifier inputs: every capture repeats one message.',
        'model_status': 'Not trained; scaling/model selection must use development groups only.'})
    print(json.dumps({k: stats[k] for k in ('capture_groups', 'images', 'all_cells', 'DATA_cells', 'split_DATA_cells')}, indent=2))


if __name__ == '__main__':
    main()
