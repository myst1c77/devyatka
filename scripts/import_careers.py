"""Rebuild dated club histories and licensed Commons portraits.

Run from any directory: python scripts/import_careers.py --cache ../career-research.
Dependencies: requests, beautifulsoup4, Pillow.
"""
import argparse
import concurrent.futures
import html
import io
import json
from pathlib import Path
import re
import time
from urllib.parse import quote

from bs4 import BeautifulSoup
from PIL import Image, ImageOps
import requests

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--cache', type=Path, required=True)
parser.add_argument('--as-of', default='2026-11-28')
args = parser.parse_args()
cache = args.cache.resolve()
cache.mkdir(exist_ok=True, parents=True)
data = ROOT / 'src/data'
media = ROOT / 'public/media/portraits'
media.mkdir(exist_ok=True, parents=True)
roster = json.loads((data / 'roster.json').read_text())
agent = {'User-Agent': 'DevyatkaFootballArchive/1.0 (educational football archive; https://github.com/myst1c77/devyatka) Python/requests'}
wiki = 'https://en.m.wikipedia.org/w/api.php'
commons = 'https://commons.wikimedia.org/w/api.php'
def read(f): return json.loads(f.read_text())
def write(f, v): f.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def get(url, params=None):
    for attempt in range(5):
        try:
            r=requests.get(url,params=params,headers=agent,timeout=30)
            if r.status_code==429: time.sleep(2**attempt)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt==4: raise
            time.sleep(2+attempt)
def batch(seq,n):return [seq[i:i+n] for i in range(0,len(seq),n)]
def info(titles,url=wiki,**params):
    result=get(url,{'action':'query','format':'json','formatversion':2,'redirects':1,'titles':'|'.join(titles),**params}).json()
    if 'query' not in result: raise ValueError(result)
    query=result['query']
    updates={r['from']:r['to'] for rule in ['normalized','redirects'] for r in query.get(rule,[])}
    bytitle={p['title']:p for p in query['pages']}
    out={}
    for t in titles:
        key=t
        seen=set()
        while key in updates and key not in seen:
            seen.add(key)
            key=updates[key]
        out[t]=bytitle.get(key, {})
    return out

def fetch_article_batch(players):
    todo=[]
    for p in players:
        f=cache/f"{p['id']}.json"
        if not f.exists() or len(read(f).get('revisions',[{}])[0].get('slots',{}).get('main',{}).get('content',''))<3000: todo.append(p)
    if not todo: return
    result=info([p['wiki'] for p in todo],prop='revisions|pageimages|langlinks',rvprop='ids|timestamp|content',rvslots='main',piprop='name',lllang='ru')
    for p in todo: write(cache/f"{p['id']}.json",result[p['wiki']])
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(fetch_article_batch,batch(roster,4)))

def clean(s):
    s=re.sub(r'<!--.*?-->|<ref\b[^>]*/\s*>|<ref\b[^>]*?>.*?</ref\s*>','',s,flags=re.S|re.I)
    return html.unescape(s).strip()
def num(s):
    s=clean(s); return int(s) if s.isdigit() else None
def stripped(s):
    s=clean(s)
    s=re.sub(r"\[\[(?:[^|\]]+\|)?([^\]]+)\]\]",r'\1',s)
    s=re.sub(r'\{\{.*?\}\}','',s)
    return BeautifulSoup(s,'html.parser').get_text(' ',strip=True).strip(" '")
def titleurl(t):return 'https://en.wikipedia.org/wiki/'+quote(t.replace(' ','_'),safe='():,')
def parse(p):
    page=read(cache/f"{p['id']}.json")
    raw=clean(page['revisions'][0]['slots']['main']['content'])
    # Footballer templates occasionally put multiple named fields on one line.
    fields = {k.lower():v.strip() for k,v in re.findall(r'\|\s*(years\d+|clubs\d+|caps\d+|goals\d+|currentclub|club-update|clubnumber|position)\s*=\s*(.*?)(?=\s*(?:\n\s*\||\|\s*[\w-]+\s*=|\n\s*\}\}|$))',raw,re.S|re.I) if len(v)<800}
    clubs=[]
    for i in range(1,60):
        club=fields.get('clubs'+str(i), '')
        if not club:continue
        club=re.sub(r'\{\{(?:flagicon|flagcountry)\|.*?\}\}','',club,flags=re.I)
        year=fields.get('years'+str(i),'')
        dates=re.findall(r'(?<!\d)(?:18|19|20)\d\d(?!\d)',year)
        if not dates: print('UNDATED',p['id'],i,club,repr(year))
        tag=re.search(r'\[\[([^]|#]+)(?:#[^]|]*)?(?:\|([^\]]+))?\]\]',club)
        eng=tag.group(1) if tag else stripped(club)
        display=stripped((tag.group(2) or eng) if tag else eng)
        ongoing=bool(re.search(r'[-–—]\s*(?:present|current)?\s*$',stripped(year),re.I))
        clubs.append({'name':display,'wikiTitle':eng,'start':dates[0] if dates else None,'end':None if ongoing or not dates else dates[-1],'loan':bool(re.search(r'loan|→',club,re.I)),'leagueApps':num(fields.get('caps'+str(i),'')),'leagueGoals':num(fields.get('goals'+str(i),'')),'reference':titleurl(eng) if tag else None})
    source={'label':'Карточка игрока · Wikipedia','url':'https://en.wikipedia.org/w/index.php?oldid='+str(page['revisions'][0]['revid'])}
    return {'clubs':clubs,'currentField':fields.get('currentclub',''),'position':stripped(fields.get('position','')),'source':source,'asOf':args.as_of,'image':page.get('pageimage'),'revisionDate':page['revisions'][0]['timestamp'][:10]}
careers={p['id']:parse(p) for p in roster}
write(cache/'parsed.json',careers)
print('Parsed',len(careers),sum(len(c['clubs']) for c in careers.values()),flush=True)

CLUB_LABELS = {
    'Al-Nassr FC':'Аль-Наср', 'Al Nasr SC (Dubai)':'Аль-Наср Дубай',
    'Borussia Dortmund':'Боруссия Дортмунд', 'Borussia Mönchengladbach':'Боруссия Мёнхенгладбах',
    'Club América':'Америка Мехико', 'America Football Club (Rio de Janeiro)':'Америка Рио-де-Жанейро',
    'FC Dynamo Kyiv':'Динамо Киев', 'GNK Dinamo Zagreb':'Динамо Загреб',
    'Inter Milan':'Интер', 'New York Cosmos (1971–1985)':'Нью-Йорк Космос',
    'Sporting CP':'Спортинг Лиссабон','Sporting CP B':'Спортинг Лиссабон B',
    'Sporting de Gijón':'Спортинг Хихон','Sporting de Gijón B':'Спортинг Хихон B',
    'AS Monaco FC II':'Монако II', 'Lyon II':'Лион II',
    'Legia Warsaw II':'Легия II', 'Bryne FK 2':'Брюне II', 'Molde FK 2':'Молде II',
    ':fr:Union sportive de Lège-Cap-Ferret':'Леж-Кап-Ферре', 'AS Lodigiani':'Лодиджани',
    'Atlético Celaya':'Атлетико Селая', 'Blacktown City FC':'Блэктаун Сити',
    'Buffalo Stallions':'Баффало Стэллионс', 'DAV Santa Ana':'Санта-Ана',
    'Dunstable Town F.C.':'Данстейбл Таун', 'FC Hebros':'Хеброс', 'Högaborgs BK':'Хёгаборг',
    'INF Vichy':'ИНФ Виши', 'Iperzola Ponteroncariale':'Иперцола',
    'New Jersey Americans (soccer)':'Нью-Джерси Американс', 'Newcastle KB United':'Ньюкасл КБ Юнайтед',
    'Orange County Blue Star':'Ориндж Каунти Блю Стар', 'Perth SC':'Перт',
    'Sea Bee':'Си Би','Sydney Olympic FC':'Сидней Олимпик','US Marocaine':'ЮС Марокен',
    'Farbenlutz':'Фарбенлутц', 'Rapid Amateur':'Рапид Аматёр', 'Delta Warsaw':'Дельта Варшава',
    'Kőbányai TC':'Кёбаньяи', 'Royston Town':'Ройстон Таун', '1. FC Herzogenaurach':'Герцогенаурах',
    'FC Yuri Gagarin':'Юрий Гагарин', '1. FC Köln II':'Кёльн II', '1. FC Kaiserslautern II':'Кайзерслаутерн II',
}
ROLES = {'striker':'нападающий','forward':'нападающий','centre forward':'центральный нападающий',
         'attacking midfielder':'атакующий полузащитник','second striker':'оттянутый нападающий',
         'midfielder':'полузащитник','central midfielder':'центральный полузащитник',
         'right winger':'правый вингер','left winger':'левый вингер','left midfielder':'левый полузащитник',
         'winger':'вингер','defender':'защитник','sweeper':'свободный защитник'}

def localize_clubs(careers):
    f=cache/'club-labels-v2.json'
    labels=read(f) if f.exists() else {}
    names=sorted({c['wikiTitle'] for entry in careers.values() for c in entry['clubs'] if c['reference']} - labels.keys())
    for group in batch(names,35):
        results=info(group,prop='langlinks',lllang='ru',lllimit='max')
        for name, result in results.items():
            labels[name]=next((x['title'] for x in result.get('langlinks',[]) if x['lang']=='ru'),None)
        write(f,labels)
    for entry in careers.values():
        for club in entry['clubs']:
            club['en']=club['name']
            t=club.pop('wikiTitle')
            ru=CLUB_LABELS.get(t) or labels.get(t)
            if ru:
                ru=re.sub(r'\s*\((?:футбольный клуб|футбольная команда|мини-футбольный клуб)[^)]*\)','',ru).strip()
                # Some B sides use the first-team article as the target of their English link.
                suffix=re.search(r' (B|C|II|III)$',club['name'])
                if suffix and not re.search(r' (?:B|C|II|III|Б|С)$',ru):ru+=' '+suffix[1]
                club['name']=ru

def commons_metadata(names):
    f=cache/'photo-info.json'
    items=read(f) if f.exists() else {}
    for group in batch(sorted(set(names)-items.keys()),18):
        files=info(['File:'+n.replace('_',' ') for n in group],url=commons,prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=500,iiextmetadatafilter='Artist|LicenseShortName|LicenseUrl|Attribution|Credit|UsageTerms|Restrictions|License')
        for name in group:
            entry=files['File:'+name.replace('_',' ')]
            ii=(entry.get('imageinfo') or [{}])[0]
            props=ii.get('extmetadata',{})
            meta=lambda k:stripped(props.get(k,{}).get('value',''))
            lic=meta('LicenseShortName')
            author=meta('Artist') or meta('Attribution')
            if (lic.startswith(('CC BY','CC0','Public domain')) and author and ii.get('thumburl')):
                items[name]={'credit':author, 'license':lic,'licenseUrl':meta('LicenseUrl') or ('https://creativecommons.org/publicdomain/mark/1.0/' if lic=='Public domain' else ''),'sourceUrl':ii.get('descriptionurl'),'thumb':ii.get('thumburl'),'original':ii.get('url')}
            else:items[name]=None
        write(f,items)
    return items

previous_file=data/'careers.json'
published=read(previous_file) if previous_file.exists() else {}
photo_sources={photo['src']:photo['sourceUrl'] for entry in published.values() for photo in [entry.get('photo'),*entry.get('gallery',[])] if photo}
def save_photo(args):
    id,entry,meta=args
    if not meta:return None
    file=media/(id+'.webp')
    path='/media/portraits/'+file.name
    if not file.exists() or photo_sources.get(path)!=meta['sourceUrl']:
        try:
            with Image.open(io.BytesIO(get(meta['thumb']).content)) as im:
                im=ImageOps.exif_transpose(im).convert('RGB')
                im.thumbnail((620,740)); im.save(file,format='WEBP',quality=80,method=4)
        except Exception as err:
            print('PHOTO',id,str(err)[:170],flush=True)
            return None
    return {'src':'/media/portraits/'+file.name,**{k:v for k,v in meta.items() if k not in ['thumb','original']}}
localize_clubs(careers)
gallery=read(Path(__file__).parent/'career_gallery.json')
careers['michel-platini']['image']='Platini vs canada.jpg'
careers['gary-lineker']['image']='Gary Linekar.jpg'
infos=commons_metadata([x['image'] for x in careers.values() if x['image']]+[row[0] for rows in gallery.values() for row in rows])
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    photos=list(pool.map(save_photo,[(pid,c,infos.get(c['image'])) for pid,c in careers.items()]))
editorial_file=Path(__file__).parent/'career_editorial.json'
editorial=read(editorial_file) if editorial_file.exists() else {}
for (pid,c),photo in zip(careers.items(),photos):
    c.pop('image')
    positions=c['position'].lower().replace('midfielder forward','midfielder, forward').split(', ')
    c['position']=', '.join(dict.fromkeys(ROLES.get(role,role) for role in positions)).capitalize()
    c.pop('currentField')
    active=next((club['name'] for club in reversed(c['clubs']) if club['start'] and not club['end']),None)
    c['status']='active' if active else 'retired'
    c['currentClub']=active
    c['photo']=photo
    c['income']=[]; c['clips']=[]
    c.update(editorial.get(pid,{}))
    for entry in c['income']:
        entry.setdefault('sourceUrl',c['source']['url'])
    c['gallery']=[]
    for idx,(filename,club,caption,year) in enumerate(gallery.get(pid,[])):
        item=save_photo((pid+'-era-'+str(idx+1),c,infos.get(filename)))
        if item:c['gallery'].append({**item,'club':club,'title':caption,**({'year':year} if year else {})})
    if not c['clubs'] or not c['photo']:
        raise ValueError('Missing verified club history or portrait: '+pid)
write(data/'careers.json',careers)
print('Published',len(careers),'profiles;',sum(bool(c['photo']) for c in careers.values()),'portraits')
