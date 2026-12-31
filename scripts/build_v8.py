"""V8 shared navigation and portal; deterministic and idempotent."""
from pathlib import Path
import html,json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
DOMAIN='https://alghad.digital'
ITEMS=[
('','الرئيسية','Home','home'),('programs/','برامجنا','Our software','layers'),('software/windows/','ويندوز','Windows','monitor'),('software/linux/','لينكس','Linux','terminal'),('software/android/','أندرويد','Android','phone'),('software/security/','الأمان','Security','shield'),('software/gaming/','الألعاب','Gaming','gamepad'),('software/github/','GitHub','GitHub','github'),('software/ai/','الذكاء الاصطناعي','AI Tools','spark'),('software/courses/','الدورات المجانية','Free courses','file'),('articles/','المقالات التقنية','Articles','news')]
MORE=[('windows-office/','تحميل ويندوز وأوفيس','Windows & Office downloads','file'),('software/macos/','ماك','macOS','apple'),('software/developers/','المطورون','Developers','code'),('software/','مكتبة البرامج','Software Hub','grid'),('#downloads','التحميلات','Downloads','download'),('top-5/','TOP 5','TOP 5','news'),('news/','أخبار التقنية','Technology news','news'),('about/','من نحن','About','info'),('security/','أمان التحميلات','Download safety','shield'),('protech/','عن ProTech','About ProTech','layers'),('privacy/','الخصوصية','Privacy','shield'),('#contact','تواصل معنا','Contact','mail')]
# Original, self-contained 24px line icons; no external font or runtime dependency.
ICONS={
'home':'<path d="m3 10 9-7 9 7v10H3zM9 20v-7h6v7"/>',
'layers':'<path d="m12 3 9 5-9 5-9-5zM3 12l9 5 9-5M3 16l9 5 9-5"/>',
'monitor':'<rect x="3" y="3" width="18" height="13" rx="2"/><path d="M8 21h8m-4-5v5M12 5v9M5 9.5h14"/>',
'file':'<path d="M4 4h7a3 3 0 0 1 3 3v14a4 4 0 0 0-3-2H4zM20 4h-3a3 3 0 0 0-3 3m0 14a4 4 0 0 1 3-2h3V4"/>',
'terminal':'<rect x="3" y="4" width="18" height="16" rx="3"/><path d="m7 9 4 3-4 3m6 0h4"/>',
'phone':'<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M10 5h4m-3 14h2"/>',
'shield':'<path d="m12 3 8 3v6c0 4-3 7-8 9-5-2-8-5-8-9V6zM8 12l3 3 5-6"/>',
'gamepad':'<path d="M7 7h10c3 0 4 3 5 8s-3 6-5 3l-2-3H9l-2 3c-2 3-6 2-5-3s2-8 5-8zM6 11v4m-2-2h4"/><circle cx="17" cy="11" r="0.7"/><circle cx="19" cy="14" r="0.7"/>',
'github':'<path d="M8 20c-4 1-4-2-6-2m14 4v-4a4 4 0 0 0-1-3c4-.4 6-2 6-6a5 5 0 0 0-2-4c.2-1 .2-2 0-3-2 0-4 1-4 2a14 14 0 0 0-6 0C8 3 6 2 4 2c-.2 1-.2 2 0 3a5 5 0 0 0-2 4c0 4 2 5.6 6 6a4 4 0 0 0-1 3v4"/>',
'spark':'<path d="M12 2l2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5zM20 2v5m-2.5-2.5h5"/>',
'apple':'<rect x="3" y="3" width="18" height="14" rx="2"/><path d="M3 14h18M9 21h6m-3-4v4"/>',
'code':'<path d="m8 6-6 6 6 6m8-12 6 6-6 6M14 4l-4 16"/>',
'grid':'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
'download':'<path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/>',
'news':'<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7 7h10M7 11h10M7 15h4m3 0h3M7 18h10"/>',
'info':'<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10v.1"/>',
'mail':'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 6 9 7 9-7"/>',
'search':'<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
}
def svg_icon(name):
 return '<svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'+ICONS[name]+'</svg>'

def esc(s):return html.escape(str(s),quote=True)
def path(slug,en):return ('/en/' if en else '/')+slug
PRIMARY=('programs/','software/windows/','software/linux/','software/android/','software/gaming/','top-5/','news/')
def stable_controls(route):
 return bool(re.fullmatch(r"/(?:en/)?(?:(?:programs(?:/[a-z0-9-]+)?|news|about|windows-office|security|privacy|protech)/)?", route))


def navigation(route,en,other=None):
 idx=2 if en else 1
 names={x[0]:x[idx] for x in ITEMS+MORE}
 names.update({'news/':'News' if en else 'الأخبار','ai-news/':'AI news' if en else 'أخبار الذكاء الاصطناعي','tech-companies/':'Tech companies' if en else 'شركات التقنية','cars/':'Automotive news' if en else 'أخبار السيارات','#faq':'FAQ' if en else 'الأسئلة الشائعة','#approved-categories':'Explore categories' if en else 'استكشف الفئات'})
 quick = ''
 if stable_controls(route):
  quick = f'<a class="quick-contact" href="{path("#contact",en)}">{names["#contact"]}</a>'
 def link(slug):
  url=path('#approved-english-faq' if en and slug=='#faq' else slug,en)
  cur=' aria-current="page"' if url==route else ''
  return f'<a class="v8-link" href="{esc(url)}"{cur}>{esc(names[slug])}</a>'
 groups=[
  ('البرامج والتنزيلات','Programs and downloads',('','programs/','protech/','#downloads','windows-office/','software/')),
  ('الأنظمة والأدوات','Platforms and tools',('software/windows/','software/android/','software/linux/','software/macos/','software/security/','software/gaming/','software/developers/','software/github/','software/ai/')),
  ('الأخبار والتعلّم','News and learning',('news/','top-5/','ai-news/','tech-companies/','cars/','articles/','software/courses/')),
  ('المساعدة والموقع','Site and help',('about/','security/','privacy/','#faq','#contact','#approved-categories'))]
 directory=''.join('<div class="approved-directory-group"><strong>'+esc(b if en else a)+'</strong>'+''.join(link(slug) for slug in slugs)+'</div>' for a,b,slugs in groups)
 if other is None: other=route.removeprefix('/en') if en else '/en'+route
 if route=='/programs/masareef/': other='/en/programs/'
 return '<!-- V8_NAV_BEGIN --><div class="v8-navigation"><button class="v8-mobile-toggle" type="button" aria-controls="v8-nav-list" aria-expanded="false"><span aria-hidden="true">☰</span> '+('Browse sections' if en else 'أقسام الموقع')+'</button>'+quick+'<nav id="v8-nav-list" class="v8-nav-list" aria-label="'+('Main sections' if en else 'أقسام الموقع الرئيسية')+'">'+''.join(link(slug) for slug in PRIMARY)+'<details class="v8-more"><summary>'+('All sections' if en else 'كل الأقسام')+'</summary><div class="v8-more-panel approved-directory-panel">'+directory+'</div></details></nav><div class="v8-utility"><a href="'+esc(other)+'" hreflang="'+('ar' if en else 'en')+'" aria-label="'+('العربية' if en else 'English software directory' if route=='/programs/masareef/' else 'English')+'">'+('AR' if en else 'EN')+'</a><button type="button" class="v8-search-button">'+('Search' if en else 'بحث')+' <span aria-hidden="true">⌕</span></button></div></div><!-- V8_NAV_END -->'
def tiles(en):
 idx=2 if en else 1
 catalog=json.loads((R/'assets/software-hub/catalog.json').read_text(encoding='utf8'))['items']
 chosen=ITEMS[1:]+[next(x for x in MORE if x[0]==k) for k in ('software/macos/','software/developers/','news/')]
 # Preserve existing sections and append the learning hub.
 lookup={'software/windows/':'windows','software/linux/':'linux','software/android/':'android','software/security/':'security','software/gaming/':'gaming','software/github/':'github','software/ai/':'ai','software/macos/':'macos','software/developers/':'developers'}
 cards=[]
 for x in chosen:
  k=lookup.get(x[0]);n=sum(k in d['sections'] for d in catalog) if k else None
  if x[0]=='software/courses/':
   from learning_courses import all_courses
   n=len(all_courses())
  cards.append(f'<a class="v8-tile" href="{path(x[0],en)}"><span class="v8-tile-icon" aria-hidden="true">{svg_icon(x[3])}</span><strong>{esc(x[idx])}</strong>'+ (f'<small>{n}</small>' if n is not None else '')+'</a>')
 return '<!-- V8_PORTAL_BEGIN --><div class="v8-portal"><div class="v8-portal-kicker">ALGHAD DIGITAL / TECHNOLOGY HUB</div><h2>'+('Explore the technology hub' if en else 'استكشف عالم التقنية')+'</h2><p>'+('Free software, apps and tools by platform and specialty.' if en else 'برامج وتطبيقات وأدوات مجانية حسب النظام والتخصص.')+'</p><button type="button" class="v8-search-button v8-portal-search">'+('Search software, tools and news…' if en else 'ابحث عن برنامج أو تطبيق أو خبر…')+' <span aria-hidden="true">⌕</span></button><div class="v8-tiles">'+''.join(cards)+'</div><div class="v8-portal-footer"><a href="'+path('software/',en)+'">'+('Explore all software' if en else 'استكشف مكتبة البرامج كاملة')+' ↗</a><span>'+str(len(catalog))+' '+('apps & distributions' if en else 'برنامجًا وتوزيعة')+'</span></div></div><!-- V8_PORTAL_END -->'
def apply(s,route):
 # The arcade player generator owns its lightweight shell and local-only CSP.
 if re.fullmatch(r"/(?:en/)?software/gaming/play/[a-z-]+/",route):return s
 from search_identity import apply as refine_search
 en=route.startswith('/en/')
 s=re.sub(r'<!-- SOCIAL_LINKS_BEGIN -->.*?<!-- SOCIAL_LINKS_END -->','',s,flags=re.S)
 s=re.sub(r'<!-- V8_(ASSETS|NAV|PORTAL|HOME)_BEGIN -->.*?<!-- V8_\1_END -->','',s,flags=re.S)
 if '</header>' not in s:return refine_search(s,route)
 s=re.sub(r'(/assets/site-search\.js\?v=)[0-9.]+',r'\g<1>8.1',s)
 s=re.sub(r'<article class="hub-card" data-id="([a-z0-9-]+)"',r'<article class="hub-card" id="app-\1" data-id="\1"',s)
 asset='<!-- V8_ASSETS_BEGIN --><link rel="stylesheet" href="/assets/v8.css?v=8.3.1"><link rel="stylesheet" href="/assets/v8-quality.css?v=8.4.0"><link rel="stylesheet" href="/assets/social-links.css?v=1"><script defer src="/assets/v8.js?v=8.3.0"></script>'
 if ('/software/' in route or '/articles/' in route) and '/assets/site-search.js?' not in s:asset+='<link rel="stylesheet" href="/assets/site-search.css?v=1"><script defer src="/assets/site-search.js?v=8.1"></script>'
 # Normalize legacy share assets and supply them on all new public routes.
 s=re.sub(r'(/assets/share\.(?:css|js)\?v=)[0-9.]+',r'\g<1>2',s)
 if '/assets/share.css?v=2' not in s and 'CSS_BUNDLE_secondary_BEGIN' not in s:
  asset+='<link rel="stylesheet" href="/assets/share.css?v=2">'
 if '/assets/share.js?v=2' not in s:
  asset+='<script defer src="/assets/share.js?v=2"></script>'
 asset+='<!-- V8_ASSETS_END -->'
 s=s.replace('</head>',asset+'</head>',1)
 if stable_controls(route):
  from static_controls import shell_controls
  s=shell_controls(s,en)
 s=s.replace('</header>',navigation(route,en)+'</header>',1)
 icons={path(x[0],en):x[3] for x in ITEMS+MORE}
 def hub_icon(m):
  head,href,label,tail=m.groups()
  label=re.sub(r'<svg\b[^>]*>.*?</svg>','',label,flags=re.S)
  return head+svg_icon(icons.get(href,'grid'))+label+tail
 s=re.sub(r'(<a class="hub-tile" href="([^"]+)"[^>]*>)(.*?)(</a>)',hub_icon,s,flags=re.S)

 if route=='/':
  a=re.search(r'<div class="hero-art"[^>]*>',s);assert a
  s=s[:a.end()]+tiles(en)+s[a.end():]
 elif route=='/en/':
  a=re.search(r'<div class="en-hero-visual[^"]*"[^>]*>',s);assert a
  s=s[:a.start()]+tiles(en)+s[a.start():]
 # additional discovery links, not moving or deleting existing products/news
 if route in ('/','/en/'):
  catalog=json.loads((R/'assets/software-hub/catalog.json').read_text(encoding='utf8'))['items']
  latest=[x for x in catalog if not x.get('legacy_windows')][:6]
  picks=['scrcpy','ollama','ghidra','newpipe','ubuntu','playnite']
  lookup={x['id']:x for x in catalog}
  def group(title,rows):
   return '<section class="v8-discover-group"><h2>'+title+'</h2><div class="v8-discover-cards">'+''.join(f'<a href="{path("software/",en)}#app-{esc(x["id"])}"><strong>{esc(x["name"])}</strong><span>{esc(x["description_en" if en else "description_ar"])}</span></a>' for x in rows)+'</div></section>'
  # Keep existing product-first order; place editorial picks immediately before footer after existing sections.
  block='<!-- V8_HOME_BEGIN --><div class="v8-discover">'+group('Recently added to the catalog' if en else 'إضافات حديثة إلى المكتبة',latest)+group('Editor’s picks' if en else 'مختارات من المكتبة',[lookup[x] for x in picks if x in lookup])+'<div class="v8-discover-shortcuts"><a href="'+path('software/github/',en)+'">GitHub ↗</a><a href="'+path('software/ai/',en)+'">'+('AI Tools' if en else 'أدوات الذكاء الاصطناعي')+' ↗</a><a href="'+path('top-5/',en)+'">TOP 5 ↗</a></div></div><!-- V8_HOME_END -->'
  news=re.search(r'<section\b[^>]*\bid="news"[^>]*>',s)
  if news:s=s[:news.start()]+block+s[news.start():]
  elif '</main>' in s:s=s.replace('</main>',block+'</main>',1)
 from social_links import render as render_social
 social=render_social(en)
 footer=re.search(r'<footer\b',s)
 if footer:s=s[:footer.start()]+social+s[footer.start():]
 else:s=s.replace('</body>',social+'</body>',1)
 from ui_refinement import apply as refine_ui
 s=refine_search(refine_ui(s,route),route)
 from language_links import normalize_language_links
 s=normalize_language_links(s)
 # Relocating the V6/V8 assets can leave a variable gap before consent CSS.
 s=re.sub(r'[ \t\r\n]+(?=<link rel="stylesheet" href="/assets/analytics-consent\.css\?v=\d+">)', '', s)
 if stable_controls(route) or route in ('/software/windows/', '/en/software/windows/'):
  from static_controls import page_share
  s=page_share(s,en)
 return s
def main(routes=None):
 from search_identity import SITEMAPS, write_sitemaps
 if routes is None:write_sitemaps(R)
 urls=[]
 for f in (SITEMAPS if routes is None else []):
  if not (R/f).exists():continue
  urls.extend(e.text for e in ET.parse(R/f).getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'))
 if routes is not None:urls=[DOMAIN+route for route in routes]
 for u in dict.fromkeys(urls):
  route=u.removeprefix(DOMAIN);p=R/route.strip('/')/'index.html'
  s=p.read_text(encoding='utf8');p.write_text(apply(s,route),encoding='utf8',newline='\n')
 catalog=json.loads((R/'assets/software-hub/catalog.json').read_text(encoding='utf8'))['items']
 records=[]
 for d in catalog:
  for lang in ('ar','en'):
   records.append(dict(id='hub-'+lang+'-'+d['id'],kind='program',lang=lang,title=d['name'],description=d['description_'+lang],content=d['description_ar']+' '+d['description_en'],category=' · '.join(d['sections']),aliases=' '.join([d['name'],d['category'],*d['sections'],d['description_ar'],d['description_en']]),url=('/en' if lang=='en' else '')+'/software/#app-'+d['id']))
 from learning_courses import all_courses
 for course in all_courses():
  ident,cat,name,provider=course['id'],course['category'],course['name'],course['provider']
  ar,en=course['description_ar'],course['description_en']
  for lang in ('ar','en'):
   records.append(dict(id='course-'+lang+'-'+ident,kind='page',lang=lang,title=name,description=ar if lang=='ar' else en,content=ar+' '+en,category='دورات مجانية' if lang=='ar' else 'Free courses',aliases=' '.join([provider,cat,ar,en]),url=('/en' if lang=='en' else '')+'/software/courses/#course-'+ident))
 from build_learning import articles
 for article in articles():
  for lang in ('ar','en'):
   data=article[lang]
   records.append(dict(id='article-'+lang+'-'+article['slug'],kind='page',lang=lang,title=data['title'],description=data['description'],content=' '.join(section['text'] for section in data['sections']),category=data['category'],aliases=article['ar']['title']+' '+article['en']['title'],url=('/en' if lang=='en' else '')+'/articles/'+article['slug']+'/'))
 payload=json.dumps(records,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e')
 (R/'assets/software-hub/search-data.js').write_text('window.AL_GHAD_HUB_SEARCH = '+payload+';\n',encoding='utf8',newline='\n')
 from build_item_share import apply_all as apply_item_share
 if routes is None:apply_item_share()
 from build_arcade import main as build_arcade
 if routes is None:build_arcade()
 print('V8_BUILD_PASS',len(set(urls)),len(records))

if __name__=='__main__':main()
