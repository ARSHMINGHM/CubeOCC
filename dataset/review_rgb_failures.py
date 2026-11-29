"""Prepare unlabelled cell crops and expand the recorded visual transcriptions."""
import argparse
import csv
from collections import defaultdict
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.optimize import linear_sum_assignment
from dataset_io import ROOT, digest, read, save_csv, write_json


from rgb.paths import CORPUS, OUT


def prepare():
    with (CORPUS / 'checked/per_capture.csv').open() as stream:
        groups = sorted(r['capture_group'] for r in csv.DictReader(stream)
                        if r['payload_matches_associated_sender'] == 'False')
    if len(groups) != 24:
        raise ValueError('Expected 24 failed captures')
    frames = read(CORPUS / 'final/manifest.json')['frames']
    sheets = OUT / 'review'
    sheets.mkdir(exist_ok=False, parents=True)
    columns = []
    for col, group in enumerate(groups):
        entries = [f for f in frames if f['source_key'].split('/')[0] == group]
        # The one screenshot replaces a missing numbered file. The layout is
        # for reviewing observed colours only. Sender matching is a later step.
        slots = {int(Path(f['source_key']).stem[-2:]): f for f in entries
                 if Path(f['source_key']).name.startswith('frame_')}
        for f in entries:
            if f not in slots.values():
                missing, = set(range(6)) - slots.keys()
                slots[missing] = f
        if set(slots) != set(range(6)) or len(entries) != 6:
            raise ValueError(group)
        for slot, frame in sorted(slots.items()):
            if digest(ROOT / frame['canonical_file']) != frame['canonical_sha256']:
                raise ValueError(frame['source_key'])
            columns.append(dict(column=col, slot=slot, **{k: frame[k] for k in
                                ('source_key','canonical_file','canonical_sha256')}))
    for slot in range(6):
        sheet = Image.new('RGB', (32 + 24*24, 32 + 64*14), '#323232')
        draw = ImageDraw.Draw(sheet)
        for cell in range(64):
            draw.text((4, 32+14*cell), str(cell), fill='white')
        for entry in (e for e in columns if e['slot'] == slot):
            x = 32 + entry['column']*24
            draw.text((x, 10), str(entry['column']), fill='white')
            with Image.open(ROOT / entry['canonical_file']) as im:
                for cell in range(64):
                    y0, x0 = divmod(cell, 8)
                    box = (20*x0+2, 15*y0+2, 20*x0+19, 15*y0+14)
                    sheet.paste(im.crop(box).resize((22,13)), (x,32+14*cell))
        sheet.save(sheets / f'slot_{slot}.png')
    write_json(sheets / 'layout.json', columns)


def transcribe():
    review = OUT / 'review'
    notes = read(review / 'readings.json')
    rows = []
    for entry in read(review / 'layout.json'):
        reading = notes[str(entry['slot'])]
        symbols = ''.join(reading['visual_rows'])
        if len(symbols) != 64 or set(symbols) - set('01234567?'):
            raise ValueError('Invalid central reading')
        overrides = reading['overrides'].get(str(entry['column']), {})
        for cell, value in enumerate(symbols):
            value = overrides.get(str(cell), value)
            if value not in '01234567?' or len(value) != 1:
                raise ValueError(value)
            rows.append(dict(source_key=entry['source_key'], cell=cell,
                             observed_symbol=value, canonical_sha256=entry['canonical_sha256']))
    save_csv(review / 'observations.csv', rows)


def associate():
    review = OUT / 'review'
    observed = defaultdict(dict)
    with (review / 'observations.csv').open() as stream:
        for row in csv.DictReader(stream):
            observed[row['source_key']][int(row['cell'])] = row['observed_symbol']
    candidates = []
    for path in sorted((ROOT / 'sim').glob('sender_frames*/**/*_frames.jsonl')):
        meta = read(path.with_name(path.name.replace('_frames.jsonl', '_frames_manifest.json')))
        if (meta.get('symbol_mode'), meta['rows'], meta['cols']) != ('rgb', 8, 8):
            continue
        frames = [json.loads(line) for line in path.read_text().splitlines() if line]
        if len(frames) >= 6:
            array = np.array([list(frame['cells']) for frame in frames])
            candidates.append((path, frames, array))
    summaries, matches = [], []
    for group in sorted({key.split('/')[0] for key in observed}):
        keys = sorted(k for k in observed if k.split('/')[0] == group)
        pixels = np.array([[observed[key][c] for c in range(64)] for key in keys])
        readable = pixels != '?'
        rankings = []
        for path, frames, array in candidates:
            costs = np.sum((pixels[:, None] != array) & readable[:, None], axis=2)
            left, right = linear_sum_assignment(costs)
            score = int(costs[left, right].sum())
            rankings.append((score, str(path.relative_to(ROOT)), right, frames, costs))
        rankings.sort(key=lambda t: t[:2])
        score, path, right, frames, costs = rankings[0]
        if score or rankings[1][0] == score:
            raise ValueError(f'Unresolved reference for {group}: {score}, runner-up {rankings[1][0]}')
        for i, j in enumerate(right):
            if (costs[i] == 0).sum() != 1:
                raise ValueError(f'Ambiguous optical index for {keys[i]}')
            matches.append(dict(source_key=keys[i], reference_file=path,
                                reference_index=frames[j]['index'], readable=int(readable[i].sum()),
                                ambiguous=int((~readable[i]).sum())))
        summaries.append(dict(capture_group=group, readable=int(readable.sum()),
                              ambiguous=int((~readable).sum()), mismatches=score,
                              runner_up_errors=rankings[1][0], candidates=len(candidates)))
    save_csv(review / 'associations.csv', matches)
    save_csv(review / 'per_group.csv', summaries)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    actions = dict(prepare=prepare, transcribe=transcribe, associate=associate)
    p.add_argument('action', choices=actions)
    actions[p.parse_args().action]()
