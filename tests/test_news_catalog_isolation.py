"""End-to-end read/write boundary for scheduled news jobs (no network)."""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree,ignore_patterns
import subprocess,sys,hashlib,re

root=Path(__file__).resolve().parents[1]
allowed={'index.html','en/index.html','news/index.html','en/news/index.html',
 'top-5/index.html','en/top-5/index.html','ai-news/index.html','en/ai-news/index.html',
 'tech-companies/index.html','en/tech-companies/index.html','cars/index.html','en/cars/index.html'}

def hashes(path):
 return {p.relative_to(path).as_posix():hashlib.sha256(p.read_bytes()).digest()
         for p in path.rglob('*') if p.is_file() and '__pycache__' not in p.parts}

with TemporaryDirectory() as target:
 work=Path(target)/'site'
 copytree(root,work,ignore=ignore_patterns('.git','node_modules','__pycache__','.pytest_cache'))
 # Half-added launch entries should not prevent a fresh, valid news publication.
 (work/'assets/products.js').write_text('BROKEN CATALOG FIXTURE\n',encoding='utf8')
 (work/'assets/release-facts.json').write_text('BROKEN RELEASE FIXTURE\n',encoding='utf8')
 before=hashes(work)
 for args in (['prerender_home.py','--news-only'],['refresh_news_pages.py']):
  subprocess.run([sys.executable,'scripts/'+args[0],*args[1:]],cwd=work,check=True)
 after=hashes(work)
 changed={p for p in set(before)|set(after) if before.get(p)!=after.get(p)}
 assert changed <= allowed, changed - allowed
 for route in ('index.html','en/index.html'):
  text=(work/route).read_text(encoding='utf8')
  for tag,count in [('TOOLS',10),('ARTICLES',8),('TOP5',5)]:
   section=re.search('<!-- HOME_HUB_'+tag+'_START -->(.*?)<!-- HOME_HUB_'+tag+'_END -->',text,re.S)[1]
   assert len(re.findall(r'<article>|<li>',section))==count,(route,tag)
  assert (text.count('class="pre-news-row"') if route=='index.html' else text.split('id="news"',1)[1].split('</section>',1)[0].count('class="en-news-card"'))==10,route
 print('NEWS_ISOLATION_PASS ignores broken product and release manifests')
