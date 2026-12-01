from pathlib import Path
import json,re,sys
from html.parser import HTMLParser
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
from catalog_platforms import PLATFORMS, ranked
from build_courses import records,CATS
from learning_courses import all_courses
catalog=json.loads((R/'assets/software-hub/catalog.json').read_text(encoding='utf8'))['items']
lookup={d['id']:d for d in catalog};assert len(lookup)==100
for platform,ids in PLATFORMS.items():
 expected=set(ids.split())
 assert {d['id'] for d in catalog if platform in d['platforms']}==expected
 for lang in ('','en/'):
  s=(R/lang/'software'/platform/'index.html').read_text(encoding='utf8')
  observed=re.findall(r'class="hub-card" id="app-([a-z0-9-]+)"',s)
  assert set(observed)==expected and len(observed)==len(expected),(platform,lang)
  order=ranked([lookup[i] for i in expected],platform)
  if platform=='linux':
   order=[d for d in order if d['category']=='distributions']+[d for d in order if d['category']!='distributions']
   assert s.count('class="hub-group"')==2
   assert all(lookup[i]['category']=='distributions' for i in observed[:17])
  assert observed==[d['id'] for d in order],(platform,lang,'ordering')
assert set(PLATFORMS['android'].split()).isdisjoint({'scrcpy','rufus','powertoys','ubuntu'})
assert 'ubuntu' not in PLATFORMS['windows'].split()
for lang in ('','en/'):
 s=(R/lang/'software/github/index.html').read_text(encoding='utf8')
 ids=re.findall(r'class="hub-card" id="app-([a-z0-9-]+)"',s)
 measured=[lookup[i]['stars'] for i in ids if lookup[i].get('stars') is not None]
 assert measured==sorted(measured,reverse=True)
 s=(R/lang/'software/courses/index.html').read_text(encoding='utf8')
 assert re.findall(r'class="hub-card" id="course-([a-z0-9-]+)"',s)==[x['id'] for x in all_courses()]
 assert len(records())==24 and len({x[1] for x in records()})==12
 for row in records():assert row[4].startswith('https://') and row[4] in s
raw=(R/'assets/software-hub/search-data.js').read_text(encoding='utf8')
data=json.loads(raw.strip().removeprefix('window.AL_GHAD_HUB_SEARCH = ').removesuffix(';'))
from build_learning import articles
assert len(data)==2*(len(catalog)+len(all_courses())+len(articles()))
for d in data:
 path,_,anchor=d['url'].partition('#');f=R/path.strip('/')/'index.html';assert f.is_file()
 if anchor:assert 'id="'+anchor+'"' in f.read_text(encoding='utf8')
print(f'CATALOG_COURSES_PASS platforms=4 courses={len(all_courses())} categories={len(CATS)} search={len(data)} distributions=17')
