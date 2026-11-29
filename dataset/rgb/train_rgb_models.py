"""Select RGB models on development capture groups, then evaluate frozen models.

The select/evaluate boundary prevents heldout scores influencing model selection.
All targets are reviewed sender labels; only three declared color features enter
the estimators. This is an offline float experiment, not an RTL receiver test.
"""
from __future__ import annotations

import argparse
import collections
import csv
import itertools
import json
from pathlib import Path
import platform
import warnings

import joblib
import numpy as np
import scipy
import sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.multioutput import MultiOutputClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.svm import LinearSVC

from rgb.frozen_sources import matches_frozen_source
from rgb.build_rgb_dataset import ROOT, assemble, digest, read, save_csv, write_json
from labeling.label_rgb_pilot import pack_bits

FEATURES = {'raw': ['mean_R', 'mean_G', 'mean_B'],
            'START_ratio': ['ratio_to_START_R', 'ratio_to_START_G', 'ratio_to_START_B']}
FAMILIES = ('threshold', 'svm_bits', 'svm_8class')
SEED = 42


def symbols_to_bits(symbols):
    values = np.asarray(symbols, dtype=int)
    if np.any((values < 0) | (values > 7)):
        raise ValueError('RGB symbols must be in 0..7')
    return (values[:, None] >> np.array([2, 1, 0])) & 1


def bits_to_symbols(bits):
    values = np.asarray(bits, dtype=int)
    if values.ndim != 2 or values.shape[1] != 3 or not np.isin(values, [0, 1]).all():
        raise ValueError('Need N by 3 binary RGB bits')
    return values @ np.array([4, 2, 1])


def learn_threshold(values, labels, nominal):
    """Minimize training bit errors; choose widest finite gap on a tie."""
    values, labels = np.asarray(values, float), np.asarray(labels, int)
    if len(values) != len(labels) or not len(values) or not np.isfinite(values).all():
        raise ValueError('Invalid threshold training data')
    unique = np.unique(values)
    # Finite exterior intervals also allow a constant predictor.
    bounds = np.r_[unique[0]-1, unique, unique[-1]+1]
    choices = []
    for low, high in zip(bounds[:-1], bounds[1:]):
        threshold = (low+high)/2
        errors = int(np.count_nonzero((values >= threshold) != labels))
        choices.append((errors, -(high-low), abs(threshold-nominal), threshold))
    return min(choices)[-1]


def candidate_grid():
    candidates = [{'family': 'threshold', 'features': feature, 'degree': 1, 'C': None}
                  for feature in FEATURES]
    candidates.extend({'family': family, 'features': feature, 'degree': degree, 'C': c}
                      for family, feature, degree, c in itertools.product(
                          FAMILIES[1:], FEATURES, (1, 2), (.01, .1, 1., 10.)))
    for i, config in enumerate(candidates):
        config['candidate_id'] = f'candidate_{i:02d}'
    return candidates


def feature_array(rows, config):
    columns = FEATURES[config['features']]
    values = np.array([[float(row[c]) for c in columns] for row in rows])
    if not np.isfinite(values).all():
        raise ValueError('Nonfinite input feature')
    return values


def fit_model(config, x, y):
    if set(np.unique(y)) != set(range(8)):
        raise ValueError('Training fold lacks an RGB class')
    if config['family'] == 'threshold':
        bits = symbols_to_bits(y)
        nominal = 127.5 if config['features'] == 'raw' else .5
        return {'thresholds': [learn_threshold(x[:, c], bits[:, c], nominal) for c in range(3)]}
    classifier = LinearSVC(C=config['C'], tol=1e-5, max_iter=50000, random_state=SEED, dual=False)
    if config['family'] == 'svm_bits':
        classifier = MultiOutputClassifier(classifier)
    stages = [('scale', StandardScaler())]
    if config['degree'] == 2:
        stages.append(('poly', PolynomialFeatures(2, include_bias=False)))
    stages.append(('classifier', classifier))
    pipeline = Pipeline(stages)
    with warnings.catch_warnings():
        warnings.simplefilter('error', ConvergenceWarning)
        pipeline.fit(x, symbols_to_bits(y) if config['family'] == 'svm_bits' else y)
    return pipeline


def predict(model, config, x):
    if config['family'] == 'threshold':
        return bits_to_symbols(x >= np.asarray(model['thresholds']))
    values = model.predict(x)
    return bits_to_symbols(values) if config['family'] == 'svm_bits' else values.astype(int)


def metrics(rows, predicted):
    truth = np.array([int(r['true_symbol']) for r in rows])
    predicted = np.asarray(predicted, dtype=int)
    if predicted.shape != truth.shape or len(rows) == 0:
        raise ValueError('Prediction length differs from nonempty truth')
    errors = predicted != truth
    bit_errors = symbols_to_bits(predicted) != symbols_to_bits(truth)
    roles = np.array([r['bit_roles_RGB'].split('|') for r in rows])
    if roles.shape != bit_errors.shape or not np.isin(roles, ['sequence', 'bitstream', 'padding']).all():
        raise ValueError('Unknown physical DATA bit role')
    per_role = {}
    for role in ('sequence', 'bitstream', 'padding'):
        mask = roles == role
        count = int(mask.sum())
        wrong = int(bit_errors[mask].sum())
        per_role[role] = {'bits': count, 'errors': wrong, 'BER': wrong/count if count else None}
    frames = collections.defaultdict(list)
    for i, row in enumerate(rows):
        frames[row['source_key']].append(i)
    symbol_errors = int(errors.sum())
    return {'cells': len(rows), 'symbol_errors': symbol_errors, 'SER': symbol_errors/len(rows),
            'confusion_matrix': confusion_matrix(truth, predicted, labels=list(range(8))).tolist(),
            'confusion_contract': 'Rows=true, columns=predicted, labels=0..7',
            'physical_bits': int(bit_errors.size), 'physical_bit_errors': int(bit_errors.sum()),
            'physical_BER': float(bit_errors.mean()),
            'channels_RGB': {c: {'bits': len(rows), 'errors': int(bit_errors[:, i].sum()),
                                 'BER': float(bit_errors[:, i].mean())} for i, c in enumerate('RGB')},
            'bit_roles': per_role, 'DATA_frames': len(frames),
            'DATA_frames_with_symbol_error': sum(bool(errors[idx].any()) for idx in frames.values())}


def development_folds(rows):
    if any(r['split'] != 'development' for r in rows):
        raise ValueError('Heldout row reached development cross-validation')
    groups = np.array([r['capture_group'] for r in rows])
    if len(set(groups)) < 3:
        raise ValueError('Need at least three development capture groups')
    for train, valid in LeaveOneGroupOut().split(np.zeros(len(rows)), groups=groups):
        if set(groups[train]) & set(groups[valid]):
            raise ValueError('Group leakage')
        yield train, valid


def ranking(summary):
    config = summary['config']
    family_cost = {'threshold': 0, 'svm_bits': 1, 'svm_8class': 2}
    return (summary['mean_group_SER'], summary['worst_group_SER'],
            summary['OOF']['bit_roles']['bitstream']['BER'], config['degree'],
            0 if config['features'] == 'raw' else 1, config['C'] or 0,
            family_cost[config['family']], config['candidate_id'])


def export_float(model, config):
    spec = {'format': 'cubeocc-rgb-float-v1', 'config': config, 'feature_columns': FEATURES[config['features']],
            'symbol_mapping': '4*R + 2*G + B', 'quantized': False}
    if config['family'] == 'threshold':
        return {**spec, **model, 'comparison': 'x >= threshold'}
    scaler = model.named_steps['scale']
    classifier = model.named_steps['classifier']
    powers = model.named_steps['poly'].powers_ if 'poly' in model.named_steps else np.eye(3, dtype=int)
    estimators = classifier.estimators_ if config['family'] == 'svm_bits' else [classifier]
    spec.update({'scaler_mean': scaler.mean_.tolist(), 'scaler_scale': scaler.scale_.tolist(),
                 'polynomial_powers': powers.tolist(),
                 'estimators': [{'coef': e.coef_.tolist(), 'intercept': e.intercept_.tolist(),
                                  'classes': e.classes_.tolist(), 'n_iter': int(e.n_iter_)} for e in estimators],
                 'decision': 'binary score > 0; multiclass argmax, first class on tie'})
    return spec


def predict_float(spec, x):
    config = spec['config']
    if config['family'] == 'threshold':
        return bits_to_symbols(x >= np.asarray(spec['thresholds']))
    scaled = (x-np.array(spec['scaler_mean']))/np.array(spec['scaler_scale'])
    powers = np.asarray(spec['polynomial_powers'])
    expanded = np.prod(scaled[:, None, :] ** powers[None, :, :], axis=2)
    decisions = []
    for estimator in spec['estimators']:
        scores = expanded @ np.array(estimator['coef']).T+np.array(estimator['intercept'])
        classes = np.array(estimator['classes'])
        indices = (scores[:, 0] > 0).astype(int) if len(classes) == 2 else scores.argmax(axis=1)
        decisions.append(classes[indices])
    return bits_to_symbols(np.array(decisions).T) if config['family'] == 'svm_bits' else decisions[0]


def load_verified(registry_path, combined):
    _, regenerated, integrity, _ = assemble(registry_path.resolve())
    with (combined/'data_features.csv').open(encoding='utf-8', newline='') as handle:
        rows = list(csv.DictReader(handle))
    if rows != [{k: str(v) for k, v in row.items()} for row in regenerated]:
        raise ValueError('Combined table differs from reviewed source assembly')
    if read(combined/'validation.json')['input_sha256'] != integrity['input_sha256']:
        raise ValueError('Dataset provenance changed since assembly')
    declared = {g['capture_group']: g['split'] for g in read(combined/'group_split.json')['groups']}
    if set(declared) != {r['capture_group'] for r in rows}:
        raise ValueError('Missing declared group')
    for row in rows:
        if row['split'] != declared[row['capture_group']]:
            raise ValueError('Inconsistent group split')
    if {r['split'] for r in rows} != {'development', 'heldout'}:
        raise ValueError('Need development and heldout groups')
    hashes = dict(integrity['input_sha256'])
    for name in ('data_features.csv', 'validation.json', 'group_split.json', 'feature_schema.json'):
        path = combined/name
        hashes[path.resolve().relative_to(ROOT).as_posix()] = digest(path)
    return rows, hashes


def prediction_rows(rows, predicted, family, phase):
    return [{'family': family, 'phase': phase, 'sample_id': row['sample_id'],
             'capture_group': row['capture_group'], 'source_key': row['source_key'], 'cell': row['cell'],
             'true_symbol': row['true_symbol'], 'predicted_symbol': int(value),
             'symbol_error': int(int(row['true_symbol']) != value), 'bit_roles_RGB': row['bit_roles_RGB']}
            for row, value in zip(rows, predicted)]


def select(args):
    target = args.out/'selection'
    if target.exists():
        raise ValueError('Selection output exists; use a fresh experiment directory')
    plan = args.out/'EXPERIMENT_PLAN.md'
    if not plan.exists():
        raise ValueError('Record an experiment plan before selection')
    rows, hashes = load_verified(args.registry, args.combined)
    development = [r for r in rows if r['split'] == 'development']
    y = np.array([int(r['true_symbol']) for r in development])
    summaries, predictions, folds = [], {}, []
    splits = list(development_folds(development))
    for config in candidate_grid():
        x = feature_array(development, config)
        oof = np.full(len(development), -1, dtype=int)
        fold_results = []
        for train, valid in splits:
            model = fit_model(config, x[train], y[train])
            oof[valid] = predict(model, config, x[valid])
            result = metrics([development[i] for i in valid], oof[valid])
            fold_results.append(result)
            scaler = None if config['family'] == 'threshold' else model.named_steps['scale']
            folds.append({'candidate_id': config['candidate_id'], 'validation_group': development[valid[0]]['capture_group'],
                          'train_groups': '|'.join(sorted({development[i]['capture_group'] for i in train})),
                          'train_cells': len(train), 'validation_cells': len(valid),
                          'SER': result['SER'], 'symbol_errors': result['symbol_errors'],
                          'bitstream_BER': result['bit_roles']['bitstream']['BER'],
                          'scaler_fit_cells': 0 if scaler is None else int(scaler.n_samples_seen_)})
        if np.any(oof < 0):
            raise ValueError('Some development cells have no OOF prediction')
        summary = {'config': config, 'OOF': metrics(development, oof),
                   'mean_group_SER': float(np.mean([r['SER'] for r in fold_results])),
                   'worst_group_SER': max(r['SER'] for r in fold_results)}
        summaries.append(summary)
        predictions[config['candidate_id']] = oof
        print(config['candidate_id'], config['family'], config['features'], config['degree'], config['C'],
              'OOF errors', summary['OOF']['symbol_errors'], flush=True)
    winners = {family: min((s for s in summaries if s['config']['family'] == family), key=ranking)
               for family in FAMILIES}
    preferred = min((winners[f] for f in FAMILIES[1:]), key=ranking)['config']['family']
    target.mkdir(parents=True)
    model_hashes, oof_rows = {}, []
    for family, winner in winners.items():
        config = winner['config']
        x = feature_array(development, config)
        model = fit_model(config, x, y)
        spec = export_float(model, config)
        if not np.array_equal(predict_float(spec, x), predict(model, config, x)):
            raise ValueError('Float coefficient replay differs from fitted estimator')
        joblib.dump(model, target/(family+'.joblib'))
        write_json(target/(family+'_float.json'), spec)
        for name in (family+'.joblib', family+'_float.json'):
            model_hashes[name] = digest(target/name)
        oof_rows.extend(prediction_rows(development, predictions[config['candidate_id']], family, 'development_OOF'))
    save_csv(target/'development_oof_predictions.csv', oof_rows)
    save_csv(target/'folds.csv', folds)
    save_csv(target/'candidate_scores.csv', [{'candidate_id': s['config']['candidate_id'], **s['config'],
        'mean_group_SER': s['mean_group_SER'], 'worst_group_SER': s['worst_group_SER'],
        'OOF_symbol_errors': s['OOF']['symbol_errors'], 'OOF_bitstream_BER': s['OOF']['bit_roles']['bitstream']['BER']}
        for s in sorted(summaries, key=ranking)])
    write_json(target/'candidate_details.json', summaries)
    frozen = {'format': 'cubeocc-rgb-frozen-selection-v1', 'seed': SEED, 'candidate_count': len(summaries),
              'development_cells': len(development), 'development_groups': sorted({r['capture_group'] for r in development}),
              'heldout_groups': sorted({r['capture_group'] for r in rows if r['split'] == 'heldout'}),
              'winners': winners, 'preferred_svm_family': preferred, 'model_sha256': model_hashes,
              'input_sha256': hashes, 'plan_sha256': digest(plan), 'script_sha256': digest(__file__),
              'dataset_builder_sha256': digest(ROOT/'dataset/rgb/build_rgb_dataset.py'),
              'versions': {'python': platform.python_version(), 'numpy': np.__version__, 'scipy': scipy.__version__,
                           'sklearn': sklearn.__version__, 'joblib': joblib.__version__},
              'heldout_scores_used_for_selection': False, 'float_replay_on_development': 'exact decisions',
              'OOF_scope': 'Used for tuning; not an unbiased independent generalization estimate'}
    write_json(target/'frozen_selection.json', frozen)
    print('Frozen selection:', preferred, flush=True)


def payload_recovery(rows, predicted, family, output):
    groups = sorted({r['capture_group'] for r in rows})
    recovered = []
    for group in groups:
        indices = sorted((i for i, r in enumerate(rows) if r['capture_group'] == group),
                         key=lambda i: (int(rows[i]['reference_frame_index']), int(rows[i]['cell'])))
        actual_bits, expected_bits, sequence_errors, padding_errors = [], [], 0, 0
        for i in indices:
            for got, expected, role in zip(symbols_to_bits([predicted[i]])[0],
                                            symbols_to_bits([int(rows[i]['true_symbol'])])[0],
                                            rows[i]['bit_roles_RGB'].split('|')):
                if role == 'bitstream':
                    actual_bits.append(int(got));expected_bits.append(int(expected))
                elif role == 'sequence':
                    sequence_errors += int(got != expected)
                elif role == 'padding':
                    padding_errors += int(got != expected)
        blob, expected = pack_bits(actual_bits), pack_bits(expected_bits)
        filename = family+'__'+group+'.bin'
        (output/filename).write_bytes(blob)
        recovered.append({'family': family, 'capture_group': group, 'bytes': len(blob),
                          'bitstream_bits': len(actual_bits), 'bitstream_errors': sum(a != b for a, b in zip(actual_bits, expected_bits)),
                          'payload_matches_reviewed_sender': blob == expected, 'sequence_bit_errors': sequence_errors,
                          'padding_bit_errors': padding_errors, 'file': filename,
                          'sha256': digest(output/filename),
                          'scope': 'Known DATA ordering/ROI/roles from reviewed metadata; no guard/CLK or timing receiver test'})
    return recovered


def evaluate(args):
    selected, target = args.out/'selection', args.out/'evaluation'
    if target.exists():
        raise ValueError('Evaluation exists; preserve this heldout result')
    frozen_path = selected/'frozen_selection.json'
    frozen = read(frozen_path)
    if not matches_frozen_source(__file__, frozen['script_sha256']) or frozen['plan_sha256'] != digest(args.out/'EXPERIMENT_PLAN.md'):
        raise ValueError('Training code or experiment plan changed after selection')
    for filename, expected in frozen['model_sha256'].items():
        if digest(selected/filename) != expected:
            raise ValueError('Frozen model changed')
    rows, hashes = load_verified(args.registry, args.combined)
    if hashes != frozen['input_sha256']:
        raise ValueError('Dataset changed after selection')
    heldout = [r for r in rows if r['split'] == 'heldout']
    if set(frozen['development_groups']) & {r['capture_group'] for r in heldout}:
        raise ValueError('Heldout overlaps fit groups')
    target.mkdir()
    payload_dir = target/'recovered_payloads';payload_dir.mkdir()
    results, table, recovery = {}, [], []
    for family, winner in frozen['winners'].items():
        config = winner['config'];x = feature_array(heldout, config)
        model = joblib.load(selected/(family+'.joblib'))
        predicted = predict(model, config, x)
        if not np.array_equal(predicted, predict_float(read(selected/(family+'_float.json')), x)):
            raise ValueError('Float replay differs on heldout')
        result = metrics(heldout, predicted)
        result['by_capture_group'] = {}
        for group in sorted({r['capture_group'] for r in heldout}):
            idx = [i for i, r in enumerate(heldout) if r['capture_group'] == group]
            result['by_capture_group'][group] = metrics([heldout[i] for i in idx], predicted[idx])
        results[family] = {'config': config, **result}
        table.extend(prediction_rows(heldout, predicted, family, 'heldout'))
        recovery.extend(payload_recovery(heldout, predicted, family, payload_dir))
        print(family, 'heldout errors', result['symbol_errors'], '/', result['cells'],
              'bitstream', result['bit_roles']['bitstream'], flush=True)
    save_csv(target/'heldout_predictions.csv', table)
    with (target/'heldout_errors.csv').open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(r for r in table if r['symbol_error'])
    write_json(target/'payload_recovery.json', recovery)
    write_json(target/'metrics.json', {'frozen_selection_sha256': digest(frozen_path),
        'preferred_svm_family_fixed_before_evaluation': frozen['preferred_svm_family'],
        'float_replay_heldout': 'exact decisions', 'models': results,
        'limitations': ['Same message across capture groups; acquisition-session independence unknown',
                        'Only reviewed DATA payload cells; START/END detection, CLK decoding and ROI failures not scored',
                        'No RTL, quantization, post-ECC, throughput, physical camera or hardware claim']})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['select', 'evaluate'])
    parser.add_argument('--registry', type=Path, required=True)
    parser.add_argument('--combined', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.stage == 'select':
        select(args)
    else:
        evaluate(args)


if __name__ == '__main__':
    main()
