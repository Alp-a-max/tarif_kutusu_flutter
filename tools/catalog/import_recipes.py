"""Build a Turkish, version-pinned offline cookbook from the Wikibooks API."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlencode, urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ASSETS = ROOT / 'assets'
CATALOG = ASSETS / 'data/recipes.json'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def get_revisions(pins, cache):
    pages = {}
    files = sorted(cache.glob('recipes*.json')) if cache else []
    if cache and not files:
        raise ValueError('No cached API pages')
    if cache:
        results = (load(f) for f in files)
    else:
        ids = list(pins.values())
        results = (fetch(ids[i:i+10]) for i in range(0, len(ids), 10))
    for result in results:
        for page in result['query']['pages']:
            key = str(page.get('pageid'))
            if key not in pins:
                continue
            version = page['revisions'][0]
            if version['revid'] != pins[key] or not page['title'].startswith('Cookbook:'):
                raise ValueError('Unexpected revision '+key)
            pages[key] = page
    if set(pages) != set(pins):
        raise ValueError('Missing pages '+str(set(pins)-set(pages)))
    return pages


def fetch(ids):
    url = 'https://en.wikibooks.org/w/api.php?' + urlencode(dict(
        action='query', format='json', formatversion=2, prop='revisions|info',
        inprop='url', rvprop='ids|content', rvslots='main', revids='|'.join(map(str, ids))))
    return json.loads(subprocess.check_output([
        'curl', '-fsS', '--retry', '2', '--max-time', '40',
        '-A', 'TarifKutusu/1.3 (offline Android cookbook)', '--', url]))


def ingredients(spec, text, foods):
    # Each translation refers to the source bullet in the pinned revision.
    # A leading index jumps over optional items. + marks a local addition.
    lines = [s[1:].strip() for s in text.splitlines() if s.startswith('*')]
    totals = Counter()
    origins = {}
    cursor = 0
    for token in spec.split():
        parts = token.split(':')
        if len(parts) == 3:
            cursor = int(parts.pop(0))
        food, weight = parts
        extra = food.startswith('+')
        food = food.lstrip('+')
        if food not in foods or int(weight) <= 0:
            raise ValueError(token)
        if not extra:
            line = lines[cursor]
            if not line:
                raise ValueError('Empty source ingredient')
            origins.setdefault(food, []).append(cursor)
            cursor += 1
        totals[food] += int(weight)
    return [dict(food=key, grams=g, sourceRows=origins.get(key, []),
                 pantryRequired=key not in ('Water','Salt','Black','Oil'))
            for key,g in totals.items()]


def compile_recipe(block, page, foods, photo):
    page_id,key,name,category,count,duration,weight,spec,summary = block[0].split('|')
    version = page['revisions'][0]
    raw = version['slots']['main']['content']
    if not re.search(r'^#', raw, re.M):
        raise ValueError('No preparation steps for '+key)
    steps = []
    for line in block[1:]:
        title, instruction, cue, *minutes = line.split('|')
        steps.append(dict(title=title,instruction=instruction,visualCue=cue,
                          timerMinutes=int(minutes[0]) if minutes else None))
    origin = dict(title=page['title'],pageId=int(page_id),revision=version['revid'],
                  url='https://en.wikibooks.org/w/index.php?oldid='+str(version['revid']),
                  license='CC BY-SA 4.0',author='Wikibooks contributors',
                  sourceHash=sha256(raw.encode()).hexdigest())
    return dict(id=key,name=name,category=category,description=summary,servings=int(count),
                minutes=int(duration),cookedGrams=int(weight),
                vegetarian=key not in ('patatescorba','tarhana'),
                baked=key in ('naan','baklava','kek','borek','sarimsak'),
                ingredients=ingredients(spec,raw,foods),steps=steps,credit=photo,origin=origin)


def build(cache=None):
    db = load(CATALOG)
    pins = load(HERE/'revisions.json')
    pages = get_revisions(pins, cache)
    credits = load(HERE/'photos.json')
    db['recipes'] = [r for r in db['recipes'] if 'origin' not in r]
    for row in (HERE/'foods.txt').read_text().splitlines():
        key,label,values,shape = row.split('|')
        db['foods'][key] = dict(label=label,nutrition=list(map(float,values.split())))
        if not re.fullmatch('[A-Za-z]+',key) or not re.fullmatch('[A-Za-z0-9., -]+',shape):
            raise ValueError(key)
        glyph = ASSETS / 'images' / ('glyph_'+key+'.svg')
        glyph.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
                         '<path fill="none" stroke="#fff" stroke-width="1.55" stroke-linecap="round" '
                         'stroke-linejoin="round" d="'+shape+'"/></svg>')
    rows = (HERE/'tr.txt').read_text().splitlines()
    if len(rows) != len(pages)*4:
        raise ValueError('Translation count does not match source')
    for i in range(0,len(rows),4):
        page_id,key = rows[i].split('|')[:2]
        page = pages.pop(page_id)
        db['recipes'].append(compile_recipe(rows[i:i+4],page,db['foods'],credits[key]))
    sections = {}
    icons = dict(line.split(' ',1) for line in (HERE/'shelf_icons.txt').read_text().splitlines())
    for row in (HERE/'shelves.txt').read_text().splitlines():
        category,items = row.split('|')
        if ';' in items:
            for item in items.split(';'):
                food,label = item.split(' ',1)
                db['foods'][food]=dict(label=label,nutrition=None,pantryOnly=True)
                path=icons[food]
                if not re.fullmatch('[A-Za-z0-9., -]+',path):
                    raise ValueError(food)
                (ASSETS/'images'/('glyph_'+food+'.svg')).write_text(
                    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
                    '<path fill="none" stroke="#fff" stroke-width="1.55" stroke-linecap="round" '
                    'stroke-linejoin="round" d="'+path+'"/></svg>')
                sections[food]=category
        else:
            for food in items.split():
                sections[food]=category
    assert set(db['foods'])-{'Water'}==set(sections)
    for food,category in sections.items():
        db['foods'][food]['shelf']=category
    guides=load(HERE/'guides.json')
    stages = load(HERE/'steps.json')
    seen = set()
    for r in db['recipes']:
        key = r['id']
        img = ASSETS / 'images' / ('food_'+key+'.jpg')
        c = credits[key]
        if not re.fullmatch('[a-z0-9_]+',key) or key in seen:
            raise ValueError('Duplicate or unsupported id '+key)
        if not c['artist'] or not c['license'] or not c['link'] or urlparse(c['source']).hostname!='commons.wikimedia.org':
            raise ValueError('Missing photo credit '+key)
        if sha256(img.read_bytes()).hexdigest()!=c['sha256']:
            raise ValueError('Unexpected photo '+key)
        r['credit']=c
        images = {c['sha256']}
        if len(stages[key])!=len(r['steps']):
            raise ValueError('Missing step photos for '+key)
        for step, media in zip(r['steps'],stages[key]):
            for media_item in [media,*media.get('more',[])]:
                name = media_item['photo']
                if not re.fullmatch('process_[a-z0-9_]+', name):
                    raise ValueError(name)
                credit = media_item['photoCredit']
                digest = sha256((ASSETS / 'images' / (name+'.jpg')).read_bytes()).hexdigest()
                if digest in images or digest!=credit['sha256']:
                    raise ValueError('Incorrect or repeated photo '+key)
                if not all(credit.get(k) for k in ('artist','title','source','license','link')):
                    raise ValueError('Incomplete attribution '+name)
                images.add(digest)
            step.pop('more',None)
            step.update(media)
        r.update(guides[key])
        if not re.fullmatch(r'https://www\.youtube\.com/watch\?v=[a-zA-Z0-9_-]{11}',r['video']['url']):
            raise ValueError('Unexpected video '+key)
        seen.add(key)
    return db


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,help='Use archived API responses instead of fetching them')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    output=build(args.cache)
    if args.check:
        if output!=load(CATALOG):
            raise SystemExit('Catalog differs')
    else:
        target=CATALOG.with_suffix('.new')
        target.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
        target.replace(CATALOG)
    print(len(output['recipes']),'recipes,',len(output['foods']),'foods')

