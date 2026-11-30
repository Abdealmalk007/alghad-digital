"""V8 shared navigation and portal; deterministic and idempotent."""
from pathlib import Path
import html,json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
DOMAIN='https://alghad.digital'
ITEMS=[
('','الرئيسية','Home','home'),('programs/','برامجنا','Our software','layers'),('software/windows/','ويندوز','Windows','monitor'),('software/linux/','لينكس','Linux','terminal'),('software/android/','أندرويد','Android','phone'),('software/security/','الأمان','Security','shield'),('software/gaming/','الجيمر','Gaming','gamepad'),('software/github/','GitHub','GitHub','github'),('software/ai/','الذكاء الاصطناعي','AI Tools','spark'),('software/courses/','الدورات المجانية','Free courses','file')]
MORE=[('windows-office/','تحميل ويندوز وأوفيس','Windows & Office downloads','file'),('software/macos/','ماك','macOS','apple'),('software/developers/','المطورون','Developers','code'),('software/','مكتبة البرامج','Software Hub','grid'),('#downloads','التحميلات','Downloads','download'),('top-5/','TOP 5','TOP 5','news'),('news/','أخبار التقنية','Technology news','news'),('about/','من نحن','About','info'),('security/','أمان التحميلات','Download safety','shield'),('protech/','عن ProTech','About ProTech','layers'),('privacy/','الخصوصية','Privacy','shield'),('#contact','تواصل معنا','Contact','mail')]
ICONS={'home':'⌂','layers':'▱','monitor':'▣','file':'▤','terminal':'›_','phone':'▯','shield':'◇','gamepad':'✛','github':'⌘','spark':'✦','apple':'◉','code':'〈〉','grid':'▦','download':'↓','news':'▤','info':'ⓘ','mail':'✉'}
def esc(s):return html.escape(str(s),quote=True)
def path(slug,en):return ('/en/' if en else '/')+slug
def navigation(route,en):
 idx=2 if en else 1
 def link(x):
  url=path(x[0],en);cur=' aria-current="page"' if url==route else ''
  return f'<a class="v8-link" href="{esc(url)}"{cur}>{esc(x[idx])}</a>'
 other=route.removeprefix('/en') if en else '/en'+route
 return '<!-- V8_NAV_BEGIN --><div class="v8-navigation"><button class="v8-mobile-toggle" type="button" aria-controls="v8-nav-list" aria-expanded="false"><span aria-hidden="true">☰</span> '+('Browse sections' if en else 'أقسام الموقع')+'</button><nav id="v8-nav-list" class="v8-nav-list" aria-label="'+('Main sections' if en else 'أقسام الموقع الرئيسية')+'">'+''.join(link(x) for x in ITEMS)+'<details class="v8-more"><summary>'+('More' if en else 'المزيد')+' <span aria-hidden="true">⌄</span></summary><div class="v8-more-panel">'+''.join(link(x) for x in MORE)+'</div></details></nav><div class="v8-utility"><a href="'+esc(other)+'" hreflang="'+('ar' if en else 'en')+'">'+('AR' if en else 'EN')+'</a><button type="button" class="v8-search-button">'+('Search' if en else 'بحث')+' <span aria-hidden="true">⌕</span></button></div></div><!-- V8_NAV_END -->'
def tiles(en):
 idx=2 if en else 1
 catalog=json.loads((R/'assets/software-hub/catalog.json').read_text(encoding='utf8'))['items']
 chosen=ITEMS[1:]+[next(x for x in MORE if x[0]==k) for k in ('software/macos/','software/developers/','news/')]
 # Keep the approved order; 12 cards. No fictional product totals.
 lookup={'software/windows/':'windows','software/linux/':'linux','software/android/':'android','software/security/':'security','software/gaming/':'gaming','software/github/':'github','software/ai/':'ai','software/macos/':'macos','software/developers/':'developers'}
 cards=[]
 for x in chosen:
  k=lookup.get(x[0]);n=sum(k in d['sections'] for d in catalog) if k else None
  cards.append(f'<a class="v8-tile" href="{path(x[0],en)}"><span class="v8-tile-icon" aria-hidden="true">{esc(ICONS[x[3]])}</span><strong>{esc(x[idx])}</strong>'+ (f'<small>{n}</small>' if n is not None else '')+'</a>')
 return '<!-- V8_PORTAL_BEGIN --><div class="v8-portal"><div class="v8-portal-kicker">ALGHAD DIGITAL / TECHNOLOGY HUB</div><h2>'+('Explore the technology hub' if en else 'استكشف عالم التقنية')+'</h2><p>'+('Free software, apps and tools by platform and specialty.' if en else 'برامج وتطبيقات وأدوات مجانية حسب النظام والتخصص.')+'</p><button type="button" class="v8-search-button v8-portal-search">'+('Search software, tools and news…' if en else 'ابحث عن برنامج أو تطبيق أو خبر…')+' <span aria-hidden="true">⌕</span></button><div class="v8-tiles">'+''.join(cards)+'</div><div class="v8-portal-footer"><a href="'+path('software/',en)+'">'+('Explore all software' if en else 'استكشف مكتبة البرامج كاملة')+' ↗</a><span>'+str(len(catalog))+' '+('apps & distributions' if en else 'برنامجًا وتوزيعة')+'</span></div></div><!-- V8_PORTAL_END -->'
def apply(s,route):
 en=route.startswith('/en/')
 s=re.sub(r'<!-- V8_(ASSETS|NAV|PORTAL|HOME)_BEGIN -->.*?<!-- V8_\1_END -->','',s,flags=re.S)
 if '</header>' not in s:return s
 s=re.sub(r'(/assets/site-search\.js\?v=)[0-9.]+',r'\g<1>8.1',s)
 s=re.sub(r'<article class="hub-card" data-id="([a-z0-9-]+)"',r'<article class="hub-card" id="app-\1" data-id="\1"',s)
 asset='<!-- V8_ASSETS_BEGIN --><link rel="stylesheet" href="/assets/v8.css?v=8.2.0"><script defer src="/assets/v8.js?v=8.2.0"></script>'
 if '/software/' in route and '/assets/site-search.js?' not in s:asset+='<link rel="stylesheet" href="/assets/site-search.css?v=1"><script defer src="/assets/site-search.js?v=8.1"></script>'
 asset+='<!-- V8_ASSETS_END -->'
 s=s.replace('</head>',asset+'</head>',1)
 s=s.replace('</header>',navigation(route,en)+'</header>',1)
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
 return s
def main():
 urls=[]
 for f in ['sitemap.xml','software/sitemap.xml']:
  urls.extend(e.text for e in ET.parse(R/f).getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'))
 for u in dict.fromkeys(urls):
  route=u.removeprefix(DOMAIN);p=R/route.strip('/')/'index.html'
  s=p.read_text(encoding='utf8');p.write_text(apply(s,route),encoding='utf8',newline='\n')
 catalog=json.loads((R/'assets/software-hub/catalog.json').read_text(encoding='utf8'))['items']
 records=[]
 for d in catalog:
  for lang in ('ar','en'):
   records.append(dict(id='hub-'+lang+'-'+d['id'],kind='program',lang=lang,title=d['name'],description=d['description_'+lang],content=d['description_ar']+' '+d['description_en'],category=' · '.join(d['sections']),aliases=' '.join([d['name'],d['category'],*d['sections'],d['description_ar'],d['description_en']]),url=('/en' if lang=='en' else '')+'/software/#app-'+d['id']))
 from build_courses import records as course_records
 for ident,cat,name,provider,url,ar,en,level in course_records():
  for lang in ('ar','en'):
   records.append(dict(id='course-'+lang+'-'+ident,kind='page',lang=lang,title=name,description=ar if lang=='ar' else en,content=ar+' '+en,category='دورات مجانية' if lang=='ar' else 'Free courses',aliases=' '.join([provider,cat,ar,en]),url=('/en' if lang=='en' else '')+'/software/courses/#course-'+ident))
 payload=json.dumps(records,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e')
 (R/'assets/software-hub/search-data.js').write_text('window.AL_GHAD_HUB_SEARCH = '+payload+';\n',encoding='utf8',newline='\n')
 print('V8_BUILD_PASS',len(set(urls)),len(records))

if __name__=='__main__':main()
