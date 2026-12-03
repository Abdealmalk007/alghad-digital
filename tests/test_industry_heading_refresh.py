"""News refresh should preserve semantic article heading levels on industry pages."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import sys
import re

R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
import build_en

industry=json.loads((R/'assets/industry-news.json').read_text(encoding='utf8'))
with TemporaryDirectory() as tmp:
    temp=Path(tmp)
    (temp/'assets').mkdir()
    (temp/'assets/news.json').write_bytes((R/'assets/news.json').read_bytes())
    rendered={}
    with patch.object(build_en,'ROOT',temp),patch.object(build_en,'page',lambda route,title,desc,body,schema:rendered.setdefault(route,body)):
        build_en.render_news(industry)
    for route in ('/ai-news/','/tech-companies/','/cars/'):
        body=rendered[route]
        assert re.search(r'class="en-news-card">.*?<h2>',body,re.S),route+' industry cards must use h2'
        assert '<h3>' not in body,route
    assert re.search(r'class="en-news-card">.*?<h3>',rendered['/news/'],re.S),'Grouped general news retains subordinate h3'
print('NEWS_HEADING_REFRESH_PASS industry h2; grouped news h3')
