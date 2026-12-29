import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_news_stream import apply_page, edition, story_identity
from arabic_coverage import has_arabic_headline


class NewsStreamTest(unittest.TestCase):
    def test_preserves_bilingual_inventory_and_is_idempotent(self):
        general = json.loads((ROOT / "assets/news.json").read_text())
        industry = json.loads((ROOT / "assets/industry-news.json").read_text())
        for en, filename in ((False, "news/index.html"), (True, "en/news/index.html")):
            with self.subTest(filename=filename):
                page = (ROOT / filename).read_text()
                rows = edition(general, industry, en)
                count = len(rows)
                if not en:
                    expected = {story_identity(row["url"]) for row in general["articles"]
                                if has_arabic_headline(row)}
                    self.assertTrue(expected <= {story_identity(row["url"]) for _, row in rows})
                    self.assertTrue(all(has_arabic_headline(row) for _, row in rows))
                self.assertEqual(len(re.findall(r'class="news-stream-row\b', page)), count)
                self.assertEqual(page.count("news-stream-row news-stream-lead"), 1)
                self.assertIn('class="global-tech-sources"', page)
                self.assertIn("UTC+3", page)
                self.assertEqual(apply_page(page, general, industry, en), page)
                dates = [t for t in re.findall(r'<time class="news-stream-time" datetime="([^"]+)"', page)]
                self.assertEqual(dates, sorted(dates, reverse=True))

    def test_cleared_publisher_story_with_original_photo_expires(self):
        for en in (False, True):
            result = edition({"generated_at": "2026-12-07T12:00:00Z", "articles": []}, {}, en)
            self.assertEqual(len(result), 1)
            self.assertTrue(result[0][1]["date_only"])
            self.assertIn("nasa.gov", result[0][1]["url"])
            result = edition({"generated_at": "2026-12-20T12:00:00Z", "articles": []}, {}, en)
            self.assertEqual(result, [])

    def test_english_backfill_uses_only_valid_unique_stories(self):
        stories = [{"title": f"Technology report {i}", "url": f"https://example.com/{i}",
                    "published_at": "2026-12-04T12:00:00Z"} for i in range(35)]
        invalid = [dict(stories[0], url="http://example.com/unsafe"),
                   dict(stories[0], title="خبر محلي", url="https://example.com/local")]
        def urls(rows):
            feed = {"topics": {"ai": {"articles": rows}}}
            return [row["url"] for _, row in edition({}, feed, True)]
        result = urls(invalid + stories[:1] * 3 + stories)
        self.assertEqual(len(result), 30)
        self.assertEqual(len(set(result)), 30)
        self.assertTrue(set(result) <= {story["url"] for story in stories})
        self.assertEqual(urls(invalid + stories[:1] * 3), [stories[0]["url"]])

    def test_riyadh_day_boundary_and_duplicates(self):
        stories = [
            {"title": "الخبر الأول", "url": "https://example.com/late", "published_at": "2026-12-04T20:59:59Z"},
            {"title": "الخبر الثاني", "url": "https://example.com/next", "published_at": "2026-12-04T21:00:00Z"},
            {"title": "خبر مكرر", "url": "https://example.com/late", "published_at": "2026-12-03T17:00:00Z"},
            {"title": "مصدر غير صالح", "url": "http://example.com/bad", "published_at": "2026-12-04T22:00:00Z"},
        ]
        rows = edition({"articles": stories}, {}, False)
        self.assertEqual([time.date().isoformat() for time, _ in rows], ["2026-12-05", "2026-12-04"])
        self.assertEqual([row["title"] for _, row in rows], ["الخبر الثاني", "الخبر الأول"])


if __name__ == "__main__":
    unittest.main()
