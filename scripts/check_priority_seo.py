"""Read-only site checks derived from the SEO Audit and Schema playbooks."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

BASE = 'https://alghad.digital'
ROOT = Path(__file__).resolve().parents[1]
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
TARGETS = {
    '/': ('WebSite', 'الغد الرقمي', 'Alghad Digital'),
    '/protech/': ('AboutPage', 'برو تك', 'ProTech'),
    '/programs/hr/': ('SoftwareApplication', 'الموارد البشرية', 'ProTech HR'),
    '/programs/smart-excel/': ('SoftwareApplication', 'Excel', 'SmartExcelAnalyzer'),
    '/news/': ('CollectionPage', 'أخبار التقنية', 'News'),
}

class Document(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.links, self.meta, self.entries, self.headings = [], [], [], []
        self.lang = None
        self.active, self.parts = None, []
        self.titles = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'html':
            self.lang = attrs.get('lang')
        if tag == 'link':
            self.links.append(attrs)
        if tag == 'meta':
            self.meta.append(attrs)
        if tag in ('title', 'h1') or (tag == 'script' and attrs.get('type') == 'application/ld+json'):
            self.active, self.parts = tag, []

    def handle_data(self, value):
        if self.active:
            self.parts.append(value)

    def handle_endtag(self, tag):
        if tag != self.active:
            return
        value = ''.join(self.parts).strip()
        if tag == 'script':
            self.entries.append(json.loads(value))
        elif tag == 'title':
            self.titles.append(value)
        elif tag == 'h1':
            self.headings.append(value)
        self.active = None

def nodes(data):
    if isinstance(data, list):
        for value in data:
            yield from nodes(value)
    elif isinstance(data, dict):
        if '@type' in data:
            yield data
        yield from nodes(data.get('@graph'))

def validate(data, origin, locale, urls, expected_type, title_term):
    doc = Document(data)
    assert doc.lang == locale, 'incorrect page language'
    assert doc.titles and len(doc.titles) == 1 and title_term.casefold() in doc.titles[0].casefold(), 'missing or unexpected title'
    assert len(doc.headings) == 1 and doc.headings[0], 'expected one visible main heading'
    assert len([m for m in doc.meta if m.get('name') == 'description' and m.get('content','').strip()]) == 1, 'missing or duplicate description'
    for meta in doc.meta:
        if (meta.get('name') or '').lower() in ('robots','googlebot'):
            assert not re.search(r'\b(noindex|none)\b',meta.get('content',''),re.I), 'page blocks indexing'
    assert [a.get('href') for a in doc.links if a.get('rel') == 'canonical'] == [origin], 'wrong or duplicate canonical'
    alts = [(a.get('hreflang'), a.get('href')) for a in doc.links if a.get('rel') == 'alternate' and 'hreflang' in a]
    assert sorted(alts) == sorted(urls.items()), 'missing, duplicate or mismatched reciprocal alternates'
    found = [x for x in nodes(doc.entries) if x['@type'] == expected_type]
    assert len(found) == 1 and found[0].get('url') == origin, 'missing, duplicate or noncanonical JSON-LD entity'
    assert isinstance(found[0].get('name'), str) and found[0]['name'].strip(), 'empty structured name'
    return found[0]

def main():
    sitemap = {x.text for x in ET.parse(ROOT/'sitemap.xml').iter(NS+'loc')}
    failures = []
    for path, (schema, ar_term, en_term) in TARGETS.items():
        urls = {'ar':BASE+path, 'en':BASE+'/en'+path, 'x-default':BASE+path}
        for locale, route, term in (('ar',path,ar_term),('en','/en'+path,en_term)):
            try:
                origin = BASE+route
                assert origin in sitemap, 'missing from sitemap'
                entity = validate((ROOT/route.strip('/')/'index.html').read_text(encoding='utf8'),
                                  origin, locale, urls, 'WebPage' if route == '/en/' else schema, term)
                if route == '/':
                    assert entity['name'] == 'الغد الرقمي', 'incorrect Google site-name signal'
                    assert 'Alghad Digital' in entity.get('alternateName', []), 'missing English brand alias'
                print(f'PASS {route}')
            except (AssertionError, OSError, ValueError, TypeError) as exc:
                failures.append(f'{route}: {exc}')
    if failures:
        raise SystemExit('\n'.join(failures))
    print('PRIORITY_SEO_PASS pages=10')

if __name__ == '__main__':
    main()
