"""Apply the user's single program-directory presentation without losing legacy data."""
import re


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
        source = re.sub(r'href="(?:/en/|/)?#(?:products|programs|downloads|featured)"', f'href="{prefix}/programs/"', source)
    if directory:
        grid = '<div class="en-grid">' if en else '<div class="directory-grid">'
        if grid not in source:
            raise ValueError('Missing program directory grid')
        toolbar = f'''<div class="ui-program-toolbar" hidden><label for="program-query">{'Search our programs' if en else 'ابحث في برامجنا'}</label><div class="ui-program-search"><input id="program-query" type="search" placeholder="{'Name or task…' if en else 'اسم البرنامج أو المهمة…'}"><button id="program-reset" type="button">{'Clear' if en else 'مسح'}</button></div><label class="ui-program-availability"><input id="program-downloadable" type="checkbox">{'Available downloads only' if en else 'البرامج المتاحة للتنزيل فقط'}</label><p id="program-results" role="status" aria-live="polite"></p><p id="program-empty" hidden>{'No matches. Try another word or clear the filters.' if en else 'لا توجد نتائج. جرّب كلمة أخرى أو امسح المرشحات.'}</p></div><script defer src="/assets/program-directory.js?v=1"></script>'''
        source = source.replace(grid, '<!-- UI_REFINEMENT_BEGIN -->' + toolbar + '<!-- UI_REFINEMENT_END -->' + grid, 1)
    if brand:
        label = 'Browse all our software' if en else 'تصفح جميع برامجنا'
        source = source.replace('</main>', f'<!-- UI_REFINEMENT_BEGIN --><p class="ui-brand-directory"><a href="{prefix}/programs/">{label} ↗</a></p><!-- UI_REFINEMENT_END --></main>', 1)
    return source
