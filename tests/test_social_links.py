from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
from html.parser import HTMLParser
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
from build_v8 import apply
links=json.loads((R/'assets/social-links.json').read_text(encoding='utf8'))
assert len(links)==4 and {x['id'] for x in links}=={'facebook','x','instagram','tiktok'}
assert all(x['url'].startswith('https://') and 'myaccount.google.com' not in x['url'] for x in links)
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,t,a):
  d=dict(a)
  if t=='a':
   assert d['target']=='_blank' and 'noopener' in d['rel']
   self.links.append(d['href'])
urls=[]
for f in ['sitemap.xml','software/sitemap.xml']:
 urls.extend(x.text for x in ET.parse(R/f).getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'))
for u in urls:
 route=u.removeprefix('https://alghad.digital');p=R/route.strip('/')/'index.html';s=p.read_text(encoding='utf8')
 assert s.count('SOCIAL_LINKS_BEGIN')==1 and s.count('/assets/social-links.css?v=1')==1,route
 q=Links();q.feed(s.split('<!-- SOCIAL_LINKS_BEGIN -->')[1].split('<!-- SOCIAL_LINKS_END -->')[0])
 assert q.links==[x['url'] for x in links],route
 assert apply(apply(s,route),route)==apply(s,route),route
print('SOCIAL_LINKS_PASS pages='+str(len(urls))+' links=4')
