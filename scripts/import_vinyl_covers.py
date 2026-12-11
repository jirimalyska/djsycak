import json,time,io,re
from pathlib import Path
import requests
from PIL import Image
root=Path('vinyl');root.mkdir(exist_ok=True)
targets=json.loads(Path('scripts/vinyl-import-targets.json').read_text())
manifest=root/'sources.json'
entries=json.loads(manifest.read_text()) if manifest.exists() else []
seen={x['release'] for x in entries}
titles={(x['artist'].casefold(),x['title'].casefold()) for x in entries}
s=requests.Session()
s.headers['User-Agent']='DJSycakVinylGallery/1.0 (vinyl@djsycak.cz)'
def norm(x): return re.sub(r'[^\w]+','',x.casefold())
for artist in targets['artists']:
    if len(entries)>=100: break
    try:
        time.sleep(1.2)
        r=s.get('https://musicbrainz.org/ws/2/release/',params={'query':f'artist:"{artist}" AND format:vinyl AND status:official','fmt':'json','limit':40},timeout=30)
        r.raise_for_status()
        added=0
        for rel in r.json().get('releases',[]):
            if added>=2 or len(entries)>=100: break
            if rel['id'] in seen: continue
            if not any(norm(a.get('name',''))==norm(artist) for a in rel.get('artist-credit',[])): continue
            if not any('vinyl' in m.get('format','').lower() for m in rel.get('media',[])): continue
            title=rel['title'];key=(artist.casefold(),title.casefold())
            if key in titles: continue
            try:
                url='https://coverartarchive.org/release/'+rel['id']
                data=s.get(url,timeout=20)
                if not data.ok: continue
                front=next((x for x in data.json()['images'] if x.get('front') and x.get('approved')),None)
                if not front: continue
                imageurl=front.get('thumbnails',{}).get('500',front['image']).replace('http://','https://',1)
                img=s.get(imageurl,timeout=30);img.raise_for_status()
                im=Image.open(io.BytesIO(img.content)).convert('RGB')
                if not .85<=im.width/im.height<=1.18: continue
                im.thumbnail((500,500),Image.Resampling.LANCZOS)
                name=re.sub(r'[^\w .-]','_',artist+' - '+title)[:120]+'.webp'
                if (root/name).exists(): continue
                im.save(root/name,quality=88)
                entries.append(dict(artist=artist,title=title,file=name,release=rel['id'],source=url,rights='Copyright may apply; reuse permission not verified'))
                seen.add(rel['id']);titles.add(key);added+=1
                print('Added',artist,title,flush=True)
            except Exception as e: print('Cover skipped',str(e),flush=True)
    except Exception as e: print('Artist skipped',artist,str(e),flush=True)
    manifest.write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
print('Imported total',len(entries))
