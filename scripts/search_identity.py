"""Stable search icon and homepage metadata matching the site's actual sections."""
import re
from html import escape

HOME = {
    '/': (
        'الغد ديجتال (جيل الغد) | أخبار التقنية وبرامج Pro Tech',
        'الغد ديجتال (جيل الغد): أخبار التقنية والذكاء الاصطناعي، برامج ProTech لويندوز وأندرويد، شروحات تقنية مبسطة ودورات عربية مجانية مع روابط المصادر الرسمية.',
    ),
    '/en/': (
        'Alghad Digital | Tech News, AI & ProTech Software',
        'Explore ProTech software, technology and AI news, practical guides and free Arabic courses on Alghad Digital, with official sources and download details.',
    ),
}


def apply(source, route):
    source = re.sub(r'<!-- SEARCH_IDENTITY_BEGIN -->.*?<!-- SEARCH_IDENTITY_END -->', '', source, flags=re.DOTALL)
    # Keep the existing browser icon family; give crawlers a stable, large PNG.
    block = ('<!-- SEARCH_IDENTITY_BEGIN -->'
             '<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">'
             '<link rel="sitemap" type="application/xml" href="/sitemap-index.xml">'
             '<!-- SEARCH_IDENTITY_END -->')
    if source.count('</head>') != 1:
        raise ValueError(f'Expected one head in {route}')
    source = source.replace('</head>', block + '</head>', 1)
    if route in HOME:
        title, description = HOME[route]
        source = re.sub(r'<title>[^<]*</title>', '<title>' + escape(title) + '</title>', source, count=1)
        for key, value in [('description', description), ('og:description', description),
                           ('twitter:description', description), ('og:title', title), ('twitter:title', title)]:
            pattern = r'(<meta (?:name|property)="' + re.escape(key) + r'" content=")[^"]*(")'
            source = re.sub(pattern, lambda m, text=value: m[1] + escape(text, quote=True) + m[2], source)
    return source
