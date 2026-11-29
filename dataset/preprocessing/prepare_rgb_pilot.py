"""Preserve RGB while rectifying reviewed 8x8 captures; write QA and empty labels.

Geometry only: no symbol classification, learned color correction, or filtering.
Automatic geometry assumes a bright white board or white corner markers; reject
unsupported contours rather than silently applying a bounding box to an END.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageOps

from preprocessing.prepare_monitor_capture import warp_image

ROOT = Path(__file__).resolve().parents[2]
CORNERS = (0, 7, 56, 63)
WIDTH, HEIGHT = 160, 120
MASK = np.fromfunction(lambda y, x: (x - 10) ** 2 + (y - 7) ** 2 <= 25, (15, 20))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def natural_key(path: Path):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r'(\d+)', path.name)]


def ordered_quad(points) -> np.ndarray:
    points = np.asarray(points, dtype=np.float64).reshape(4, 2)
    # Appropriate for this upright capture pilot; strongly rotated input needs
    # explicit TL/TR/BR/BL coordinates via --corners.
    indices = [int(np.argmin(points.sum(1))), int(np.argmax(points[:, 0]-points[:, 1])),
               int(np.argmax(points.sum(1))), int(np.argmin(points[:, 0]-points[:, 1]))]
    if len(set(indices)) != 4:
        raise ValueError('Ambiguous corner orientation: provide reviewed outer corners')
    return points[indices]


def project(homography, points):
    pts = np.asarray(points, dtype=float).reshape(-1, 2)
    homogeneous = np.c_[pts, np.ones(len(pts))] @ homography.T
    if np.any(np.abs(homogeneous[:, 2]) < 1e-10):
        raise ValueError('Singular projected point')
    return homogeneous[:, :2] / homogeneous[:, 2, None]


def validate_quad(quad, size):
    width, height = size
    quad = np.asarray(quad, dtype=np.float64)
    if quad.shape != (4, 2) or not np.isfinite(quad).all():
        raise ValueError('Need finite TL/TR/BR/BL outer vertices')
    if not cv2.isContourConvex(quad.astype(np.float32)):
        raise ValueError('ROI is not a convex quadrilateral')
    if cv2.contourArea(quad.astype(np.float32)) < width * height * .1:
        raise ValueError('ROI too small for this pilot; review corners')
    if np.any(quad < -.5) or np.any(quad[:, 0] > width-.5) or np.any(quad[:, 1] > height-.5):
        raise ValueError('Inferred ROI lies outside input image')


def detect_outer_quad(image, threshold=180):
    array = np.asarray(image.convert('RGB'))
    # min(R,G,B), rather than max(), separates white from bright RGB payload.
    mask = (array.min(axis=2) >= threshold).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    minimum = max(100, int(image.width * image.height * .001))
    components = []
    rejected_components = []
    hull_points = []
    for index in range(1, count):
        x, y, w, h, area = map(int, stats[index])
        if area < minimum or min(w, h) < 8:
            continue
        # These captures retain a margin around the board. Screen-edge glare
        # can otherwise pull the white hull to the photograph boundary; thin
        # diagonal keyboard reflections can masquerade as an END fourth point.
        touches_border = x == 0 or y == 0 or x+w == image.width or y+h == image.height
        fill_ratio = area/(w*h)
        if touches_border or fill_ratio < .2:
            rejected_components.append({'box':[x,y,w,h], 'area':area,
                'reason':'image_border' if touches_border else 'sparse_reflection'})
            continue
        contours, _ = cv2.findContours((labels == index).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contour = max(contours, key=cv2.contourArea)
        hull = cv2.convexHull(contour)
        approximate = cv2.approxPolyDP(hull, .02 * cv2.arcLength(hull, True), True)[:, 0]
        components.append({'box': [x, y, w, h], 'area': area, 'vertices': approximate.tolist()})
        hull_points.extend(hull[:, 0].tolist())
    if not hull_points:
        raise ValueError('No usable white ROI support')
    hull = cv2.convexHull(np.asarray(hull_points, dtype=np.int32))
    approximate = cv2.approxPolyDP(hull, .02 * cv2.arcLength(hull, True), True)[:, 0]
    diagnostics = {'white_threshold': threshold, 'minimum_component_area': minimum,
                   'components': components, 'rejected_components': rejected_components,
                   'white_hull_vertices': approximate.tolist()}
    if len(approximate) == 4:
        quad = ordered_quad(approximate)
        method = 'white_support_outer_hull'
    elif len(components) == 3 and all(len(c['vertices']) == 4 for c in components):
        # The three white squares correspond to grid cells TL, TR and BL.
        # Fit their twelve boundary points, not their centroids, to recover the
        # missing BR and the board extent including the black END payload.
        centers = np.array([np.mean(c['vertices'], axis=0) for c in components])
        tl = int(np.argmin(centers.sum(1)))
        tr = int(np.argmax(centers[:, 0]-centers[:, 1]))
        bl = int(np.argmin(centers[:, 0]-centers[:, 1]))
        if len({tl, tr, bl}) != 3:
            raise ValueError('Cannot identify three corner squares')
        source, grid = [], []
        for index, (col, row) in zip((tl, tr, bl), ((0, 0), (7, 0), (0, 7))):
            c = components[index]
            if not .65 < c['box'][2]/c['box'][3] < 1.5:
                raise ValueError('Three-corner support is not square-like')
            source.extend(ordered_quad(c['vertices']))
            grid.extend([[col, row], [col+1, row], [col+1, row+1], [col, row+1]])
        homography, _ = cv2.findHomography(np.asarray(grid, float), np.asarray(source, float), 0)
        if homography is None:
            raise ValueError('Three-marker fit failed')
        residual = np.linalg.norm(project(homography, grid) - np.asarray(source), axis=1)
        if residual.max() > 3.0:
            raise ValueError('Three-marker fit residual exceeds 3 input pixels')
        quad = project(homography, [[0, 0], [8, 0], [8, 8], [0, 8]])
        diagnostics['marker_vertex_rms_pixels'] = float(np.sqrt(np.mean(residual**2)))
        diagnostics['marker_vertex_max_error_pixels'] = float(residual.max())
        method = 'three_white_corner_squares_inferred_BR'
    else:
        raise ValueError('Unsupported white geometry: provide reviewed outer corners')
    validate_quad(quad, image.size)
    return quad, method, diagnostics


def source_overlay(image, quad):
    overlay = image.copy()
    draw = ImageDraw.Draw(overlay)
    logical = np.array([[0, 0], [8, 0], [8, 8], [0, 8]], dtype=np.float32)
    h = cv2.getPerspectiveTransform(logical, np.asarray(quad, np.float32))
    for i in range(9):
        color = '#ff944d' if i in (0, 8) else '#27e6e6'
        for points in ([[i, 0], [i, 8]], [[0, i], [8, i]]):
            line = project(h, points)
            draw.line([tuple(p) for p in line], fill=color, width=2)
    for label, point in zip(('TL', 'TR', 'BR', 'BL'), quad):
        x, y = point
        draw.ellipse((x-5, y-5, x+5, y+5), outline='red', width=2)
        draw.text((x+6, y+5), label, fill='red', stroke_width=1, stroke_fill='white')
    return overlay


def grid_overlay(rectified):
    overlay = rectified.resize((800, 600), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(overlay)
    for i in range(9):
        draw.line((i*100, 0, i*100, 599), fill='#29d8dd', width=1)
        draw.line((0, i*75, 799, i*75), fill='#29d8dd', width=1)
    for cell in range(64):
        col, row = cell % 8, cell // 8
        cx, cy = col*100+50, row*75+35
        role = 'M' if cell in CORNERS else ('CLK' if cell == 1 else '')
        draw.text((col*100+4, row*75+3), f'{cell} {role}', fill='white', stroke_width=1, stroke_fill='black')
        draw.ellipse((cx-25, cy-25, cx+25, cy+25), outline='#f5c963', width=1)
    return overlay


def contact_sheet(paths, labels, destination, columns=2, size=(500, 375)):
    tile_width, tile_height = size
    sheet = Image.new('RGB', (columns*tile_width, math.ceil(len(paths)/columns)*(tile_height+35)), '#19202a')
    draw = ImageDraw.Draw(sheet)
    for i, (path, title) in enumerate(zip(paths, labels)):
        with Image.open(path) as image:
            thumb = ImageOps.contain(image.convert('RGB'), size)
        x, y = (i % columns)*tile_width, (i // columns)*(tile_height+35)
        draw.text((x+8, y+8), title, fill='white')
        sheet.paste(thumb, (x+(tile_width-thumb.width)//2, y+35+(tile_height-thumb.height)//2))
    sheet.save(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--corners', type=Path, help='Reviewed outer TL/TR/BR/BL overrides keyed by input filename')
    parser.add_argument('--white-threshold', type=int, default=180)
    args = parser.parse_args()
    input_dir, output = args.input_dir.resolve(), args.out.resolve()
    if input_dir == output or input_dir in output.parents:
        raise ValueError('Output must be outside source image tree')
    if (output/'cell_labels.json').exists() or (output/'manifest.json').exists():
        raise ValueError('Output already contains a pilot; use a new output directory to preserve review/labels')
    paths = sorted((p for p in input_dir.iterdir() if p.suffix.lower() in ('.jpg', '.jpeg', '.png')), key=natural_key)
    if not paths:
        raise ValueError('No input images')
    overrides = json.loads(args.corners.read_text()) if args.corners else {}
    for name in ('rgb_160x120', 'rectified_512', 'source_overlays', 'grid_overlays', 'cells', 'qa'):
        (output/name).mkdir(parents=True, exist_ok=True)
    manifest = {'format': 'cubeocc-rgb-preprocessing-v1', 'input_dir': str(input_dir),
                'output_size': [WIDTH, HEIGHT], 'channel_order': 'RGB', 'grid': [8, 8],
                'interpolation': 'Pillow bicubic, one shared inverse homography for RGB',
                'color_correction': 'none', 'denoise': 'bypass', 'sample_pixels_per_cell': int(MASK.sum()),
                'optical_order_verified': False, 'truth_source': None,
                'script_sha256': sha256(Path(__file__)), 'geometry_source_sha256': sha256(ROOT/'dataset/preprocessing/prepare_monitor_capture.py'),
                'frames': [], 'errors': []}
    rows = []
    label_template = {'format': 'cubeocc-rgb-cell-labels-v1', 'ground_truth_status': 'unlabeled', 'frames': {}}
    for path in paths:
        try:
            with Image.open(path) as original:
                image = original.convert('RGB')
            if path.name in overrides:
                value = overrides[path.name]
                raw = value.get('outer_corners', value) if isinstance(value, dict) else value
                quad = np.array([raw[k] for k in ('tl', 'tr', 'br', 'bl')] if isinstance(raw, dict) else raw, float)
                validate_quad(quad, image.size)
                method, diagnostics = 'reviewed_outer_corner_override', {}
            else:
                quad, method, diagnostics = detect_outer_quad(image, args.white_threshold)
            identifier = path.stem
            canonical = warp_image(image, quad, WIDTH, HEIGHT)
            canonical.save(output/'rgb_160x120'/f'{identifier}.png')
            warp_image(image, quad, 512, 512).save(output/'rectified_512'/f'{identifier}.png')
            source_overlay(image, quad).save(output/'source_overlays'/f'{identifier}.png')
            grid_overlay(canonical).save(output/'grid_overlays'/f'{identifier}.png')
            pixels = np.asarray(canonical)
            cells_dir = output/'cells'/identifier
            cells_dir.mkdir(exist_ok=True)
            source_key = input_dir.name+'/'+path.name
            labels = []
            for cell in range(64):
                row, col = divmod(cell, 8)
                crop = canonical.crop((col*20, row*15, (col+1)*20, (row+1)*15))
                crop.save(cells_dir/f'cell_{cell:02d}.png')
                sample = np.asarray(crop)[MASK].astype(np.int64)
                sums = sample.sum(axis=0)
                rows.append({'source_key': source_key, 'cell': cell, 'row': row, 'col': col,
                    'role': 'marker' if cell in CORNERS else ('CLK' if cell == 1 else 'payload'),
                    'sample_count': len(sample), 'sum_R': int(sums[0]), 'sum_G': int(sums[1]), 'sum_B': int(sums[2]),
                    'mean_R': float(sample[:, 0].mean()), 'mean_G': float(sample[:, 1].mean()), 'mean_B': float(sample[:, 2].mean()),
                    'true_symbol': '', 'label_status': 'unlabeled'})
                labels.append({'cell': cell, 'true_symbol': None, 'status': 'unlabeled'})
            label_template['frames'][source_key] = {'source_sha256': sha256(path), 'optical_frame_index': None,
                'frame_role': None, 'cells': labels}
            manifest['frames'].append({'source_key': source_key, 'source_file': str(path), 'source_sha256': sha256(path),
                'source_size': list(image.size), 'output_id': identifier, 'geometry_method': method,
                'outer_corners': {k: list(map(float, p)) for k, p in zip(('tl', 'tr', 'br', 'bl'), quad)},
                'geometry_review': 'pending', 'diagnostics': diagnostics,
                'non_grayscale_pixels': int(np.count_nonzero(np.ptp(pixels.astype(np.int16), axis=2)>10))})
            print(path.name, method, flush=True)
        except Exception as exc:
            manifest['errors'].append({'source_file': str(path), 'reason': str(exc)})
            print('ERROR', path.name, str(exc), flush=True)
    for filename, data in [('manifest.json', manifest), ('cell_labels.json', label_template)]:
        (output/filename).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    if rows:
        with (output/'cell_rgb_samples.csv').open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
        frames = manifest['frames']
        for folder in ('source_overlays', 'grid_overlays'):
            contact_sheet([output/folder/(f['output_id']+'.png') for f in frames],
                [f['output_id'] for f in frames], output/'qa'/(folder+'_contact_sheet.png'))
    if manifest['errors']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
