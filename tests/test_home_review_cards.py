from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
for path in ('index.html','en/index.html'):
 s=(ROOT/path).read_text()
 grid=re.search(r'<section[^>]+id="downloads".*?</section>',s,re.S)[0]
 cards=re.findall(r'<article class="(?:pre-release-card|en-release-card)"[^>]*>.*?</article>',grid,re.S)
 assert cards and all('class="release-preview-art"' in c for c in cards),path
 for c in cards:
  image=re.search(r'<img class="release-preview-art" src="(/assets/previews/[^"]+)"',c)[1]
  assert (ROOT/image.lstrip('/')).exists(),image
 if path=='index.html':
  tools=re.search(r'<div id="windows-tools-grid".*?</div>\s*<p class="editorial-footnote"',s,re.S)[0]
  assert tools.count('class="windows-tool-card"')==4
  assert '4 من 24 أدوات' in s
 else:
  tools=re.search(r'<section id="approved-windows".*?</section>',s,re.S)[0]
  assert tools.count('class="windows-tool-static-art"')==4
print('HOME_RELEASE_ART_AND_WINDOWS_FALLBACK_PASS')
