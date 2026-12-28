"""Bilingual editorial lead, refreshed with the existing TOP 5 snapshot."""
from datetime import datetime, timezone
from html import escape
from math import isfinite
import re
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from editorial_order import timestamp, news_art
from build_news_stream import safe_url
from arabic_coverage import has_arabic_headline

START = '<!-- HOME_FRONT_NEWS_START -->'
END = '<!-- HOME_FRONT_NEWS_END -->'
LINK = '<link rel="stylesheet" href="/assets/home-front-news.css?v=1">'
GROUPS = {
    'ai': ('الذكاء الاصطناعي', 'Artificial intelligence', ('ai',)),
    'security': ('الأمن السيبراني', 'Cybersecurity', ('security',)),
    'tech': ('التقنيات الجديدة', 'New technology', ('emerging', 'tech', 'computers', 'smartphones', 'apple', 'android')),
    'software': ('البرامج والأنظمة', 'Software & systems', ('windows', 'software')),
}
RIYADH = ZoneInfo('Asia/Riyadh')

def esc(value):
    return escape(str(value or ''), quote=True)

def score(item):
    try:
        value = float(item.get('ranking_score') or 0)
        return value if isfinite(value) else 0
    except (ValueError, TypeError):
        return 0

def key(item):
    return (-score(item), -timestamp(item.get('published_at')), item.get('url', ''))

def identity(item):
    parsed = urlsplit(item['url'])
    return parsed.hostname, parsed.path.rstrip('/')

def select_stories(payload, en=False):
    generated = timestamp(payload.get('generated_at'))
    if not generated:
        return []
    groups = payload.get('topics') or {}
    candidates = {}
    for name, (_, _, keys) in GROUPS.items():
        valid = []
        for topic in keys:
            for row in groups.get(topic, []):
                if not en and not has_arabic_headline(row):
                    continue
                date = timestamp(row.get('published_at'))
                if (not date or not 0 <= generated-date <= 48*3600
                        or not safe_url(row.get('url'))
                        or not (row.get('title_ar') or row.get('original_title'))
                        or not (row.get('title_en') or row.get('original_title'))):
                    continue
                valid.append(row)
        candidates[name] = sorted(valid, key=key)
    result, seen, sources = [], set(), set()
    for name, rows in candidates.items():
        for prefer_diverse in (True, False):
            chosen = next((i for i in rows if identity(i) not in seen and
                (not prefer_diverse or i.get('source_name') not in sources)), None)
            if chosen is not None:
                result.append((name,chosen))
                seen.add(identity(chosen)); sources.add(chosen.get('source_name'))
                break
    # Sparse feeds still show useful distinct headlines, never filler.
    if len(result) < 4:
        pool = sorted(((name,item) for name,rows in candidates.items() for item in rows),
                      key=lambda pair:key(pair[1]))
        for name,item in pool:
            if identity(item) in seen:
                continue
            result.append((name,item));seen.add(identity(item))
            if len(result)==4:
                break
    # The strongest story becomes the lead. The existing registry alone can grant art.
    result.sort(key=lambda pair:key(pair[1]))
    return result[:4]

def local_time(value):
    stamp=timestamp(value)
    return datetime.fromtimestamp(stamp, timezone.utc).astimezone(RIYADH) if stamp else None

def render(payload,en=False):
    title='Top technology stories' if en else 'أبرز أخبار التقنية'
    label='ALGHAD DAILY' if en else 'الغد الرقمي | الأخبار'
    read='All technology news' if en else 'جميع الأخبار'
    programs='Explore our programs' if en else 'برامجنا'
    updated='Last update' if en else 'آخر تحديث'
    tz='Riyadh time' if en else 'بتوقيت الرياض'
    prefix='/en/' if en else '/'
    date=local_time(payload.get('generated_at'))
    meta=(f'{updated}: <time datetime="{esc(date.isoformat())}">{date:%Y-%m-%d · %H:%M}</time> · {tz}'
          if date else ('Update time unavailable' if en else 'وقت التحديث غير متاح'))
    wrapper='home-front-news' if en else 'shell home-front-news'
    parts=[f'<section class="{wrapper}" id="home-front-news" aria-labelledby="home-front-news-title">',
           f'<header class="home-front-header"><div><span class="home-front-kicker">{label}</span><h2 id="home-front-news-title">{title}</h2><p class="home-front-updated">{meta}</p></div>',
           f'<div class="home-front-actions"><a class="home-front-all" href="{prefix}news/">{read} <span aria-hidden="true">↗</span></a><a href="{prefix}programs/">{programs}</a></div></header>']
    stories=select_stories(payload,en)
    if not stories:
        parts.append('<p class="home-front-empty">'+('No recent verified headlines available.' if en else 'لا توجد عناوين حديثة متاحة حاليًا.')+'</p>')
    else:
        parts.append('<div class="home-front-grid">')
        for idx,(name,item) in enumerate(stories):
            heading=item.get('title_en' if en else 'title_ar') or item.get('original_title')
            source=item.get('source_name') or item.get('source') or ('Publisher' if en else 'الناشر')
            category=GROUPS[name][int(en)]
            published=local_time(item.get('published_at'))
            lead=' home-front-lead' if idx==0 else ''
            photo=news_art(item,en=en) if idx==0 else ''
            if idx==0 and photo: lead+=' home-front-with-photo'
            rank=('Top story' if en else 'الخبر الأبرز') if idx==0 else f'{idx+1:02d}'
            # Keep translated title clear, and always link to the original publisher.
            parts.append(f'<article class="home-front-card{lead}">{photo}<div class="home-front-card-copy"><div class="home-front-card-top"><span class="home-front-rank">{rank}</span><span class="home-front-category">{category}</span></div>'
                f'<h3><a class="home-front-headline" href="{esc(item["url"])}" target="_blank" rel="noopener noreferrer" dir="auto">{esc(heading)}</a></h3>'
                f'<p class="home-front-source"><bdi>{esc(source)}</bdi> <span aria-hidden="true">·</span> <time datetime="{esc(published.isoformat())}">{published:%Y-%m-%d · %H:%M}</time></p></div></article>')
        parts.append('</div>')
    parts.append('<p class="home-front-note">'+('Selected headlines; links open original publishers. Translations may be automated.' if en else 'مختارات إخبارية بروابط مباشرة إلى الناشرين الأصليين. قد تكون بعض العناوين مترجمة آليًا.')+'</p></section>')
    return ''.join(parts)

def apply_front(text,en,payload):
    fragment=START+render(payload,en)+END
    pattern=re.escape(START)+r'.*?'+re.escape(END)
    count=len(re.findall(pattern,text,re.S))
    if count>1: raise ValueError('Duplicate home front news fragment')
    if count:
        text=re.sub(pattern,lambda _:fragment,text,count=1,flags=re.S)
    else:
        anchor='<section class="en-hero"' if en else '<section class="hero"'
        if text.count(anchor)!=1:
            raise ValueError('Expected a single home hero')
        text=text.replace(anchor,fragment+anchor,1)
    if LINK not in text:
        text=text.replace('</head>',LINK+'</head>',1)
    return text
