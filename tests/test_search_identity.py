"""Crawlability and identity checks across every declared sitemap route."""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from search_identity import apply

DOMAIN = 'https://alghad.digital'
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
maps = [x.text for x in ET.parse(ROOT / 'sitemap-index.xml').iter(NS + 'loc')]
assert len(maps) == 4
urls = []
for sitemap in maps:
    urls.extend(x.text for x in ET.parse(ROOT / sitemap.removeprefix(DOMAIN + '/')).iter(NS + 'loc'))
assert len(urls) == len(set(urls))
for url in urls:
    route = url.removeprefix(DOMAIN)
    source = (ROOT / route.strip('/') / 'index.html').read_text(encoding='utf8')
    assert f'rel="canonical" href="{url}"' in source, url
    assert not re.search(r'<meta[^>]+(?:name="robots"|name="googlebot")[^>]+noindex', source), url
    assert source.count('sizes="192x192" href="/icon-192.png"') == 1, url
    assert apply(source, route) == source, url
    assert '<title>' in source and 'name="description"' in source, url
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.DOTALL):
        json.loads(block)
assert 'Disallow: /' not in (ROOT / 'robots.txt').read_text()
print(f'SEARCH_IDENTITY_PASS routes={len(urls)} sitemaps={len(maps)} canonical=PASS jsonld=PASS stable_icon=PASS idempotence=PASS')
