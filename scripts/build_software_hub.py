"""Offline, deterministic software hub; independent of daily news."""
from pathlib import Path
from catalog_platforms import enrich, ranked
from software_sources import SOURCES, validate as validate_microsoft
from build_courses import render as render_courses
import json, hashlib, re, ast, html, urllib.parse, xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
A=R/'assets/software-hub'
DOMAIN='https://alghad.digital'
SECTIONS={'windows':('Windows','Windows'),'android':('Android','Android'),'linux':('Linux','Linux'),'gaming':('أدوات الألعاب','Gaming'),'github':('GitHub','GitHub'),'macos':('macOS','macOS'),'ai':('الذكاء الاصطناعي','AI Tools'),'security':('الأمان والخصوصية','Security'),'developers':('أدوات المطورين','Developers')}
CATS={'files':('الملفات والبحث','Files & search'),'maintenance':('الصيانة والنسخ الاحتياطي','Maintenance & backup'),'media':('الصور والصوت والفيديو','Media'),'office':('المكاتب والمستندات','Office & documents'),'productivity':('الإنتاجية','Productivity'),'security':('الأمان والخصوصية','Security & privacy'),'network':('الشبكات والإنترنت','Networking'),'distributions':('توزيعات Linux','Linux distributions'),'gaming':('الألعاب والأداء','Gaming & performance'),'development':('البرمجة والتطوير','Development'),'reverse':('الهندسة العكسية','Reverse engineering'),'ai':('الذكاء الاصطناعي','AI')}
def esc(x):return html.escape(str(x),quote=True)
def read(p):return json.loads(p.read_text(encoding='utf8'))
def write(p,s):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf8',newline='\n')
def route(s,lang):
 prefix='/en' if lang=='en' else ''
 return prefix+'/software/'+(s+'/' if s else '')
def nav(lang):
 i=int(lang=='en')
 return '<nav class="hub-legacy-nav" aria-label="'+('Software categories' if i else 'أقسام البرامج')+'">'+''.join(f'<a href="{route(s,lang)}">{esc(SECTIONS[s][i])}</a>' for s in SECTIONS)+f'<a href="{route("",lang)}">{("All software" if i else "جميع البرامج المجانية")}</a></nav>'
def load_catalog():
 old=read(R/'assets/tools.json')['items']; provenance=read(R/'assets/tools/vendor/SOURCES.json')['assets']
 # Existing Windows data remains the upstream source for its legacy pages; no second manual record.
 en={}
 for node in ast.parse((R/'scripts/build_en.py').read_text(encoding='utf8')).body:
  if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOOLS' for t in node.targets):en=ast.literal_eval(node.value)
 catmap={'بحث وملفات':'files','USB وأنظمة':'maintenance','صور ووسائط':'media','إنترنت وإنتاجية':'productivity','مكاتب ومستندات':'office','صيانة ونسخ احتياطي':'maintenance','أمان وخصوصية':'security'}
 cross={'obs':['linux','macos','gaming'],'handbrake':['linux','macos'],'losslesscut':['linux','macos','github'],'audacity':['linux','macos'],'gimp':['linux','macos'],'vlc':['linux','macos','android'],'libreoffice':['linux','macos'],'localsend':['linux','macos','android','github'],'keepassxc':['linux','macos','security'],'bleachbit':['linux','security'],'freefilesync':['linux','macos'],'7zip':['linux'],'powertoys':['github','developers'],'concat':['github']}
 out=[]
 for x in old:
  z=provenance[x['id']]
  out.append(dict(id=x['id'],name=x['name'],sections=['windows']+cross.get(x['id'],[]),category=catmap.get(x['category'],'productivity'),url=x['url'],description_ar=x['description'],description_en=x.get('description_en') or en.get(x['id']) or x['name']+' — see publisher for details.',license=x['license'],license_en=x.get('license_en') or ('Open source' if 'مفتوح' in x['license'] else 'Free edition; see publisher terms'),license_source=x['url'],source_verified=True,icon='/'+z['asset'],icon_source=z['publisher_art_url'],icon_sha256=z['sha256'],checked_at='2026-11-30',legacy_windows=True))
 new=read(A/'seed-verified.json')+read(A/'distros-v82.json')
 from validate_content import validate_software
 validate_software(new, SECTIONS, CATS)
 for d in new:
  if not d['source_verified']:continue
  if d.get('archived'):d['maintenance_note']='archived'
  out.append(d)
 assert len({x['id'] for x in out})==len(out)
 for d in out:
  assert d['url'].startswith('https://') and d['category'] in CATS and all(s in SECTIONS for s in d['sections'])
  if d.get('icon'):
   p=R/d['icon'].lstrip('/'); assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==d['icon_sha256'],d['id']
 return sorted(enrich(out),key=lambda x:x['name'].casefold())
def license_text(d,lang):
 l=d['license']
 if d.get('legacy_windows'):return d.get('license_en',l) if lang=='en' else l
 v={'publisher terms':('مجاني بحسب الإصدار؛ راجع ترخيص الناشر','Free edition; verify publisher terms'),'freeware':('مجاني؛ حقوق الملكية محفوظة','Freeware; proprietary'),'free edition':('إصدار مجاني؛ مزايا مدفوعة محتملة','Free edition; paid features may exist'),'source available':('مصدر متاح؛ قيود الترخيص','Source available; license restrictions'),'mixed':('تراخيص متعددة؛ راجع المكونات','Multiple licenses; check components')}
 return v.get(l,(l,l))[int(lang=='en')]
def card(d,lang):
 en=lang=='en';i=int(en)
 name=esc(d['name']); desc=esc(d['description_'+lang]); icon=d.get('icon')
 art=f'<img src="{esc(icon)}" width="64" height="64" loading="lazy" decoding="async" alt="">' if icon else '<span class="hub-monogram" aria-hidden="true">'+esc(d['name'][:2].upper())+'</span>'
 tags=' · '.join(SECTIONS[s][i] for s in d['platforms']) or ('See publisher' if en else 'راجع الناشر')
 note=d.get('distribution_note_'+lang,'')
 if 'android' in d['sections'] and not note:note=('Check the publisher for available Android distribution channels.' if en else 'راجع الناشر لمعرفة قنوات توزيع Android المتاحة.')
 if d.get('archived'):note+=(' Archived repository; check maintenance status.' if en else ' المستودع مؤرشف؛ تحقق من حالة الصيانة.')
 if d['category']=='distributions':note+=(' Verify official ISO checksums before installing.' if en else ' تحقق من بصمة ISO الرسمية قبل التثبيت.')
 search=' '.join([d['name'],d['description_ar'],d['description_en'],CATS[d['category']][0],CATS[d['category']][1],*d['sections'],tags,license_text(d,lang)])
 repo=d.get('repo_url')
 if not repo and 'github' in d['sections'] and d['url'].startswith('https://github.com/'):repo=d['url']
 github=f'<a href="{esc(repo)}" target="_blank" rel="noopener noreferrer">GitHub</a>' if repo and repo!=d['url'] else ''
 stars=f'<span class="hub-stat">★ {d["stars"]:,} · {esc(d["checked_at"])}</span>' if d.get('stars') is not None else ''
 if d.get('latest_release') and d.get('release_url'):
  stars+=f'<p class="hub-stat"><a href="{esc(d["release_url"])}" target="_blank" rel="noopener noreferrer">{("Latest stable release" if en else "آخر إصدار مستقر")}: {esc(d["latest_release"])}</a></p>'
 fallback='' if icon else f'<small>{("Text label — official icon unavailable" if en else "رمز نصي — الأيقونة الرسمية غير متاحة")}</small>'
 return f'<article class="hub-card" id="app-{esc(d["id"])}" data-id="{esc(d["id"])}" data-category="{esc(d["category"])}" data-sections="{esc(" ".join(d["sections"]))}" data-search="{esc(search)}"><div class="hub-card-head">{art}<div><h2 dir="auto">{name}</h2><p class="hub-category">{esc(CATS[d["category"]][i])}</p>{fallback}</div></div><p class="hub-desc">{desc}</p><p class="hub-meta">{esc(tags)}</p><p class="hub-license"><a href="{esc(d["license_source"])}" target="_blank" rel="noopener noreferrer">{esc(license_text(d,lang))}</a></p>{f"<p class=hub-note>{esc(note)}</p>" if note else ""}{stars}<div class="hub-actions"><a class="hub-primary" href="{esc(d["url"])}" target="_blank" rel="noopener noreferrer">{("Official source / download" if en else "المصدر الرسمي / التحميل")}</a>{github}</div></article>'
def microsoft_panel(lang):
 en=lang=='en';prefix='/en/' if en else '/'
 validate_microsoft()
 rows=[]
 for edition in SOURCES:
  name=esc(edition.name)
  status=('Support ended' if en else 'انتهى الدعم') if edition.support_status=='unsupported' else edition.image_type
  links=''.join(f'<a class="hub-primary microsoft-direct-file" href="{esc(m.url)}" data-download-language="{m.language}" data-microsoft-file="{edition.image_type.lower()}" aria-label="{esc(edition.name)} — {m.language}">{("العربية" if m.language=="ar" else "English")} · {m.size_bytes/1e9:.2f} GB</a>' for m in edition.downloads)
  rows.append(f'<div class="hub-ms-row"><div><strong dir="auto">{name}</strong><small>{esc(status)}</small></div><div class="hub-ms-actions">{links}</div></div>')
 # Keep official landing pages distinct from direct ISO downloads.
 pro_links="".join(f'<a class="hub-primary" data-win10-lang="{locale[:2]}" href="https://www.microsoft.com/{locale}/software-download/windows10ISO">{label}</a>' for locale,label in (("ar-sa","Arabic ISO page" if en else "صفحة ISO العربية"),("en-us","English ISO page" if en else "صفحة ISO الإنجليزية")))
 pro_status="ISO x64 · Home/Pro · standard support ended" if en else "ISO x64 · Home/Pro · انتهى الدعم المعتاد"
 ltsc_links="".join(f'<a class="hub-primary microsoft-direct-file" href="{esc(url)}" data-microsoft-file="iso" data-download-language="en">English ISO · {arch} · {size} GB</a>' for url,arch,size in zip(('https://software-download.microsoft.com/download/db/444969d5-f34g-4e03-ac9d-1f9786c69161/19044.1288.211006-0501.21h2_release_svc_refresh_CLIENT_LTSC_EVAL_x64FRE_en-us.iso', 'https://software-download.microsoft.com/download/sg/444969d5-f34g-4e03-ac9d-1f9786c69161/19044.1288.211006-0501.21h2_release_svc_refresh_CLIENT_LTSC_EVAL_x86FRE_en-us.iso'),("x64","x86"),("4.90","3.45")))
 ltsc_status="ISO · 90-day evaluation · fewer bundled apps" if en else "ISO مباشر · تقييم 90 يومًا · تطبيقات مدمجة أقل"
 rows[1:1]=[f'<div class="hub-ms-row" id="windows10-pro"><div><strong dir="auto">Windows 10 Pro / Home — 22H2</strong><small>{esc(pro_status)}</small></div><div class="hub-ms-actions">{pro_links}</div></div>',f'<div class="hub-ms-row" id="windows10-ltsc"><div><strong dir="auto">Windows 10 Enterprise LTSC 2021</strong><small>{esc(ltsc_status)}</small></div><div class="hub-ms-actions">{ltsc_links}</div></div>']
 title='Windows & Office — official downloads' if en else 'تحميل ويندوز وأوفيس من Microsoft'
 intro='Original Microsoft CDN installation images. Choose your language; activation requires a valid license. Office IMG files are mountable; legacy Office 2021 is no longer supported.' if en else 'ملفات التثبيت الأصلية من خوادم Microsoft. اختر اللغة؛ يلزم ترخيص صالح للتفعيل. ملفات Office بصيغة IMG قابلة للتركيب؛ انتهى دعم Office 2021.'
 return f'<section class="hub-ms" id="windows-office-downloads" aria-labelledby="hub-ms-title"><h2 id="hub-ms-title">{title}</h2><p>{intro}</p>{"".join(rows)}<p><a href="{prefix}windows-office/">{("Full download details" if en else "تفاصيل التحميل الكاملة")}</a> · <a href="https://blogs.windows.com/">{("Windows news from Microsoft" if en else "أخبار ويندوز من Microsoft")}</a> · <a href="{prefix}windows-office/#windows10-iso">{("Windows 10 ISO from Microsoft" if en else "Windows 10 ISO من Microsoft")}</a> · <a href="#hub-search">{("Browse free Windows software" if en else "تصفح برامج ويندوز المجانية")}</a></p></section><script src="/assets/win10-pro-download.js?v=1" defer></script>'

MIGRATION_WINDOWS=('mint','zorin','mxlinux','kubuntu','linuxlite')
MIGRATION_MAC=('elementary','ubuntubudgie','zorin')
def migration_panel(lang):
 en=lang=='en'
 names={'mint':'Linux Mint','zorin':'Zorin OS Core','mxlinux':'MX Linux','kubuntu':'Kubuntu','linuxlite':'Linux Lite','elementary':'elementary OS','ubuntubudgie':'Ubuntu Budgie'}
 def links(ids):
  return ''.join(f'<a href="#app-{i}">{names[i]}</a>' for i in ids)
 return f'<section class="hub-migration" aria-label="{("Migration guides" if en else "دليل الانتقال إلى لينكس")}"><h2>{("Choose a familiar Linux experience" if en else "اختر لينكس بواجهة مألوفة")}</h2><div class="hub-migration-grid"><div><h3>{("Alternatives to Windows" if en else "بدائل ويندوز")}</h3><p>{("Familiar desktop layouts and everyday use." if en else "واجهات مألوفة واستخدام يومي سهل.")}</p>{links(MIGRATION_WINDOWS)}</div><div><h3>{("Alternatives to macOS" if en else "بدائل macOS")}</h3><p>{("A polished desktop and dock-style workflow; not macOS compatibility." if en else "واجهة أنيقة وشريط تطبيقات؛ لا يعني توافق تطبيقات macOS.")}</p>{links(MIGRATION_MAC)}</div></div><p>{("Check hardware and application compatibility before migration. These recommendations concern desktop experience, not binary compatibility." if en else "تحقق من توافق الأجهزة والبرامج قبل الانتقال؛ هذه البدائل تتعلق بتجربة سطح المكتب وليست ضمانًا لتشغيل برامج النظام الأصلي.")}</p></section>'

def page(lang,section,items):
 en=lang=='en';i=int(en);url=route(section,lang);other=route(section,'ar' if en else 'en')
 title=SECTIONS[section][i] if section else ('Free Software Hub' if en else 'مكتبة البرامج المجانية')
 desc=('Discover free software and official download sources, categorized by operating system and specialty.' if en else 'اكتشف البرامج المجانية ومصادر التحميل الرسمية حسب نظام التشغيل والتخصص.')
 if section:desc=title+' — '+desc
 if section=='android':desc=('Official Android distribution channels outside Google Play; some apps also have Play editions.' if en else 'تطبيقات Android بمصادر توزيع رسمية خارج Google Play؛ قد تتوفر لبعضها نسخ في المتجر أيضًا.')
 if section=='linux':desc=('Linux distributions, official ISO download pages, and useful tools.' if en else 'توزيعات Linux وروابط تنزيل ISO الرسمية وأدوات مفيدة.')
 prefix='/en/' if en else '/'
 options=''.join(f'<option value="{k}">{esc(v[i])}</option>' for k,v in CATS.items() if any(d['category']==k for d in items))
 sections=''.join(f'<option value="{k}">{esc(v[i])}</option>' for k,v in SECTIONS.items()) if not section else ''
 categories=''.join(f'<a class="hub-tile" href="{route(k,lang)}" {"aria-current=page" if k==section else ""}><strong>{esc(v[i])}</strong></a>' for k,v in SECTIONS.items())
 disclaimer='Free does not always mean open source. Check publisher terms and installation requirements. We do not host installers. Logos identify their owners; no affiliation implied.' if en else 'المجاني لا يعني دائمًا مفتوح المصدر. راجع تراخيص الناشر ومتطلبات التشغيل. لا نستضيف ملفات التثبيت. الأيقونات للتعريف بأصحابها ولا تعني شراكة.'
 items=ranked(items,section)
 cards=''.join(card(d,lang) for d in items)
 if section=='linux':
  dist=[d for d in items if d['category']=='distributions'];tools=[d for d in items if d['category']!='distributions']
  cards=''.join(f'<section class="hub-group"><h2>{label}</h2><div class="hub-grid">{"".join(card(d,lang) for d in subset)}</div></section>' for label,subset in [(('Linux distributions' if en else 'توزيعات Linux'),dist),(('Linux apps and tools' if en else 'برامج وأدوات Linux'),tools)])
 ranking=('GitHub stars (dated snapshot); unmeasured projects follow.' if en else 'الترتيب حسب نجوم GitHub وقت التحقق، ثم المشاريع التي لا تتوفر لها بيانات.') if section=='github' else ('Editorial popularity picks first, then available GitHub stars; not a measured download ranking.' if en else 'الأشهر بحسب الاختيار التحريري أولاً، ثم نجوم GitHub المتاحة؛ ليس ترتيبًا إحصائيًا للتنزيلات.')
 if section=='windows':desc+=(' · The original Windows directory is preserved.' if en else ' · دليل ويندوز السابق محفوظ.')
 direction='ltr' if en else 'rtl'
 return f'''<!doctype html>
<html lang="{lang}" dir="{direction}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#101D35"><meta name="color-scheme" content="dark light"><title>{esc(title)} — {("Free Software" if en else "البرامج المجانية")} | {'ALGHAD DIGITAL' if en else 'الغد الرقمي'}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{DOMAIN}{url}"><link rel="alternate" hreflang="ar" href="{DOMAIN}{route(section,"ar")}"><link rel="alternate" hreflang="en" href="{DOMAIN}{route(section,"en")}"><link rel="alternate" hreflang="x-default" href="{DOMAIN}{route(section,"ar")}"><meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'"><link rel="icon" href="/favicon.ico"><script src="/assets/v7-theme.js"></script><link rel="stylesheet" href="/assets/fonts/plex.css?v=5.3.1"><link rel="stylesheet" href="/assets/software-hub/hub.css?v=3"><script defer src="/assets/software-hub/hub.js?v=3"></script></head><body><a class="hub-skip" href="#main">{("Skip to content" if en else "انتقل إلى المحتوى")}</a><header class="hub-header"><a class="hub-brand" href="{prefix}"><img width="42" height="42" src="/assets/brand/dawn-g.svg" alt="">{'ALGHAD DIGITAL' if en else 'الغد الرقمي'}</a><nav><a href="{prefix}programs/">{("ProTech" if en else "برامج ProTech")}</a><a href="{route("",lang)}">{("Software Hub" if en else "مكتبة البرامج")}</a><a href="{prefix}news/">{("News" if en else "الأخبار")}</a><a href="{other}" hreflang="{("ar" if en else "en")}">{("العربية" if en else "EN")}</a><button type="button" id="hub-theme">{("Theme" if en else "المظهر")}</button></nav></header><main id="main" class="hub-shell"><div class="hub-hero"><a href="{route("",lang)}">{("Software Hub" if en else "مكتبة البرامج المجانية")}</a><h1>{esc(title)}</h1><p>{esc(desc)}</p></div><nav class="hub-sections" aria-label="{("Software sections" if en else "أقسام البرامج")}">{categories}<a class="hub-tile" href="{prefix}software/courses/"><strong>{("Free courses" if en else "الدورات المجانية")}</strong></a></nav>{microsoft_panel(lang) if section=="windows" else ""}{migration_panel(lang) if section=="linux" else ""}<p class="hub-ranking">{esc(ranking)}</p>{f'<p><a href="{prefix}free-windows-tools/">{("Original Windows directory" if en else "دليل ويندوز السابق")}</a></p>' if section=="windows" else ""}<div class="hub-toolbar"><label>{("Search software" if en else "ابحث عن برنامج")}<input id="hub-search" type="search" placeholder="{("Name, description or specialty" if en else "الاسم أو الوصف أو التخصص")}"></label><label>{("Specialty" if en else "التخصص")}<select id="hub-category"><option value="">{("All specialties" if en else "كل التخصصات")}</option>{options}</select></label>{f'<label>{("Section" if en else "القسم")}<select id="hub-section"><option value="">{("All sections" if en else "جميع الأقسام")}</option>{sections}</select></label>' if sections else ''}<button id="hub-clear" type="button">{("Clear" if en else "مسح البحث")}</button><p id="hub-count" aria-live="polite">{len(items)} / {len(items)}</p></div><noscript><p>{("All cards are visible; search requires JavaScript." if en else "جميع البطاقات ظاهرة؛ البحث يحتاج JavaScript.")}</p></noscript><p id="hub-empty" hidden>{("No matching software" if en else "لا توجد نتائج مطابقة")}</p>{cards if section=="linux" else f'<div class="hub-grid">{cards}</div>'}<p class="hub-disclaimer">{esc(disclaimer)}</p></main><footer class="hub-shell"><a href="{prefix}privacy/">{("Privacy" if en else "الخصوصية")}</a> · <a href="{prefix}">{("Home" if en else "الرئيسية")}</a> · {'ALGHAD DIGITAL' if en else 'الغد الرقمي'}</footer></body></html>'''
def main():
 items=load_catalog()
 write(A/'catalog.json',json.dumps({'version':1,'items':items},ensure_ascii=False,indent=2)+'\n')
 ns='http://www.sitemaps.org/schemas/sitemap/0.9';ET.register_namespace('',ns);root=ET.Element('{'+ns+'}urlset')
 for lang in ('ar','en'):
  for s in ['']+list(SECTIONS):
   subset=[d for d in items if not s or s in d['sections']]
   path=route(s,lang)
   write(R/path.strip('/')/'index.html',page(lang,s,subset))
   node=ET.SubElement(root,'{'+ns+'}url');ET.SubElement(node,'{'+ns+'}loc').text=DOMAIN+path
  cp=route('courses',lang)
  write(R/cp.strip('/')/'index.html',render_courses(lang))
  node=ET.SubElement(root,'{'+ns+'}url');ET.SubElement(node,'{'+ns+'}loc').text=DOMAIN+cp
 ET.indent(root)
 write(R/'software/sitemap.xml',ET.tostring(root,encoding='unicode',xml_declaration=True)+'\n')
 print('SOFTWARE_HUB_BUILD_PASS',len(items),{k:sum(k in d['sections'] for d in items) for k in SECTIONS},'icons',sum(bool(d.get('icon')) for d in items))
if __name__=='__main__':
 import sys
 if '--full-site' in sys.argv:
  main()
  from build_v8 import main as build_v8_main
  build_v8_main()
 else:
  from refresh_catalog import main as refresh
  refresh()
