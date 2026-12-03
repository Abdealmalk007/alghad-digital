#!/usr/bin/env python3
"""Refresh editorial fragments without rewriting the published site shell."""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from shutil import copyfile

import build_en as en
import build_seo as ar
from build_top5 import render_body

ROOT = Path(__file__).resolve().parents[1]
TOPICS = {"ai": "ai-news", "companies": "tech-companies", "cars": "cars"}


class FragmentSpans(HTMLParser):
    def __init__(self, markup, target):
        super().__init__(convert_charrefs=False)
        self.lines = [0]
        self.markup = markup
        for line in markup.splitlines(keepends=True):
            self.lines.append(self.lines[-1] + len(line))
        self.tag, self.selector = target
        self.stack = []
        self.spans = []
        self.feed(markup)
        self.close()

    def byte_index(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag == self.tag:
            attrs = dict(attrs)
            matches = (attrs.get("id") == self.selector[1:] if self.selector.startswith("#")
                       else self.selector in attrs.get("class", "").split())
            self.stack.append(self.byte_index() if matches else None)

    def handle_endtag(self, tag):
        if tag == self.tag and self.stack:
            start = self.stack.pop()
            if start is not None:
                end = self.markup.index(">", self.byte_index()) + 1
                self.spans.append((start, end))


def bounds(markup, start, end):
    starts = sorted(FragmentSpans(markup, start).spans)
    ends = sorted(FragmentSpans(markup, end).spans)
    if len(starts) != 1 or not ends:
        raise ValueError(f"Missing or ambiguous editorial fragment: {start}, {end}")
    lo, hi = starts[0][0], ends[-1][1]
    if lo >= hi:
        raise ValueError(f"Out-of-order editorial fragment: {start}, {end}")
    return lo, hi


def replace_fragment(original, rendered, start, end):
    old_a, old_b = bounds(original, start, end)
    new_a, new_b = bounds(rendered, start, end)
    return original[:old_a] + rendered[new_a:new_b] + original[old_b:]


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
            outputs[live] = replace_fragment(live.read_text(encoding="utf8"),
                                               (tmp / relative).read_text(encoding="utf8"),
                                               first, last)
    for locale, route in (("ar", "top-5"), ("en", "en/top-5")):
        target = ROOT / route / "index.html"
        marker = ("div", "#top5-hub")
        outputs[target] = replace_fragment(target.read_text(encoding="utf8"),
                                          render_body(locale, config, top), marker, marker)
    for path, html in outputs.items():
        path.write_text(html, encoding="utf8", newline="\n")
    print(f"NEWS_PAGE_FRAGMENTS_PASS {len(outputs)}")


if __name__ == "__main__":
    build()
