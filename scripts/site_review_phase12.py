"""Scoped presentation changes; never update release files or editorial data."""
from pathlib import Path
from html import escape
import re
ROOT=Path(__file__).resolve().parents[1]
NAV=re.compile(r'<!-- V8_NAV_BEGIN -->.*?<!-- V8_NAV_END -->',re.S)
STYLE='<link rel="stylesheet" href="/assets/site-review.css?v=1">'
RELEASE_START='<!-- PUBLIC_RELEASE_ACCESS_BEGIN -->'
RELEASE_END='<!-- PUBLIC_RELEASE_ACCESS_END -->'

def arrange_program(s,entry,en):
    if not entry.get('files'): return s
    actions=re.search(r'<div class="'+('en-actions' if en else 'actions')+r'">.*?</div>',s,re.S)
    chips=re.search(r'<div class="'+('en-chips' if en else 'chips')+r'">.*?</div>',s,re.S)
    if not actions or not chips: return s
    action=actions[0]
    available={f['url'] for f in entry['files']}
    if not any(url in action for url in available): return s  # do not infer unpublished release
    # Remove previous generated access wrapper, or the old action row.
    if RELEASE_START in s:
        s=re.sub(re.escape(RELEASE_START)+r'.*?'+re.escape(RELEASE_END),'',s,flags=re.S)
    else:
        start=actions.start()
        line=s.rfind('\n',0,start)+1
        if not s[line:start].strip() and s[actions.end():actions.end()+1]=='\n':
            s=s[:line]+s[actions.end()+1:]
        else:s=s[:start]+s[actions.end():]
    version=escape(str(entry['version']),quote=True)
    # Explicitly distinguish the downloadable release from any project/catalog version.
    shown=('Public download version' if en else 'نسخة التنزيل المتاحة')
    status=('Preview / Beta — test before production use.' if en else 'نسخة تجريبية؛ اختبرها قبل الاعتماد.') if entry.get('channel')=='preview' else ('Check release notes.' if en else 'راجع ملاحظات الإصدار.')
    aid='Documentation and support' if en else 'التوثيق والدعم'
    secure='Release notes and files' if en else 'ملاحظات الإصدار والملفات'
    release=entry.get('release','')
    extra=f'<a href="{escape(release,quote=True)}" target="_blank" rel="noopener noreferrer">{secure}</a>' if release.startswith('https://github.com/Abdealmalk007/') else ''
    block=RELEASE_START+f'<div class="public-release-access" data-public-version="{version}"><div class="public-release-meta"><strong>{shown}: <bdi>{version}</bdi></strong><span>{status}</span></div>'+action+f'<div class="public-release-links"><a href="#documentation">{aid}</a>{extra}</div></div>'+RELEASE_END
    chips=re.search(r'<div class="'+('en-chips' if en else 'chips')+r'">.*?</div>',s,re.S)
    chip_markup=chips[0]
    if not en and 'الإصدار: '+str(entry['version'])+'<' not in chip_markup:
        chip_markup=chip_markup.replace('الإصدار: ','إصدار المشروع: ',1)
    s=s[:chips.start()]+chip_markup+block+s[chips.end():]
    if '</head>' in s and STYLE not in s:s=s.replace('</head>',STYLE+'</head>',1)
    return s

def apply(s,route,entry=None):
    from build_v8 import navigation
    en=route.startswith('/en/')
    m=NAV.search(s)
    if m:
        # Preserve the existing language switch rather than assuming an alternate exists.
        other=re.search(r'<div class="v8-utility"><a href="([^"]+)"',m[0])
        new=navigation(route,en,other[1] if other else None)
        s=s[:m.start()]+new+s[m.end():]
    if route=='/programs/masareef/':
        if not m:
            header='<a class="skip" href="#main">تجاوز إلى المحتوى</a><header class="site-header masareef-site-header"><div class="masareef-brand"><a href="/"><img src="/assets/brand/dawn-g.svg" width="38" height="38" alt=""> الغد الرقمي</a></div>'+navigation(route,False)+'</header>'
            s=s.replace('<body><main>','<body data-ui-page="content">'+header+'<main id="main">',1)
        action=re.search(r'<a id="masareef-download".*?</a><p id="masareef-download-status">.*?</p>',s,re.S)
        if action and s.index('id="masareef-download"')>s.index('ماذا ينجز مصاريف بلس'):
            block=action[0];s=s[:action.start()]+s[action.end():]
            end=s.index('</h1>')+5
            s=s[:end]+'<div class="masareef-release-access">'+block+'</div>'+s[end:]
        if '<!-- V8_ASSETS_BEGIN -->' not in s:
            assets=('<link rel="stylesheet" href="/assets/v8.css?v=8.3.1">','<link rel="stylesheet" href="/assets/v8-quality.css?v=8.4.0">','<script defer src="/assets/v8.js?v=8.3.0"></script>')
            for asset in assets:s=s.replace(asset,'',1)
            s=s.replace('</head>','<!-- V8_ASSETS_BEGIN -->'+''.join(assets)+'<!-- V8_ASSETS_END --></head>',1)
        if STYLE not in s:s=s.replace('</head>',STYLE+'</head>',1)
    elif entry:
        s=arrange_program(s,entry,en)
        # Existing artwork is not a current screenshot; expose the sole verified historical screenshot.
        if route.endswith('/download/') and '/assets/screenshots/download-v6-tools-20261029.webp' not in s:
            caption=('Historical QA screenshot (29 Oct 2026), not the current build.' if en else 'لقطة اختبار سابقة بتاريخ 29 أكتوبر 2026، وليست للإصدار الحالي.')
            label=('View historical screenshot' if en else 'عرض لقطة الاختبار السابقة')
            entry_html=f'<p class="historical-screenshot">{caption} <a href="/assets/screenshots/download-v6-tools-20261029.webp">{label}</a></p>'
            s=s.replace('</aside>',entry_html+'</aside>',1)
    if m or route=='/programs/masareef/':s=s.replace('/assets/v8.css?v=8.3.0','/assets/v8.css?v=8.3.1')
    if route=='/':
        s=re.sub(r'(<span id="visible-count">)\d+(</span>)',r'\g<1>6\2',s)
        s=s.replace('assets/app.js?v=featured-2','assets/app.js?v=featured-3')
    if route in ('/','/en/'):
        s=re.sub(r'/assets/approved-design\.css\?v=\d+', '/assets/approved-design.css?v=4',s)
    return s

def main():
    from build_seo import read_javascript_data
    downloads=read_javascript_data('assets/downloads.js','AL_GHAD_DOWNLOADS')
    n=0
    for p in ROOT.rglob('index.html'):
        relative=p.relative_to(ROOT).as_posix()
        if relative.startswith('.git/'): continue
        route='/'+relative.removesuffix('index.html')
        parts=route.strip('/').split('/')
        entry=downloads.get(parts[-1]) if len(parts) in (2,3) and parts[-2]=='programs' else None
        s=p.read_text();out=apply(s,route,entry)
        if s!=out:
            assert apply(out,route,entry)==out,route
            p.write_text(out);n+=1
    print('SITE_REVIEW_UPDATED',n)
if __name__=='__main__':main()
