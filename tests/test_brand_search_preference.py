"""Read the same published HTML and sitemap fields that crawlers see."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
from xml.etree import ElementTree as ET

R = Path(__file__).resolve().parents[1]
D = 'https://alghad.digital'
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
BRAND = 'الغد الرقمي'
LEGACY = 'الغد' + ' ديجتال'

class Head(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.metas = {}
        self.canonical = []
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'meta' and ('name' in a or 'property' in a):
            self.metas.setdefault(a.get('name') or a['property'], []).append(a.get('content'))
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical.append(a['href'])

def read(route):
    return (R / route.strip('/') / 'index.html').read_text(encoding='utf8')

home = read('/')
sites = []
for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', home, re.S):
    obj = json.loads(raw)
    for node in (obj.get('@graph', [obj]) if isinstance(obj,dict) else obj):
        if node.get('@type') == 'WebSite':
            sites.append(node)
assert len(sites) == 1 and sites[0]['name'] == BRAND, 'Homepage WebSite.name must prefer the approved Arabic name'
assert sites[0]['url'] == D+'/' and sites[0]['alternateName'] == ['Alghad Digital','alghad.digital']
assert '<title>'+BRAND+' |' in home
for route in ['/','/programs/','/news/','/top-5/','/software/windows/','/programs/astool/','/programs/masareef/','/en/','/en/programs/','/en/programs/astool/']:
    p = read(route)
    h = Head(p)
    assert h.canonical == [D+route], route
    assert h.metas['og:site_name'] == ['Alghad Digital' if route.startswith('/en/') else BRAND], route
    assert len(h.metas['description']) == 1 and 65 <= len(h.metas['description'][0]) <= 165, route
    assert h.metas['og:description'] == h.metas['description'], route
    assert h.metas['twitter:description'] == h.metas['description'], route
    assert LEGACY not in p, route
assert '<h1 id="hero-title">الغد الرقمي' in home
assert re.search(r'<a[^>]+href="protech/"[^>]*>[^<]*برو تك', home)
brand = read('/protech/')
assert re.search(r'<h1>برو تك \(ProTech\)', brand)
for page in (home, brand):
    assert '["Pro Tech","برو تك","بروتك"]' in page
assert 'برو تك' in Head(brand).metas['description'][0]
assert 'برو تك' in read('/programs/')
assert D+'/protech/' in (R/'sitemap.xml').read_text(encoding='utf8')
for route, term in [('/protech/', 'برو تك'),('/programs/hr/', 'إدارة الموارد البشرية'),('/programs/smart-excel/', 'تحليل بيانات Excel')]:
    markup=read(route)
    assert term in re.search(r'<title>(.*?)</title>',markup).group(1),route
assert 'href="programs/hr/">إدارة الموارد البشرية' in home
assert 'href="programs/smart-excel/">تحليل بيانات Excel' in home
p = read('/programs/masareef/')
assert 'releases/download/v2.0.1/MasareefPlus.apk' in p and p.count('/assets/share.js?v=2') == 1
h = Head(p)
assert h.metas['og:url'] == [D + '/programs/masareef/']
assert h.metas['twitter:card'] == ['summary_large_image']
maps = [x.text for x in ET.parse(R/'sitemap-index.xml').iter(NS+'loc')]
assert D+'/programs/sitemap.xml' in maps
all_urls = [u.text for m in maps for u in ET.parse(R/m.removeprefix(D+'/')).iter(NS+'loc')]
assert len(all_urls)==len(set(all_urls)) and D+'/programs/masareef/' in all_urls
assert D+'/en/programs/masareef/' not in all_urls, 'Do not claim a nonexistent English page'
print('BRAND_PREFERENCE_PASS one primary WebSite, 10 priority routes,',len(all_urls),'distinct canonical sitemap URLs')
