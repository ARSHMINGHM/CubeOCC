import json, pathlib, sys
import numpy as np
from PIL import Image, ImageOps, ImageDraw
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'dataset'))
from preprocessing.prepare_rgb_pilot import source_overlay
from preprocessing.prepare_monitor_capture import warp_image
base=pathlib.Path(__file__).resolve().parent
keys=json.loads((base/'geometry_rejections.json').read_text())['source_keys']
records={r['source_key']:r for r in json.loads((base/'geometry_candidates.json').read_text())}
(base/'alternatives').mkdir(exist_ok=True)
for batch in range(0,len(keys),4):
    sheet=Image.new('RGB',(1200,4*360),'#18212c');d=ImageDraw.Draw(sheet)
    for row,key in enumerate(keys[batch:batch+4]):
        rec=records[key]
        with Image.open(rec['file']) as im:im=im.convert('RGB')
        for col,option in enumerate(rec['options']):
            quad=np.array(option['quad']);x=col*400;y=row*360
            d.text((x+4,y+3),key.split('/')[0][:22]+'/'+key.split('/')[1]+' t'+str(option['threshold']),fill='white')
            thumb=ImageOps.contain(source_overlay(im,quad),(390,140))
            sheet.paste(thumb,(x+(400-thumb.width)//2,y+22))
            sheet.paste(warp_image(im,quad,192,192),(x+100,y+165))
    sheet.save(base/'alternatives'/f'batch_{batch//4:02d}.png')
