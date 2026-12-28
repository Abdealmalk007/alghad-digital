"""Build chronological Arabic and English headlines without replacing the site shell."""
from datetime import datetime, timezone, timedelta
from itertools import groupby
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
import html
import json
import re

from editorial_order import approved_news_photos, news_art, rank_news
from global_tech_editorial import publisher_highlights
from news_fragments import bounds
from arabic_coverage import has_arabic_headline

ROOT = Path(__file__).resolve().parents[1]
STREAM = ("section", "#latest-news-stream")
SOURCES = ("section", "global-tech-sources")
LOCAL = ZoneInfo("Asia/Riyadh")
MIN_ENGLISH_STORIES = 30
TOPICS = ("ai", "companies", "cars")
LINK = '<link rel="stylesheet" href="/assets/news-stream.css?v=1">'


def esc(value):
    return html.escape(str(value or ""), quote=True)


def parse_time(value):
    try:
        instant = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return instant.astimezone(LOCAL) if instant.tzinfo else instant.replace(tzinfo=timezone.utc).astimezone(LOCAL)
    except (ValueError, OverflowError):
        return None


def safe_url(value):
    if not isinstance(value, str) or re.search(r'[\s<>"\x27]', value):
        return False
    try:
        url = urlsplit(value)
        return url.scheme == "https" and bool(url.hostname) and not (url.username or url.password or url.port)
    except ValueError:
        return False


def edition(general, industry, en):
    articles = general.get("articles", [])
    if en:
        featured = publisher_highlights(articles, each=2)
        articles = rank_news(featured) + rank_news([
            row for key in TOPICS for row in industry.get("topics", {}).get(key, {}).get("articles", [])[:8]
        ])
    # A small, optional selection of original publisher reports with cleared art.
    # It never modifies the fetched news feed or its reported update time.
    latest = parse_time(general.get("generated_at"))
    if latest:
        for url, photo in approved_news_photos().items():
            row = photo.get("editorial_article") if isinstance(photo, dict) else None
            if not isinstance(row, dict):
                continue
            date = parse_time(row.get("published_at"))
            if date and timedelta(0) <= latest - date < timedelta(days=10) and news_art({"url": url}, en=en):
                articles = [*articles, {**row, "url": url, "date_only": True}]
    # Keep every editorial pick. Fill gaps only after filtering and deduplication.
    selected = len(articles)
    if en:
        reserve = [row for key in TOPICS
                   for row in industry.get("topics", {}).get(key, {}).get("articles", [])[8:]]
        articles.extend(rank_news(reserve + general.get("articles", [])))
    items = {}
    for index, row in enumerate(articles):
        if index >= selected and len(items) >= MIN_ENGLISH_STORIES:
            break
        title, url, date = row.get("title"), row.get("url"), parse_time(row.get("published_at"))
        if not isinstance(title, str) or not title.strip() or not safe_url(url) or date is None:
            continue
        if not en and not has_arabic_headline(row):
            continue
        if en and (not re.search(r"[A-Za-z]{3}", title) or len(re.findall(r"[\u0621-\u064a]", title)) > 10):
            continue
        items.setdefault(url, (date, row))
    return sorted(items.values(), key=lambda pair: (-pair[0].timestamp(), pair[1]["url"]))


def report(general, industry, en):
    path = "/en/" if en else "/"
    links = [
        ("top-5/", "TOP 5", "أفضل 5 أخبار"),
        ("ai-news/", "AI news", "الذكاء الاصطناعي"),
        ("tech-companies/", "Tech companies", "الشركات التقنية"),
        ("cars/", "Automotive", "السيارات")
    ]
    title = "Latest technology headlines" if en else "آخر الأخبار التقنية"
    summary = ("Newest first · Riyadh time (UTC+3) · Links open the original publishers." if en
               else "الأحدث أولًا · بتوقيت الرياض (UTC+3) · العناوين تفتح مواقع الناشرين الأصليين.")
    label = "More news sections" if en else "أقسام الأخبار"
    parts = [f'<section class="news-stream" id="{STREAM[1][1:]}" aria-labelledby="global-tech-headlines-title">',
             f'<nav class="news-stream-topics" aria-label="{label}">',
             *(f'<a href="{path}{slug}">{english if en else arabic}</a>' for slug, english, arabic in links),
             '</nav>', f'<h2 class="news-stream-title global-other-news-title" id="global-tech-headlines-title">{title}</h2>',
             f'<p class="news-stream-intro">{summary}</p>']
    if en:
        parts.append('<p class="news-stream-intro">Top stories from global technology publishers and official newsrooms, in publication order.</p>')
    rows = edition(general, industry, en)
    lead = True
    for date, group in groupby(rows, key=lambda pair: pair[0].date()):
        day = date.isoformat()
        parts.extend([f'<section class="news-stream-day" aria-labelledby="news-day-{day}">',
                      f'<h3 class="news-stream-date" id="news-day-{day}"><time datetime="{day}">{day}</time></h3>',
                      '<ol class="news-stream-list">'])
        for date_time, article in group:
            original = article["title"]
            translated = not en and article.get("translation_status") == "machine" and isinstance(article.get("title_ar"), str) and len(article["title_ar"]) >= 4
            language = "ar" if translated else "en" if en or article.get("language") == "en" else "ar"
            editorial_ar = not en and article.get("date_only") and article.get("title_ar")
            if editorial_ar:
                language = "ar"
            headline = article["title_ar"] if translated or editorial_ar else original
            category = ({"ai": "AI", "companies": "Tech companies", "cars": "Automotive"}.get(article.get("topic"), "Technology")
                        if en else article.get("category", "التقنية"))
            source = article.get("source_name") or ("Original publisher" if en else "الناشر الأصلي")
            stamp = date_time.isoformat()
            clock = (f'<span class="news-stream-time" aria-hidden="true"></span>' if article.get("date_only")
                     else f'<time class="news-stream-time" datetime="{stamp}">{date_time:%H:%M}</time>')
            detail = ""
            if translated:
                detail = (f'<p class="news-stream-original original-news-title" lang="en" dir="ltr">{esc(original)}</p>'
                          '<p class="translation-disclaimer">ترجمة آلية · العنوان الأصلي أعلاه</p>')
            elif not en and article.get("translation_status") == "unavailable":
                detail = '<p class="translation-disclaimer">العنوان الأصلي · الترجمة غير متاحة</p>'
            lead_class = " news-stream-lead" if lead else ""
            lead = False
            parts.append(
                f'<li><article class="news-stream-row{lead_class}">{clock}'
                f'<div class="news-stream-copy"><p class="news-stream-meta"><span>{esc(source)}</span><span>{esc(category)}</span></p>'
                f'<h4 class="news-stream-headline"><a href="{esc(article["url"])}" lang="{language}" dir="auto" target="_blank" rel="noopener noreferrer">{esc(headline)}</a></h4>'
                f'{detail}{news_art(article, en=en)}</div></article></li>')
        parts.append('</ol></section>')
    if not rows:
        parts.append('<p>No verified headlines are available yet.</p>' if en else '<p>لا تتوفر عناوين موثقة حاليًا.</p>')
    parts.append('</section>')
    return '\n'.join(parts)


def apply_page(page, general, industry, en):
    new = report(general, industry, en)
    if f'id="{STREAM[1][1:]}"' in page:
        start, end = bounds(page, STREAM, STREAM)
        page = page[:start] + new + page[end:]
    else:
        start, source_end = bounds(page, SOURCES, SOURCES)
        try:
            _, end = bounds(page, SOURCES, ("div", "en-news-grid" if en else "news-grid"))
        except ValueError:
            if not en:
                raise
            end, _ = bounds(page, ("div", "en-news-links"), ("div", "en-news-links"))
        source_start = start
        page = page[:start] + new + "\n" + page[source_start:source_end] + page[end:]
    page = page.replace(LINK + "\n", "").replace(LINK, "")
    return page.replace("</head>", LINK + "</head>", 1)


def apply(root=ROOT):
    general = json.loads((root / "assets/news.json").read_text(encoding="utf8"))
    industry = json.loads((root / "assets/industry-news.json").read_text(encoding="utf8"))
    for en, path in ((False, "news/index.html"), (True, "en/news/index.html")):
        page = root / path
        page.write_text(apply_page(page.read_text(encoding="utf8"), general, industry, en),
                        encoding="utf8", newline="\n")


if __name__ == "__main__":
    apply()
