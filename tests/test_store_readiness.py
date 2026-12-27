"""Only explicitly verified Store records can enable a Microsoft link."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from store_release_links import validate, apply, public_map
current=json.loads((ROOT/'config/microsoft-store-releases.json').read_text())
public_current=validate(current)
if not public_current:
    for p in (ROOT/'index.html',ROOT/'en/index.html',ROOT/'programs/smart-excel/index.html',ROOT/'en/programs/hr/index.html'):
        s=p.read_text();assert 'class="store-download-cta"' not in s
else:
    for slug,url in public_map(public_current).items():
        assert url in (ROOT/'programs'/slug/'index.html').read_text()
fixture={"schema":1,"published":{"smart-excel":{"store_id":"9TESTONLY123","verified_date":"2026-12-27","visibility":"public","listing_title":"Synthetic test only"}}}
active=validate(fixture)
assert public_map(active)=={'smart-excel':'https://apps.microsoft.com/detail/9TESTONLY123'}
html='<html><head></head><body><div class="actions"><a href="https://github.com/Abdealmalk007/SmartExcelAnalyzer-30.7/releases/download/v30.7.11/SmartExcelAnalyzer_30.7.11_Setup.exe">GitHub download</a></div></body></html>'
downloads={'smart-excel':{'files':[{'url':'https://github.com/Abdealmalk007/SmartExcelAnalyzer-30.7/releases/download/v30.7.11/SmartExcelAnalyzer_30.7.11_Setup.exe'}]}}
updated=apply(html,active,downloads,False)
assert updated.count('https://apps.microsoft.com/detail/9TESTONLY123')==1
assert 'GitHub download' in updated and updated.index('store-download-cta')<updated.index('GitHub download')
assert apply(updated,active,downloads,False)==updated
assert apply(updated,{},downloads,False)==html
from unittest import TestCase
reject = TestCase().assertRaises
for value in ['https://evil.example','ABC<script>','9TESTONLY123?foo']:
    bad={"schema":1,"published":{"smart-excel":dict(fixture['published']['smart-excel'],store_id=value)}}
    reject(ValueError, validate, bad)
bad={"schema":1,"published":{"smart-excel":dict(fixture['published']['smart-excel'],visibility='draft')}}
reject(ValueError, validate, bad)
print('MICROSOFT_STORE_LINK_READINESS_PASS production registry validated; explicit published synthetic gate; GitHub preserved')
