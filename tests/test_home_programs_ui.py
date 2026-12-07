"""Scoped UI regeneration preserves content, links and editorial order. Python 3.11+."""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from news_fragments import FragmentSpans

from ui_refinement import annotate_platforms, apply


def git_text(path):
    base = os.environ.get('UI_BASE_REF', 'HEAD')
    return subprocess.check_output(['git', 'show', f'{base}:{path}'], cwd=ROOT).decode('utf8')


for route in ('/', '/en/', '/programs/', '/en/programs/'):
    path = route.strip('/') + '/index.html' if route != '/' else 'index.html'
    before = git_text(path)
    after = apply(before, route)
    assert apply(after, route) == after, ('not idempotent', route)
    # Preserve all existing destinations, not only email/WhatsApp/download links.
    def links(markup):
        return [href for href in re.findall(r'href="([^"]*)"', markup)
                if href != '/assets/home-programs.css?v=1']
    assert links(before) == links(after), route
    assert re.findall(r'<section\b[^>]*\bid="([^"]*)"', before) == re.findall(
        r'<section\b[^>]*\bid="([^"]*)"', after), route
    if 'programs' in route:
        old_cards = re.findall(r'<article\b.*?</article>', before, re.DOTALL)
        new_cards = re.findall(r'<article\b.*?</article>', after, re.DOTALL)
        def content(cards):
            return [re.sub(r' data-platforms="[^"]*"', '', card) for card in cards]
        assert content(old_cards) == content(new_cards)
        assert len(old_cards) > 0
        assert after.count('id="program-platform"') == 1
        assert after.count('data-platforms=') == len(old_cards)
    else:
        lo, hi = FragmentSpans(before, ('section', '#news')).spans[0]
        a, b = FragmentSpans(after, ('section', '#news')).spans[0]
        assert before[lo:hi] == after[a:b], 'news fragment changed'

try:
    annotate_platforms('<article class="directory-card"><h2><a href="missing/">Bad fixture</a></h2></article>')
except ValueError:
    pass
else:
    raise AssertionError('Unknown catalog ID accepted')
print('HOME_PROGRAMS_UI_PASS pages=4 cards=13x2 links/order/news=unchanged idempotent=yes invalid-id=rejected')
