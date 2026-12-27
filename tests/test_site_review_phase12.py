"""Regression: coherent navigation, visible program actions and truthful release metadata."""
from pathlib import Path
import re, sys, subprocess
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build_seo import read_javascript_data
manifest=read_javascript_data('assets/downloads.js','AL_GHAD_DOWNLOADS')
navs=0
for p in ROOT.rglob('index.html'):
    s=p.read_text()
    m=re.search(r'<!-- V8_NAV_BEGIN -->(.*?)<!-- V8_NAV_END -->',s,re.S)
    if not m: continue
    navs+=1
    prefix='/en/' if p.relative_to(ROOT).parts[0]=='en' else '/'
    primary=m[1].split('<details',1)[0]
    for route in ('programs/','software/windows/','software/linux/','software/android/','software/gaming/','top-5/','news/'):
        assert f'href="{prefix}{route}"' in primary, (str(p),route)
    assert '>Giming<' not in m[1]
assert navs>=70
print('UNIFIED_NAV_PASS',navs)
for lang in ('','en/'):
    for slug,e in manifest.items():
        if slug=='masareef': continue
        p=ROOT/lang/'programs'/slug/'index.html'
        if not p.is_file(): continue
        s=p.read_text()
        marker='class="en-actions"' if lang else 'class="actions"'
        assert s.index(marker)<s.index('PROTECH_PROGRAM_EXPERIENCE_BEGIN'),p
        assert 'id="documentation"' in s
        assert 'href="#documentation"' in s[:s.index('PROTECH_PROGRAM_EXPERIENCE_BEGIN')],p
        assert 'data-public-version="'+str(e['version'])+'"' in s,p
        assert any(f['url'] in s[:s.index('PROTECH_PROGRAM_EXPERIENCE_BEGIN')] for f in e['files']),p
        before=subprocess.check_output(['git','show','HEAD:'+p.relative_to(ROOT).as_posix()],cwd=ROOT).decode()
        assert set(re.findall(r'href="(https://github.com/[^"]+/releases/download/[^"]+)"',before))<=set(re.findall(r'href="(https://github.com/[^"]+/releases/download/[^"]+)"',s)),p
print('PROGRAM_RELEASE_ACTION_PASS')
mas=(ROOT/'programs/masareef/index.html').read_text()
assert '/assets/v8.css?v=8.3.1' in mas and '/assets/v8.js?v=8.3.0' in mas
assert 'V8_NAV_BEGIN' in mas and mas.index('id="masareef-download"')<mas.index('ماذا ينجز مصاريف بلس')
assert '<span id="visible-count">6</span>' in (ROOT/'index.html').read_text()
assert 'matched.slice(0,featuredIds.length)' in (ROOT/'assets/app.js').read_text()
print('MASAREEF_AND_HOME_COUNT_PASS')
