"""Apply the user's single program-directory presentation without losing legacy data."""
import re
from html import escape
from pathlib import Path


def annotate_platforms(source):
    """Use catalog facts, never infer platforms from translated card copy."""
    from build_seo import read_javascript_data
    releases = read_javascript_data('assets/downloads.js', 'AL_GHAD_DOWNLOADS')
    platforms = {p['id']: ' '.join(x.lower() for x in p.get('platforms', []))
                 for p in read_javascript_data('assets/products.js', 'AL_GHAD_PRODUCTS')}

    first_card = True
    def annotate(match):
        nonlocal first_card
        card = match[0]
        if first_card:
            card = card.replace('loading="lazy"', 'loading="eager" fetchpriority="high"', 1)
            first_card = False
        else:
            card = card.replace('loading="eager" fetchpriority="high"', 'loading="lazy"', 1)
        ident = re.search(r'data-product="([a-z0-9-]+)"', card)
        if not ident:
            ident = re.search(r'<h2><a href="([a-z0-9-]+)/"', card)
        if not ident or ident[1] not in platforms:
            raise ValueError('Program card has no matching catalog platform data')
        card = re.sub(r' data-platforms="[^"]*"', '', card)
        card = re.sub(r'<div class="release-facts">.*?</div>', '', card)
        english = 'class="en-product-card"' in card
        facts = [] if english else [part.title()
                                    for part in re.findall(r'android(?: 8\+)?|windows', platforms[ident[1]])]
        if releases.get(ident[1],{}).get('channel') == 'preview':
            facts.append('Preview download' if english else '\u062a\u0646\u0632\u064a\u0644 \u062a\u062c\u0631\u064a\u0628\u064a')
        if facts:
            badges = ''.join(f'<bdi>{escape(fact)}</bdi>' for fact in facts)
            card = re.sub(r'</h[23]>', lambda m: m[0] + '<div class="release-facts">' + badges + '</div>', card, count=1)
        from static_controls import card_share
        card=card_share(card,english)
        return card.replace('<article ', '<article data-platforms="' + escape(platforms[ident[1]], quote=True) + '" ', 1)

    annotated = re.sub(r'<article\b[^>]*class="(?:directory-card|en-product-card)"[^>]*>.*?</article>', annotate, source, flags=re.DOTALL)

    return annotated


def accessible_header(source):
    return (source.replace(' aria-label="Alghad Digital English home"', '')
            .replace('aria-label="\u0627\u0644\u0639\u0631\u0628\u064a\u0629 - switch to Arabic"',
                     'aria-label="AR - switch to Arabic"'))


def apply(source, route):
    en = route.startswith('/en/')
    prefix = '/en' if en else ''
    home = route in ('/', '/en/')
    directory = route in ('/programs/', '/en/programs/')
    brand = route in ('/protech/', '/en/protech/')
    source = re.sub(r'<!-- UI_REFINEMENT_BEGIN -->.*?<!-- UI_REFINEMENT_END -->', '', source, flags=re.DOTALL)
    source = re.sub(r' data-ui-page="[^"]*"', '', source)
    page = 'home' if home else 'programs' if directory else 'brand' if brand else 'content'
    source = source.replace('<body', '<body data-ui-page="' + page + '"', 1)
    if en and (home or directory):
        source = accessible_header(source)
    if home or directory:
        # Preserve CSS cascade order when later stages have appended styles.
        style = '<link rel="stylesheet" href="/assets/home-programs.css?v=2">'
        source, count = re.subn(r'<link rel="stylesheet" href="/assets/home-programs\.css\?v=\d+">', style, source)
        if not count:
            source = source.replace('</head>', style + '</head>', 1)
    if home:
        # Existing generators retain their source markers; the shared style removes
        # repeated program panels from presentation and keyboard navigation.
        title = 'Our software, in one place' if en else 'برامجنا، في مكان واحد'
        text = ('Browse all ProTech programs, release status and official downloads.' if en else
                'تصفح برامج ProTech وحالة كل إصدار وروابط تحميله الرسمية في صفحة واحدة.')
        label = 'Browse our software' if en else 'تصفح برامجنا'
        block = f'<section class="ui-program-entry"><div><h2>{title}</h2><p>{text}</p></div><a href="{prefix}/programs/">{label} ↗</a></section>'
        marker = '<!-- V6_FEATURED_BEGIN -->'
        if marker not in source:
            raise ValueError('Missing homepage program insertion point')
        source = source.replace(marker, '<!-- UI_REFINEMENT_BEGIN -->' + block + '<!-- UI_REFINEMENT_END -->' + marker, 1)
    if directory:
        grid = '<div class="en-grid">' if en else '<div class="directory-grid">'
        if grid not in source:
            raise ValueError('Missing program directory grid')
        toolbar = f'''<div class="ui-program-toolbar"><label for="program-query">{'Search our programs' if en else 'ابحث في برامجنا'}</label><div class="ui-program-search"><input id="program-query" type="search" disabled placeholder="{'Name or task…' if en else 'اسم البرنامج أو المهمة…'}"><button id="program-reset" type="button" disabled>{'Clear' if en else 'مسح'}</button></div><label class="ui-program-availability"><input id="program-downloadable" type="checkbox" disabled>{'Available downloads only' if en else 'البرامج المتاحة للتنزيل فقط'}</label><p id="program-results" role="status" aria-live="polite"></p><p id="program-empty" hidden>{'No matches. Try another word or clear the filters.' if en else 'لا توجد نتائج. جرّب كلمة أخرى أو امسح المرشحات.'}</p></div><script defer src="/assets/program-directory.js?v=1"></script>'''
        platform_filter = (f'<div class="ui-program-platform"><label for="program-platform">'
                           f'{"Platform" if en else "النظام"}</label><select id="program-platform" disabled>'
                           f'<option value="all">{"All platforms" if en else "كل الأنظمة"}</option>'
                           f'<option value="windows">{"Windows" if en else "ويندوز"}</option>'
                           f'<option value="android">{"Android" if en else "أندرويد"}</option></select></div>')
        toolbar = toolbar.replace('<label class="ui-program-availability">', platform_filter + '<label class="ui-program-availability">')
        toolbar = toolbar.replace('program-directory.js?v=1', 'program-directory.js?v=2')
        if en:
            toolbar += '<h2 class="directory-list-heading">ProTech programs</h2>'
        count=len(re.findall(r'class="(?:directory-card|en-product-card)"',source))
        toolbar=toolbar.replace('aria-live="polite"></p>',f'aria-live="polite">{count} / {count}</p>')
        source = source.replace(grid, '<!-- UI_REFINEMENT_BEGIN -->' + toolbar + '<!-- UI_REFINEMENT_END -->' + grid, 1)
        source = annotate_platforms(source)
    if brand:
        label = 'Browse all our software' if en else 'تصفح جميع برامجنا'
        source = source.replace('</main>', f'<!-- UI_REFINEMENT_BEGIN --><p class="ui-brand-directory"><a href="{prefix}/programs/">{label} ↗</a></p><!-- UI_REFINEMENT_END --></main>', 1)
    return source


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    for route in ('/', '/en/', '/programs/', '/en/programs/'):
        path = root / route.strip('/') / 'index.html'
        path.write_text(apply(path.read_text(encoding='utf8'), route), encoding='utf8', newline='\n')
    print('HOME_PROGRAMS_UI_APPLIED pages=4')
