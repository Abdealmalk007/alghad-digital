"""Static first paint for software previews: same existing catalog sources and links."""
import re,json
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from news_fragments import FragmentSpans
ROOT=Path(__file__).resolve().parents[1]
PICKS=('VLC media player','7-Zip','LibreOffice','GIMP')
CSS='<link rel="stylesheet" href="/assets/site-review.css?v=2">'
def esc(v):return escape(str(v),quote=True)
def release_art(product,en=False):
    image=product.get('preview','')
    if not re.fullmatch(r'assets/previews/[a-z0-9_-]+\.(svg|png|webp)',image) or not (ROOT/image).is_file():
        raise ValueError('Missing existing product illustration: '+image)
    alt=('Illustration of ' if en else 'رسم توضيحي لبرنامج ')+product['title']
    return f'<img class="release-preview-art" src="/{esc(image)}" alt="{esc(alt)}" width="960" height="540" loading="lazy" decoding="async">'
def pick_tools(payload):
    items=payload['items'];byname={x['name']:x for x in items}
    selected=[byname[n] for n in PICKS]
    hosts={'www.videolan.org','www.7-zip.org','www.libreoffice.org','www.gimp.org','videolan.org','7-zip.org','libreoffice.org','gimp.org'}
    for x in selected:
        u=urlsplit(x['url'])
        assert u.scheme=='https' and u.hostname in hosts and not u.username and not u.password and not u.port
        assert re.fullmatch(r'assets/tools/[a-z0-9-]+\.svg',x['image']) and (ROOT/x['image']).is_file()
    return selected
def render_tools(payload,en=False):
    selected=pick_tools(payload);cards=[]
    for i,x in enumerate(selected,1):
        name=esc(x['name']);url=esc(x['url']);img=esc('/'+x['image']+'?v=vendor-1')
        if en:
            cards.append(f'<article><img class="windows-tool-static-art" src="{img}" width="160" height="90" alt="{name} official icon" loading="lazy"><strong>{name}</strong><a href="{url}" rel="noopener noreferrer" target="_blank">Official source</a></article>')
        else:
            cards.append(f'<article class="windows-tool-card"><a class="windows-tool-picture" href="{url}" target="_blank" rel="noopener noreferrer"><img src="{img}" alt="أيقونة برنامج {name} الأصلية" width="960" height="540" loading="lazy" decoding="async"></a><div class="windows-tool-body"><div class="windows-tool-eyebrow"><span class="windows-tool-num">{i:02d}</span><span class="windows-tool-category">{esc(x["category"])}</span></div><h3 class="windows-tool-title">{name}</h3><p class="windows-tool-description">{esc(x["description"])}</p><ul class="windows-tool-features">'+''.join('<li>'+esc(f)+'</li>' for f in x['features'][:3])+f'</ul><div class="windows-tool-footer"><span class="windows-license">{esc(x["license"])}</span><a class="windows-tool-button" href="{url}" target="_blank" rel="noopener noreferrer">الموقع والتحميل الرسمي ↗</a></div></div></article>')
    return ''.join(cards)
def apply_home_cards(s,en,products,downloads,tools):
    products={p['id']:p for p in products}
    lookup={f['url']:slug for slug,e in downloads.items() for f in e.get('files',[])}
    marker='en-release-card' if en else 'pre-release-card'
    def add(m):
        card=m[0]
        if 'class="release-preview-art"' in card:return card
        id=re.search(r'data-prerender-release="([^"]+)"',card)
        slug=id[1] if id else next((lookup[u] for u in re.findall(r'href="([^"]+)"',card) if u in lookup),None)
        if slug not in products:raise ValueError('No matching program in release card')
        end=card.index('>')+1
        return card[:end]+release_art(products[slug],en)+card[end:]
    s=re.sub(r'<article class="'+marker+r'"[^>]*>.*?</article>',add,s,flags=re.S)
    if en:
        spans=FragmentSpans(s,('div','approved-tool-list')).spans
        if spans:
            a,b=spans[0];s=s[:a]+'<div class="approved-tool-list">'+render_tools(tools,True)+'</div>'+s[b:]
    else:
        a,b=FragmentSpans(s,('div','#windows-tools-grid')).spans[0]
        start=s.index('>',a)+1
        # Include fallback directory link even with scripts disabled; actual cards appear right away.
        end=b-len('</div>')
        markup=render_tools(tools)+'<a class="pre-tools-fallback" href="/free-windows-tools/">المزيد من أدوات ويندوز المجانية وروابطها الرسمية ↗</a>'
        s=s[:start]+markup+s[end:]
        s=re.sub(r'(<strong id="windows-tools-count">).*?(</strong>)',lambda m:m[1]+f'{len(PICKS)} من {len(tools["items"])} أدوات'+m[2],s,count=1)
    s=re.sub(r'<link rel="stylesheet" href="/assets/site-review.css\?v=\d+">','',s)
    return s.replace('</head>',CSS+'</head>',1)
def main():
    from build_seo import read_javascript_data
    products=read_javascript_data('assets/products.js','AL_GHAD_PRODUCTS')
    downloads=read_javascript_data('assets/downloads.js','AL_GHAD_DOWNLOADS')
    tools=json.loads((ROOT/'assets/tools.json').read_text())
    for path,en in (('index.html',False),('en/index.html',True)):
        p=ROOT/path;s=apply_home_cards(p.read_text(),en,products,downloads,tools)
        assert apply_home_cards(s,en,products,downloads,tools)==s
        p.write_text(s)
if __name__=='__main__':main()
