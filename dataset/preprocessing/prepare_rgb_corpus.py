"""Rectify the full RGB corpus with explicit geometry and visual QA artifacts."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from rgb.build_rgb_dataset import ROOT, digest, read, write_json
from preprocessing.prepare_monitor_capture import warp_image
from preprocessing.prepare_rgb_pilot import source_overlay


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidates', type=Path, required=True)
    parser.add_argument('--known-registry', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise ValueError('Output exists')
    known = {}
    for group in read(args.known_registry)['groups']:
        pilot = ROOT/group['pilot']
        for frame in read(pilot/'manifest.json')['frames']:
            known[frame['source_key']] = (frame, pilot)
    args.out.mkdir(parents=True)
    (args.out/'rgb').mkdir();(args.out/'qa').mkdir()
    records = [];sheets = {}
    for index, record in enumerate(read(args.candidates)):
        source = Path(record['file'])
        if digest(source) != record['sha256']:
            raise ValueError('Source changed during geometry preparation')
        key = record['source_key'];group, filename = key.split('/')
        if key in known:
            frame, pilot = known[key]
            quad = np.array([frame['outer_corners'][c] for c in ('tl','tr','br','bl')])
            method = 'reuse_reviewed_pilot';threshold = None
        else:
            option = min(record['options'], key=lambda o:o['threshold'])
            quad = np.array(option['quad']);method=option['method'];threshold=option['threshold']
        with Image.open(source) as original:
            image = original.convert('RGB')
        canonical = warp_image(image,quad,160,120)
        output = args.out/'rgb'/f'{index:03d}.png';canonical.save(output)
        records.append({'source_key':key,'source_file':str(source),'source_sha256':record['sha256'],
            'source_size':list(image.size),'quad':quad.tolist(),'geometry_method':method,'threshold':threshold,
            'geometry_review':'prior_review' if key in known else 'pending',
            'canonical_file':output.resolve().relative_to(ROOT).as_posix(),'canonical_sha256':digest(output)})
        sheet = sheets.setdefault(group,Image.new('RGB',(1536,500),'#1b2430'))
        n = sum(r['source_key'].startswith(group+'/') for r in records)-1
        draw=ImageDraw.Draw(sheet);draw.text((n*256+4,4),filename[:35],fill='white')
        overlay=ImageOps.contain(source_overlay(image,quad),(250,210))
        sheet.paste(overlay,(n*256+(256-overlay.width)//2,25+(210-overlay.height)//2))
        sheet.paste(canonical.resize((256,256)),(n*256,244))
        if n==5:
            sheet.save(args.out/'qa'/(group+'.png'))
            print(group,flush=True)
    write_json(args.out/'manifest.json',{'frames':records,'script_sha256':digest(__file__),
        'candidate_sha256':digest(args.candidates),'known_registry_sha256':digest(args.known_registry),
        'geometry_review_scope':'Review status must be recorded separately from automatic preparation.'})


if __name__=='__main__':main()
