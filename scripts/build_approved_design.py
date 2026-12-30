"""Apply the approved responsive layout to canonical pages, not a static preview copy."""
from pathlib import Path
from urllib.parse import quote
from html import escape
import re,json
from editorial_order import HOME_FEATURED_IDS,rank_home_products,rank_products,rank_news
from build_seo import read_javascript_data
from news_fragments import FragmentSpans
from build_contact_security import BASE, SVG
from catalog_platforms import ranked as catalog_ranked
from build_v8 import ITEMS, MORE, svg_icon, tiles as category_tiles
from home_hub import add_blocks

ROOT=Path(__file__).resolve().parents[1]
CSS='<link rel="stylesheet" href="/assets/approved-design.css?v=2">'
ABOUT_CSS='<link rel="stylesheet" href="/assets/approved-about.css?v=3">'
EMAIL='admin@alghad.digital'
BILINGUAL={
'programs/':('برامجنا','Our software','مكتبة برو تك','ProTech catalog','layers'),
'software/windows/':('برامج ويندوز','Windows apps','المكتبة الكاملة','Full catalog','monitor'),
'software/android/':('أندرويد','Android','تطبيقات الجوال','Mobile apps','phone'),
'software/linux/':('لينكس','Linux','توزيعات وأدوات','Distros and tools','terminal'),
'news/':('أخبار التقنية','Technology news','كل العناوين','All headlines','news'),
'top-5/':('مختارات TOP 5','TOP 5 picks','حسب التخصص','By topic','spark'),
'software/courses/':('الدورات المجانية','Free courses','مصادر للتعلّم','Learning resources','file'),
'#contact':('تواصل معنا','Contact us','واتساب والبريد','WhatsApp and email','mail')
}

def directory(en):
    idx=2 if en else 1
    pre='/en/' if en else '/'
    source={item[0]:item[idx] for item in ITEMS+MORE}
    source.update({
     'software/gaming/':'Gaming' if en else 'الألعاب',
     'ai-news/':'AI news' if en else 'أخبار الذكاء الاصطناعي',
     'tech-companies/':'Tech companies' if en else 'شركات التقنية',
     'cars/':'Automotive news' if en else 'أخبار السيارات',
     '#faq':'FAQ' if en else 'الأسئلة الشائعة',
     '#approved-categories':'Explore categories' if en else 'استكشف الفئات',
    })
    groups=[
     ('البرامج والتنزيلات','Programs and downloads',('','programs/','protech/','#downloads','windows-office/','software/')),
     ('الأنظمة والأدوات','Platforms and tools',('software/windows/','software/android/','software/linux/','software/macos/','software/security/','software/gaming/','software/developers/','software/github/','software/ai/')),
     ('الأخبار والتعلّم','News and learning',('news/','top-5/','ai-news/','tech-companies/','cars/','articles/','software/courses/')),
     ('المساعدة والموقع','Site and help',('about/','security/','privacy/','#faq','#contact','#approved-categories')),
    ]
    def href(slug):
        if slug=='#faq' and en: return pre+'#approved-english-faq'
        return pre+slug
    return ''.join(f'<div class="approved-directory-group"><strong>{b if en else a}</strong>'+
        ''.join(f'<a href="{href(slug)}">{escape(source[slug])}</a>' for slug in items)+'</div>'
        for a,b,items in groups)

def quick_panel(en):
    idx=int(en)
    pre='/en/' if en else '/'
    actions=''.join(f'<a class="approved-shortcut" href="{slug if slug.startswith("#") else pre+slug}">{svg_icon(rec[4])}'
                    f'<span><strong>{rec[idx]}</strong><small>{rec[idx+2]}</small></span></a>'
                    for slug,rec in BILINGUAL.items())
    label='Quick access' if en else 'وصول سريع'
    hint='Go straight to the section you need.' if en else 'اختصر الطريق للقسم اللي تحتاجه.'
    all_sections='All sections' if en else 'كل الأقسام'
    return ('<!-- V8_PORTAL_BEGIN --><div class="v8-portal approved-quick" aria-labelledby="approved-quick-title">'
            f'<div class="approved-quick-head"><div><h2 id="approved-quick-title">{label}</h2><p>{hint}</p></div>'
            '<img class="approved-emblem" src="/assets/brand/dawn-g.svg" width="44" height="44" alt=""></div>'
            f'<nav class="approved-shortcuts" aria-label="{label}">{actions}</nav>'
            f'<details class="approved-quick-directory"><summary class="approved-all">{svg_icon("grid")}{all_sections}</summary><div class="approved-directory-panel">{directory(en)}</div></details></div><!-- V8_PORTAL_END -->')

def span(markup,tag,selector):
    spans=FragmentSpans(markup,(tag,selector)).spans
    if len(spans)!=1: raise ValueError(f'Expected one {selector}; got {len(spans)}')
    return spans[0]

def order_home(text,en):
    if en:
        order=('programs','downloads','news','trust','contact')
        spans=sorted((span(text,'section','#'+name),name) for name in order)
        blocks={name:text[a:b] for (a,b),name in spans}
        for ((a,b),_),name in reversed(list(zip(spans,order))):
            text=text[:a]+blocks[name]+text[b:]
        return text
    order=('home','products','free-tools','downloads','news','about','featured','security','contact','faq')
    spans=sorted((span(text,'section','#'+name),name) for name in order)
    blocks={name:text[a:b] for (a,b),name in spans}
    # Distribute the existing between-section markup unchanged, without detaching generator comments.
    edits=[(coords,blocks[name]) for (coords,_),name in zip(spans,order)]
    for (a,b),replacement in reversed(edits):
        text=text[:a]+replacement+text[b:]
    return text

def add_action(text, selector, markup, key):
    text=re.sub(f'<!-- APPROVED_{key}_BEGIN -->.*?<!-- APPROVED_{key}_END -->','',text,flags=re.S)
    a,_=span(text,'section','#'+selector)
    end=text.index('>',a)+1
    return text[:end]+f'<!-- APPROVED_{key}_BEGIN -->{markup}<!-- APPROVED_{key}_END -->'+text[end:]

def ordered_ids(home=False):
    rank=rank_home_products if home else rank_products
    return {p['id']:i for i,p in enumerate(rank(
        read_javascript_data("assets/products.js","AL_GHAD_PRODUCTS"),
        read_javascript_data("assets/downloads.js","AL_GHAD_DOWNLOADS")))}

def order_cards(text,selector,en=False,home=False):
    spans=sorted(FragmentSpans(text,("article",selector)).spans)
    if not spans:return text
    cards=[text[a:b] for a,b in spans]
    positions=ordered_ids(home)
    def key(card):
        m=re.search(r'data-(?:prerender-)?product="([a-z0-9-]+)"',card)
        if not m:m=re.search(r'<h2><a href="([a-z0-9-]+)/"',card)
        return positions.get(m[1],999) if m else 999
    for (a,b),card in reversed(list(zip(spans,sorted(cards,key=key)))):
        text=text[:a]+card+text[b:]
    return text

def clean_social(t,en):
    labels={'Facebook':'فيسبوك','X':'إكس','Instagram':'إنستغرام','TikTok':'تيك توك'}
    def block(m):
        def anchor(a):
            before,name,svg=a.groups()
            name=escape(name if en else labels.get(name,name),quote=True)
            return f'{before}aria-label="{name}" title="{name}">{svg}</a>'
        return re.sub(r'(<a[^>]*? )aria-label="([^"]+)"(?: title="[^"]+")?>(<svg.*?</svg>)(?:<span>.*?</span>)?</a>',anchor,m[0],flags=re.S)
    return re.sub(r'<!-- SOCIAL_LINKS_BEGIN -->.*?<!-- SOCIAL_LINKS_END -->',block,t,flags=re.S)

def include_masareef(text,grid_selector):
    if 'data-product="masareef"' in text:
        return text
    rows=read_javascript_data("assets/products.js","AL_GHAD_PRODUCTS")
    product=next((p for p in rows if p['id']=='masareef' and p['status']=='published'),None)
    if not product or not (ROOT/'programs/masareef/index.html').is_file():
        return text
    from build_en import brand_card
    a,_=span(text,'div',grid_selector)
    start=text.index('>',a)+1
    return text[:start]+brand_card(product,{})+text[start:]

def english_home_news(text):
    from build_en import news_cards
    general=json.loads((ROOT/'assets/news.json').read_text(encoding='utf8'))
    top=json.loads((ROOT/'assets/top5-news.json').read_text(encoding='utf8'))
    articles=rank_news(general.get('articles',[]),general.get('generated_at'),top.get('topics'))
    a,b=span(text,'section','#news')
    body=text[a:b]
    grids=FragmentSpans(body,('div','en-news-grid')).spans
    if len(grids)==1:
        lo,hi=grids[0]; body=body[:lo]+news_cards(articles,limit=10)+body[hi:]
    return text[:a]+body+text[b:]

def compact_about(en):
    if en:
        intro='Practical software for real work'
        desc='Alghad Digital brings together ProTech tools for productivity, business and design.'
        cta='Browse our software'; href='/en/programs/'
        rows=[('Practical solutions','Tools for everyday tasks.','layers'),
              ('Continuous improvement','Updates follow testing.','spark'),
              ('Windows and Android','Check the platform on each product page.','monitor'),
              ('Clear release status','See what is available and what is still in preview.','shield')]
    else:
        intro='التقنية ليست مجرد كود.<br><em>إنها حل لمشكلة حقيقية.</em>'
        desc='الغد الرقمي يجمع برامج برو تك للإنتاجية وإدارة الأعمال والتصميم.'
        cta='شاهد مجموعة البرامج'; href='/programs/'
        rows=[('حلول عملية','أدوات لمهام العمل اليومية.','layers'),
              ('تطوير متواصل','تحسينات تُنشر بعد الاختبار.','spark'),
              ('ويندوز وأندرويد','النظام المدعوم موضّح بجانب كل برنامج.','monitor'),
              ('شفافية الإصدار','تعرف من البداية إن كانت النسخة متاحة أو تجريبية.','shield')]
    items=''.join(f'<li><span class="approved-about-icon">{svg_icon(icon)}</span><div><h3>{title}</h3><p>{detail}</p></div></li>' for title,detail,icon in rows)
    return (f'<section id="about" class="approved-about {"en-section" if en else "section"}" aria-labelledby="about-title">'
            f'<div class="{"en-shell" if en else "shell"} approved-about-inner"><div class="approved-about-summary">'
            f'<p class="approved-about-label">{"About Alghad Digital" if en else "عن الغد الرقمي"}</p><h2 id="about-title">{intro}</h2>'
            f'<p>{desc}</p><a class="approved-about-link" href="{href}">{cta}</a></div>'
            f'<ul class="approved-about-list">{items}</ul></div></section>')

def compact_trust(en):
    pre='/en/' if en else '/'
    title='Download with confidence' if en else 'حمّل من المصدر، وتحقّق قبل التثبيت'
    summary=('A secure connection does not mean an installer is digitally signed.' if en
             else 'اتصال الموقع آمن، لكن هذا لا يعني أن كل ملف تثبيت موقّع رقميًا.')
    rows=(
      [('Check the site','Use the official website and never enter a password to download.','shield','security/'),
       ('Open the official download','Choose the release from GitHub or its original publisher.','download','programs/'),
       ('Verify the file','Compare its SHA-256 checksum when available.','file','articles/verify-download-sha256/')] if en else
      [('تأكّد من الموقع','استخدم النطاق الرسمي. لا تحتاج كلمة مرور لتنزيل البرامج.','shield','security/'),
       ('افتح التنزيل الرسمي','اختر الإصدار من GitHub أو من موقع ناشره الأصلي.','download','programs/'),
       ('تحقّق من الملف','قارن بصمة SHA-256 قبل التثبيت عند توفرها.','file','articles/verify-download-sha256/')]
    )
    section_id='trust' if en else 'security'
    heading='trust-title' if en else 'security-title'
    parts=''.join(f'<li><a href="{pre+href}"><span class="approved-about-icon">{svg_icon(icon)}</span><span><strong>{label}</strong><small>{detail}</small></span></a></li>' for label,detail,icon,href in rows)
    tools = "" if en else '<p id="trust-current-connection" role="status"></p><a href="#downloads">انتقل إلى التنزيلات</a>'
    return (f'<section id="{section_id}" class="approved-trust" aria-labelledby="{heading}"><div class="{"en-shell" if en else "shell"} approved-trust-inner">'
            f'<div><p class="approved-about-label">{"Safety and transparency" if en else "الأمان والشفافية"}</p><h2 id="{heading}">{title}</h2><p>{summary}</p>{tools}</div>'
            f'<ul class="approved-trust-links">{parts}</ul></div></section>')

def explore_next(en):
    pre='/en/' if en else '/'
    title='What would you like to explore next?' if en else 'وش تحب تستكشف بعد؟'
    rows=(
      [('Find a program','Browse ProTech by task.','layers','programs/'),
       ('Catch up on technology','Open TOP 5 by topic.','news','top-5/'),
       ('Learn something new','Explore free courses.','file','software/courses/')] if en else
      [('اختر برنامجًا لمهمتك','تصفّح برامج برو تك حسب احتياجك.','layers','programs/'),
       ('تابع أهم أخبار تخصصك','تصفّح مختارات TOP 5.','news','top-5/'),
       ('تعلّم مهارة جديدة','استكشف الدورات المجانية.','file','software/courses/')]
    )
    links=''.join(f'<a href="{pre+href}"><span class="approved-about-icon">{svg_icon(icon)}</span><span><strong>{label}</strong><small>{detail}</small></span></a>' for label,detail,icon,href in rows)
    return (f'<!-- APPROVED_NEXT_BEGIN --><nav class="{"en-shell" if en else "shell"} approved-next" aria-labelledby="approved-next-title">'
            f'<h2 id="approved-next-title">{title}</h2><div>{links}</div></nav><!-- APPROVED_NEXT_END -->')

def english_faq():
    qa=(
        ('Where do I download the applications?',
         'Open the program page to see the available releases, or use its direct download button. If there is no public release yet, the program page will say so.'),
        ('Why might Windows or Android show an installation warning?',
         'Windows SmartScreen or Android can warn about unsigned files or unfamiliar publishers. Keep your security settings enabled. Verify the publisher and check the signature or SHA-256 checksum if provided.'),
        ('Is every program free and open source?',
         'No. Licensing and release status vary by project. Check the program page and the license and release notes in its GitHub repository.'),
        ('Which programs work on Windows or Android?',
         'The program card lists its supported platform. Open the program page to see operating system requirements and release notes.'),
    )
    rows=''.join(f'<details><summary>{escape(q)} <span aria-hidden="true">+</span></summary><p>{escape(a)}</p></details>'
                 for q,a in qa)
    return ('<section class="en-section approved-faq" id="approved-english-faq" aria-labelledby="english-faq-title">'
            '<div class="en-shell faq-layout"><div class="approved-faq-header"><h2 id="english-faq-title">Frequently asked questions</h2>'
            '<p>Downloads, safety, licenses and compatibility.</p></div>'
            f'<div class="faq-list">{rows}</div></div></section>')


def apply_home(path,en):
    t=path.read_text(encoding='utf8')
    title='Welcome to Alghad Digital' if en else 'أهلًا بكم في الغد الرقمي'
    welcome='<!-- ALGHAD_WELCOME_BEGIN --><section class="alghad-welcome shell" aria-label="'+escape(title)+'"><img src="/assets/brand/dawn-g.svg" width="44" height="44" alt="" decoding="async"><div class="alghad-welcome__copy"><strong class="alghad-welcome__title">'+escape(title)+'</strong></div></section><!-- ALGHAD_WELCOME_END -->'
    t=re.sub(r'<!-- ALGHAD_WELCOME_BEGIN -->.*?<!-- ALGHAD_WELCOME_END -->','',t,flags=re.S)
    t,count=re.subn(r'<main\b[^>]*>',lambda m:m[0]+welcome,t,count=1)
    if count!=1: raise ValueError('Missing home main element: '+str(path))
    t=re.sub(r'<!-- APPROVED_NEXT_BEGIN -->.*?<!-- APPROVED_NEXT_END -->','',t,flags=re.S)
    t=re.sub(r'<!-- APPROVED_CATEGORIES_BEGIN -->.*?<!-- APPROVED_CATEGORIES_END -->','',t,flags=re.S)
    t=re.sub(r'<!-- V8_PORTAL_BEGIN -->.*?<!-- V8_PORTAL_END -->',lambda _:quick_panel(en),t,count=1,flags=re.S)
    if 'approved-quick-title' not in t:raise ValueError(f'Missing portal in {path}')
    t=t.replace('>Giming</a>','>الألعاب</a>').replace('>admin@alghad.digital</a>', '>'+('Email ProTech' if en else 'أرسل بريدًا')+'</a>')
    t=re.sub(r'assets/editorial\.js\?v=\d+', 'assets/editorial.js?v=27', t)
    t=order_home(t,en)
    if not en:t=re.sub(r'(<span id="visible-count">)\d+(</span>)',r'\g<1>6\2',t)
    a,b=span(t,'details','v8-more')
    all_label='All sections' if en else 'كل الأقسام'
    t=t[:a]+f'<details class="v8-more"><summary>{all_label}</summary><div class="v8-more-panel approved-directory-panel">{directory(en)}</div></details>'+t[b:]
    # Preserve the accessible navigation toggle and directory, reorder only primary links.
    nav_a,nav_b=span(t,'nav','#v8-nav-list')
    nav=t[nav_a:nav_b]
    head=nav[:nav.index('>')+1]
    main_links=('programs/','software/windows/','software/linux/','software/android/','software/gaming/','top-5/','news/')
    names={r[0]:r[int(en)+1] for r in ITEMS+MORE}
    names['news/']='News' if en else 'الأخبار'
    t=t[:nav_a]+head+''.join(f'<a class="v8-link" href="/{"en/" if en else ""}{route}">{names[route]}</a>' for route in main_links)+nav[nav.index('<details'):]+t[nav_b:]
    if en: t=english_home_news(order_cards(include_masareef(t,'#en-catalog'),'en-product-card',en=True,home=True))
    else:
        t=re.sub(r'(id="catalog")(?: data-home-featured="[^"]*")?',lambda m:m[1]+' data-home-featured="'+' '.join(HOME_FEATURED_IDS)+'"',t,count=1)
        t=re.sub(r'src="assets/app\.js(?:\?v=[^"]*)?"','src="assets/app.js?v=featured-3"',t,count=1)
    pre='/en/' if en else '/'
    main_programs='programs' if en else 'products'
    cta=(('View all software','View all news','Windows software','View all Windows apps')
         if en else ('عرض كل برامجنا','عرض كل الأخبار','برامج ويندوز','عرض كل برامج ويندوز'))
    t=t.replace('الغد <em>ديجتال</em>','الغد <em>الرقمي</em>',1)
    if en:
        a,b=span(t,'section','en-hero')
        hero=re.sub(r'<h1>.*?</h1>','<h1>Software for work.<br><span>Tools for every day.</span></h1>',t[a:b],count=1,flags=re.S)
    else:
        a,b=span(t,'section','#home')
        hero=re.sub(r'<h1 id="hero-title">.*?</h1>','<h1 id="hero-title">برامج عملك.<br><span>أدوات يومك.</span></h1>',t[a:b],count=1,flags=re.S)
    hero=re.sub(r'(href=")(?:/en)?/top-5/(">(?:أحدث الأخبار|Latest news))',lambda m:m[1]+pre+'news/'+m[2],hero,count=1)
    t=t[:a]+hero+t[b:]
    beg,end=span(t,'section','#'+main_programs)
    sec=t[beg:end]
    for old,new in [('استكشف برامجنا','مختارات من برامجنا'),('Explore ProTech software','Highlights from ProTech'),('All available projects, clearly labeled by release status.','Selected programs, with release status shown.')]:
        sec=sec.replace(old,new)
    sec=sec.replace('اكتشف <span class="accent-text">برامجنا</span>','مختارات من <span class="accent-text">برامجنا</span>')
    t=t[:beg]+sec+t[end:]
    t=add_action(t,main_programs,f'<a class="approved-list-link" href="{pre}programs/">{cta[0]}</a>','PROGRAMS')
    t=add_action(t,'news',f'<a class="approved-list-link" href="{pre}news/">{cta[1]}</a>','NEWS')
    if not en:
        t=add_action(t,'free-tools',f'<a class="approved-list-link" href="/software/windows/">{cta[3]}</a>','WINDOWS')
    _,end=span(t,'section','#'+('programs' if en else 'free-tools'))
    windows=(f'<section id="approved-windows" class="en-section approved-windows"><h2>{cta[2]}</h2><a class="approved-list-link" href="{pre}software/windows/">{cta[3]}</a></section>' if en else '')
    if en:
        catalog=json.loads((ROOT/'assets/software-hub/catalog.json').read_text(encoding='utf8'))["items"]
        chosen=catalog_ranked([d for d in catalog if 'windows' in d['sections']], 'windows')[:4]
        cards=''.join(f'<article><strong>{escape(d["name"])}</strong><a href="{escape(d["url"],quote=True)}" rel="noopener noreferrer" target="_blank">Official source</a></article>' for d in chosen)
        windows=windows.replace('</section>',f'<div class="approved-tool-list">{cards}</div></section>')
    cats=category_tiles(en).replace('Giming','Gaming' if en else 'الألعاب').replace('<!-- V8_PORTAL_BEGIN -->','').replace('<!-- V8_PORTAL_END -->','')
    cats=re.sub(r'<button type="button" class="v8-search-button v8-portal-search">.*?</button>','',cats,flags=re.S)
    section=(f'<!-- APPROVED_CATEGORIES_BEGIN -->{windows}<section id="approved-categories" class="approved-categories {"en-shell" if en else "shell"}">{cats}</section><!-- APPROVED_CATEGORIES_END -->')
    _,end=span(t,"section","en-hero" if en else "#home")
    t=t[:end]+section+t[end:]
    a,b=span(t,'section','#contact')
    raw=f'Hello, I would like to contact you about …' if en else 'السلام عليكم، أرغب بالتواصل معكم بخصوص …'
    mail='Send an email' if en else 'أرسل بريدًا'
    wa='Chat via WhatsApp' if en else 'راسلنا على واتساب'
    title='Contact us' if en else 'تواصل معنا'
    desc='Questions about software, the site, or a new idea?' if en else 'استفسار عن برنامج، ملاحظة على الموقع، أو اقتراح؟'
    copy_action = "" if en else '<button type="button" class="button" id="copy-protech-email">نسخ البريد</button><span id="contact-copy-note" role="status"></span>'
    body=(f'<section class="approved-contact {"en-section" if en else "shell"}" id="contact" aria-labelledby="contact-title">'
          f'<div><h2 id="contact-title">{title}</h2><p>{desc}</p></div><div class="approved-contact-actions">'
          f'<a class="approved-mail" href="mailto:{EMAIL}">{svg_icon("mail")}{mail}</a>{copy_action}'
          f'<a class="approved-wa" href="{BASE}?text={quote(raw,safe="")}" target="_blank" rel="noopener noreferrer">{SVG}{wa}</a></div></section>')
    t=t[:a]+body+t[b:]
    target=FragmentSpans(t,('section','#about')).spans
    if target:
        a,b=span(t,'section','#about')
        t=t[:a]+compact_about(en)+t[b:]
    elif en:
        a,_=span(t,'section','#trust')
        t=t[:a]+compact_about(True)+t[a:]
    a,b=span(t,'section','#trust' if en else '#security')
    t=t[:a]+compact_trust(en)+explore_next(en)+t[b:]
    # Keep the Arabic question text intact for its existing FAQ schema.
    if en:
        current=FragmentSpans(t,('section','#approved-english-faq')).spans
        if current:
            a,b=current[0]
            t=t[:a]+t[b:]
        t=t.replace('</main>',english_faq()+'</main>',1)
    else:
        a,b=span(t,'section','#faq')
        original=t[a:b]
        original=original.replace('class="faq-section section"', 'class="faq-section section approved-faq"')
        original=original.replace('<div><span class="section-kicker">03 / FAQ</span>', '<div class="approved-faq-header">')
        original=original.replace('معلومات سريعة قبل استعراض أي برنامج.', 'التنزيل، تحذيرات التثبيت، الترخيص والتوافق.')
        original=original.replace('<span>+</span>', '<span aria-hidden="true">+</span>')
        t=t[:a]+t[b:]
        beg='<!-- APPROVED_FINAL_FAQ_BEGIN -->'; end='<!-- APPROVED_FINAL_FAQ_END -->'
        t=t.replace(beg,'').replace(end,'')
        t=t.replace('</main>',beg+original+end+'</main>',1)
    return re.sub(r'(?m)^[ \t]+$', '', t)

def with_css(t,home=False):
    t=re.sub(r'<link rel="stylesheet" href="/assets/approved-design\.css(?:\?v=[^"]+)?">','',t)
    return t.replace('</head>',(CSS.replace('?v=2','?v=4-welcome1') if home else CSS)+'</head>',1)

def main():
    for en in (False,True):
        prefix=ROOT/'en' if en else ROOT
        p=prefix/'index.html'
        home=re.sub(r'<link rel="stylesheet" href="/assets/approved-about\.css\?v=[0-9]+">',"",with_css(clean_social(apply_home(p,en),en),home=True)).replace("</head>",ABOUT_CSS+"</head>",1)
        home=add_blocks(home,en)
        from home_review_cards import apply_home_cards
        home=apply_home_cards(home,en,read_javascript_data("assets/products.js","AL_GHAD_PRODUCTS"),read_javascript_data("assets/downloads.js","AL_GHAD_DOWNLOADS"),json.loads((ROOT/"assets/tools.json").read_text()))
        # Reordering homepage styles can expose a newline after the V8 pass.
        home=re.sub(r'[ \t\r\n]+(?=<link rel="stylesheet" href="/assets/analytics-consent\.css\?v=\d+">)', '', home)
        p.write_text(home,encoding='utf8',newline='\n')
        catalog=prefix/'programs'/'index.html'
        base=catalog.read_text(encoding='utf8')
        if en:base=include_masareef(base,'en-grid')
        catalog.write_text(order_cards(base,'en-product-card' if en else 'directory-card',en),encoding='utf8',newline='\n')
        for k in ('news','top-5','ai-news','tech-companies','cars'):
            page=prefix/k/'index.html'
            page.write_text(with_css(clean_social(page.read_text(encoding='utf8'),en)),encoding='utf8',newline='\n')
    from build_news_stream import apply as apply_news_stream
    apply_news_stream(ROOT)
    from store_release_links import main as apply_store_links
    apply_store_links()
    print('APPROVED_DESIGN_APPLIED')
if __name__=='__main__': main()
