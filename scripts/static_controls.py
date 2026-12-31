"""First-paint controls used by the morning shell and content generators."""
import re
from html import escape
from news_fragments import FragmentSpans

SHARE_SVG='<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" class="alghad-share-icon" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M8.5 10.5l7-4m-7 7 7 4" fill-rule="evenodd"></path><circle cx="5" cy="12" r="3"></circle><circle cx="18.5" cy="5" r="3"></circle><circle cx="18.5" cy="19" r="3"></circle></svg>'
def share_button(en, *, page=False, news=False):
 label=("Share this page" if page else "Share news" if news else "Share") if en else ("مشاركة هذه الصفحة" if page else "مشاركة الخبر" if news else "مشاركة")
 cls="alghad-share-button"+(" alghad-page-share" if page else "")
 return f'<button class="{cls}" type="button" data-static-share aria-haspopup="dialog" aria-expanded="false" aria-label="{escape(label,quote=True)}" disabled>{SHARE_SVG}<span>{escape(label)}</span></button>'

def shell_controls(source,en):
 # Only the marked controls are regenerated; existing theme button is retained.
 source=re.sub(r'<!-- MORNING_THEME_BEGIN -->.*?<!-- MORNING_THEME_END -->','',source,flags=re.S)
 match=re.search(r'<header\b[^>]*>.*?</header>',source,re.S)
 if match and 'id="theme-toggle"' not in match[0]:
  head=match[0];label="Switch appearance" if en else "تبديل المظهر"
  button=f'<!-- MORNING_THEME_BEGIN --><button class="v6-theme v7-static-theme" data-v7-static-theme type="button" aria-label="{label}" disabled>◐</button><!-- MORNING_THEME_END -->'
  if en:
   anchor=re.search(r'<a\b[^>]*class="en-lang-switch"[^>]*>.*?</a>',head,re.S)
   if not anchor: raise ValueError("Missing English topbar language control")
   head=head[:anchor.end()]+button+head[anchor.end():]
  else:
   anchor=re.search(r'</div>' if 'masareef-brand' in head else r'</nav>',head)
   if not anchor: raise ValueError("Missing Arabic topbar")
   head=head[:anchor.start()]+button+head[anchor.start():]
  source=source[:match.start()]+head+source[match.end():]
 return source

def page_share(source,en):
 source=re.sub(r'<!-- MORNING_PAGE_SHARE_BEGIN -->.*?<!-- MORNING_PAGE_SHARE_END -->','',source,flags=re.S)
 start=source.find('<main')
 if start<0:start=0
 match=re.search(r'<h1\b[^>]*>.*?</h1>',source[start:],re.S)
 if not match:raise ValueError("Missing page heading for stable share control")
 end=start+match.end()
 return source[:end]+'<!-- MORNING_PAGE_SHARE_BEGIN -->'+share_button(en,page=True)+'<!-- MORNING_PAGE_SHARE_END -->'+source[end:]

def card_share(card,en):
 card=re.sub(r'<!-- MORNING_CARD_SHARE_BEGIN -->.*?<!-- MORNING_CARD_SHARE_END -->','',card,flags=re.S)
 target="en-product-actions" if en else "directory-actions"
 spans=FragmentSpans(card,('div',target)).spans
 if len(spans)==1:
  a,b=spans[0]; end=card.rfind('</div>',a,b)
 else:
  end=card.rfind('</article>')
 if end<0:raise ValueError("Missing card share insertion point")
 return card[:end]+'<!-- MORNING_CARD_SHARE_BEGIN -->'+share_button(en)+'<!-- MORNING_CARD_SHARE_END -->'+card[end:]
