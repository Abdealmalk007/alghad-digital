"""Apply the V7 shared layer after existing page generators, preserving content/links."""
from pathlib import Path
from xml.etree import ElementTree as ET
import re, hashlib, base64
R=Path(__file__).resolve().parents[1]
theme_js=(R/'assets/v7-theme.js').read_text(encoding='utf8').strip()
assert '</script' not in theme_js.lower()
def csp_hash(js):
 return "'sha256-"+base64.b64encode(hashlib.sha256(js.encode('utf8')).digest()).decode('ascii')+"'"
theme_hash=csp_hash(theme_js)
urls=[e.text for e in ET.parse(R/'sitemap.xml').getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
for url in urls:
 route=url.removeprefix('https://alghad.digital').strip('/')
 p=R/route/'index.html';s=p.read_text(encoding='utf8');en=route=='en' or route.startswith('en/')
 old_boot=re.search(r'<!-- V7_BOOT_BEGIN --><script id="v7-theme-bootstrap">([\s\S]*?)</script>',s)
 if old_boot:
  s=s.replace(" "+csp_hash(old_boot.group(1)),"")
 s=re.sub(r'<!-- V7_(?:BOOT|ASSETS)_BEGIN -->[\s\S]*?<!-- V7_(?:BOOT|ASSETS)_END -->','',s)
 s=re.sub(r'<meta name="color-scheme" content="[^"]*">','<meta name="color-scheme" content="dark light">',s)
 s=s.replace("worker-src 'none'","worker-src 'self'")
 boot='<!-- V7_BOOT_BEGIN --><script id="v7-theme-bootstrap">'+theme_js+'</script>'
 if route in ('','en'):
  subset='latin' if en else 'arabic'
  boot+=''.join(f'<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/optimized/ibm-plex-sans-arabic-{subset}-{w}-normal.woff2" crossorigin>' for w in (400,700))
 boot+='<!-- V7_BOOT_END -->'
 assert s.count('</title>')==1
 def authorize(m):
  tag=m.group(0)
  # The exact known bootstrap is the only new inline script authorized.
  tag=tag.replace("script-src 'self'","script-src 'self' "+theme_hash,1)
  if "script-src-elem 'self'" in tag:
   tag=tag.replace("script-src-elem 'self'","script-src-elem 'self' "+theme_hash,1)
  return tag+boot
 s,n=re.subn(r'<meta http-equiv="Content-Security-Policy" content="[^"]+">',authorize,s,count=1);assert n==1
 assert s.index('V7_BOOT_BEGIN')<s.index('rel="stylesheet"')

 assets='<!-- V7_ASSETS_BEGIN --><link rel="stylesheet" href="/assets/fonts/plex.css?v=5.3.1"><link rel="stylesheet" href="/assets/v7.css?v=7.1.0"><script defer src="/assets/v7.js?v=7.0.0"></script><!-- V7_ASSETS_END -->'
 if route in ('','en','free-windows-tools','en/free-windows-tools'):
  assets=assets.replace('v7.css?v=7.1.0','v7.css?v=7.1.2')
 assert s.count('</head>')==1
 s=s.replace('</head>',assets+'</head>',1)
 if route=='':
  # Named generic containers need an accessible group role.
  for target in ('micro-strip','release-showcase','featured-cards','technology-news-grid','contact-points'):
   pat=r'<div\b[^>]*\baria-label="[^"]+"[^>]*>'
   def name_group(m):
    tag=m.group(0)
    if re.search(r'(?:id|class)="[^"]*\b'+re.escape(target)+r'\b[^"]*"',tag) and not re.search(r'\brole=',tag):
     return tag.replace('<div','<div role="group"',1)
    return tag
   s=re.sub(pat,name_group,s)
  s=re.sub(r'(<img[^>]*src="assets/previews/[^"]+"[^>]*?)loading="eager"',r'\g<1>loading="lazy"',s)
  if 'data-v7-about' not in s:
   s=s.replace('</nav>','<a data-v7-about class="nav-link" href="/about/">من نحن</a></nav>',1)
  s,n=re.subn(r'(<h1 id="hero-title">).*?(</h1>)',r'\g<1>تقنيات اليوم.<br><span class="gradient-text">حلول الغد.</span>\g<2>',s,count=1,flags=re.S);assert n==1
  s,n=re.subn(r'(<p class="hero-description">).*?(</p>)',r'\g<1>منصة رقمية تجمع الحلول البرمجية والأدوات التقنية المبتكرة وأحدث مستجدات التكنولوجيا في مكان واحد.\g<2>',s,count=1,flags=re.S);assert n==1
  s=s.replace('class="button button-secondary button-lg" href="#contact"','class="button button-secondary button-lg" href="/top-5/"',1)
  s=re.sub(r'(<a class="button button-secondary button-lg" href="/top-5/">).*?(</a>)',r'\g<1>أحدث الأخبار <span aria-hidden="true">←</span>\g<2>',s,count=1)
 elif route=='en':
  if 'data-v7-about' not in s:
   s=s.replace('</nav>','<a data-v7-about href="/en/about/">About</a></nav>',1)
  s=s.replace('href="/en/#downloads"','href="#downloads"',1)
  s,n=re.subn(r'(<div class="en-hero-copy">[\s\S]*?<h1>).*?(</h1>)',r'\g<1>Today’s technology.<br><span>Tomorrow’s solutions.</span>\g<2>',s,count=1);assert n==1
  s=s.replace('class="en-btn en-btn-outline" href="#downloads">Official downloads','class="en-btn en-btn-outline" href="/en/top-5/">Latest news',1)
 if route in ('','en'):
  # Keep product discovery ahead of topic navigation, in actual DOM/tab order.
  topic=re.search(r'<!-- PROTECH_TOPIC_TAGS_BEGIN -->[\s\S]*?<!-- PROTECH_TOPIC_TAGS_END -->',s)
  if topic:
   block=topic.group(0)
   s=s[:topic.start()]+s[topic.end():]
   anchor='<!-- V6_RELEASES_BEGIN -->'
   assert s.count(anchor)==1
   s=s.replace(anchor,block+anchor,1)
 p.write_text(s,encoding='utf8',newline='\n')
print("V7_BUILD_PASS",len(urls))

from build_v8 import main as build_v8_main
build_v8_main()
