import requests, time, re, json, html, io
import cv2, numpy as np
from pathlib import Path
from PIL import Image, ImageOps
from bs4 import BeautifulSoup
s=requests.Session()
s.headers['User-Agent']='DJSycakPortraitImporter/1.0 (https://github.com/jirimalyska/djsycak)'
out=Path('artists');out.mkdir(exist_ok=True)
names=[
  "Karel Gott",
  "Lucie (band)",
  "Michal David",
  "Ewa Farna",
  "Věra Špinarová",
  "Hana Zagorová",
  "Lucie Bílá",
  "Helena Vondráčková",
  "Waldemar Matuška",
  "Jiří Schelinger",
  "Petr Muk",
  "David Stypka",
  "Iveta Bartošová",
  "Kryštof (band)",
  "Mirai (band)",
  "Chinaski (band)",
  "Kabát (band)",
  "Olympic (band)",
  "Marie Rottrová",
  "Jana Kirschner",
  "Miroslav Žbirka",
  "Elán (band)",
  "Vašo Patejdl",
  "Richard Müller (singer)",
  "IMT Smile",
  "No Name (band)",
  "Tublatanka",
  "Peter Nagy",
  "Marika Gombitová",
  "Desmod",
  "Team (band)",
  "Katarína Knechtová",
  "Kristína (singer)",
  "Dara Rolins",
  "Marta Kubišová",
  "Anna K.",
  "Tomáš Klus",
  "Xindl X",
  "Marek Ztracený",
  "Jelen (band)",
  "Wohnout",
  "Divokej Bill",
  "Mandrage",
  "Slza (band)",
  "Ready Kirken",
  "Buty",
  "Support Lesbiens",
  "Monkey Business (band)",
  "Dan Bárta",
  "Aneta Langerová",
  "Michael Jackson",
  "Madonna",
  "Whitney Houston",
  "Queen (band)",
  "Freddie Mercury",
  "Elvis Presley",
  "The Beatles",
  "ABBA",
  "Bee Gees",
  "Boney M.",
  "Tina Turner",
  "Cher",
  "Cyndi Lauper",
  "George Michael",
  "Wham!",
  "Prince (musician)",
  "David Bowie",
  "Elton John",
  "Billy Joel",
  "Stevie Wonder",
  "Lionel Richie",
  "Phil Collins",
  "Genesis (band)",
  "Roxette",
  "A-ha",
  "Depeche Mode",
  "Pet Shop Boys",
  "Erasure",
  "Modern Talking",
  "Sandra (singer)",
  "Kim Wilde",
  "Samantha Fox",
  "Rick Astley",
  "Kylie Minogue",
  "Robbie Williams",
  "Backstreet Boys",
  "Spice Girls",
  "Britney Spears",
  "Christina Aguilera",
  "Shakira",
  "Jennifer Lopez",
  "Lady Gaga",
  "Rihanna",
  "Beyoncé",
  "Katy Perry",
  "Taylor Swift",
  "Adele",
  "Ed Sheeran",
  "Bruno Mars",
  "The Weeknd",
  "Dua Lipa",
  "Miley Cyrus",
  "Pink (singer)",
  "Coldplay",
  "Imagine Dragons",
  "Bon Jovi",
  "Bryan Adams",
  "U2",
  "AC/DC",
  "Guns N' Roses",
  "Metallica",
  "Nirvana (band)",
  "Linkin Park",
  "The Cranberries",
  "Scorpions (band)",
  "Europe (band)",
  "Aerosmith",
  "The Rolling Stones",
  "Pink Floyd",
  "Gigi D'Agostino",
  "Alice Deejay",
  "2 Unlimited",
  "Scooter (band)",
  "Safri Duo",
  "Scatman John",
  "Haddaway",
  "Culture Beat",
  "Snap!",
  "Dr. Alban",
  "La Bouche",
  "Corona (band)",
  "Eiffel 65",
  "Vengaboys",
  "Aqua (band)",
  "ATB",
  "Darude",
  "Robert Miles",
  "Faithless",
  "Daft Punk",
  "Avicii",
  "David Guetta",
  "Calvin Harris",
  "Tiësto",
  "Armin van Buuren",
  "Martin Garrix",
  "Swedish House Mafia",
  "Alan Walker (music producer)",
  "Kygo",
  "Robin Schulz",
  "Lost Frequencies"
]
def get(url, **params):
    for attempt in range(4):
        r=s.get(url,params=params,timeout=45)
        if r.status_code in (429,500,502,503,504):
            time.sleep(5*(attempt+1));continue
        r.raise_for_status();return r
    raise RuntimeError('HTTP retry limit')
def api(host,**p):
    return get('https://'+host+'/w/api.php',format='json',formatversion=2,**p).json()
detector=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
groups=set("Lucie|Kryštof|Mirai|Chinaski|Kabát|Olympic|Elán|IMT Smile|No Name|Tublatanka|Desmod|Team|Jelen|Wohnout|Divokej Bill|Mandrage|Slza|Ready Kirken|Buty|Support Lesbiens|Monkey Business|Queen|The Beatles|ABBA|Bee Gees|Boney M.|Wham!|Genesis|Roxette|A-ha|Depeche Mode|Pet Shop Boys|Erasure|Modern Talking|Backstreet Boys|Spice Girls|Coldplay|Imagine Dragons|Bon Jovi|U2|AC/DC|Guns N' Roses|Metallica|Nirvana|Linkin Park|The Cranberries|Scorpions|Europe|Aerosmith|The Rolling Stones|Pink Floyd|Alice Deejay|2 Unlimited|Scooter|Safri Duo|Culture Beat|Snap!|La Bouche|Corona|Eiffel 65|Vengaboys|Aqua|Faithless|Daft Punk|Swedish House Mafia".split('|'))
def portrait(img,group):
    w,h=img.size
    gray=cv2.equalizeHist(cv2.cvtColor(np.array(img),cv2.COLOR_RGB2GRAY))
    faces=detector.detectMultiScale(gray,scaleFactor=1.08,minNeighbors=5,minSize=(24,24))
    faces=[tuple(map(int,f)) for f in faces if f[2]>=min(w,h)*0.065]
    if not faces:raise ValueError('no visible face')
    if group:
        if len(faces)<2:raise ValueError('group needs multiple visible faces')
        x=min(f[0] for f in faces);y=min(f[1] for f in faces)
        right=max(f[0]+f[2] for f in faces);bottom=max(f[1]+f[3] for f in faces)
        side=max(right-x,bottom-y)*1.5;cx=(x+right)/2;cy=(y+bottom)/2
    else:
        x,y,fw,fh=max(faces,key=lambda f:f[2]*f[3])
        if fw<min(w,h)*0.09:raise ValueError('face too small')
        side=max(fw,fh)*2.5;cx=x+fw/2;cy=y+fh*0.65
    side=min(side,w,h);left=max(0,min(w-side,cx-side/2));top=max(0,min(h-side,cy-side/2))
    crop=img.crop((int(left),int(top),int(left+side),int(top+side)))
    return ImageOps.fit(crop,(400,400),method=Image.Resampling.LANCZOS),len(faces) if group else max(f[2] for f in faces)/min(w,h)
def candidate(file,group):
    page=api('commons.wikimedia.org',action='query',titles='File:'+file,prop='imageinfo',iiprop='url|extmetadata|mime',iiurlwidth=640)['query']['pages'][0]
    info=page['imageinfo'][0];m=info['extmetadata']
    def val(k):return m.get(k,{}).get('value','')
    lic=val('LicenseShortName');url=val('LicenseUrl')
    if not re.fullmatch(r'CC BY(?:-SA)? [234][.]0|CC0',lic,re.I):raise ValueError('license '+lic)
    if not url.startswith('https://creativecommons.org/'):raise ValueError('license URL')
    if val('Restrictions') or val('DeletionReason'):raise ValueError('additional restrictions')
    author=BeautifulSoup(val('Artist'),'html.parser').get_text(' ',strip=True)
    if not author:raise ValueError('missing author')
    if info['mime'] not in ('image/jpeg','image/png','image/webp'):raise ValueError('not photo format')
    img=Image.open(io.BytesIO(get(info.get('thumburl',info['url'])).content))
    img=ImageOps.exif_transpose(img).convert('RGB')
        img,score=portrait(img,group)
    return img,score,author,lic,url,info['descriptionurl']
records=[];missing=[];used=set()
for name in names:
    try:
        time.sleep(0.6)
        plain=name.split(' (')[0];group=plain in groups
        pages=api('en.wikipedia.org',action='query',titles=name,redirects=1,prop='pageimages',piprop='name',pilicense='free')['query']['pages']
        lead=pages[0].get('pageimage')
        candidates=[lead] if lead else []
        errors=[];chosen=None
        def try_files(files):
            for file in files:
                if not file or file in used:continue
                try:return (file,*candidate(file,group))
                except Exception as e:errors.append(str(e))
            return None
        chosen=try_files(candidates)
        if not chosen:
            results=api('commons.wikimedia.org',action='query',list='search',srnamespace=6,srsearch='"'+plain+'" '+('band' if group else 'portrait'),srlimit=8)['query']['search']
            chosen=try_files([p['title'].removeprefix('File:') for p in results if p['title'].removeprefix('File:') not in candidates])
        if not chosen:raise ValueError('; '.join(errors[-4:]) or 'no candidates')
        file,img,score,author,lic,url,source=chosen
        filename=re.sub(r'[<>:"/|?*]','-',name)+'.webp'
        img.save(out/filename,'WEBP',quality=84)
        records.append(dict(name=name,file=filename,author=author,license=lic,license_url=url,source=source,changes='Face-focused square crop, resized, WebP; grayscale on website',face_score=score,needs_identity_review=True))
        used.add(file);print('OK',name,flush=True)
    except Exception as e:
        missing.append(dict(name=name,reason=str(e)));print('SKIP',name,e,flush=True)
(out/'credits.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'import-report.json').write_text(json.dumps(missing,ensure_ascii=False,indent=2),encoding='utf-8')
print('Imported',len(records),'of',len(names))
if len(records)<26: raise SystemExit('Not enough portraits for animation')
