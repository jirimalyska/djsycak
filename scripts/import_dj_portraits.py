import requests, json, pathlib, re, html, time
from PIL import Image, ImageOps
from io import BytesIO
s=requests.Session()
s.headers['User-Agent']='DJ-Sycak portrait gallery (https://jirimalyska.github.io/djsycak/)'
root=pathlib.Path('artists')
credits=json.loads((root/'credits.json').read_text())
names=["Carl Cox","Eric Prydz","Paul van Dyk","Paul Oakenfold","Fatboy Slim","Sasha (DJ)","John Digweed","Richie Hawtin","Jeff Mills","Laurent Garnier","Sven Väth","Ferry Corsten","Markus Schulz","Above & Beyond (band)","Hardwell","Martin Solveig","Afrojack","Steve Aoki","Dimitri Vegas & Like Mike","Alesso","Zedd","Skrillex","Deadmau5","Marshmello","Alan Walker (music producer)","Don Diablo","Oliver Heldens","Nicky Romero","KSHMR","Lost Frequencies","Robin Schulz","Felix Jaehn","Purple Disco Machine","Meduza (producers)","Fisher (musician)","Charlotte de Witte","Amelie Lens","Nina Kraviz","Peggy Gou","Solomun","Boris Brejcha","Adam Beyer","Reinier Zonneveld","Armand van Helden","Roger Sanchez","Bob Sinclar","Benny Benassi","ATB","Darude","Robert Miles","Gigi D'Agostino","Sash!","ATC (band)","Alice Deejay","Safri Duo","Timmy Trumpet","W&W","Blasterjaxx","Kaskade","Porter Robinson","Madeon","Illenium","Diplo","DJ Snake","Major Lazer","The Chainsmokers","R3hab","Laidback Luke","Tiësto","Armin van Buuren","David Guetta","Calvin Harris","Avicii","Martin Garrix","Kygo","Swedish House Mafia"]
def api(url,**kw):
 r=s.get(url,params=kw,timeout=30);r.raise_for_status();return r.json()
def clean(v):return html.unescape(re.sub('<[^>]+>','',v)).strip()
excluded={x.casefold() for x in json.loads((root/'import-excluded.json').read_text())}
for name in names:
 if name.casefold() in excluded:
  print('EXCLUDED',name,flush=True)
  continue
 try:
  file=name+'.webp'
  if any(x['file']==file for x in credits):continue
  p=api('https://en.wikipedia.org/w/api.php',action='query',format='json',titles=name,redirects=1,prop='pageimages|pageprops',piprop='name')
  page=next(iter(p['query']['pages'].values()))
  if 'disambiguation' in page.get('pageprops',{}) or not page.get('pageimage'):raise ValueError('no unambiguous portrait')
  title='File:'+page['pageimage']
  q=api('https://commons.wikimedia.org/w/api.php',action='query',format='json',titles=title,prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=600)
  info=next(iter(q['query']['pages'].values()))['imageinfo'][0]
  m=info['extmetadata']
  get=lambda k:clean(m.get(k,{}).get('value',''))
  lic=get('LicenseShortName');url=get('LicenseUrl');author=get('Artist')
  if not re.fullmatch(r'CC BY(?:-SA)? [234]\.0|CC0|Public domain',lic,re.I) or not author:raise ValueError('license '+lic)
  if not url and lic.lower()=='public domain':url='https://creativecommons.org/publicdomain/mark/1.0/'
  if not url.startswith('https://'):raise ValueError('license URL')
  if get('Restrictions'):raise ValueError('restrictions '+get('Restrictions'))
  res=s.get(info.get('thumburl',info['url']),timeout=45);res.raise_for_status()
  im=Image.open(BytesIO(res.content)).convert('RGB')
  im=ImageOps.pad(im,(400,400),color=(18,18,18),centering=(.5,.5))
  im.save(root/file,'WEBP',quality=84)
  credits.append(dict(name=name,file=file,author=author,license=lic,license_url=url,source=info['descriptionurl'],changes='Full image fitted into square, resized, WebP; grayscale on website',needs_identity_review=True))
  print('ADDED',name,flush=True)
 except Exception as e:print('SKIPPED',name,str(e),flush=True)
 time.sleep(1)
(root/'credits.json').write_text(json.dumps(credits,ensure_ascii=False,indent=2)+'\n')
