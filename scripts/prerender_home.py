#!/usr/bin/env python3
"""HTML pre-rendering of ProTech's homepage products, releases and up to ten recent stories.

Python 3.11+, Node.js 22+. Uses only verified local product and release manifests.
Headlines are sourced from the current, attributed daily RSS JSON snapshot.
Search engines and visitors with JS disabled can read products and download links.
"""
from __future__ import annotations
from pathlib import Path
import sys
from urllib.parse import urlsplit
import html
import json
import re
import subprocess
from editorial_order import rank_home_products, rank_news, news_art
from home_review_cards import release_art
from arabic_coverage import has_arabic_headline

ROOT=Path(__file__).resolve().parents[1]
PAGE=ROOT/"index.html"

def esc(s)->str:
    return html.escape(str(s if s is not None else ""),quote=True)

def safe_release(url:str|None)->bool:
    if not isinstance(url,str):return False
    try:
        parts=urlsplit(url)
    except ValueError:return False
    return (parts.scheme=="https" and parts.hostname=="github.com"
            and parts.username is None and parts.password is None and
            re.fullmatch(r"/Abdealmalk007/[A-Za-z0-9_.-]+/releases/(?:tag|download)/[^?#\s]+",parts.path) is not None)

def anchor(url,label,css="",external=False):
    attrs=(' target="_blank" rel="noopener noreferrer"' if external else "")
    return f'<a href="{esc(url)}" class="{esc(css)}"{attrs}>{esc(label)}</a>'

def recommended(pid, downloads):
    entry=downloads.get(pid,{})
    for file in entry.get("files",[]):
        if file.get("recommended") and safe_release(file.get("url")) and file.get("bytes",0)>50000:
            return entry,file
    return entry,None

def product_fragments():
    node_script=r'''
    const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
    const root=process.argv[1],sandbox={window:{}};
    for(const file of ["assets/products.js","assets/downloads.js"]){
      vm.runInNewContext(fs.readFileSync(path.join(root,file),"utf8"),sandbox,{timeout:1800});
    }
    process.stdout.write(JSON.stringify({products:sandbox.window.AL_GHAD_PRODUCTS,
      downloads:sandbox.window.AL_GHAD_DOWNLOADS}));
    '''
    res=subprocess.run(["node","-e",node_script,str(ROOT)],capture_output=True,
                       text=True,encoding="utf-8",timeout=25,check=True)
    manifest=json.loads(res.stdout)
    products=manifest["products"]
    downloads=manifest["downloads"]
    products=rank_home_products(products, downloads)
    release_facts=json.loads((ROOT/"assets"/"release-facts.json").read_text(encoding="utf-8"))
    assert release_facts["version"]==1 and {"stone","marble","hr","reports","download","quotes","care","protech-music","astool"} <= set(release_facts["releases"]) <= set(downloads)
    # The browser only receives already-approved public release information.
    (ROOT/"assets"/"release-facts-data.js").write_text(
        "window.AL_GHAD_RELEASE_FACTS = "+json.dumps(release_facts,ensure_ascii=True,separators=(",",":"))+";\n",
        encoding="utf-8")
    assert len(products)>=10
    byid={p["id"]:p for p in products}
    assert len(byid)==len(products)
    ids=[p["id"] for p in products]
    assert len(ids)==len(products)

    catalog=[]
    for i,id in enumerate(ids):
        p=byid[id]
        entry,featured=recommended(id, downloads)
        status=("متاح للتنزيل" if p.get("status")=="published" else "Beta · نسخة عامة للتجربة" if featured else
                "مستودع منشور · التنزيل غير متاح" if p["status"]=="public" else "قريبًا")
        label=("راجع إصدار التطبيق في صفحة التفاصيل" if p.get("status")=="published" else f"الإصدار {entry['version']} · تجريبي" if featured else
               "المستودع منشور على GitHub" if p["status"]=="public" else "قيد التطوير")
        links=(anchor(featured["url"],"↓ تنزيل مباشر" if id not in ("stone","quotes","care") else "↓ تنزيل مباشر (Beta · غير موقّع)","pre-product-download",True)
               if featured else '' if p.get('status')=='published' else '<span class="pre-product-unavailable">التنزيل قريبًا</span>')
        links=anchor(f"programs/{id}/", "تفاصيل", "program-details")+links
        card=f'''<article class="pre-product-card" data-prerender-product="{esc(id)}">
          <div class="pre-product-cover">
            <img src="{esc(p["preview"])}" alt="{esc(p["previewAlt"])} — صورة توضيحية للبرنامج" width="960" height="540" decoding="async" loading="{'eager' if i<2 else 'lazy'}">
          </div>
          <div class="pre-product-content">
            <span class="pre-product-badge">{esc(status)}</span>
            <h3>{anchor(f"programs/{id}/",p["title"],"pre-product-title")}</h3>
            <p class="pre-product-description">{esc(p["description"])}</p>
            <small>{esc(label)}</small>
            <div class="pre-product-actions">{links}</div>
          </div>
        </article>'''
        catalog.append(card)
    assert len(catalog)==len(products)

    release_cards=[]
    for id in ["reports","hr","download","stone","marble","quotes","care","protech-music","astool"]:
        p=byid[id]
        entry,file=recommended(id, downloads)
        assert entry.get("channel")=="preview" and file
        checksum=(anchor(entry["checksum"],"ملف SHA-256","pre-release-checksum",True)
                  if safe_release(entry.get("checksum")) else "")
        label=esc(file["platform"])
        size=round(file["bytes"]/1048576,1)
        verified=release_facts["releases"][id]
        assert verified["repository"]==entry["repository"] and verified["version"]==entry["version"]
        selected=next((x for x in verified["assets"] if x["url"]==file["url"] and x["bytes"]==file["bytes"]),None)
        assert selected and re.fullmatch(r"[a-f0-9]{64}",selected["sha256"])
        published=esc(verified["published_at"][:10])
        digest=esc(selected["sha256"])
        release_cards.append(
          '<article class="pre-release-card" data-prerender-release="'+esc(id)+'">'+
          release_art(p)+ '<span class="pre-release-status">Beta / Preview</span>'
          '<h3>'+esc(p["title"])+'</h3>'
          f'<p>الإصدار {esc(entry["version"])} · {label} · {size} MB</p>'
          '<div class="pre-release-actions">'+anchor(file["url"],"تحميل مباشر","pre-release-download",True)
          +''
          +f'<div class="pre-release-verified"><span>تاريخ النشر: {published}</span>'
          +f'<code dir="ltr" aria-label="SHA-256 من GitHub">SHA-256: {digest}</code></div>'
          +'</div></article>')
    assert len(release_cards)==9

    return (("PRODUCTS","\n".join(catalog)), ("DOWNLOADS","\n".join(release_cards)))

news=json.loads((ROOT/"assets"/"news.json").read_text(encoding="utf-8"))
trusted=["theverge.com","techcrunch.com","arstechnica.com","wired.com","engadget.com","aitnews.com","tech-wd.com","arabhardware.net","techvoicearabia.com",
         "technologyarabia.com","3arrafni.com","th3professional.com",
         "aljazeera.net","bbc.com","bbc.co.uk","unlimit-tech.com"]
def safe_news(url):
    try:
        u=urlsplit(url)
        return u.scheme=="https" and bool(u.hostname) and any(u.hostname==base or u.hostname.endswith("."+base) for base in trusted)
    except (ValueError,TypeError):return False

top=json.loads((ROOT/"assets"/"top5-news.json").read_text(encoding="utf8"))
items=[p for p in rank_news(news["articles"],news.get("generated_at"),top.get("topics")) if has_arabic_headline(p) and isinstance(p.get("title"),str)
       and safe_news(p.get("url")) and re.fullmatch(r"\d{4}-\d{2}-\d{2}.*",p.get("published_at",""))][:10]
assert len(items)>=5
brief=[]
for item in items:
    translated=(item.get("translation_status")=="machine" and
                isinstance(item.get("title_ar"),str) and len(item["title_ar"])>=4)
    name=item["title_ar"] if translated else item["title"]
    original=(f'<small lang="en" dir="ltr" class="pre-news-original">{esc(item["title"])}</small>'
              if translated else "")
    brief.append('<article class="pre-news-row">'+news_art(item)+'<span class="pre-news-date">'
        +esc(item.get("source_name","المصدر الأصلي"))+" · "+esc(item["published_at"][:10])
        +'</span><h3>'+anchor(item["url"],name,"pre-news-link",True)
        +'</h3>'+original+'</article>')

body=PAGE.read_text(encoding="utf-8")
fragments = (("NEWS", "\n".join(brief)),)
if "--news-only" not in sys.argv:
    fragments = product_fragments() + fragments
for label,markup in fragments:
    pat=re.compile(r"<!-- PRE_RENDER_"+label+r"_START -->[\s\S]*?<!-- PRE_RENDER_"+label+r"_END -->")
    assert len(pat.findall(body))==1,f"Missing or duplicated prerender marker {label}"
    body=pat.sub(lambda _:f"<!-- PRE_RENDER_{label}_START -->\n{markup}\n<!-- PRE_RENDER_{label}_END -->",body,count=1)
PAGE.write_text(body,encoding="utf-8",newline="\n")
print("PRERENDERED_CATALOG_MODE="+("skipped" if "--news-only" in sys.argv else "full"))
print("PRERENDERED_NEWS_HEADLINES="+str(len(brief)))
