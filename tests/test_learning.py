"""Learning data contracts, published routes, schema and preserved content."""
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from learning_courses import all_courses
from build_learning import articles
from build_courses import CATS, records

rows = all_courses()
arabic = [row for row in rows if 'ar' in row['languages']]
assert len(arabic) == 27 and len(rows) == 51
assert {row['category'] for row in arabic} == set(CATS)
assert all(row['free_content'] and row['evidence_url'].startswith('https://') for row in arabic)
assert len({row['id'] for row in rows}) == len(rows)
assert all(row[0] in {course['id'] for course in rows} for row in records())
urls = {node.text for node in ET.parse(ROOT / 'articles/sitemap.xml').getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
for lang in ('ar', 'en'):
    prefix = '/en' if lang == 'en' else ''
    course_page = (ROOT / (prefix + '/software/courses/').strip('/') / 'index.html').read_text(encoding='utf8')
    assert course_page.count('class="hub-card"') == len(rows)
    for control in ('hub-language', 'hub-level', 'hub-category', 'hub-search'):
        assert 'id="' + control + '"' in course_page
    for row in articles():
        route = prefix + '/articles/' + row['slug'] + '/'
        assert 'https://alghad.digital' + route in urls
        page = (ROOT / route.strip('/') / 'index.html').read_text(encoding='utf8')
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page).group(1))
        assert schema['@type'] == 'TechArticle' and schema['inLanguage'] == lang
        assert page.count('<h1>') == 1
        assert '/assets/site-search.js?' in page
        for href in re.findall(r'href="(/[^"?#]*)', page):
            target = ROOT / href.strip('/')
            assert (target / 'index.html').exists() if href.endswith('/') else target.exists(), href
print(f'LEARNING_TEST_PASS courses={len(rows)} Arabic={len(arabic)} categories={len(CATS)} articles={len(articles())} translated_pages={2*len(articles())}')
