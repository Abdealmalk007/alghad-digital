"""End-to-end read/write boundary for scheduled news jobs (no network)."""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree,ignore_patterns
import subprocess,sys,hashlib,re

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from check_news_boundary import ALLOWED
from news_fragments import FragmentSpans
allowed={'index.html','en/index.html','news/index.html','en/news/index.html',
 'top-5/index.html','en/top-5/index.html','ai-news/index.html','en/ai-news/index.html',
 'tech-companies/index.html','en/tech-companies/index.html','cars/index.html','en/cars/index.html'}
allowed.update('assets/'+name for name in ['news.json','news-data.js','industry-news.json',
 'industry-news-data.js','top5-news.json','translation-cache.json','top5-translation-cache.json'])
assert allowed <= ALLOWED

def home_shell(text, english):
 if english:
  spans=FragmentSpans(text,('section','#news')).spans
  assert len(spans)==1
  a,b=spans[0];text=text[:a]+'NEWS'+text[b:]
 else:
  text=re.sub(r'<!-- PRE_RENDER_NEWS_START -->.*?<!-- PRE_RENDER_NEWS_END -->','NEWS',text,flags=re.S)
 text=re.sub(r'<!-- HOME_FRONT_NEWS_START -->.*?<!-- HOME_FRONT_NEWS_END -->','FRONT',text,flags=re.S)
 return re.sub(r'<!-- HOME_HUB_TOP5_START -->.*?<!-- HOME_HUB_TOP5_END -->','TOP5',text,flags=re.S)

def hashes(path):
 return {p.relative_to(path).as_posix():hashlib.sha256(p.read_bytes()).digest()
         for p in path.rglob('*') if p.is_file() and '__pycache__' not in p.parts}

for mode in ('broken', 'missing'):
 with TemporaryDirectory() as target:
  work=Path(target)/'site'
  copytree(root,work,ignore=ignore_patterns('.git','node_modules','__pycache__','.pytest_cache','qa-*','QA'))
 # Half-added launch entries should not prevent a fresh, valid news publication.
  for name in ('products.js','downloads.js','release-facts.json','software-hub/catalog.json','software-hub/seed-verified.json'):
   p=work/'assets'/name
   if mode=='missing':p.unlink()
   else:p.write_text('BROKEN CATALOG FIXTURE\n',encoding='utf8')
  before=hashes(work)
  preserved={route:(work/route).read_text(encoding='utf8') for route in ('index.html','en/index.html')}
  subprocess.run([sys.executable,'tests/news_pipeline_fixture.py'],cwd=work,check=True)
  after=hashes(work)
  changed={p for p in set(before)|set(after) if before.get(p)!=after.get(p)}
  assert changed <= allowed, changed - allowed
  assert 'assets/news.json' in changed, 'Fixture did not actually refresh news'
  for route,original in preserved.items():
   text=(work/route).read_text(encoding='utf8')
   assert home_shell(text,route.startswith('en/'))==home_shell(original,route.startswith('en/')),route+' shell changed'
   for tag in ('TOOLS','ARTICLES'):
    pattern='<!-- HOME_HUB_'+tag+'_START -->(.*?)<!-- HOME_HUB_'+tag+'_END -->'
    assert re.search(pattern,text,re.S)[0]==re.search(pattern,original,re.S)[0],(route,tag)
   assert re.findall(r'<section\b[^>]*\bid="([^"]+)"',text)==re.findall(r'<section\b[^>]*\bid="([^"]+)"',original),route
  print('NEWS_ISOLATION_PASS',mode,'manifests; changed=',sorted(changed))
