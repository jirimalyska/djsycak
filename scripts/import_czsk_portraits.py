import requests, json, pathlib, re, html, time
from PIL import Image, ImageOps
from io import BytesIO
s=requests.Session()
s.headers['User-Agent']='DJ-Sycak portrait gallery (https://jirimalyska.github.io/djsycak/)'
root=pathlib.Path('artists')
credits=json.loads((root/'credits.json').read_text())
candidates=[["Marek Ztracený",2018],["Pokáč",2018],["Sebastian (Czech singer)",2018],["Lenny (Czech singer)",2018],["Debbi (singer)",2018],["David Stypka",2018],["Vojtěch Dyk",2018],["Pavel Callta",2018],["Jakub Děkan",2018],["Adam Mišík",2018],["Jan Bendig",2018],["Monika Bagárová",2018],["Barbora Poláková",2018],["Kateřina Marie Tichá",2018],["Vesna (band)",2018],["Katarína Knechtová",2018],["Adam Ďurica",2018],["Emma Drobná",2018],["Sima (singer)",2018],["Celeste Buckingham",2018],["Kristína Peláková",2018],["Mária Čírová",2018],["Peter Bič Project",2018],["Kandráčovci",2018],["Rybičky 48",2018],["Petr Bende",2005],["Sámer Issa",2005],["Tomáš Savka",2005],["Jana Kirschner",2005],["Zuzana Norisová",2005],["Tereza Kerndlová",2005],["Leona Machálková",2005],["Monika Absolonová",2005],["Bohuš Matuš",2005],["Petr Kolář (singer)",2005],["Kamil Střihavka",2005],["Pavol Habera",2005],["Ivan Tásler",2005],["Richard Krajčo",2005],["Michal Malátný",2005],["Marta Jandová",2005],["Daniel Landa",2005],["Katarína Knechtová",2005],["Peha",2005],["Desmod",2005],["Horkýže Slíže",2005],["Divokej Bill",2005],["Kabát (band)",2005],["Wohnout",2005],["Škwor",2005],["Vypsaná fiXa",2005],["Ilona Csáková",1996],["Pavla Kapitánová",1996],["Linda Finková",1996],["Bára Basiková",1996],["Bohouš Josef",1996],["Pavel Vítek",1996],["Martin Maxa",1996],["Petr Fiala (musician)",1996],["Robert Kodym",1996],["Vilém Čok",1996],["Petr Muk",1996],["Daniel Hůlka",1996],["Janek Ledecký",1996],["Lešek Semelka",1996],["Lucie Vondráčková",1996],["Těžkej Pokondr",1996],["Holki",1996],["Lunetic",1996],["Maxim Turbulenc",1996],["Chaozz",1996],["Tata Bojs",1996],["Mňága a Žďorp",1996],["Miko Hladký",1996],["Gladiator (band)",1996],["Maduar",1996],["MC Erik & Barbara",1996],["Hana Zagorová",1986],["Věra Špinarová",1986],["Petra Janů",1986],["Heidi Janků",1986],["Dalibor Janda",1986],["Stanislav Hložek",1986],["Petr Kotvald",1986],["Michal Tučný",1986],["Pavel Horňák",1986],["Jiří Zmožek",1986],["Vítězslav Vávra",1986],["Marcela Holanová",1986],["Jitka Zelenková",1986],["Hana Křížková",1986],["Iveta Bartošová",1986],["Vladimír Mišík",1986],["Michal Prokop",1986],["Petr Rezek",1986],["Pavel Roth",1986],["Pavel Novák (singer)",1986],["Karel Zich",1986],["Milan Drobný",1986],["Jana Kratochvílová",1986],["Beáta Dubasová",1986],["Júlia Hečková",1986],["Robo Grigorov",1986],["Jozef Ráž",1986],["Vašo Patejdl",1986],["Peter Lipa",1986],["Pavol Hammel",1986],["Tublatanka",1986],["Marie Rottrová",1976],["Pavel Bobek",1976],["Naďa Urbánková",1976],["Jitka Molavcová",1976],["Karel Kahovec",1976],["Petr Novák (singer)",1976],["Viktor Sodoma",1976],["Jiří Schelinger",1976],["František Ringo Čech",1976],["Václav Neckář",1976],["Karel Černoch",1976],["Petr Spálený",1976],["Miluše Voborníková",1976],["Petra Černocká",1976],["Hana Ulrychová",1976],["Petr Ulrych",1976],["Věra Martinová",1976],["Lenka Filipová",1976],["Jana Kocianová",1976],["Karol Duchoň",1976],["Eva Máziková",1976],["Marcela Laiferová",1976],["Dušan Grúň",1976],["Miroslav Žbirka",1976],["Janko Lehotský",1976],["Karel Hála",1966],["Milan Chladil",1966],["Yvetta Simonová",1966],["Judita Čeřovská",1966],["Josef Zíma",1966],["Jana Petrů",1966],["Jiří Šlitr",1966],["Karel Štědrý",1966],["Rudolf Cortés",1966],["Richard Adam",1966],["Waldemar Matuška",1966],["Karel Gott",1966],["Marta Kubišová",1966],["Eva Pilarová",1966],["Yvonne Přenosilová",1966],["Pavlína Filipovská",1966],["Hana Hegerová",1966],["František Kristof Veselý",1966],["Hana Zagorová",1966],["Zora Kolínska",1966],["Eva Kostolányiová",1966]]
names=[x[0] for x in candidates]
peak_years=dict(candidates)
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
  page={}
  for lang in ['cs','sk','en']:
   title=name.split(' (')[0] if lang!='en' else name
   p=api('https://'+lang+'.wikipedia.org/w/api.php',action='query',format='json',titles=title,redirects=1,prop='pageimages|pageprops',piprop='name')
   page=next(iter(p['query']['pages'].values()))
   if page.get('pageimage') and 'disambiguation' not in page.get('pageprops',{}):break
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
,'',name) if lang!='en' else name
   p=api('https://'+lang+'.wikipedia.org/w/api.php',action='query',format='json',titles=title,redirects=1,prop='pageimages|pageprops',piprop='name')
   page=next(iter(p['query']['pages'].values()))
   if page.get('pageimage') and 'disambiguation' not in page.get('pageprops',{}):break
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
