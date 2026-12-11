import json
from pathlib import Path
from PIL import Image
root=Path('artists')
manifest=root/'credits.json'
credits=json.loads(manifest.read_text())
count=0
for entry in credits:
    if 'fitted into square' not in entry.get('changes','').lower(): continue
    p=root/entry['file']
    if not p.is_file(): continue
    with Image.open(p) as src:
        im=src.convert('RGB')
    w,h=im.size
    if w!=h: continue
    pix=im.load()
    def dark(x,y): return max(abs(v-18) for v in pix[x,y])<=20
    def col(x): return sum(dark(x,y) for y in range(h))/h>=.95
    def row(y): return sum(dark(x,y) for x in range(w))/w>=.95
    l,t,r,b=0,0,w,h
    while l<w*49//100 and col(l): l+=1
    while r>w*51//100 and col(r-1): r-=1
    while t<h*49//100 and row(t): t+=1
    while b>h*51//100 and row(b-1): b-=1
    # Padding is symmetric and only on one axis.
    if min(l,w-r)>=2 and abs(l-(w-r))<=8 and l+r-w<=8:
        box=(l,0,r,h)
    elif min(t,h-b)>=2 and abs(t-(h-b))<=8:
        box=(0,t,w,b)
    else: continue
    im.crop(box).save(p,quality=92)
    entry['changes']='Artificial padding removed, resized, WebP; grayscale on website'
    count+=1
manifest.write_text(json.dumps(credits,ensure_ascii=False,indent=2)+'\n')
print(f'Removed padding from {count} portraits')
