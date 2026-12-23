"""Check every published page, translations, SEO families, links and supplied copy."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from PIL import Image
import build

ROOT=Path(__file__).resolve().parent
families=[{k:v+'index.html' for k,v in build.ROUTES.items()},
          {k:v+'privacy.html' for k,v in build.ROUTES.items()},
          {k:v+'index.html' for k,v in build.GUIDE_ROUTES.items()}]
soups={}
titles=set()
for family in families:
    expected_alts={build.LANGS[k][0]:build.BASE+v.removesuffix('index.html') for k,v in family.items()}
    expected_alts['x-default']=expected_alts['en']
    for lang,route in family.items():
        path=ROOT/route
        text=path.read_text(encoding='utf-8')
        s=BeautifulSoup(text,'html.parser');soups[path.resolve()]=s
        assert '\ufffd' not in text and '???' not in text,path
        assert s.html['lang']==build.LANGS[lang][0],path
        assert len(s.select('h1'))==1,path
        assert s.title.string not in titles,path
        titles.add(s.title.string)
        ids=[t['id'] for t in s.select('[id]')]
        assert len(ids)==len(set(ids)),path
        assert s.select_one('link[rel=canonical]')['href']==build.BASE+route.removesuffix('index.html'),path
        alts=s.select('link[rel=alternate][hreflang]')
        assert len(alts)==8 and {t['hreflang']:t['href'] for t in alts}==expected_alts,path
        assert s.select_one('meta[name=description]')['content'],path
        for field in ['og:title','og:description','og:image','og:image:alt','og:url']:
            assert s.select_one(f'meta[property="{field}"]')['content'],(path,field)
        assert s.select_one('meta[name=google-site-verification]')['content']==build.GOOGLE_SITE_VERIFICATION
        assert s.select_one('meta[name="msvalidate.01"]')['content']==build.BING_SITE_VERIFICATION
        assert not s.select('iframe,meta[http-equiv=refresh]'),path
        # Home pages: one request form posting to the school's Google Apps Script, and our own assets/site.js only.
        forms=s.select('form')
        if family is families[0]:
            assert len(forms)==1 and forms[0]['id']=='request' and forms[0]['action']==build.FORM_ENDPOINT and forms[0]['method']=='post',path
            assert forms[0]['action'].startswith('https://script.google.com/macros/s/') and 'FORM_ID' not in forms[0]['action'],(path,'form endpoint not set')
            for field in ['name','email','phone','level','message','website','lang','page']:
                assert forms[0].select_one(f'[name={field}]'),(path,field)
            assert forms[0].select_one('[name=email]').has_attr('required') and not forms[0].select_one('[name=phone]').has_attr('required'),path
            assert len(s.select('.rv'))==len(build.REVIEWS)==10,(path,'reviews')
        else:
            assert not forms,path
        assert all(t['src'].split('?')[0].endswith(('assets/site.js','assets/analytics.js')) for t in s.select('script[src]')),path
        assert len(s.select('script[src*="assets/analytics.js"]'))==1,(path,'analytics.js missing')
        for script in s.select('script:not([src])'):
            assert script.get('type')=='application/ld+json',path
            data=json.loads(script.string)
            assert not any(key in script.string for key in ['aggregateRating','reviewRating']),path
            for item in data.get('@graph',[]):
                if item.get('@type')=='Article':
                    assert item['author']['name']=='Liuba' and item['publisher']['name']=='Russ with Love'
                    assert item['mainEntityOfPage']==s.select_one('link[rel=canonical]')['href']
        if family is families[0]:
            for value in ['€225','€270','€298','€140','€155','€30','€33','€160','€176','€370','€400','€15','Europe/Rome','Azra','Carolina','Corinne','Federico','Ionella','Luca','04015341201']:
                assert value in text or (value.startswith('€') and (value[1:]+' €' in text or value[1:]+'\u00a0€' in text)),(lang,value)
            # Compact home (2026-12-07): the page shows the essentials only; check that copy.
            d=build.DATA[lang]
            shown=[d['hero'][0],*d['about'],d['approach'][0],d['call'][0],d['call'][1],d['call'][2],d['call'][4],d['app'][0],d['groupPrice'],d['pairText'],d['practical'][3][1],d['timezone']]
            for paragraph in shown:
                assert build.e(paragraph) in text,(lang,paragraph[:40])
            assert s.select_one('#lessons .free-call') and len(s.select('#lessons .plan'))==5,(lang,'prices')
        if family is families[2]:
            assert len(s.select('.guide-resource'))==7
            assert len(s.select('.guide-table tbody tr'))==8
            assert len(s.select('.guide-close .button'))==1
            assert all(a['href'].startswith('https://gramillaapp.github.io/grammilla-support/') for a in s.select('.actions a'))
            assert not any('apps.apple.com' in a['href'] or 'play.google.com' in a['href'] for a in s.select('a[href]'))

for path,s in soups.items():
    for el in s.select('[href],[src]'):
        for key in ['href','src']:
            if not el.has_attr(key):continue
            u=urlsplit(el[key]);url=unquote(u.path)
            if u.scheme in ['https','mailto']:continue
            assert not u.scheme,(path,el[key])
            if url.startswith(build.LOCAL):target=ROOT/url[len(build.LOCAL):]
            else:target=path.parent/url if url else path
            if target.is_dir():target=target/'index.html'
            target=target.resolve()
            assert target.is_relative_to(ROOT) and target.is_file(),(path,el[key],target)
            if u.fragment:
                assert target in soups and soups[target].find(id=u.fragment),(path,el[key])
        if el.name=='img':
            assert el.get('alt') and el.get('width') and el.get('height'),(path,el)
            image=ROOT/el['src'][len(build.LOCAL):] if el['src'].startswith(build.LOCAL) else path.parent/el['src']
            assert Image.open(image).size==(int(el['width']),int(el['height'])),(path,image)

urls=[el.find('{http://www.sitemaps.org/schemas/sitemap/0.9}loc').text for el in ET.parse(ROOT/'sitemap.xml').getroot()]
assert len(urls)==21 and len(set(urls))==21
assert (ROOT/'sitemap.txt').read_text(encoding='utf-8').splitlines()==urls
assert set(urls)=={s.select_one('link[rel=canonical]')['href'] for s in soups.values()}
assert build.ROUTES['en']==''
for k in ['fr','es','de','pt']:
    assert set(build.DATA[k])==set(build.DATA['en']),(k,set(build.DATA['en'])-set(build.DATA[k]))
for size in [540,1080]:assert Image.open(ROOT/'assets'/f'liuba-{size}.webp').size==(size,size)
assert Image.open(ROOT/'assets/social.jpg').size==(1200,630)
print('PASS: 21 UTF-8 pages; 7 complete locales; all local files/anchors; reciprocal hreflang; canonical; JSON-LD; supplied copy; prices; image dimensions; sitemap; no trackers or app-store CTAs.')
