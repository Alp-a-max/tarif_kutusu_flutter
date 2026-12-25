"""Validate bundled Commons photographs, restore missing assets, and build credits."""
import argparse
import hashlib
from pathlib import Path
import subprocess
from urllib.parse import urlparse

from import_recipes import ROOT, CATALOG, ASSETS, load


def checked(name, meta, fetch):
    path = ASSETS/'images'/(name+'.jpg')
    if path.exists():
        data = path.read_bytes()
    elif fetch:
        url = meta['download']
        if urlparse(url).hostname not in ('thumb.wikimedia.org','upload.wikimedia.org') or not url.startswith('https://'):
            raise ValueError('Invalid Commons URL')
        data = subprocess.check_output(['curl','-fsS','--retry','2','--max-time','45',
                                        '-A','TarifKutusu/1.3 offline cookbook','--',url])
    else:
        raise FileNotFoundError(path)
    if not data.startswith(b'\xff\xd8\xff') or hashlib.sha256(data).hexdigest()!=meta['sha256']:
        raise ValueError('Content differs, check photo and license before updating '+name)
    if not path.exists():
        path.write_bytes(data)


def generate(fetch):
    lines=['# TarifKutusu 1.3 · Fotoğraf, video ve tarif kaynakları','',
           'Fotoğraflar Wikimedia Commons üzerinden alındı. Dosyalar değiştirilmedi. Uygulama bazı önizlemeleri ekrana sığdırmak için kırpar. Albümde tam kare bulunur. Teknik, doku ve sunum örnekleri farklı mutfaklardan gelebilir.',
           '', 'Wikibooks katkıcılarının tarifleri Türkçeye uyarlandı. Ölçüler, süreler, bazı malzemeler ve yöntemler düzenlendi. Bu tarif uyarlamaları [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) kapsamındadır. Kaynak sürümün geçmişi katkıcıları gösterir. Fotoğraflar kendi lisanslarını korur.',
           '', 'Videolar harici bağlantıdır. Ölçüler, malzemeler ve teknikler değişebilir. [Pişirme sıcaklıkları için kaynak](https://www.foodsafety.gov/food-safety-charts/safe-minimum-internal-temperatures).','']
    seen={}
    count=0
    for r in load(CATALOG)['recipes']:
        lines.extend(['## '+r['name'],''])
        if 'origin' in r:
            origin=r['origin']
            lines.extend(['[Wikibooks · '+origin['title']+']('+origin['url']+') · CC BY-SA 4.0',''])
        video=r['video']
        lines.extend(['[Yapım videosu]('+video['url']+') · '+video['author']+' '+video['note'],''])
        def add(name, label, credit):
            if name not in seen:
                checked(name,credit,fetch)
                seen[name]=credit
            if seen[name]!=credit:
                raise ValueError('Inconsistent credits '+name)
            title=credit['title'].replace('[','(').replace(']',')')
            lines.append('- '+label+' — ['+title+'](<'+credit['source']+'>) · '+credit['artist']+' · ['+credit['license']+']('+credit['link']+')')
        add('food_'+r['id'],'Sunum',r['credit'])
        for i,step in enumerate(r['steps'],1):
            for item in [step,*step.get('more',[])]:
                count+=1
                add(item['photo'],'Adım '+str(i)+' · '+item['caption'],item['photoCredit'])
        lines.append('')
    (ROOT/'licenses/PHOTOS.md').write_text('\n'.join(lines),encoding='utf-8')
    print(len(seen),'unique photos,',count,'preparation frames')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore',action='store_true',help='Download missing images after validation')
    generate(parser.parse_args().restore)
