"""Offline execution of every news producer, with deterministic feed responses."""
import datetime as dt
import json
import runpy
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import update_news as general
import update_industry_news as industry
import translate_news
import build_top5
import top5_translate

stamp = dt.datetime.now(dt.timezone.utc).isoformat().replace('+00:00', 'Z')
news = json.loads((ROOT / 'assets/news.json').read_text(encoding='utf8'))
official = json.loads((ROOT / 'assets/industry-news.json').read_text(encoding='utf8'))


def feed(spec):
    ident, name, url, host, broad = spec
    rows = [dict(a, title=a['title']+' QA fixture', published_at=stamp)
            for a in news['articles'] if a['source'] == ident]
    return ident, name, url, len(rows), rows, ''


def official_feed(spec):
    rows = [dict(a, topic=topic, published_at=stamp) for topic, group in official['topics'].items()
            for a in group['articles'] if a['source'] == spec['id']]
    return spec, rows, None


with patch('urllib.request.urlopen', side_effect=AssertionError('Unexpected network access')):
    # An outage must preserve the previous JSON and JS, including timestamps.
    before = {p: p.read_bytes() for p in (ROOT / 'assets').glob('*news*') if p.is_file()}
    with patch.object(general, 'gather', side_effect=lambda s: (*s[:3], 0, [], 'fixture outage')):
        assert general.main() == 2
    with patch.object(industry, 'fetch_one', side_effect=lambda s: (s, [], 'fixture outage')):
        assert industry.main() == 2
    assert all(p.read_bytes() == value for p, value in before.items())
    with patch.object(general, 'gather', side_effect=feed):
        assert general.main() == 0
    with patch.object(industry, 'fetch_one', side_effect=official_feed):
        assert industry.main() == 0
    with patch.object(translate_news, 'translate_title', return_value=None):
        assert translate_news.main() == 0
    with patch.object(build_top5, 'fetch_extra', return_value=[]), patch.object(top5_translate, 'translate', return_value=None):
        build_top5.main()
    for script, args in [('prerender_home.py', ['--news-only']), ('refresh_news_pages.py', [])]:
        with patch.object(sys, 'argv', [script, *args]):
            runpy.run_path(str(ROOT / 'scripts' / script), run_name='__main__')
print('OFFLINE_NEWS_PIPELINE_PASS outage preserves snapshots; new fixture published locally')

# Translation outage must never surface untranslated headlines in Arabic sections.
from html import unescape
from build_site_search import article_record
fresh_general=json.loads((ROOT/'assets/news.json').read_text(encoding='utf8'))
fresh_industry=json.loads((ROOT/'assets/industry-news.json').read_text(encoding='utf8'))
fresh_top=json.loads((ROOT/'assets/top5-news.json').read_text(encoding='utf8'))
missing=[(row,'tech') for row in fresh_general['articles'] if row.get('translation_status')=='unavailable']
for topic,section in fresh_industry['topics'].items():
    missing.extend((row,topic) for row in section['articles'] if row.get('translation_status')=='unavailable')
assert missing,'Expected at least one unseen English title after zero translation success'
raw_only={row['title'] for row,_ in missing}
raw_only.update(a['original_title'] for rows in fresh_top['topics'].values() for a in rows if not a.get('title_ar') and len(__import__('re').findall(r'[\u0621-\u064a]',a['original_title']))<4)
for route in ('index.html','news/index.html','ai-news/index.html','tech-companies/index.html','cars/index.html','top-5/index.html'):
    page=unescape((ROOT/route).read_text(encoding='utf8'))
    assert not any(title in page for title in raw_only),f'Arabic page leaked untranslated headline: {route}'
assert all(article_record(row,topic,n)['lang']=='en' for n,(row,topic) in enumerate(missing))
english='\n'.join(unescape((ROOT/route).read_text(encoding='utf8')) for route in ('en/news/index.html','en/ai-news/index.html','en/tech-companies/index.html','en/cars/index.html','en/top-5/index.html','en/index.html'))
assert any(title in english for title in raw_only),'English edition lost the untranslated original headlines'
print(f'ZERO_TRANSLATION_COVERAGE_PASS {len(raw_only)} untranslated headlines excluded from Arabic and English originals preserved')
