from pathlib import Path
import re,sys,tempfile
from html.parser import HTMLParser
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
import build_seo as seo
products=seo.read_javascript_data('assets/products.js','AL_GHAD_PRODUCTS')
downloads=seo.read_javascript_data('assets/downloads.js','AL_GHAD_DOWNLOADS')
def check(s):
 cards=re.findall(r'<article\b[^>]*class="directory-card"[^>]*>.*?</article>',s,re.S)
 assert len(cards)==len(products)
 seen=set()
 for index,c in enumerate(cards):
  slug=re.search(r'<h2><a href="([a-z0-9-]+)/">',c)[1]
  x=next(p for p in products if p['id']==slug)
  assert seo.catalog_artwork(x, first=index==0) in c and c.count('class="directory-program-art"')==1
  assert (R/x['preview']).is_file()
  assert ('fetchpriority="high"' in c)==(index==0)
  assert ('loading="lazy"' in c)==(index!=0)
  seen.add(slug)
 assert len(seen)==len(products)
check((R/'programs/index.html').read_text(encoding='utf8'))
with tempfile.TemporaryDirectory() as d:
 seo.PAGES_DIR=Path(d)
 seo.render_catalog(products,downloads)
 check((Path(d)/'index.html').read_text(encoding='utf8'))
print('PROGRAM_CATALOG_ART_PASS',len(products))
