"""Evaluate exposure and colour calibration with nested capture-group validation."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import numpy as np
from scipy.stats import rankdata
from sklearn.model_selection import GroupKFold

from dataset_io import ROOT, digest, read, save_csv, write_json
from rgb.paths import CORPUS, OUT
from rgb.train_rgb_models import fit_model, metrics, symbols_to_bits


CONFIG = dict(family='svm_8class', degree=1, C=0.1)
MODES = ('raw', 'start', 'stretch', 'colour')


def frame_features(rgb, start):
    """Use only this frame's unlabelled cell means and its group's START image."""
    low, high = np.percentile(rgb, [10, 90], axis=0)
    stretch = (rgb-low) / np.maximum(high-low, 8)
    white = (rgb-low) / np.maximum(start-low, 8)
    ranks = (rankdata(rgb, axis=0, method='average') - 1) / 63
    positive = np.maximum(stretch, 0)
    chroma = positive / np.maximum(positive.sum(axis=1, keepdims=True), 0.05)
    return dict(raw=rgb, start=white, stretch=stretch,
                colour=np.column_stack([rgb, white, stretch, ranks, chroma]))


def records(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def inputs():
    manifest = read(CORPUS / 'vectors/manifest.json')
    truth = manifest['truth_source']
    reference = CORPUS / 'vectors/reference_cells.csv'
    raw = ROOT / truth['source_bitstream_file']
    if (digest(reference) != manifest['reference_cells_sha256'] or
            digest(raw) != truth['source_bitstream_sha256'] or
            digest(ROOT / truth['reference_file']) != truth['reference_sha256']):
        raise ValueError('Source evidence has changed')
    groups_by_frame = defaultdict(list)
    for row in records(reference):
        groups_by_frame[row['source_key']].append(row)
    associations = {r['source_key']: r for r in records(OUT / 'review/associations.csv')}
    observed = {(r['source_key'], int(r['cell'])): r for r in records(OUT / 'review/observations.csv')}
    if len(associations) != 144 or set(observed) != {(k, i) for k in associations for i in range(64)}:
        raise ValueError('Incomplete review')
    frames = {r['source_key']: r for r in manifest['frames']}
    if set(frames) != set(groups_by_frame) or not associations.keys() <= frames.keys():
        raise ValueError('Frame identity mismatch')
    means, starts = {}, {}
    for key, cells in groups_by_frame.items():
        if [int(r['cell']) for r in cells] != list(range(64)):
            raise ValueError(key)
        means[key] = np.array([[int(r['sum_'+c]) for c in 'RGB'] for r in cells])/81
        if cells[0]['frame_role'] == 'START':
            starts[cells[0]['capture_group']] = means[key]
        if key in associations:
            match = associations[key]
            if (match['reference_file'].replace(chr(92), '/') != truth['reference_file'] or
                    int(match['reference_index']) != frames[key]['reference_frame_index']):
                raise ValueError('Transferred frame index contradicted by review: '+key)
            for c, r in enumerate(cells):
                reading = observed[key, c]
                if (reading['canonical_sha256'] != frames[key]['canonical_sha256'] or
                        reading['observed_symbol'] not in ('?', r['true_symbol'])):
                    raise ValueError('Conflicting cell observation: '+key)
    rows, features = [], {m: [] for m in MODES}
    for key, cells in sorted(groups_by_frame.items()):
        if cells[0]['frame_role'] != 'DATA':
            continue
        per_frame = frame_features(means[key], starts[cells[0]['capture_group']])
        for cell, r in enumerate(cells):
            if r['role'] != 'payload':
                continue
            if key in associations:
                status = 'ambiguous' if observed[key, cell]['observed_symbol'] == '?' else 'readable'
            else:
                status = 'readable' if r['truth_status'] == 'independent_cell_review' else 'transfer'
            rows.append({**r, 'review': status})
            for mode in MODES:
                features[mode].append(per_frame[mode][cell])
    return rows, {m: np.array(values) for m, values in features.items()}, raw.read_bytes()


def fit(x, y, train):
    return fit_model(CONFIG, x[train], y[train])


def select(features, y, groups, train):
    # Each group's readable-cell error rate has equal weight, even where glare
    # removed many of its training labels. Ties prefer the simpler transform.
    scores = {m: [] for m in MODES}
    splits = GroupKFold(n_splits=5).split(train, groups=groups[train])
    for a, b in splits:
        learn, check = train[a], train[b]
        if set(groups[learn]) & set(groups[check]):
            raise ValueError('Inner group overlap')
        for mode, x in features.items():
            errors = fit(x, y, learn).predict(x[check]) != y[check]
            scores[mode].extend(float(errors[groups[check] == g].mean())
                                for g in np.unique(groups[check]))
    rates = {m: float(np.mean(v)) for m, v in scores.items()}
    return min(MODES, key=rates.get), rates


def message(rows, predicted, source):
    order = sorted(range(len(rows)), key=lambda i: (int(rows[i]['reference_frame_index']), int(rows[i]['cell'])))
    mask = np.array([rows[i]['bit_roles_RGB'].split('|') for i in order]) == 'bitstream'
    bits = symbols_to_bits(predicted[order])[mask]
    ref = symbols_to_bits([int(rows[i]['true_symbol']) for i in order])[mask]
    if len(bits) != 8*len(source) or np.packbits(ref).tobytes() != source:
        raise ValueError('Sender stream or bit roles changed')
    return np.packbits(bits).tobytes() == source, int((bits != ref).sum())


def evaluate(out):
    rows, features, source = inputs()
    y = np.array([int(r['true_symbol']) for r in rows])
    groups = np.array([r['capture_group'] for r in rows])
    status = np.array([r['review'] for r in rows])
    reviewed = status != 'transfer'
    readable = status == 'readable'
    reviewed_groups = np.unique(groups[reviewed])
    if len(reviewed_groups) != 31 or len(np.unique(groups)) != 60 or len(rows) != 14160:
        raise ValueError('Incomplete DATA coverage')
    old = np.array([int(r['integer_symbol']) for r in rows])
    predictions = {m: np.full(len(y), -1) for m in (*MODES, 'selected')}
    folds = []
    for g in reviewed_groups:
        train = np.flatnonzero(readable & (groups != g))
        test = groups == g
        selected, scores = select(features, y, groups, train)
        for m, x in features.items():
            predictions[m][test] = fit(x, y, train).predict(x[test])
        predictions['selected'][test] = predictions[selected][test]
        folds.append(dict(held_out=g, training_groups=len(set(groups[train])), training_cells=len(train),
                          selected=selected, inner_macro_SER=scores))
    train = np.flatnonzero(readable)
    mode, scores = select(features, y, groups, train)
    model = fit(features[mode], y, train)
    joblib.dump(dict(mode=mode, classifier=model), out / 'model.joblib')
    for m, x in features.items():
        predictions[m][~reviewed] = fit(x, y, train).predict(x[~reviewed])
    predictions['selected'][~reviewed] = predictions[mode][~reviewed]
    replay = joblib.load(out / 'model.joblib')['classifier'].predict(features[mode][~reviewed])
    if not np.array_equal(replay, predictions['selected'][~reviewed]):
        raise ValueError('Reloaded model differs')
    predictions['frozen_rtl'] = old
    summary, by_group = {}, []
    for name, p in predictions.items():
        if not np.isin(p, np.arange(8)).all():
            raise ValueError('Missing prediction')
        summary[name] = {}
        for label, mask in dict(readable=readable, ambiguous=status == 'ambiguous',
                                reviewed_groups=reviewed, transfer=~reviewed).items():
            subset = [rows[i] for i in np.flatnonzero(mask)]
            summary[name][label] = metrics(subset, p[mask])
        for g in np.unique(groups):
            idx = np.flatnonzero(groups == g)
            exact, wrong = message([rows[i] for i in idx], p[idx], source)
            by_group.append(dict(model=name, capture_group=g, scope='reviewed' if reviewed[idx[0]] else 'transfer',
                                 symbol_errors=int((p[idx] != y[idx]).sum()), message_bit_errors=wrong,
                                 exact=exact))
    save_csv(out / 'per_capture.csv', by_group)
    save_csv(out / 'predictions.csv', [dict(source_key=r['source_key'], cell=r['cell'], review=r['review'],
             target=r['true_symbol'], **{m:int(p[i]) for m,p in predictions.items()}) for i,r in enumerate(rows)])
    write_json(out / 'evaluation.json', dict(metrics=summary, folds=folds, final_mode=mode,
               final_inner_macro_SER=scores, final_training_cells=len(train),
               exact_messages={m:{s:sum(r['exact'] for r in by_group if r['model']==m and r['scope']==s)
                                  for s in ('reviewed','transfer')} for m in predictions},
               sha256={p.relative_to(ROOT).as_posix():digest(p) for p in
                       [Path(__file__).resolve(), OUT/'review/observations.csv', OUT/'review/associations.csv',
                        CORPUS/'vectors/reference_cells.csv', CORPUS/'vectors/manifest.json']}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=OUT / 'evaluation')
    destination = parser.parse_args().out.resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        parser.error('Choose a fresh output directory')
    with TemporaryDirectory(dir=destination.parent) as temporary:
        stage = Path(temporary) / 'evaluation'
        stage.mkdir()
        evaluate(stage)
        stage.rename(destination)


if __name__ == '__main__':
    main()
