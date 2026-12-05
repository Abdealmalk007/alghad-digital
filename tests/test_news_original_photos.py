import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import editorial_order as news


class NewsOriginalPhotosTest(unittest.TestCase):
    article = {"url": "https://news.example/story", "image": "https://news.example/thumb.jpg"}
    photo = {"src": "/assets/news-photos/publisher-story.webp", "credit": "Rights & credit",
             "permission_url": "https://news.example/license", "width": 640, "height": 400,
             "alt_en": "The original phone photo", "alt_ar": "صورة الهاتف"}

    def test_unapproved_image_is_not_rendered(self):
        with patch.object(news, "approved_news_photos", return_value={}):
            self.assertEqual(news.news_art(self.article), "")

    def render(self, photo, en=False, exists=True):
        with patch.object(news, "approved_news_photos", return_value={self.article["url"]: photo}), \
             patch.object(Path, "is_file", return_value=exists):
            return news.news_art(self.article, en=en)

    def test_validated_local_publisher_photo_and_credit(self):
        html = self.render(self.photo, en=True)
        self.assertIn('src="/assets/news-photos/publisher-story.webp"', html)
        self.assertIn('alt="The original phone photo"', html)
        self.assertIn('Photo: <a href="https://news.example/license"', html)
        self.assertIn('Rights &amp; credit', html)
        self.assertIn('alt="صورة الهاتف"', self.render(self.photo))

    def test_invalid_or_missing_images_leave_no_markup(self):
        self.assertEqual(self.render(self.photo, exists=False), "")
        for changes in ({"permission_url": ""}, {"credit": ""}, {"width": 0},
                        {"src": "https://example.org/og.jpg"}, {"src": "/assets/editorial/tech.svg"}):
            self.assertEqual(self.render(dict(self.photo, **changes)), "")


if __name__ == "__main__":
    unittest.main()
