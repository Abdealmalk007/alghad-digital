'''Keep visible bilingual navigation same-origin, without changing SEO metadata.'''
import re
ANCHOR=re.compile(r'<a\b[^>]*>', re.I)
LOCALE=re.compile(r'\bhreflang="(?:ar|en)"', re.I)
def normalize_language_links(html):
    def anchor(match):
        tag=match[0]
        if not LOCALE.search(tag):
            return tag
        return re.sub(r'(\bhref=")https://alghad\.digital(?=/)',r'\1',tag,count=1,flags=re.I)
    return ANCHOR.sub(anchor,html)
