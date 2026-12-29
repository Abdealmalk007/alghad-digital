"""Independent home sections: editorial rendering never reads the software catalog."""
from pathlib import Path
from html import escape
from build_news_stream import safe_url
import json,re
from editorial_order import timestamp, news_art
from home_front_news import apply_front, identity, select_stories, edition_payload
from arabic_coverage import has_arabic_headline

ROOT=Path(__file__).resolve().parents[1]
TOP_START='<!-- HOME_HUB_TOP5_START -->'
TOP_END='<!-- HOME_HUB_TOP5_END -->'
TOP_KEYS={'computers':('الحاسب','Computers'),'android':('أندرويد','Android'),
 'windows':('ويندوز','Windows'),'apple':('آبل','Apple'),'tech':('التقنية','Technology'),
 'emerging':('تقنيات ناشئة','Emerging tech'),'cars':('السيارات','Cars'),'software':('البرامج','Software'),
 'ai':('الذكاء الاصطناعي','AI'),'security':('الأمان','Security'),'smartphones':('الهواتف','Phones')}
WINDOWS=('7zip','libreoffice','vlc','sumatrapdf','obs','handbrake','gimp','audacity','sharex','localsend')
PICKS=('verify-download-sha256','free-and-open-source','ai-agent-api-mcp-explained','rag-embeddings-vector-search','cloud-dns-cache-https-explained','ai-hallucination-explained')

def esc(s):return escape(str(s or ''),quote=True)
def block(title,href,labels,items,cls,en,tag='div'):
    wrap='en-shell' if en else 'shell'
    return f'<section class="{wrap} home-hub-block" aria-label="{esc(title)}"><div class="home-hub-head"><h2>{esc(title)}</h2><a href="{esc(href)}">{esc(labels)}</a></div><{tag} class="{cls}">{items}</{tag}></section>'

def top_markup(en, payload, *, below_front=False):
    featured = {identity(row) for _, row in select_stories(payload, en)} if below_front else set()
    stories=[]
    for k,group in payload.get('topics',{}).items():
        if k not in TOP_KEYS:continue
        for item in group:
            if not en and not has_arabic_headline(item):continue
            if not safe_url(item.get('url')):continue
            if not 0 <= timestamp(payload.get('generated_at'))-timestamp(item.get('published_at')) <= 7*86400:continue
            u=identity(item)
            if u in featured:continue
            stories.append((k,item,u))
    def rank(row):
        i=row[1]; return (-int(timestamp(i.get('published_at'))//86400),-float(i.get('ranking_score',0)),i.get('rank',99),row[2])
    ordered=sorted(stories,key=rank)
    picks=[]; seen=set(); kinds=set(); sources=set()
    for strict in (True,False):
        for k,i,u in ordered:
            source=i.get('source_name',i.get('source',''))
            if u in seen or strict and (k in kinds or source in sources):continue
            picks.append((k,i,source));seen.add(u);kinds.add(k);sources.add(source)
            if len(picks)==5:break
        if len(picks)==5:break
    parts=[]
    for n,(k,i,source) in enumerate(picks,1):
        title=i.get('title_en' if en else 'title_ar') or i.get('original_title')
        date=str(i.get('published_at',''))[:10]
        parts.append(f'<li>{news_art(i,en=en)}<div class="home-hub-top-copy"><span class="home-hub-num" aria-hidden="true">{n}</span><div><small>{TOP_KEYS[k][int(en)]} · {esc(source)} · <time datetime="{esc(date)}">{esc(date)}</time></small><h3><a href="{esc(i["url"])}" target="_blank" rel="noopener noreferrer"><bdi>{esc(title)}</bdi></a></h3></div></div></li>')
    return block('TOP 5','/en/top-5/' if en else '/top-5/','More by topic' if en else 'المزيد حسب النوع',''.join(parts),'home-hub-top',en,'ol')

def refresh_top(text,en,payload):
    p=re.compile(re.escape(TOP_START)+'.*?'+re.escape(TOP_END),re.S)
    if not p.search(text):return text
    return p.sub(lambda _:TOP_START+top_markup(en,payload,below_front=True)+TOP_END,text,count=1)

def add_blocks(text,en):
    base='/en/' if en else '/'
    for marker in ('TOOLS','ARTICLES','TOP5'):
        text=re.sub('<!-- HOME_HUB_'+marker+'_START -->.*?<!-- HOME_HUB_'+marker+'_END -->','',text,flags=re.S)
    data=json.loads((ROOT/'assets/software-hub/catalog.json').read_text(encoding='utf8'))['items']
    picked={p['id']:p for p in data if 'windows' in p.get('sections',[])}
    tools=[]
    for key in WINDOWS:
        if key not in picked or not (ROOT/(base.strip('/')+'/' if en else '')/'software/windows/apps'/key/'index.html').is_file():continue
        p=picked[key]
        src=p.get('icon','')
        desc=p.get('description_en' if en else 'description_ar','')
        image=f'<img src="{esc(src)}" width="42" height="42" loading="lazy" alt="">' if re.fullmatch(r'/assets/[\w/.-]+',src) else ''
        tools.append(f'<article><a href="{base}software/windows/apps/{key}/">{image}<span><strong><bdi>{esc(p["name"])}</bdi></strong><small>{esc(desc)}</small></span></a></article>')
    articles=json.loads((ROOT/'assets/articles.json').read_text(encoding='utf8'))
    order={s:i for i,s in enumerate(PICKS)}
    articles.sort(key=lambda a:(order.get(a['slug'],999),-timestamp(a.get('date'))))
    lang='en' if en else 'ar'
    reads=''.join(f'<article><small>{esc(a[lang]["category"])}</small><h3><a href="{base}articles/{esc(a["slug"])}/">{esc(a[lang]["title"])}</a></h3><p>{esc(a[lang]["description"])}</p></article>' for a in articles[:8])
    more='View all' if en else 'عرض الكل'
    top=edition_payload(json.loads((ROOT/'assets/top5-news.json').read_text(encoding='utf8')),
                        json.loads((ROOT/'assets/news.json').read_text(encoding='utf8')))
    sections=(
        '<!-- HOME_HUB_TOOLS_START -->'+block('10 Windows essentials' if en else 'أهم برامج ويندوز',base+'software/windows/',more,''.join(tools),'home-hub-tools',en)+'<!-- HOME_HUB_TOOLS_END -->'+
        '<!-- HOME_HUB_ARTICLES_START -->'+block('Technology articles' if en else 'المقالات التقنية',base+'articles/',more,reads,'home-hub-articles',en)+'<!-- HOME_HUB_ARTICLES_END -->'+
        TOP_START+top_markup(en,top,below_front=True)+TOP_END)
    anchor='<!-- APPROVED_NEXT_BEGIN -->'
    if text.count(anchor)!=1:raise ValueError('Expected a single home hub anchor')
    from news_fragments import FragmentSpans
    spans=FragmentSpans(text,('section','#news')).spans
    if len(spans)!=1:raise ValueError('Expected a single news section')
    a,b=spans[0]
    return apply_front(text[:b]+sections+text[b:], en, top)
