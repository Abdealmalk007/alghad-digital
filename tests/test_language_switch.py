import re,sys,unittest,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
from language_links import normalize_language_links
class Switch(unittest.TestCase):
 def test_anchors_metadata(self):
  for path in (R/'sitemap.xml',R/'software/sitemap.xml'):
   for loc in ET.parse(path).getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'):
    rel=urlsplit(loc.text).path; f=R/rel.strip('/')/'index.html'; raw=f.read_text(encoding='utf8')
    self.assertEqual(normalize_language_links(raw),raw,str(f))
    for tag in re.findall(r'<a\b[^>]*>',raw,re.I):
     if not re.search(r'\bhreflang="(?:ar|en)"',tag,re.I):continue
     href=re.search(r'\bhref="([^"]+)"',tag)
     if not href:continue
     # Localized external vendor downloads also carry hreflang; they are not site switches.
     if urlsplit(href[1]).netloc and urlsplit(href[1]).netloc!='alghad.digital':
      self.assertNotRegex(tag,r'class="[^"]*(?:lang-toggle|en-lang-switch)')
      continue
     self.assertTrue(href[1].startswith('/') and not href[1].startswith('//'),(f,href[1]))
     target=R/urlsplit(href[1]).path.strip('/')/'index.html'
     self.assertTrue(target.is_file(),(f,href[1]))
 def test_only_links_not_metadata(self):
  h='<link rel="alternate" hreflang="ar" href="https://alghad.digital/news/"><a href="https://alghad.digital/news/" hreflang="ar">AR</a><a href="https://example.com/news/" hreflang="ar">other</a>'
  self.assertEqual(normalize_language_links(h),h.replace('<a href="https://alghad.digital/news/"','<a href="/news/"'))
if __name__=='__main__':unittest.main()
