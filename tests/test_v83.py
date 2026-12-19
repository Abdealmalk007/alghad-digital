from pathlib import Path
import sys,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
from build_v8 import apply
from html.parser import HTMLParser
class Tiles(HTMLParser):
 def __init__(self):
  super().__init__();self.tiles=[];self.current=None
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='a' and a.get('class') in ('v8-tile','hub-tile'):
   assert self.current is None
   self.current=[a['href'],0];self.tiles.append(self.current)
  if t=='svg' and self.current is not None:
   assert a.get('aria-hidden')=='true'
   self.current[1]+=1
 def handle_endtag(self,t):
  if t=='a':self.current=None
urls=[]
for f in ['sitemap.xml','software/sitemap.xml','articles/sitemap.xml']:
 urls.extend(x.text for x in ET.parse(R/f).getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'))
count=0
for u in urls:
 route=u.removeprefix('https://alghad.digital')
 f=R/route.strip('/')/'index.html';s=f.read_text(encoding='utf8')
 player=re.fullmatch(r"/(?:en/)?software/gaming/play/([a-z-]+)/",route)
 if player:
  assert '/assets/v8-quality.css' not in s,route
  assert s.count('/assets/arcade.css?v=1')==1 and s.count('/assets/arcade-play.css?v=1')==1,route
  assert s.count('/assets/arcade-play.js?v=1')==1,route
  assert f'data-arcade-game="{player[1]}"' in s and 'data-arcade-stage hidden' in s,route
  assert "connect-src 'none'" in s,route
 else:
  # Masareef Plus is a hand-built Arabic-only page without the V8 shell.
  assert s.count('/assets/v8-quality.css?v=8.4.0')==(0 if route=='/programs/masareef/' else 1),route
 assert apply(apply(s,route),route)==apply(s,route),route
 parser=Tiles();parser.feed(s)
 for href,n in parser.tiles:
  assert n==1,(route,href,n)
  assert (R/href.strip('/')/'index.html').exists(),href
  count+=1
 if route in ('/','/en/'):assert len(parser.tiles)==13
css=(R/'assets/v8-quality.css').read_text(encoding='utf8')
for token in ['--quality-muted','#334155','#CBD5E1','pointer-events:none','focus-visible','.translation-disclaimer','.original-news-title']:
 assert token in css,token
print('V83_STATIC_PASS pages='+str(len(urls))+' tiles='+str(count))
