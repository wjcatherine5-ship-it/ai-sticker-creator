#!/usr/bin/env python3
"""Technical inspection + light/dark contact sheets; not a visual approval tool.
Usage: python inspect_gif.py INPUT.gif OUTPUT.png [--limit 500000]
Requires Pillow. No network or writes to source.
"""
import argparse, json
from pathlib import Path
from PIL import Image, ImageDraw
p=argparse.ArgumentParser(); p.add_argument('input',type=Path); p.add_argument('preview',type=Path); p.add_argument('--limit',type=int,default=500000); a=p.parse_args()
if a.input.resolve() == a.preview.resolve():
    p.error("Preview path must differ from input path")
im=Image.open(a.input); n=getattr(im,'n_frames',1); loop=im.info.get('loop'); fmt=im.format; size=im.size
frames=[]; details=[]
for k in range(n):
    im.seek(k); f=im.convert('RGBA').copy(); frames.append(f); alpha=f.getchannel('A'); b=alpha.getbbox(); extrema=alpha.getextrema(); details.append({'frame':k+1,'duration_ms':im.info.get('duration',0),'bbox':b,'transparent_pixels':alpha.histogram()[0],'has_visible_pixels':b is not None,'touches_edge':bool(b and (b[0]==0 or b[1]==0 or b[2]==f.width or b[3]==f.height)),'alpha_range':extrema})
cols=min(4,n); rows=(n+cols-1)//cols; tile=200; ht=220
sheet=Image.new('RGB',(cols*tile,2*rows*ht),'#ddd'); draw=ImageDraw.Draw(sheet)
for k,f in enumerate(frames):
    f.thumbnail((190,190),Image.Resampling.LANCZOS)
    for j,bg in enumerate(['#ffffff','#303030']):
        x=(k%cols)*tile;y=(k//cols+j*rows)*ht
        panel=Image.new('RGBA',(tile,ht),bg);panel.alpha_composite(f,((tile-f.width)//2,24+(190-f.height)//2));sheet.paste(panel.convert('RGB'),(x,y));draw.text((x+5,y+4),f'Frame {k+1}',fill='black' if j==0 else 'white')
a.preview.parent.mkdir(parents=True,exist_ok=True);sheet.save(a.preview)
checks={'gif_format':fmt=='GIF','size_240':size==(240,240),'animated':n>1,'infinite_loop':loop==0,'within_limit':a.input.stat().st_size<=a.limit,'every_frame_nonempty':all(d['has_visible_pixels'] for d in details),'every_frame_has_transparency':all(d['transparent_pixels']>0 for d in details),'no_frame_touches_canvas':not any(d['touches_edge'] for d in details)}
print(json.dumps({'file':str(a.input),'format':fmt,'size':size,'bytes':a.input.stat().st_size,'frames':n,'duration_ms':sum(d['duration_ms'] for d in details),'loop':loop,'checks':checks,'frame_details':details,'preview':str(a.preview),'visual_approval':'REQUIRED: inspect decoded frames and playback; transparency existence does not prove correct background or complete mascot.'},ensure_ascii=False,indent=2))
