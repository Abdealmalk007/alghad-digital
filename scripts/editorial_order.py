"""Consistent editorial priority, preserving original product and publisher URLs."""
from datetime import datetime, timezone
from html import escape
from math import isfinite
from pathlib import Path
from functools import lru_cache
from urllib.parse import urlsplit
import json
import re

ROOT = Path(__file__).resolve().parents[1]

PRODUCT_PRIORITY = ('masareef','hr','download','reports','astool','smart-excel','marble',
                    'protech-music','care','google-maps-reviews-tracker','stone','quotes','kitchen')

# Editorial selection for the homepage only; directory ranking is unchanged.
HOME_FEATURED_IDS = ("masareef", "hr", "download", "reports", "astool", "smart-excel")


def rank_home_products(products, downloads):
    ranked = rank_products(products, downloads)
    by_id = {item["id"]: item for item in ranked}
    return [by_id[key] for key in HOME_FEATURED_IDS if key in by_id] + [
        item for item in ranked if item["id"] not in HOME_FEATURED_IDS
    ]


def rank_products(products, downloads):
    positions = {slug: i for i, slug in enumerate(PRODUCT_PRIORITY)}
    def key(row):
        slug = row['id']
        entry = downloads.get(slug, {})
        release = str(row.get('release') or entry.get('release') or '')
        files = entry.get('files') or ()
        available = release.startswith('https://github.com/') or bool(files)
        status = str(row.get('displayStatus') or '')
        terms = (status + ' ' + str(row.get('releaseLabel') or '')).casefold()
        preview = entry.get('channel') == 'preview' or any(s in terms for s in ('beta','preview','تجريب'))
        stage = 3 if not available else 0 if not preview else 1 if status == 'مكتمل' else 2
        return stage, positions.get(slug, 999), slug
    return sorted(products, key=key)

def timestamp(value):
    try:
        d = datetime.fromisoformat(str(value).replace('Z','+00:00'))
        return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).timestamp()
    except (ValueError, TypeError, OverflowError):
        return 0

def rank_news(articles, generated_at='', topics=None):
    rows = list(articles)
    now = timestamp(generated_at) or max((timestamp(x.get('published_at')) for x in rows), default=0)
    editorial = {}
    for stories in (topics or {}).values():
        for item in stories:
            try: n = float(item.get('ranking_score') or 0)
            except (TypeError, ValueError): continue
            if isfinite(n):
                href = item.get('url','')
                editorial[href] = max(editorial.get(href, 0), n)
    def key(a):
        date = timestamp(a.get('published_at'))
        age_hours = max(0, (now-date)/3600)
        score = min(10, editorial.get(a.get('url'),0)/10) + max(0,8-age_hours/6)
        if a.get('category') in {'الأمن السيبراني','Cybersecurity'}: score += 2
        return age_hours >= 48, -score, -date, str(a.get('url') or '')
    return sorted(rows, key=key)

@lru_cache(maxsize=1)
def approved_news_photos():
    """Manually cleared publisher images; feeds and OG images are never permissions."""
    return json.loads((ROOT / "config/news-original-photos.json").read_text(encoding="utf8"))


def news_art(item, *, en=False):
    photo = approved_news_photos().get(item.get("url"))
    if not isinstance(photo, dict):
        return ""
    src = photo.get("src", "")
    if not isinstance(src, str) or not re.fullmatch(r"/assets/news-photos/[a-z0-9-]+\.(webp|jpe?g|png|avif)", src):
        return ""
    if not (ROOT / src.lstrip("/")).is_file():
        return ""
    credit, permission = photo.get("credit"), photo.get("permission_url")
    if not isinstance(credit, str) or not credit.strip() or not isinstance(permission, str):
        return ""
    try:
        url = urlsplit(permission)
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            return ""
    except ValueError:
        return ""
    width, height = photo.get("width"), photo.get("height")
    if not all(type(x) is int and 0 < x <= 10000 for x in (width, height)):
        return ""
    label = "Photo" if en else "الصورة"
    alt = str(photo.get("alt_en" if en else "alt_ar") or "")
    return (f'<figure class="news-original-photo"><img class="editorial-art" src="{escape(src)}" '
            f'width="{width}" height="{height}" loading="lazy" decoding="async" alt="{escape(alt)}">'
            f'<figcaption>{label}: <a href="{escape(permission)}" target="_blank" rel="noopener noreferrer">'
            f'{escape(credit)}</a></figcaption></figure>')
