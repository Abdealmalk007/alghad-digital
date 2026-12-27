from pathlib import Path
import json,sys,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from home_front_news import select_stories, apply_front, START, END, render
root=Path(__file__).resolve().parents[1]
p=json.loads((root/'assets/top5-news.json').read_text())
rows=select_stories(p)
assert len(rows)==4,rows
assert len({x[1]['url'] for x in rows})==4
assert len({x[0] for x in rows})>=3
empty={'generated_at':p['generated_at'],'topics':{'ai':[{'url':'javascript:alert(1)','title_ar':'<bad>','title_en':'bad','published_at':p['generated_at'],'ranking_score':100}, {'url':'https://example.com/old','title_ar':'قديم','title_en':'Old','published_at':'2020-01-01T00:00:00Z'}]}}
assert select_stories(empty)==[]
for en in (False,True):
 html=(root/('en/index.html' if en else 'index.html')).read_text()
 result=apply_front(html,en,p)
 assert result.count(START)==result.count(END)==1
 assert apply_front(result,en,p)==result
 assert 'href="/en/news/"' in render(p,True) and 'href="/news/"' in render(p,False)
 assert re.sub(re.escape(START)+r'.*?'+re.escape(END),'',result,flags=re.S).replace('<link rel="stylesheet" href="/assets/home-front-news.css?v=1">','') == re.sub(re.escape(START)+r'.*?'+re.escape(END),'',html,flags=re.S).replace('<link rel="stylesheet" href="/assets/home-front-news.css?v=1">','')
 assert result.index(START)<result.index('<section class="en-hero"' if en else '<section class="hero"')
print('HOME_FRONT_NEWS_PASS')

# Compact hero is scoped only to the updated homepage; its program links remain in the document.
css=(root/'assets/home-front-news.css').read_text()
assert '#home-front-news ~ #home .hero-copy' in css
assert '#home-front-news ~ .en-hero .en-hero-copy' in css
assert '#home-front-news ~ #approved-categories' in css
for route in ('index.html','en/index.html'):
    from news_fragments import FragmentSpans
    html=(root/route).read_text()
    a,b=FragmentSpans(html,('section','en-hero' if route.startswith('en/') else 'hero')).spans[0]
    hero_links=set(re.findall('href="([^"]+)"',html[a:b]))
    rest_links=set(re.findall('href="([^"]+)"',html[:a]+html[b:]))
    if route.startswith('en/'):
        assert '/en/#contact' in rest_links or '#contact' in rest_links
        hero_links.discard('#contact')
    assert hero_links<=rest_links,(route,hero_links-rest_links)
print('HOME_COMPACT_NAV_PRESERVATION_PASS')
