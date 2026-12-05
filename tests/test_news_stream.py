import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_news_stream import apply_page, edition


class NewsStreamTest(unittest.TestCase):
    def test_preserves_bilingual_inventory_and_is_idempotent(self):
        general = json.loads((ROOT / "assets/news.json").read_text())
        industry = json.loads((ROOT / "assets/industry-news.json").read_text())
        for en, filename in ((False, "news/index.html"), (True, "en/news/index.html")):
            with self.subTest(filename=filename):
                page = (ROOT / filename).read_text()
                rows = edition(general, industry, en)
                count = len(rows) if en else len(general["articles"])
                self.assertEqual(len(re.findall(r'class="news-stream-row\b', page)), count)
                self.assertEqual(page.count("news-stream-row news-stream-lead"), 1)
                self.assertIn('class="global-tech-sources"', page)
                self.assertIn("UTC+3", page)
                self.assertEqual(apply_page(page, general, industry, en), page)
                dates = [t for t in re.findall(r'<time class="news-stream-time" datetime="([^"]+)"', page)]
                self.assertEqual(dates, sorted(dates, reverse=True))

    def test_riyadh_day_boundary_and_duplicates(self):
        stories = [
            {"title": "First source", "url": "https://example.com/late", "published_at": "2026-12-04T20:59:59Z"},
            {"title": "Second source", "url": "https://example.com/next", "published_at": "2026-12-04T21:00:00Z"},
            {"title": "Duplicate story", "url": "https://example.com/late", "published_at": "2026-12-03T17:00:00Z"},
            {"title": "Invalid source", "url": "http://example.com/bad", "published_at": "2026-12-04T22:00:00Z"},
        ]
        rows = edition({"articles": stories}, {}, False)
        self.assertEqual([time.date().isoformat() for time, _ in rows], ["2026-12-05", "2026-12-04"])
        self.assertEqual([row["title"] for _, row in rows], ["Second source", "First source"])


if __name__ == "__main__":
    unittest.main()
