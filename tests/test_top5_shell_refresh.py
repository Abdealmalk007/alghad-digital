"""A daily TOP 5 data refresh must not regenerate the surrounding site shell."""
import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_top5
from refresh_news_pages import bounds, replace_fragment

cfg = json.loads((ROOT / "config/top5_categories.json").read_text(encoding="utf8"))
data = json.loads((ROOT / "assets/top5-news.json").read_text(encoding="utf8"))
tag = ("div", "#top5-hub")
fixture = (ROOT / "top-5/index.html").read_text(encoding="utf8")
fixture = fixture.replace("</head>", '<meta name="shell-proof" content="keep"><link rel="stylesheet" href="/assets/v8-quality.css?v=8.4.0"></head>')
fixture = fixture.replace("</body>", '<!-- PUBLISHER_SHELL_SENTINEL --></body>')
old_start, old_end = bounds(fixture, tag, tag)
fixture = fixture[:old_start] + '<div id="top5-hub"><p>OUTDATED_TEST_STORY</p></div>' + fixture[old_end:]
expected = replace_fragment(fixture, build_top5.render_body("ar", cfg, data), tag, tag)
with TemporaryDirectory() as tmp:
    isolated = Path(tmp)
    shutil.copytree(ROOT / "scripts", isolated / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ROOT / "assets", isolated / "assets", ignore=shutil.ignore_patterns("*.woff2", "items"))
    path = isolated / "top-5/index.html"
    path.parent.mkdir()
    path.write_text(fixture, encoding="utf8")
    with patch.object(build_top5, "ROOT", isolated):
        build_top5.render_ar(cfg, data)
        assert path.read_text(encoding="utf8") == expected, "daily TOP 5 refresh replaced the site shell"
        build_top5.render_ar(cfg, data)
        assert path.read_text(encoding="utf8") == expected, "daily TOP 5 refresh is not idempotent"
    path.unlink()
    with patch.object(build_top5, "ROOT", isolated):
        build_top5.render_ar(cfg, data)
    fresh = path.read_text(encoding="utf8")
    assert '/assets/v7-theme.js' in fresh and '/assets/v7.js?v=7.0.0' in fresh, "fresh TOP 5 renderer lacks theme runtime"
    assert fresh.count('V8_NAV_BEGIN') == 1 and fresh.count('SOCIAL_LINKS_BEGIN') == 1, "fresh TOP 5 renderer lacks the shared shell"
print("TOP5_SHELL_REFRESH_PASS preserves wrapper and replaces editorial body")
