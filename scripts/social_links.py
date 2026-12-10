"""Public social profiles supplied and authorized by the site owner."""
from pathlib import Path
import html,json
ROOT=Path(__file__).resolve().parents[1]
ICONS={
 "facebook":'<path d="M14 21v-8h3l.5-3H14V8c0-1 .3-2 2-2h2V3h-3c-3 0-5 2-5 5v2H7v3h3v8"/>',
 "x":'<path d="M4 4h4l12 16h-4zM20 4 4 20"/>',
 "instagram":'<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>',
 "tiktok":'<path d="M14 3v13a5 5 0 1 1-5-5m5-8c0 4 3 6 6 6"/>',
 "telegram":'<path d="M3 11 21 4l-4 16-6-5-4 3 1-6z"/><path d="m8 12 8-5"/>'
}
def render(en):
 links=json.loads((ROOT/"assets/social-links.json").read_text(encoding="utf8"))
 title="Follow ALGHAD DIGITAL" if en else "تابع الغد الرقمي"
 parts=[]
 for d in links:
  u=html.escape(d["url"],quote=True);n=html.escape("\u062a\u0644\u064a\u062c\u0631\u0627\u0645" if not en and d["id"]=="telegram" else d["name"])
  svg='<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+ICONS[d["id"]]+'</svg>'
  parts.append(f'<a href="{u}" target="_blank" rel="noopener noreferrer" aria-label="{n}">{svg}<span>{n}</span></a>')
 return '<!-- SOCIAL_LINKS_BEGIN --><section class="alghad-social" aria-label="'+title+'"><h2>'+title+'</h2><div class="alghad-social-links">'+''.join(parts)+'</div></section><!-- SOCIAL_LINKS_END -->'
