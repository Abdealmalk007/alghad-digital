from pathlib import Path
import json, hashlib, re, sys, xml.etree.ElementTree as ET, subprocess
from html.parser import HTMLParser
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
import build_software_hub as hub
def load(p):return json.loads((R/p).read_text(encoding='utf8'))
items=load('assets/software-hub/catalog.json')['items']; ids={d['id'] for d in items}
assert len(ids)==len(items)==95
legacy=load('assets/tools.json')['items']
assert {x['id'] for x in legacy}=={x['id'] for x in items if x.get('legacy_windows')}
assert all(x['source_verified'] and x['url'].startswith('https://') and x['license_source'].startswith('https://') for x in items)
assert sum(x['category']=='distributions' for x in items)==12
for d in items:
 if d.get('icon'):
  p=R/d['icon'].lstrip('/');assert p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==d['icon_sha256']
class Page(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.links=[];self.assets=[];self.canonical=[];self.lang=None;self.alts={};self.title=0;self.h1=0
 def handle_starttag(self,t,a):
  d=dict(a)
  if t=='html':self.lang=d['lang']
  if t=='article' and 'hub-card' in d.get('class',''):self.ids.append(d['data-id'])
  if t=='a':self.links.append(d.get('href',''))
  if t in ('script','img') and d.get('src'):self.assets.append(d['src'])
  if t=='link':
   if d.get('rel')=='canonical':self.canonical.append(d['href'])
   elif d.get('rel')=='alternate':self.alts[d['hreflang']]=d['href']
   elif d.get('rel')=='stylesheet':self.assets.append(d['href'])
  if t=='h1':self.h1+=1
  if t=='title':self.title+=1
pages=ET.parse(R/'software/sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
assert len(pages)==18
for lang in ('ar','en'):
 for s in ['']+[k for k in hub.SECTIONS if k!='windows']:
  route=hub.route(s,lang);p=R/route.strip('/')/'index.html';q=Page();q.feed(p.read_text(encoding='utf8'))
  expected={x['id'] for x in items if not s or s in x['sections']}
  assert set(q.ids)==expected and len(q.ids)==len(expected),(route,len(q.ids))
  assert q.lang==lang and q.title==q.h1==1 and q.canonical==[hub.DOMAIN+route]
  assert q.alts['ar']==hub.DOMAIN+hub.route(s,'ar') and q.alts['en']==hub.DOMAIN+hub.route(s,'en')
  assert all(hub.route(k,lang) in q.links for k in hub.SECTIONS)
  for a in q.assets:assert a.startswith('/') and (R/a.split('?')[0].lstrip('/')).exists(),a
for path,lang in [('index.html','ar'),('en/index.html','en'),('free-windows-tools/index.html','ar'),('en/free-windows-tools/index.html','en')]:
 q=Page();q.feed((R/path).read_text(encoding='utf8'));assert all(hub.route(k,lang) in q.links for k in hub.SECTIONS),path
assert 'https://alghad.digital/software/sitemap.xml' in (R/'robots.txt').read_text(encoding='utf8')
print('HUB_STATIC_PASS',len(items),'sections',len(hub.SECTIONS),'pages',len(pages),'icons',sum(bool(d.get('icon')) for d in items),'releases',sum(bool(d.get('latest_release')) for d in items))
