from pathlib import Path
import re,json
R=Path(__file__).resolve().parents[1]
p=R/'scripts/build_v8.py';s=p.read_text(encoding='utf8')
# Install card panel before the existing news section when a stable boundary exists.
# Keep all existing content and generated sections in original order.
for f in ('index.html','en/index.html'):
 t=(R/f).read_text(encoding='utf8')
 print(f,[(m.group(0)[:170]) for m in re.finditer(r'<section\b[^>]*(?:news|featured|download)[^>]*>',t,re.I)][:20])
# Idempotence and nav path checks, including fragments.
import sys
sys.path.insert(0,str(R/'scripts'));import build_v8 as b
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
urls=[]
for f in ['sitemap.xml','software/sitemap.xml']:
 urls.extend(x.text for x in ET.parse(R/f).getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'))
for u in urls:
 route=u.removeprefix(b.DOMAIN);f=R/route.strip('/')/'index.html';t=f.read_text(encoding='utf8')
 assert t.count('V8_NAV_BEGIN')==t.count('V8_ASSETS_BEGIN')==1,route
 assert b.apply(b.apply(t,route),route)==b.apply(t,route),route
 nav=t.split('<!-- V8_NAV_BEGIN -->')[1].split('<!-- V8_NAV_END -->')[0]
 hrefs=re.findall(r'class="v8-link" href="([^"]+)"',nav)
 assert hrefs[:len(b.ITEMS)]==[b.path(x[0],route.startswith('/en/')) for x in b.ITEMS],route
 for href in hrefs:
  path,_,fragment=href.partition('#');target=R/path.strip('/')/'index.html'
  assert target.is_file(),href
  if fragment:assert re.search(r'id=["\x27]'+re.escape(fragment)+r'["\x27]',target.read_text(encoding='utf8')),href
print('V8_STATIC_PASS',len(urls))
