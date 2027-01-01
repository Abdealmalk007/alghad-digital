"""Prepare the public website for verified Microsoft Store listings. No inferred or draft links."""
from pathlib import Path
from html import escape,unescape
from datetime import date
import re,json
ROOT=Path(__file__).resolve().parents[1]
LINK_START='<!-- STORE_LINK_BEGIN -->'
LINK_END='<!-- STORE_LINK_END -->'
ASSETS_START='<!-- STORE_LINK_ASSETS_BEGIN -->'
ASSETS_END='<!-- STORE_LINK_ASSETS_END -->'
ASSETS=ASSETS_START+'<link rel="stylesheet" href="/assets/store-downloads.css?v=1"><script defer src="/assets/store-listings-data.js?v=1"></script><script defer src="/assets/store-downloads.js?v=1"></script>'+ASSETS_END
def validate(config):
    if config.get('schema')!=1 or not isinstance(config.get('published'),dict):raise ValueError('Invalid Store manifest')
    result={}
    for slug,item in config['published'].items():
        if not re.fullmatch('[a-z0-9-]+',slug) or not isinstance(item,dict):raise ValueError('Invalid slug')
        if item.get('visibility')!='public':raise ValueError('Only public Store listings may be enabled')
        if not re.fullmatch('[A-Z0-9]{12}',str(item.get('store_id',''))):raise ValueError('Invalid Store ID')
        if not str(item.get('listing_title','')).strip():raise ValueError('Verified listing name required')
        try:date.fromisoformat(item['verified_date'])
        except (KeyError,ValueError,TypeError):raise ValueError('Verification date required')
        result[slug]=item
    return result

def public_map(entries):
    return {slug:'https://apps.microsoft.com/detail/'+item['store_id'] for slug,item in entries.items()}

def release_map(entries,downloads):
    urls=public_map(entries); result={}
    for slug,url in urls.items():
        files=downloads.get(slug,{}).get('files',[])
        if not files:raise ValueError('Unknown published catalog program: '+slug)
        # Keep alternate GitHub files unmodified, one Store CTA per primary download.
        f=next((f for f in files if f.get('recommended')),files[0])
        raw=f.get('url','')
        if not re.fullmatch(r'https://github\.com/Abdealmalk007/[A-Za-z0-9_.-]+/releases/download/[^\s"<>]+',raw):raise ValueError('Invalid existing release URL')
        result[raw]=url
    return result

def apply(html,entries,downloads,en=False):
    html=re.sub(re.escape(LINK_START)+r'.*?'+re.escape(LINK_END),'',html,flags=re.S)
    html=re.sub(re.escape(ASSETS_START)+r'.*?'+re.escape(ASSETS_END),'',html,flags=re.S)
    mapping=release_map(entries,downloads)
    if not mapping:return html
    label='Get it from Microsoft Store' if en else 'تنزيل من Microsoft Store'
    def insert(m):
        url=mapping.get(unescape(m[1]))
        if not url:return m[0]
        button=f'<a class="store-download-cta" href="{escape(url,quote=True)}" target="_blank" rel="noopener noreferrer">{label}</a>'
        return LINK_START+button+LINK_END+m[0]
    result=re.sub(r'<a\b[^>]*\bhref="([^"]+)"[^>]*>.*?</a>',insert,html,flags=re.S)
    if result==html:return html
    # The home catalog renders cards dynamically: this local script re-applies exactly the same mapping.
    return result.replace('</head>',ASSETS+'</head>',1)

def main():
    from build_seo import read_javascript_data
    entries=validate(json.loads((ROOT/'config/microsoft-store-releases.json').read_text()))
    downloads=read_javascript_data('assets/downloads.js','AL_GHAD_DOWNLOADS')
    mapping=release_map(entries,downloads)
    (ROOT/'assets/store-listings-data.js').write_text('window.AL_GHAD_STORE_LINKS = '+json.dumps(mapping,ensure_ascii=False,sort_keys=True)+';\n')
    targets=['index.html','en/index.html','programs/index.html','en/programs/index.html','protech/index.html','en/protech/index.html']
    targets += [p.relative_to(ROOT).as_posix() for base in ('programs','en/programs') for p in (ROOT/base).glob('*/index.html') if p.parent.name!='porcelain']
    for relative in targets:
        p=ROOT/relative;src=p.read_text();result=apply(src,entries,downloads,relative.startswith('en/'))
        if result!=src:p.write_text(result)
    print('STORE_LISTINGS_ACTIVE',len(entries),'pages_checked',len(targets))
if __name__=='__main__':main()
