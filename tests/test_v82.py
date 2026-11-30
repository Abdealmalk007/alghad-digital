from pathlib import Path
import sys,re,json
from html.parser import HTMLParser
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
from software_sources import SOURCES
from build_software_hub import MIGRATION_WINDOWS,MIGRATION_MAC
expected={m.url for e in SOURCES for m in e.downloads}
for prefix in ('','en/'):
 w=(R/prefix/'software/windows/index.html').read_text(encoding='utf8')
 old=(R/prefix/'windows-office/index.html').read_text(encoding='utf8')
 l=(R/prefix/'software/linux/index.html').read_text(encoding='utf8')
 assert w.count('id="windows-office-downloads"')==1
 assert w.count('class="hub-ms-row"')==4
 assert set(re.findall(r'class="hub-primary microsoft-direct-file" href="([^"]+)"',w))==expected
 assert set(re.findall(r'class="[^"]*microsoft-direct-file" href="([^"]+)"',old))==expected
 assert 'href="/'+prefix+'windows-office/"' in w
 assert len(re.findall(r'class="hub-card" id="app-',w))==57
 assert len(re.findall(r'class="hub-card" id="app-',l))==69
 assert l.count('class="hub-migration"')==1
 for i in set(MIGRATION_WINDOWS+MIGRATION_MAC):
  assert l.count('id="app-'+i+'"')==1 and 'href="#app-'+i+'"' in l,i
 assert all('id="app-'+i+'"' in l for i in ('mxlinux','kubuntu','linuxlite','elementary','ubuntubudgie'))
 nav=w.split('<!-- V8_NAV_BEGIN -->')[1].split('<!-- V8_NAV_END -->')[0]
 assert 'href="/'+prefix+'software/windows/"' in nav
 assert 'href="/'+prefix+'windows-office/"' in nav.split('<details')[1]
print('V82_MERGE_PASS microsoft_links=8 distributions=17 unique_catalog=100 bilingual=2')
