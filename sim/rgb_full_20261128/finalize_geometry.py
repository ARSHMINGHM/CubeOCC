import json,pathlib,sys
import numpy as np
from PIL import Image,ImageOps,ImageDraw
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'dataset'))
from preprocessing.prepare_monitor_capture import warp_image
from preprocessing.prepare_rgb_pilot import source_overlay
from rgb.build_rgb_dataset import digest
base=pathlib.Path(__file__).resolve().parent
manifest=json.loads((base/'prepared/manifest.json').read_text())
overrides=json.loads((base/'geometry_overrides.json').read_text())
out=base/'final';out.mkdir(exist_ok=False);(out/'corrected').mkdir();(out/'qa').mkdir()
special=[]
for index,rec in enumerate(manifest['frames']):
    key=rec['source_key']
    if key in overrides:
        old={k:rec[k] for k in ('quad','geometry_method','threshold','canonical_file','canonical_sha256')}
        rec['initial_attempt']=old;choice=overrides[key]
        rec.update(quad=choice['quad'],threshold=choice['threshold'],geometry_method=choice['method'],review_note=choice['note'])
        with Image.open(rec['source_file']) as im:im=im.convert('RGB')
        canonical=warp_image(im,np.array(rec['quad']),160,120)
        path=out/'corrected'/f'{index:03d}.png';canonical.save(path)
        rec.update(canonical_file=path.relative_to(ROOT).as_posix(),canonical_sha256=digest(path))
        if key.startswith(('MLCAP_020','MLCAP_023','MLCAP_062')) or (key.startswith('MLCAP_060') and key.endswith('03.jpg')):
            special.append((key,im,canonical,np.array(rec['quad'])))
    rec['geometry_review']='assistant_source_overlay_and_rectified_grid_review'
    rec['label_review']='existing independent pilot labels' if rec['geometry_method']=='reuse_reviewed_pilot' else 'reference transfer only; no independent 64-cell annotation'
manifest['geometry_overrides_sha256']=digest(base/'geometry_overrides.json')
(out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
sheet=Image.new('RGB',(1200,500),'#18212c');draw=ImageDraw.Draw(sheet)
for n,(key,im,canonical,quad) in enumerate(special):
    draw.text((n*300+3,3),key.split('/')[0][:20],fill='white')
    thumb=ImageOps.contain(source_overlay(im,quad),(296,210));sheet.paste(thumb,(n*300,25))
    sheet.paste(canonical.resize((256,256)),(n*300,244))
sheet.save(out/'qa/manual_corrections.png')
print('Final geometry prepared',len(manifest['frames']))
