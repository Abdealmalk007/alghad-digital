"""Deterministic, static share URLs and metadata. Does not modify download or news destinations."""
import argparse
import html
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

R = Path(__file__).resolve().parents[1]
DOMAIN = 'https://alghad.digital'
PROG = re.compile(r'<article\b[^>]*class="directory-card"[^>]*>.*?</article>', re.S)
HUB = re.compile(r'<article class="hub-card"[^>]*\bdata-id="([a-z0-9-]+)"[^>]*>')
LEGACY = re.compile(r'<article\b[^>]*class="[^"]*\b(?:tool-card|en-product-card)\b[^"]*"[^>]*>.*?</article>', re.S)

def esc(s):
    return html.escape(str(s), quote=True)

def windows_route(ident, en):
    return ('/en' if en else '') + f'/software/windows/apps/{ident}/'

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding='utf8') != data:
        path.write_text(data, encoding='utf8', newline='\n')

def existing_products():
    products = {}
    for card in PROG.findall((R / 'programs/index.html').read_text(encoding='utf8')):
        detail = re.search(r'<a\b[^>]*class="program-details"[^>]*\bhref="([a-z0-9-]+)/"', card)
        art = re.search(r'<img\b[^>]*\bsrc="(/assets/[^"]+)"', card)
        title = re.search(r'<h2\b[^>]*>(.*?)</h2>', card, re.S)
        if detail and art and title:
            ident = detail[1]
            if ident == "astool":
                art_path = "/assets/previews/astool-share-icon.svg"
            else:
                art_path = unquote(urlsplit(art[1]).path)
            products[ident] = (html.unescape(re.sub(r'<[^>]+>', '', title[1])).strip(), art_path)
    return products

def social_meta(url, name, description, art, en):
    locale = 'en_US' if en else 'ar_SA'
    image = DOMAIN + art
    image_type = 'image/png' if art.endswith('.png') else 'image/jpeg'
    og = {'og:type':'website','og:site_name':'Alghad Digital','og:locale':locale,'og:url':DOMAIN+url,
          'og:title':name,'og:description':description,'og:image':image,
          'og:image:secure_url':image,'og:image:type':image_type,
          'og:image:width':'1200','og:image:height':'630','og:image:alt':name}
    twitter = {'twitter:card':'summary_large_image','twitter:title':name,
               'twitter:description':description,'twitter:image':image,'twitter:image:alt':name}
    return '\n'.join(f'<meta {kind}="{k}" content="{esc(v)}">' for kind,d in [('property',og),('name',twitter)] for k,v in d.items())

def page(item, en):
    lang = 'en' if en else 'ar'
    pre = '/en' if en else ''
    route = windows_route(item['id'], en)
    name = item['name']
    desc = item['description_'+lang]
    source = item['url']
    u = urlsplit(source)
    assert u.scheme == 'https' and u.hostname and not u.username and not u.password
    art = f'/assets/social/items/windows-{item["id"]}.jpg'
    if not (R / art.lstrip('/')).is_file():
        art = '/assets/social/alghad-digital.png'
    icon = item.get('icon')
    icon_markup = f'<img src="{esc(icon)}" width="64" height="64" alt="">' if icon else ''
    publisher = 'Third-party software. Download from the official publisher.' if en else 'برنامج من ناشر خارجي. التحميل من المصدر الرسمي.'
    official = 'Open official download source' if en else 'المصدر الرسمي / التحميل'
    back = 'All Windows software' if en else 'كل برامج ويندوز'
    return f'''<!doctype html>
<html lang="{lang}" dir="{'ltr' if en else 'rtl'}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(name)} | {'ALGHAD DIGITAL' if en else 'الغد الرقمي'}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{DOMAIN+route}">
<link rel="alternate" hreflang="ar" href="{DOMAIN+windows_route(item['id'],False)}">
<link rel="alternate" hreflang="en" href="{DOMAIN+windows_route(item['id'],True)}">
<link rel="icon" href="/favicon.ico">
{social_meta(route,name,desc,art,en)}
<link rel="stylesheet" href="/assets/fonts/plex.css?v=5.3.1">
<link rel="stylesheet" href="/assets/software-hub/hub.css?v=3">
<link rel="stylesheet" href="/assets/share.css?v=2"><script defer src="/assets/share.js?v=2"></script>
</head><body>
<header class="hub-header"><a class="hub-brand" href="{pre}/"><img src="/assets/brand/dawn-g.svg" alt="" width="42" height="42">{'ALGHAD DIGITAL' if en else 'الغد الرقمي'}</a><nav><a href="{pre}/software/windows/">{back}</a></nav></header>
<main class="hub-shell" id="main"><div class="hub-hero">{icon_markup}<h1 dir="auto">{esc(name)}</h1><p>{esc(desc)}</p></div>
<section class="hub-card"><p>{publisher}</p><p dir="ltr">{esc(u.hostname)}</p><div class="hub-actions"><a class="hub-primary" href="{esc(source)}" rel="noopener noreferrer">{official}</a><a href="{pre}/software/windows/#app-{item['id']}">{back}</a></div></section></main>
</body></html>\n'''

def attach_product_preview(text, ident, title):
    art = DOMAIN + f'/assets/social/items/protech-{ident}.jpg'
    def setmeta(text, key, value, attribute='property'):
        tag = f'<meta {attribute}="{key}" content="{esc(value)}">'
        pattern = rf'<meta\s+{attribute}="{re.escape(key)}"[^>]*>'
        if re.search(pattern, text):
            return re.sub(pattern, lambda _:tag, text, count=1)
        return text.replace('</head>',tag+'\n</head>',1)
    for key,value in [('og:image',art),('og:image:secure_url',art),('og:image:type','image/jpeg'),
                      ('og:image:width','1200'),('og:image:height','630'),('og:image:alt',title)]:
        text=setmeta(text,key,value)
    return setmeta(setmeta(text,'twitter:image',art,'name'),'twitter:image:alt',title,'name')

def decorate_markup(text, en, items, legacy=False):
    ids = {x['id'] for x in items}
    domains = {x['url'].rstrip('/'):x['id'] for x in items if x.get('legacy_windows')}
    def attr(mark, ident):
        mark = re.sub(r'\sdata-item-share-url="[^"]*"', '', mark, count=1)
        return mark[:-1] + f' data-item-share-url="{windows_route(ident,en)}">'
    if not legacy:
        return HUB.sub(lambda m:attr(m[0],m[1]) if m[1] in ids else m[0], text)
    def tag(m):
        original = m[0]
        end = original.index('>')+1
        for href in re.findall(r'\bhref="(https://[^"]+)"', original):
            ident = domains.get(html.unescape(href).rstrip('/'))
            if ident:
                return attr(original[:end],ident)+original[end:]
        return original
    return LEGACY.sub(tag,text)

def artwork(asset, title, key, publisher=None):
    # Optional offline artwork stage; normal site/CI builds use the checked-in JPEGs.
    from PIL import Image, ImageDraw, ImageFont
    target = R / f'assets/social/items/{key}.jpg'
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        return
    im=Image.new('RGB',(1200,630),'#101d35')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,1200,12), fill='#65e8d5')
    d.rounded_rectangle((65,151,397,484),32,fill='#173458',outline='#44657e',width=2)
    d.rounded_rectangle((69,514,393,520),3,fill='#f9c76a')
    fontdir = Path('/usr/share/fonts/truetype/dejavu')
    def font(sz):
        return ImageFont.truetype(str(fontdir/'DejaVuSans-Bold.ttf'),sz)
    d.text((76,66),'ALGHAD DIGITAL  /  SOFTWARE',font=font(30),fill='#65e8d5')
    img=None
    if asset:
        original=(R/asset.lstrip('/')).resolve()
        assert original.is_relative_to(R/'assets') and original.is_file()
        if original.suffix.lower()=='.svg':
            with tempfile.TemporaryDirectory() as tmp:
                out=Path(tmp)/'art.png'
                subprocess.run([shutil.which('inkscape') or 'inkscape',str(original),'--export-width=290',f'--export-filename={out}'],check=True,capture_output=True)
                with Image.open(out) as pic: img=pic.convert('RGBA')
        else:
            with Image.open(original) as pic: img=pic.convert('RGBA')
    if img:
        if max(img.size) < 205:
            scale = 205 / max(img.size)
            img = img.resize(tuple(round(n*scale) for n in img.size), Image.Resampling.LANCZOS)
        img.thumbnail((284,284), Image.Resampling.LANCZOS)
        im.paste(img, (231-img.width//2,317-img.height//2), img)
    else:
        d.text((231,320),title[:2].upper(),font=font(76),fill='#65e8d5',anchor='mm')
    # Product pages carry localized description; the clean card stays readable in social crops.
    source_title=re.sub(r'\s+',' ', title).strip()
    if len(source_title)>54 and '|' in source_title:
        source_title=source_title.split('|',1)[0].strip()
    direction='rtl' if re.search(r'[\u0600-\u06ff]', source_title) else 'ltr'
    place=1100 if direction=='rtl' else 447
    anchor='rm' if direction=='rtl' else 'lm'
    sz=64
    while sz>26 and d.textlength(source_title,font=font(sz),direction=direction)>650:
        sz-=2
    d.text((place,303),source_title,font=font(sz),fill='white',anchor=anchor,direction=direction)
    d.text((449,403),'alghad.digital',font=font(27),fill='#a8c9e3')
    if publisher:
        d.text((449,462),'Official source: '+publisher,font=font(20),fill='#a8c9e3')
    im.save(target,quality=87,optimize=True,progressive=True)

def apply_all(make_art=False):
    items = [x for x in json.loads((R/'assets/software-hub/catalog.json').read_text(encoding='utf8'))['items'] if 'windows' in x['sections']]
    assert all(re.fullmatch(r'[a-z0-9-]+', x['id']) for x in items)
    assert len({x['id'] for x in items}) == len(items)
    products = existing_products()
    for item in items:
        if make_art:
            artwork(item.get('icon'),item['name'],f'windows-{item["id"]}',urlsplit(item["url"]).hostname)
        for en in (False, True):
            save(R/windows_route(item['id'],en).strip('/')/'index.html',page(item,en))
    for ident,(title,asset) in products.items():
        if make_art:
            artwork(asset,title,f'protech-{ident}')
        for prefix in ('','en/'):
            dest=R/f'{prefix}programs/{ident}/index.html'
            if dest.is_file():
                save(dest,attach_product_preview(dest.read_text(encoding='utf8'),ident,title))
    for prefix in ('','en/'):
        for dest in [R/f'{prefix}free-windows-tools/index.html',*sorted((R/f'{prefix}software').glob('*/index.html')),R/f'{prefix}software/index.html']:
            if dest.is_file():
                save(dest,decorate_markup(dest.read_text(encoding='utf8'),bool(prefix),items,'free-windows-tools' in str(dest)))
    print('ITEM_SHARE_BUILD_PASS',len(items)*2,'Windows pages;',len(products),'ProTech programs')

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--artwork',action='store_true')
    apply_all(parser.parse_args().artwork)
