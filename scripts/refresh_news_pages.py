#!/usr/bin/env python3
"""Refresh editorial fragments without rewriting the published site shell."""
from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
import json
from shutil import copyfile

import build_en as en
import build_seo as ar
from build_top5 import render_body
from news_fragments import replace_fragment
from build_news_stream import SOURCES, STREAM, apply_page
from editorial_order import rank_news
from news_fragments import FragmentSpans
from home_hub import refresh_top
from home_front_news import apply_front, edition_payload

ROOT = Path(__file__).resolve().parents[1]
TOPICS = {"ai": "ai-news", "companies": "tech-companies", "cars": "cars"}


def build():
    general = json.loads((ROOT / "assets/news.json").read_text(encoding="utf8"))
    industry = json.loads((ROOT / "assets/industry-news.json").read_text(encoding="utf8"))
    config = json.loads((ROOT / "config/top5_categories.json").read_text(encoding="utf8"))
    top = json.loads((ROOT / "assets/top5-news.json").read_text(encoding="utf8"))
    specs = {
        "news": (("p", "updated"), ("div", "news-grid")),
        "en/news": (("section", "global-tech-sources"), ("div", "en-news-grid")),
        **{slug: (("p", "updated"), ("div", "news-grid")) for slug in TOPICS.values()},
        **{"en/" + slug: (("div", "en-news-grid"),) * 2 for slug in TOPICS.values()},
    }
    top = edition_payload(top, general)
    outputs = {}
    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        (tmp / "assets").mkdir()
        copyfile(ROOT / "assets/news.json", tmp / "assets/news.json")
        old_ar, old_en, old_en_out = ar.ROOT, en.ROOT, en.EN
        try:
            ar.ROOT = en.ROOT = tmp
            en.EN = tmp / "en"
            ar.render_news(general)
            for key in TOPICS:
                ar.render_industry(industry, key)
            en.render_news(industry)
        finally:
            ar.ROOT, en.ROOT, en.EN = old_ar, old_en, old_en_out
        for route, (first, last) in specs.items():
            relative = Path(route) / "index.html"
            live = ROOT / relative
            current = live.read_text(encoding="utf8")
            generated = (tmp / relative).read_text(encoding="utf8")
            if route in {"news", "en/news"} and f'id="{STREAM[1][1:]}"' in current:
                current = replace_fragment(current, generated, SOURCES, SOURCES)
                if route == "news":
                    current = replace_fragment(current, generated, ("p", "updated"), ("p", "updated"))
                outputs[live] = apply_page(current, general, industry, route.startswith("en/"))
            else:
                outputs[live] = replace_fragment(current, generated, first, last)
    for locale, route in (("ar", "top-5"), ("en", "en/top-5")):
        target = ROOT / route / "index.html"
        marker = ("div", "#top5-hub")
        outputs[target] = replace_fragment(target.read_text(encoding="utf8"),
                                          render_body(locale, config, top), marker, marker)
    # Update only the English homepage news grid. Do not touch catalog, hero or search.
    home = ROOT / "en/index.html"
    markup = home.read_text(encoding="utf8")
    section = FragmentSpans(markup, ("section", "#news")).spans
    if len(section) != 1:
        raise ValueError("Expected exactly one English homepage news section")
    a, b = section[0]
    body = markup[a:b]
    grids = FragmentSpans(body, ("div", "en-news-grid")).spans
    if len(grids) != 1:
        raise ValueError("Expected exactly one English homepage news grid")
    n, m = grids[0]
    ranked = rank_news(general["articles"], general.get("generated_at"), top.get("topics"))
    cards = en.news_cards(ranked, limit=10)
    if not cards.startswith('<div class="en-news-grid">'):
        cards = '<div class="en-news-grid">' + cards + "</div>"
    outputs[home] = markup[:a] + body[:n] + cards + body[m:] + markup[b:]
    outputs[home] = apply_front(refresh_top(outputs[home], True, top), True, top)
    ar_home=ROOT/"index.html"
    outputs[ar_home]=apply_front(refresh_top(ar_home.read_text(encoding="utf8"), False, top), False, top)
    from language_links import normalize_language_links
    for path, html in outputs.items():
        path.write_text(normalize_language_links(html), encoding="utf8", newline="\n")
    print(f"NEWS_PAGE_FRAGMENTS_PASS {len(outputs)}")


if __name__ == "__main__":
    build()
