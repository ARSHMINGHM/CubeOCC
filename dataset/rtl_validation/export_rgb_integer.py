"""Fold a frozen linear RGB model onto 81-pixel sums, then quantize and audit.

Selection uses development DATA and a declared global score-error budget.
Regression and synthetic boundary probes never choose the fractional precision.
No RTL classifier is instantiated or simulated by this tool.
"""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction
import itertools
from pathlib import Path

import numpy as np

from rgb.frozen_sources import matches_frozen_source
from rgb.build_rgb_dataset import ROOT, digest, read, write_json
from rgb.train_rgb_models import load_verified, metrics, payload_recovery, predict_float

SAMPLE_COUNT = 81
MAX_SUM = SAMPLE_COUNT*255
ERROR_BUDGET = 1e-4


def signed_width(low, high):
    if low > high:
        raise ValueError('Invalid signed range')
    bits = 1
    while low < -(1 << (bits-1)) or high > (1 << (bits-1))-1:
        bits += 1
    return bits


def fold_model(spec):
    config = spec['config']
    if (config['family'], config['features'], config['degree']) != ('svm_8class', 'raw', 1):
        raise ValueError('Only the frozen raw linear 8-class model is supported')
    if spec['feature_columns'] != ['mean_R', 'mean_G', 'mean_B']:
        raise ValueError('Unexpected input feature order')
    if spec['polynomial_powers'] != np.eye(3, dtype=int).tolist() or len(spec['estimators']) != 1:
        raise ValueError('Unsupported polynomial/estimator layout')
    estimator = spec['estimators'][0]
    if estimator['classes'] != list(range(8)):
        raise ValueError('Need ordered classes 0..7 for deterministic argmax')
    w, b = np.array(estimator['coef'], float), np.array(estimator['intercept'], float)
    mu, sigma = np.array(spec['scaler_mean'], float), np.array(spec['scaler_scale'], float)
    if w.shape != (8, 3) or b.shape != (8,) or mu.shape != (3,) or sigma.shape != (3,):
        raise ValueError('Unexpected coefficient shapes')
    if not all(np.isfinite(v).all() for v in (w, b, mu, sigma)) or np.any(sigma <= 0):
        raise ValueError('Invalid floating coefficients/scaler')
    return {'weights': (w/(SAMPLE_COUNT*sigma)).tolist(),
            'bias': (b-w @ (mu/sigma)).tolist(), 'sample_count': SAMPLE_COUNT,
            'formula': 'score[k] = sum_RGB dot weights[k] + bias[k]'}


def checked_sums(sums):
    values = np.asarray(sums)
    if values.ndim != 2 or values.shape[1] != 3 or not np.issubdtype(values.dtype, np.integer):
        raise ValueError('Need N by 3 integer RGB sums')
    if np.any(values < 0) or np.any(values > MAX_SUM):
        raise ValueError('RGB sum outside 0..20655')
    return values.astype(np.int64)


def float_scores(spec, sums):
    x = checked_sums(sums)/SAMPLE_COUNT
    estimator = spec['estimators'][0]
    z = (x-np.array(spec['scaler_mean']))/np.array(spec['scaler_scale'])
    return z @ np.array(estimator['coef']).T+np.array(estimator['intercept'])


def arithmetic_bounds(weights, bias):
    """Exact ranges for every product and bias,R,G,B accumulation prefix."""
    records = []
    for row, initial in zip(weights, bias):
        low = high = int(initial)
        prefix = [[low, high]]
        products = []
        for weight in row:
            product = int(weight)*MAX_SUM
            product_low, product_high = min(0, product), max(0, product)
            products.append([product_low, product_high])
            low += product_low;high += product_high
            prefix.append([low, high])
        records.append({'product_ranges_RGB': products, 'prefix_ranges_bias_RGB': prefix})
    flat_w = [int(v) for row in weights for v in row]
    coefficient_bits = signed_width(min(flat_w), max(flat_w))
    bias_bits = signed_width(min(bias), max(bias))
    # Unsigned 15-bit sums require an explicit leading zero before signed multiply.
    sum_bits = MAX_SUM.bit_length()
    product_bits = coefficient_bits+sum_bits+1
    extrema = [p for r in records for bounds in r['prefix_ranges_bias_RGB'] for p in bounds]
    accumulator_bits = max(product_bits, bias_bits, signed_width(min(extrema), max(extrema)))
    return {'sum_bits_unsigned': sum_bits, 'sum_bits_signed_zero_extended': sum_bits+1,
            'coefficient_bits_signed': coefficient_bits, 'bias_bits_signed': bias_bits,
            'product_bits_signed': product_bits, 'accumulator_bits_signed': accumulator_bits,
            'minimum_prefix_score': min(extrema), 'maximum_prefix_score': max(extrema),
            'classes': records}


def score_error_bounds(folded, weights, bias, fractional_bits):
    """Exact rational extrema for the float64 folded coefficients over the cube."""
    bounds, exact = [], []
    scale = 1 << fractional_bits
    for f_row, q_row, f_bias, q_bias in zip(folded['weights'], weights, folded['bias'], bias):
        deltas = [Fraction(int(q), scale)-Fraction.from_float(float(f)) for q, f in zip(q_row, f_row)]
        b_delta = Fraction(int(q_bias), scale)-Fraction.from_float(float(f_bias))
        low = b_delta+MAX_SUM*sum(min(d, 0) for d in deltas)
        high = b_delta+MAX_SUM*sum(max(d, 0) for d in deltas)
        absolute = max(abs(low), abs(high))
        # Round the rational bound outward and allow negligible floating replay noise.
        bounds.append(float(np.nextafter(float(absolute), np.inf))+1e-12)
        exact.append({'low': str(low), 'high': str(high)})
    return {'absolute_per_class': bounds, 'max_absolute': max(bounds),
            'exact_folded_error_extrema_rational': exact, 'floating_replay_allowance': 1e-12}


def quantize(folded, fractional_bits):
    if not 0 <= fractional_bits <= 40:
        raise ValueError('Unsupported fractional precision')
    w = np.rint(np.array(folded['weights'])*(1 << fractional_bits))
    b = np.rint(np.array(folded['bias'])*(1 << fractional_bits))
    if not np.isfinite(w).all() or not np.isfinite(b).all() or max(np.abs(w).max(), np.abs(b).max()) >= 2**60:
        raise ValueError('Quantized coefficient too large for safe integer reference')
    weights, bias = w.astype(np.int64).tolist(), b.astype(np.int64).tolist()
    bounds = arithmetic_bounds(weights, bias)
    if bounds['accumulator_bits_signed'] > 62:
        raise ValueError('Proven accumulator range exceeds reference capacity')
    return {'format': 'cubeocc-rgb-integer-v1', 'sample_count': SAMPLE_COUNT, 'max_sum': MAX_SUM,
            'classes': list(range(8)), 'fractional_bits': fractional_bits,
            'rounding': 'nearest, ties to even; offline coefficients only', 'weights_RGB': weights, 'bias': bias,
            'argmax_tie': 'first/smallest class; update best only on strict greater-than',
            'runtime': 'exact signed multiply/add; no shift, divide, wrap or saturation',
            'arithmetic': bounds, 'score_error_bound': score_error_bounds(folded, weights, bias, fractional_bits)}


def integer_scores(model, sums):
    values = checked_sums(sums)
    weights, bias = np.asarray(model['weights_RGB']), np.asarray(model['bias'])
    if weights.shape != (8, 3) or bias.shape != (8,) or not all(np.issubdtype(a.dtype, np.integer) for a in (weights, bias)):
        raise ValueError('Malformed integer coefficients')
    required = arithmetic_bounds(weights.tolist(), bias.tolist())
    if required != model['arithmetic'] or required['accumulator_bits_signed'] > 62:
        raise ValueError('Arithmetic width/range contract differs from coefficients')
    if (model['sample_count'], model['max_sum'], model['classes']) != (SAMPLE_COUNT, MAX_SUM, list(range(8))):
        raise ValueError('Incompatible sampling/class contract')
    return values @ weights.astype(np.int64).T+bias.astype(np.int64)


def as_sums(rows):
    return np.array([[int(r['sum_'+c]) for c in 'RGB'] for r in rows], dtype=np.int64)


def source_inputs(args):
    selected = args.float_experiment/'selection'
    frozen_path = selected/'frozen_selection.json'
    frozen = read(frozen_path)
    if frozen['preferred_svm_family'] != 'svm_8class':
        raise ValueError('Frozen preferred family differs')
    spec_path = selected/'svm_8class_float.json'
    if digest(spec_path) != frozen['model_sha256']['svm_8class_float.json']:
        raise ValueError('Frozen float coefficients changed')
    if not matches_frozen_source(ROOT/'dataset/rgb/train_rgb_models.py', frozen['script_sha256']):
        raise ValueError('Frozen training code changed')
    spec = read(spec_path);folded = fold_model(spec)
    rows, hashes = load_verified(args.registry, args.combined)
    if hashes != frozen['input_sha256']:
        raise ValueError('Dataset differs from the frozen float experiment')
    hashes.update({spec_path.resolve().relative_to(ROOT).as_posix(): digest(spec_path),
                   frozen_path.resolve().relative_to(ROOT).as_posix(): digest(frozen_path)})
    return rows, spec, folded, hashes


def save_rows(path, rows, fields):
    with Path(path).open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader();writer.writerows(rows)


def select(args):
    target = args.out/'selection'
    if target.exists():
        raise ValueError('Integer selection exists; use a fresh output version')
    plan = args.out/'EXPERIMENT_PLAN.md'
    if not plan.exists():
        raise ValueError('Record a precision-selection plan first')
    rows, spec, folded, hashes = source_inputs(args)
    development = [r for r in rows if r['split'] == 'development']
    sums = as_sums(development)
    reference = float_scores(spec, sums).argmax(axis=1)
    sweep, choices = [], []
    for precision in range(8, 33):
        model = quantize(folded, precision)
        mismatches = int(np.count_nonzero(integer_scores(model, sums).argmax(axis=1) != reference))
        bound = model['score_error_bound']['max_absolute']
        eligible = mismatches == 0 and bound <= ERROR_BUDGET
        sweep.append({'fractional_bits': precision, 'development_cells': len(development),
                      'development_float_disagreements': mismatches, 'global_max_score_error_bound': bound,
                      'coefficient_bits': model['arithmetic']['coefficient_bits_signed'],
                      'bias_bits': model['arithmetic']['bias_bits_signed'],
                      'accumulator_bits': model['arithmetic']['accumulator_bits_signed'], 'eligible': eligible})
        if eligible:
            choices.append(model)
    if not choices:
        raise ValueError('No precision meets declared score budget and development decision agreement')
    model = choices[0]
    target.mkdir()
    write_json(target/'folded_float.json', folded)
    write_json(target/'integer_model.json', model)
    save_rows(target/'precision_sweep.csv', sweep, list(sweep[0]))
    write_json(target/'frozen_integer_selection.json', {'format': 'cubeocc-rgb-integer-selection-v1',
        'model_sha256': digest(target/'integer_model.json'), 'folded_sha256': digest(target/'folded_float.json'),
        'input_sha256': hashes, 'plan_sha256': digest(plan), 'script_sha256': digest(__file__),
        'fractional_bits': model['fractional_bits'], 'score_error_budget': ERROR_BUDGET,
        'selection_groups': sorted({r['capture_group'] for r in development}),
        'regression_or_synthetic_probes_used_for_precision_selection': False})
    print('Selected F=', model['fractional_bits'], 'widths=',
          {k: model['arithmetic'][k] for k in ('coefficient_bits_signed', 'bias_bits_signed', 'accumulator_bits_signed')},
          'max score error bound=', model['score_error_bound']['max_absolute'], flush=True)


def synthetic_sets(folded):
    axis = np.rint(np.linspace(0, MAX_SUM, 33)).astype(np.int64)
    grid = np.array(list(itertools.product(axis, repeat=3)), dtype=np.int64)
    rng = np.random.default_rng(42)
    random = rng.integers(0, MAX_SUM+1, size=(65536, 3), dtype=np.int64)
    weights, bias = np.array(folded['weights']), np.array(folded['bias'])
    boundary = []
    for left, right in itertools.combinations(range(8), 2):
        delta, initial = weights[left]-weights[right], bias[left]-bias[right]
        channel = int(np.abs(delta).argmax())
        if abs(delta[channel]) < 1e-16:
            continue
        probes = rng.integers(0, MAX_SUM+1, size=(256, 3), dtype=np.int64)
        other = [c for c in range(3) if c != channel]
        solved = -(probes[:, other] @ delta[other]+initial)/delta[channel]
        for offset in (0, 1):
            points = probes.copy()
            points[:, channel] = np.floor(solved).astype(np.int64)+offset
            boundary.extend(points[(points >= 0).all(1) & (points <= MAX_SUM).all(1)])
    return {'grid_33_cubed': grid, 'random_seed42': random,
            'pairwise_boundary_floor_ceil': np.unique(np.array(boundary, dtype=np.int64).reshape(-1, 3), axis=0)}


def compare(model, spec, sums):
    floating, integer = float_scores(spec, sums), integer_scores(model, sums)
    original_pred, integer_pred = floating.argmax(1), integer.argmax(1)
    gap = np.sort(floating, axis=1)[:, -1]-np.sort(floating, axis=1)[:, -2]
    bound = model['score_error_bound']['max_absolute']
    certified = gap > 2*bound
    mismatches = original_pred != integer_pred
    if np.any(mismatches & certified):
        raise ValueError('Integer decision differs outside proven score-error margin')
    errors = np.abs(integer/(1 << model['fractional_bits'])-floating)
    if np.any(errors > np.array(model['score_error_bound']['absolute_per_class'])+1e-12):
        raise ValueError('Observed score error exceeds the coefficient-derived bound')
    summary = {'inputs': len(sums), 'float_disagreements': int(mismatches.sum()),
               'max_observed_score_error': float(errors.max()), 'minimum_float_margin': float(gap.min()),
               'margin_certified_inputs': int(certified.sum()), 'uncertified_inputs': int((~certified).sum()),
               'disagreements_on_certified_inputs': 0}
    return summary, original_pred, integer_pred, integer, gap, certified


def export_svh(model, path):
    a = model['arithmetic']
    def literal(value, bits):
        return ('-' if value < 0 else '')+f"{bits}'sd{abs(value)}"
    lines = ['// Generated parameters only; RTL implementation/simulation is a separate step.',
             f'localparam integer RGB_SVM_FRAC_BITS = {model["fractional_bits"]};',
             f'localparam integer RGB_SVM_SAMPLE_COUNT = {SAMPLE_COUNT};',
             f'localparam integer RGB_SVM_MAX_SUM = {MAX_SUM};']
    for key, name in [('sum_bits_unsigned', 'SUM_W'), ('coefficient_bits_signed', 'WEIGHT_W'),
                      ('bias_bits_signed', 'BIAS_W'), ('product_bits_signed', 'PRODUCT_W'),
                      ('accumulator_bits_signed', 'ACC_W')]:
        lines.append(f'localparam integer RGB_SVM_{name} = {a[key]};')
    lines.append("localparam logic signed [RGB_SVM_WEIGHT_W-1:0] RGB_SVM_W [0:7][0:2] = '{")
    lines.append(',\n'.join("    '{"+', '.join(literal(v, a['coefficient_bits_signed']) for v in row)+'}' for row in model['weights_RGB'])+'\n};')
    lines.append("localparam logic signed [RGB_SVM_BIAS_W-1:0] RGB_SVM_B [0:7] = '{"+
                 ', '.join(literal(v, a['bias_bits_signed']) for v in model['bias'])+'};')
    path.write_text('\n'.join(lines)+'\n', encoding='utf-8')


def validate(args):
    target, selected = args.out/'validation', args.out/'selection'
    if target.exists():
        raise ValueError('Integer validation exists; preserve previous evidence')
    frozen_path = selected/'frozen_integer_selection.json'
    frozen = read(frozen_path)
    if not matches_frozen_source(__file__, frozen['script_sha256']) or digest(args.out/'EXPERIMENT_PLAN.md') != frozen['plan_sha256']:
        raise ValueError('Integer code/plan changed after precision selection')
    if digest(selected/'integer_model.json') != frozen['model_sha256'] or digest(selected/'folded_float.json') != frozen['folded_sha256']:
        raise ValueError('Integer parameters changed after precision selection')
    rows, spec, folded, hashes = source_inputs(args)
    if hashes != frozen['input_sha256']:
        raise ValueError('Input data/model changed after precision selection')
    model = read(selected/'integer_model.json')
    if model != quantize(folded, frozen['fractional_bits']):
        raise ValueError('Integer model does not reproduce the frozen quantization')
    target.mkdir()
    real, f_pred, q_pred, scores, margin, certified = compare(model, spec, as_sums(rows))
    if not np.array_equal(f_pred, predict_float(spec, as_sums(rows)/SAMPLE_COUNT)):
        raise ValueError('Float score reference differs from the previous exported model')
    records = []
    for i, row in enumerate(rows):
        records.append({'sample_id': row['sample_id'], 'capture_group': row['capture_group'], 'split': row['split'],
                        **{c: row[c] for c in ('sum_R', 'sum_G', 'sum_B', 'true_symbol', 'bit_roles_RGB')},
                        'float_symbol': int(f_pred[i]), 'integer_symbol': int(q_pred[i]),
                        'float_integer_disagreement': int(f_pred[i] != q_pred[i]), 'float_margin': float(margin[i]),
                        'margin_certified': bool(certified[i]), **{f'score_{c}': int(scores[i, c]) for c in range(8)}})
    save_rows(target/'real_predictions.csv', records, list(records[0]))
    summary = {'real_DATA': real, 'by_split': {}, 'synthetic': {},
               'frozen_selection_sha256': digest(frozen_path), 'model_sha256': digest(selected/'integer_model.json')}
    for split in ('development', 'heldout'):
        idx = [i for i, r in enumerate(rows) if r['split'] == split]
        summary['by_split'][split] = {'float': metrics([rows[i] for i in idx], f_pred[idx]),
                                      'integer': metrics([rows[i] for i in idx], q_pred[idx]),
                                      'float_disagreements': int(np.count_nonzero(f_pred[idx] != q_pred[idx])),
                                      'scope': 'Final fitted model: development is in-sample; heldout is previously seen regression'}
    disagreement_fields = ['set', 'sum_R', 'sum_G', 'sum_B', 'float_symbol', 'integer_symbol', 'float_margin', 'margin_certified']
    disagreements = []
    vector_sets = [('real_DATA', as_sums(rows), q_pred, scores)]
    for name, values in synthetic_sets(folded).items():
        result, fp, qp, qs, gaps, cert = compare(model, spec, values)
        summary['synthetic'][name] = result
        for i in np.flatnonzero(fp != qp):
            disagreements.append({'set': name, 'sum_R': int(values[i, 0]), 'sum_G': int(values[i, 1]),
                'sum_B': int(values[i, 2]), 'float_symbol': int(fp[i]), 'integer_symbol': int(qp[i]),
                'float_margin': float(gaps[i]), 'margin_certified': bool(cert[i])})
        vector_sets.append((name, values, qp, qs))
    # Keep every real disagreement alongside synthetic cases, even if the selected development portion agreed.
    for i in np.flatnonzero(f_pred != q_pred):
        disagreements.append({'set': 'real_DATA', **{k: records[i][k] for k in disagreement_fields[1:]}})
    save_rows(target/'all_float_integer_disagreements.csv', disagreements, disagreement_fields)
    export_svh(model, target/'rgb_svm_integer_params.svh')
    width = model['arithmetic']['accumulator_bits_signed'];digits = (width+3)//4
    mask = (1 << width)-1
    vector_count = 0
    with (target/'test_vectors.mem').open('w', encoding='ascii') as handle:
        for _, values, predicted, result in vector_sets:
            for sums, label, score in zip(values, predicted, result):
                handle.write(' '.join([*(f'{int(v):04x}' for v in sums), f'{int(label):x}',
                                       *(f'{int(v)&mask:0{digits}x}' for v in score)])+'\n')
                vector_count += 1
    write_json(target/'vector_schema.json', {'vectors': vector_count, 'fields': ['sum_R', 'sum_G', 'sum_B', 'integer_symbol']+
        [f'integer_score_{i}' for i in range(8)], 'radix': 'hex', 'sum_width': 15, 'symbol_width': 3,
        'score_width': width, 'score_encoding': 'two complement in exactly score_width bits; leading hex padding zero',
        'set_order': [{'set': name, 'count': len(values)} for name, values, _, _ in vector_sets],
        'scope': 'Classifier input sums and expected output scores/symbol; not camera/ROI/protocol vectors'})
    payload_dir = target/'recovered_payloads';payload_dir.mkdir()
    idx = [i for i, r in enumerate(rows) if r['split'] == 'heldout']
    write_json(target/'payload_recovery.json', payload_recovery([rows[i] for i in idx], q_pred[idx], 'integer', payload_dir))
    summary.update({'vector_count': vector_count, 'score_error_bound': model['score_error_bound'],
                    'arithmetic': model['arithmetic'], 'RTL_executed': False})
    write_json(target/'summary.json', summary)
    print({k: summary[k] for k in ('real_DATA', 'synthetic', 'vector_count')}, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['select', 'validate'])
    parser.add_argument('--float-experiment', type=Path, required=True)
    parser.add_argument('--registry', type=Path, required=True)
    parser.add_argument('--combined', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.stage == 'select':
        select(args)
    else:
        validate(args)


if __name__ == '__main__':
    main()
