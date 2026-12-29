"""Offline tests using the actual feed collector, translator and publication guard."""
import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import morning
import update_news
from build_news_stream import edition, report
from translate_news import decorate_item
from home_front_news import select_stories


class MorningTests(unittest.TestCase):
    def test_schedule(self):
        old = "2026-12-28T21:27:33Z"
        today = "2026-12-29T04:31:00Z"
        for hour, minute, stamp, expected in [
            (7, 29, old, "skip"), (7, 30, old, "refresh"),
            (8, 0, old, "refresh"), (8, 0, today, "skip"),
            (8, 17, old, "refresh"), (8, 17, today, "skip"),
            (10, 47, old, "refresh"), (10, 47, today, "skip"),
            (14, 13, old, "refresh"), (14, 13, today, "skip")
        ]:
            with patch.object(morning, "verify"):
                now = datetime(2026, 12, 29, hour, minute, tzinfo=morning.LOCAL)
                self.assertEqual(morning.plan("schedule", stamp, now), expected)
        with patch.object(morning, "verify", side_effect=RuntimeError("simulated Pages mismatch")):
            self.assertEqual(morning.plan("schedule", today, now), "recover")
            self.assertEqual(morning.plan("workflow_dispatch", today, now), "refresh")

    def test_all_sources_down(self):
        before = morning.load("news")
        with patch.object(update_news, "gather", return_value=(None, None, None, 0, [], "timeout")):
            self.assertEqual(update_news.main(), 2)
        self.assertEqual(morning.load("news"), before)

    def test_translation_failure(self):
        data = morning.load("news")
        article = data["articles"][0]
        article["title"] = "A new technology report with no cached translation"
        self.assertEqual(decorate_item(article, {}), "unavailable")
        # The Arabic edition still has enough translated articles. Preserve the
        # original headline in English rather than discard the entire edition.
        morning.validate(data, morning.load("top5-news"))
        self.assertNotIn(article["title"], report(data, {}, False))
        self.assertIn(article["title"], report(data, {}, True))
        for item in data["articles"]:
            item.update(title_ar=None, translation_status="unavailable")
        with self.assertRaisesRegex(ValueError, "Arabic"):
            morning.validate(data, morning.load("top5-news"))

    def test_industry_outage(self):
        industry = morning.load("industry-news")
        industry["topics"]["cars"]["articles"] = []
        with self.assertRaisesRegex(ValueError, "cars"):
            morning.validate(morning.load("news"), morning.load("top5-news"), industry)

    def test_welcome(self):
        for path in ("index.html", "en/index.html"):
            markup = Path(path).read_text(encoding="utf8")
            self.assertIn("alghad-welcome__title", markup)
            self.assertNotIn("alghad-welcome__prayer", markup)

    def test_repeated_url(self):
        item = dict(title="عنوان الخبر التقني", published_at="2026-12-29T04:00:00Z",
                    url="https://example.com/news?id=1")
        data = {"articles": [item, dict(item, url=item["url"] + "&utm_source=test#ref")]}
        self.assertEqual(len(edition(data, {}, False)), 1)

    def test_impact(self):
        row = dict(title_ar="تحديث للحماية من الهجمات", title_en="Critical vulnerability",
                   published_at="2026-12-29T04:00:00Z", url="https://example.com/a", ranking_score=56)
        newer = dict(row, title_en="New device", url="https://example.com/b",
                     ranking_score=65, published_at="2026-12-29T04:20:00Z")
        data = dict(generated_at="2026-12-29T04:30:00Z", topics=dict(tech=[newer], security=[row]))
        self.assertEqual(select_stories(data)[0][1], row)


if __name__ == "__main__":
    unittest.main()
