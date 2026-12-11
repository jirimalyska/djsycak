import requests, json, pathlib, re, html, time
from PIL import Image, ImageOps
from io import BytesIO
s=requests.Session()
s.headers['User-Agent']='DJ-Sycak portrait gallery (https://jirimalyska.github.io/djsycak/)'
root=pathlib.Path('artists')
credits=json.loads((root/'credits.json').read_text())
candidates=[["Billie Eilish",2018],["Olivia Rodrigo",2018],["Ariana Grande",2018],["The Weeknd",2018],["Harry Styles",2018],["Lewis Capaldi",2018],["Sam Smith",2018],["Sia",2018],["Lizzo",2018],["Doja Cat",2018],["Post Malone",2018],["OneRepublic",2018],["Maroon 5",2018],["Benson Boone",2018],["Tate McRae",2018],["Sabrina Carpenter",2018],["Vance Joy",2018],["George Ezra",2018],["Tom Odell",2018],["Måneskin",2018],["Of Monsters and Men",2018],["Kodaline",2018],["Lukas Graham",2018],["Kryštof (band)",2018],["Pokáč",2018],["Ben Cristovao",2018],["Marek Ztracený",2018],["Tomáš Klus",2018],["Katarína Knechtová",2018],["Adam Ďurica",2018],["Emma Drobná",2018],["Anastacia",2005],["Nelly Furtado",2005],["Dido (singer)",2005],["James Blunt",2005],["Robbie Williams",2005],["Kesha",2005],["Leona Lewis",2005],["Kelly Clarkson",2005],["Alicia Keys",2005],["Sean Paul",2005],["Pitbull (rapper)",2005],["Flo Rida",2005],["Black Eyed Peas",2005],["Sugababes",2005],["Girls Aloud",2005],["Atomic Kitten",2005],["t.A.T.u.",2005],["Crazy Frog",2005],["Cascada",2005],["Basshunter",2005],["September (singer)",2005],["In-Grid",2005],["O-Zone",2005],["Gigi D'Agostino",2005],["Safri Duo",2005],["Eric Prydz",2005],["Chester Bennington",2005],["Amy Lee",2005],["Daniel Landa",2005],["Richard Krajčo",2005],["Aqua (band)",1996],["2 Unlimited",1996],["Culture Beat",1996],["Haddaway",1996],["Dr. Alban",1996],["Captain Jack (band)",1996],["DJ BoBo",1996],["Mr. President (band)",1996],["Real McCoy (band)",1996],["Eiffel 65",1996],["Alice Deejay",1996],["Sash!",1996],["Scatman John",1996],["Ace of Base",1996],["Technotronic",1996],["Faithless",1996],["The Prodigy",1996],["The Chemical Brothers",1996],["Fatboy Slim",1996],["Natalie Imbruglia",1996],["Alanis Morissette",1996],["Shania Twain",1996],["Ricky Martin",1996],["Enrique Iglesias",1996],["Seal (musician)",1996],["George Michael",1996],["Oasis (band)",1996],["Blur (band)",1996],["R.E.M.",1996],["Sheryl Crow",1996],["Wanastowi Vjecy",1996],["Pavol Habera",1996],["Marta Jandová",1996],["Modern Talking",1986],["Thomas Anders",1986],["Dieter Bohlen",1986],["Alphaville (band)",1986],["Falco (musician)",1986],["Nena",1986],["Laura Branigan",1986],["Belinda Carlisle",1986],["Bonnie Tyler",1986],["Sabrina Salerno",1986],["Sade (singer)",1986],["Gloria Estefan",1986],["Billy Idol",1986],["Bruce Springsteen",1986],["Toto (band)",1986],["Survivor (band)",1986],["Foreigner (band)",1986],["Eurythmics",1986],["Annie Lennox",1986],["Duran Duran",1986],["Spandau Ballet",1986],["Tears for Fears",1986],["Soft Cell",1986],["Bronski Beat",1986],["The Human League",1986],["The Police",1986],["Sting (musician)",1986],["Petra Janů",1986],["Hana Zagorová",1986],["Stanislav Hložek",1986],["Petr Kotvald",1986],["Dalibor Janda",1986],["Michal Tučný",1986],["Věra Špinarová",1986],["Bára Basiková",1986],["Heidi Janků",1986],["ABBA",1976],["Donna Summer",1976],["Gloria Gaynor",1976],["Village People",1976],["Chic (band)",1976],["Earth, Wind & Fire",1976],["Kool & the Gang",1976],["KC and the Sunshine Band",1976],["The Jackson 5",1976],["Barry White",1976],["Baccara",1976],["Smokie (band)",1976],["Sweet (band)",1976],["Slade",1976],["Suzi Quatro",1976],["Rod Stewart",1976],["Electric Light Orchestra",1976],["Fleetwood Mac",1976],["Eagles (band)",1976],["Deep Purple",1976],["Led Zeppelin",1976],["Black Sabbath",1976],["Ozzy Osbourne",1976],["Alice Cooper",1976],["Status Quo (band)",1976],["John Travolta",1976],["Olivia Newton-John",1976],["Boney M.",1976],["Helena Vondráčková",1976],["Marie Rottrová",1976],["Hana Hegerová",1976],["Pavel Bobek",1976],["Václav Neckář",1976],["Petr Spálený",1976],["Karel Černoch",1976],["Jiří Korn",1976],["Elvis Presley",1966],["Chuck Berry",1966],["Little Richard",1966],["Jerry Lee Lewis",1966],["Buddy Holly",1966],["Roy Orbison",1966],["Ray Charles",1966],["James Brown",1966],["Aretha Franklin",1966],["Diana Ross",1966],["The Supremes",1966],["The Temptations",1966],["Marvin Gaye",1966],["Otis Redding",1966],["The Beach Boys",1966],["The Doors",1966],["Jim Morrison",1966],["Janis Joplin",1966],["Jimi Hendrix",1966],["Bob Dylan",1966],["Simon & Garfunkel",1966],["The Mamas & the Papas",1966],["The Kinks",1966],["The Who",1966],["Tom Jones (singer)",1966],["Engelbert Humperdinck (singer)",1966],["Frank Sinatra",1966],["Dean Martin",1966],["Louis Armstrong",1966],["Édith Piaf",1966],["Johnny Cash",1966],["Nancy Sinatra",1966],["Sandie Shaw",1966],["Petula Clark",1966],["Yvonne Přenosilová",1966],["Eva Pilarová",1966],["Karel Hála",1966],["Jiří Suchý",1966],["Jiří Šlitr",1966],["Milan Chladil",1966],["Hana Ulrychová",1966],["Petr Novák (singer)",1966]]
names=[x[0] for x in candidates]
peak_years=dict(candidates)
def api(url,**kw):
 r=s.get(url,params=kw,timeout=30);r.raise_for_status();return r.json()
def clean(v):return html.unescape(re.sub('<[^>]+>','',v)).strip()
excluded={x.casefold() for x in json.loads((root/'import-excluded.json').read_text())}
for name in names:
 if sum(1 for x in credits if x.get('peak_year')==peak_years[name])>=55:continue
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
  credits.append(dict(name=name,file=file,author=author,license=lic,license_url=url,source=info['descriptionurl'],changes='Full image fitted into square, resized, WebP; grayscale on website',needs_identity_review=True,peak_year=peak_years[name]))
  print('ADDED',name,flush=True)
 except Exception as e:print('SKIPPED',name,str(e),flush=True)
 time.sleep(1)
(root/'credits.json').write_text(json.dumps(credits,ensure_ascii=False,indent=2)+'\n')
