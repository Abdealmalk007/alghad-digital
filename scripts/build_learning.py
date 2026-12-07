"""Build bilingual original tutorials and preserve them in the daily pipeline."""
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from learning_common import DOMAIN, esc, shell
from learning_courses import render as courses

ROOT = Path(__file__).resolve().parents[1]
NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'


def articles():
    rows = json.loads((ROOT / 'assets/articles.json').read_text(encoding='utf-8'))
    ids = set()
    for row in rows:
        slug = row['slug']
        if slug in ids or not slug or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in slug):
            raise ValueError('Invalid article slug')
        ids.add(slug)
        for lang in ('ar', 'en'):
            if not row[lang]['sections'] or not row[lang]['description']:
                raise ValueError('Missing article translation: ' + slug)
        if not all(source['url'].startswith('https://') for source in row['sources']):
            raise ValueError('Article sources must use HTTPS')
    return rows


def detail(row, lang):
    en = lang == 'en'
    prefix = '/en' if en else ''
    data = row[lang]
    toc = ''.join(f'<li><a href="#step-{i}">{esc(section["title"])}</a></li>' for i, section in enumerate(data['sections'], 1))
    sections = []
    for i, section in enumerate(data['sections'], 1):
        code = '<pre tabindex="0" dir="ltr"><code>' + esc(section['code']) + '</code></pre>' if section.get('code') else ''
        sections.append(f'<section id="step-{i}"><h2>{esc(section["title"])}</h2><p>{esc(section["text"])}</p>{code}</section>')
    sources = ''.join(f'<li><a href="{esc(source["url"])}" target="_blank" rel="noopener noreferrer">{esc(source["name"])}</a></li>' for source in row['sources'])
    content = f'''<article class="learning-article"><a href="{prefix}/articles/">{'All articles' if en else 'جميع المقالات'} ←</a><header class="hub-hero"><p class="learning-eyebrow">{esc(data['category'])}</p><h1>{esc(data['title'])}</h1><p>{esc(data['description'])}</p><p>ALGHAD DIGITAL · <time datetime="{row['date']}">{row['date']}</time></p></header><nav class="article-toc" aria-label="{'Contents' if en else 'محتويات المقال'}"><h2>{'In this article' if en else 'في هذا المقال'}</h2><ol>{toc}</ol></nav>{''.join(sections)}<section class="article-sources"><h2>{'Official references' if en else 'مراجع رسمية للتوسع'}</h2><ul>{sources}</ul></section><aside class="article-related"><h2>{'Continue learning' if en else 'واصل التعلم'}</h2><a href="{prefix}/software/courses/">{'Explore free courses' if en else 'استكشف الكورسات المجانية'}</a> · <a href="{prefix}/articles/">{'More technical guides' if en else 'المزيد من الشروحات التقنية'}</a></aside></article>'''
    route = '/articles/' + row['slug'] + '/'
    schema = {'@context': 'https://schema.org', '@type': 'TechArticle', 'headline': data['title'], 'description': data['description'], 'inLanguage': lang, 'datePublished': row['date'], 'dateModified': row['date'], 'author': {'@type': 'Organization', 'name': 'ALGHAD DIGITAL', 'url': DOMAIN}, 'mainEntityOfPage': DOMAIN + prefix + route}
    return shell(lang, route, data['title'], data['description'], content, schema)


def index(rows, lang):
    en = lang == 'en'
    prefix = '/en' if en else ''
    title = 'Practical technology articles' if en else 'مقالات تقنية وشروحات عملية'
    description = ('Practical guides to programming, developer tools, web concepts and safe downloads, with clear examples and links to official documentation.' if en else 'شروحات تقنية عملية في البرمجة وأدوات المطورين ومفاهيم الويب وأمان التحميلات، بأمثلة واضحة ومراجع رسمية تساعدك على مواصلة التعلم.')
    cards = []
    categories = {}
    for row in rows:
        data = row[lang]
        categories[row['category']] = data['category']
        cards.append(f'<article class="hub-card" data-category="{row["category"]}" data-search="{esc(data["title"] + " " + data["description"])}"><p class="learning-eyebrow">{esc(data["category"])}</p><h2><a href="{prefix}/articles/{row["slug"]}/">{esc(data["title"])}</a></h2><p>{esc(data["description"])}</p><time datetime="{row["date"]}">{row["date"]}</time><a class="hub-primary" href="{prefix}/articles/{row["slug"]}/">{("Read guide" if en else "اقرأ الشرح")}</a></article>')
    options = ''.join(f'<option value="{key}">{esc(value)}</option>' for key, value in categories.items())
    content = f'''<section class="hub-hero learning-hero"><p class="learning-eyebrow">{'UNDERSTAND. TRY. BUILD.' if en else 'افهم. جرّب. طوّر.'}</p><h1>{title}</h1><p>{description}</p></section><div class="hub-toolbar"><label>{'Search articles' if en else 'ابحث في المقالات'}<input id="hub-search" type="search"></label><label>{'Topic' if en else 'المجال'}<select id="hub-category"><option value="">{'All topics' if en else 'كل المجالات'}</option>{options}</select></label><button id="hub-clear" type="button">{'Clear' if en else 'مسح'}</button><p id="hub-count" aria-live="polite">{len(rows)} / {len(rows)}</p></div><p id="hub-empty" hidden>{'No matching articles' if en else 'لا توجد مقالات مطابقة'}</p><div class="hub-grid">{''.join(cards)}</div>'''
    return shell(lang, '/articles/', title, description, content)


def main():
    rows = articles()
    routes = []
    for lang in ('ar', 'en'):
        prefix = '/en' if lang == 'en' else ''
        pages = {prefix + '/articles/': index(rows, lang), prefix + '/software/courses/': courses(lang)}
        pages.update({prefix + '/articles/' + row['slug'] + '/': detail(row, lang) for row in rows})
        for route, page in pages.items():
            target = ROOT / route.strip('/') / 'index.html'
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(page, encoding='utf-8', newline='\n')
            if '/articles/' in route:
                routes.append(route)
    ET.register_namespace('', NS)
    tree = ET.ElementTree(ET.Element('{' + NS + '}urlset'))
    for route in routes:
        node = ET.SubElement(tree.getroot(), '{' + NS + '}url')
        ET.SubElement(node, '{' + NS + '}loc').text = DOMAIN + route
    tree.write(ROOT / 'articles/sitemap.xml', encoding='utf-8', xml_declaration=True)
    robots = ROOT / 'robots.txt'
    directive = 'Sitemap: ' + DOMAIN + '/articles/sitemap.xml'
    text = robots.read_text(encoding='utf8')
    text = '\n'.join(line for line in text.splitlines() if line != directive)
    main_directive = 'Sitemap: ' + DOMAIN + '/sitemap.xml'
    if main_directive not in text:
        raise ValueError('Main sitemap declaration is missing')
    robots.write_text(text.replace(main_directive, directive + '\n' + main_directive).rstrip() + '\n', encoding='utf8')
    from build_v8 import main as navigation
    navigation(routes=routes + ['/software/courses/', '/en/software/courses/'])
    print('LEARNING_BUILD_PASS', len(rows), 'articles', len(routes), 'article routes')


if __name__ == '__main__':
    main()
