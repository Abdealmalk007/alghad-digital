"""Stable search icon, approved bilingual brand, and priority-page snippets."""
import re
from html import escape
from xml.etree import ElementTree as ET

DOMAIN = 'https://alghad.digital'
BRAND_AR = 'الغد الرقمي'
BRAND_EN = 'Alghad Digital'
SITE_ALIASES = [BRAND_EN, 'alghad.digital']
SITEMAPS = ('sitemap.xml', 'software/sitemap.xml', 'articles/sitemap.xml', 'programs/sitemap.xml')
MASAREEF = '/programs/masareef/'

HOME = {
    '/': (
        'الغد الرقمي | أخبار التقنية وبرامج برو تك (ProTech)',
        'الغد الرقمي: أخبار التقنية والذكاء الاصطناعي، برامج برو تك (ProTech) لويندوز وأندرويد، وشروحات ودورات عربية مجانية مع روابط المصادر الرسمية.',
    ),
    '/en/': (
        'Alghad Digital | Tech News, AI & ProTech Software',
        'Explore ProTech software, technology and AI news, practical guides and free Arabic courses on Alghad Digital, with official sources and download details.',
    ),
}
SNIPPETS = {
    **HOME,
    '/programs/': (
        'برامج برو تك (ProTech) لويندوز وأندرويد | الغد الرقمي',
        'استكشف برامج برو تك (ProTech) لإدارة الأسطول والموارد البشرية وتحليل Excel وتنظيم المصاريف. راجع الأنظمة المدعومة وحالة كل إصدار وروابط التنزيل الرسمية.',
    ),
    '/en/programs/': (
        'ProTech Software for Windows & Android | Alghad Digital',
        'Browse ProTech apps for fleet management, HR, Excel analysis and more. Compare supported platforms, release status and official downloads.',
    ),
    '/news/': (
        'أخبار التقنية والذكاء الاصطناعي | الغد الرقمي',
        'تابع أخبار التقنية والذكاء الاصطناعي والأمن السيبراني والهواتف بالعربية، مع روابط المصادر الأصلية وتحديث يومي.',
    ),
    '/top-5/': (
        'أفضل 5 أخبار تقنية حسب التخصص | الغد الرقمي',
        'تصفّح مختارات أخبار التقنية حسب التخصص: أندرويد وويندوز والذكاء الاصطناعي والأمن السيبراني والسيارات، مع تواريخ وروابط النشر الأصلية.',
    ),
    '/software/windows/': (
        'برامج ويندوز مجانية من مصادرها الرسمية | الغد الرقمي',
        'اعثر على برامج ويندوز مجانية للتقارير والمكاتب والوسائط والأمان. كل بطاقة توضح الوظيفة والترخيص وتربطك بالمصدر الرسمي للتنزيل.',
    ),
    '/programs/astool/': (
        'أسطول ASTOOL | برنامج إدارة المركبات والسائقين',
        'يدير أسطول المركبات والسائقين والوقود والصيانة والمصروفات ويصدّر التقارير. إصدار ويندوز تجريبي غير موقّع، مخصص للاختبار.',
    ),
    '/en/programs/astool/': (
        'ASTOOL | Fleet Management Software',
        'ASTOOL manages vehicles, drivers, fuel, maintenance and expenses. Review its reporting features and the current unsigned Windows beta.',
    ),
    '/protech/': (
        'برو تك (ProTech) | مطوّر برامج الغد الرقمي',
        'تعرّف على برو تك (ProTech)، مطوّر برامج الغد الرقمي لويندوز وأندرويد، واستكشف تطبيقات إدارة الأعمال والتقارير وتحليل Excel.',
    ),
    '/programs/hr/': (
        'ProTech HR | برنامج إدارة الموارد البشرية والموظفين',
        'برنامج إدارة الموارد البشرية والموظفين ProTech HR ينظّم الحضور والإجازات والتقارير على ويندوز، مع حالة الإصدار ورابط التنزيل الرسمي.',
    ),
    '/programs/smart-excel/': (
        'SmartExcelAnalyzer | برنامج تحليل بيانات Excel والإحصاءات',
        'برنامج تحليل بيانات Excel والإحصاءات SmartExcelAnalyzer يحوّل الجداول إلى مؤشرات ورسوم وتقارير على ويندوز، مع حالة الإصدار ورابطه الرسمي.',
    ),
    MASAREEF: (
        'مصاريف بلس | تطبيق إدارة المصاريف والميزانية للأندرويد',
        'نظّم مصاريفك وفواتيرك والتزاماتك في مصاريف بلس للأندرويد. تابع إجمالي الشهر وشارك التقارير أو قوائم المقاضي بصيغة PDF أو نص.',
    ),
}


def _meta(source, attribute, key, value):
    tag = f'<meta {attribute}="{key}" content="{escape(value, quote=True)}">'
    pattern = r'<meta\s+' + re.escape(attribute) + r'="' + re.escape(key) + r'"\s+content="[^"]*"[^>]*>'
    result, count = re.subn(pattern, lambda _: tag, source)
    if count > 1:
        raise ValueError(f'Duplicate metadata for {key}')
    if count == 0:
        result = result.replace('</head>', tag + '</head>', 1)
    return result


def apply(source, route):
    identity = re.compile(r'<!-- SEARCH_IDENTITY_BEGIN -->.*?<!-- SEARCH_IDENTITY_END -->', re.DOTALL)
    if len(identity.findall(source)) > 1:
        raise ValueError(f'Duplicate search identity block in {route}')
    if source.count('</head>') != 1:
        raise ValueError(f'Expected one head in {route}')
    source = _meta(source, 'property', 'og:site_name', BRAND_EN if route.startswith('/en/') else BRAND_AR)
    if route in SNIPPETS:
        title, description = SNIPPETS[route]
        source = re.sub(r'<title>[^<]*</title>', '<title>' + escape(title) + '</title>', source, count=1)
        for attr, key, value in [
            ('name', 'description', description),
            ('property', 'og:description', description),
            ('name', 'twitter:description', description),
            ('property', 'og:title', title),
            ('name', 'twitter:title', title),
        ]:
            source = _meta(source, attr, key, value)
    if route == MASAREEF:
        source = _meta(source, 'property', 'og:url', DOMAIN + MASAREEF)
        source = _meta(source, 'name', 'twitter:card', 'summary_large_image')
        if '/assets/share.css?v=2' not in source:
            source = source.replace('</head>', '<link rel="stylesheet" href="/assets/share.css?v=2"></head>', 1)
        if '/assets/share.js?v=2' not in source:
            source = source.replace('</head>', '<script defer src="/assets/share.js?v=2"></script></head>', 1)
    # Keep the existing browser icon family and one stable, explicit index link.
    block = ('<!-- SEARCH_IDENTITY_BEGIN -->'
             '<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">'
             '<link rel="sitemap" type="application/xml" href="/sitemap-index.xml">'
             '<!-- SEARCH_IDENTITY_END -->')
    # Later generators may append styles after this block. Preserve its position
    # so an unrelated catalog/article build does not reorder the existing head.
    if identity.search(source):
        return identity.sub(lambda _: block, source, count=1)
    return source.replace('</head>', block + '</head>', 1)


def write_sitemaps(root):
    """Index the actual Arabic-only release page without inventing a translation."""
    namespaces = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', namespaces)
    tag = '{' + namespaces + '}'
    product = root / MASAREEF.strip('/') / 'index.html'
    if not product.is_file() or f'rel="canonical" href="{DOMAIN+MASAREEF}"' not in product.read_text(encoding='utf-8'):
        raise ValueError('Masareef is not a canonical published page')
    group = ET.Element(tag + 'urlset')
    ET.SubElement(ET.SubElement(group,tag+'url'),tag+'loc').text = DOMAIN + MASAREEF
    index = ET.Element(tag + 'sitemapindex')
    for path in SITEMAPS:
        ET.SubElement(ET.SubElement(index,tag+'sitemap'),tag+'loc').text = DOMAIN + '/' + path
    for path, doc in ((SITEMAPS[-1], group), ('sitemap-index.xml', index)):
        ET.indent(doc)
        (root / path).write_bytes(ET.tostring(doc,encoding='utf-8',xml_declaration=True)+b'\n')
