import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import translate_news as tr
import top5_translate as top
class ReviewedTranslations(unittest.TestCase):
    def test_exact_reviewed_title_preserves_facts_and_provider(self):
        original = "Example phone has 2 cameras"
        translated = "\u0647\u0627\u062a\u0641 \u062a\u062c\u0631\u064a\u0628\u064a \u0644\u062f\u064a\u0647 2 \u0643\u0627\u0645\u064a\u0631\u0627"
        self.assertTrue(hasattr(tr, "read_overrides"), "Missing reviewed translation fallback")
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "overrides.json"
            p.write_text(json.dumps({"version": 1,"entries": {original:translated,"Example with 5 cameras":translated}}),encoding="utf-8")
            old = tr.OVERRIDES
            try:
                tr.OVERRIDES=p
                reviewed=tr.read_overrides()
                self.assertEqual(reviewed,{tr.cache_key(original):translated})
                item={"title":original,"url":"https://example.com/x","published_at":"2026-12-28T00:00:00Z"}
                self.assertEqual(tr.decorate_item(item, {}, reviewed), "machine")
                self.assertEqual(item["title_ar"], translated)
                self.assertEqual(item["translation_provider"], "Alghad Digital")
                self.assertEqual(item["title"],original)
                self.assertEqual(item["url"],"https://example.com/x")
                self.assertEqual(item["published_at"],"2026-12-28T00:00:00Z")
                top_item={"original_title":original,"title_ar":"","title_en":original}
                top.CACHE=Path(tmp)/"top-cache.json"
                top.enrich({"tech":[top_item]})
                self.assertEqual(top_item["title_ar"],translated)
            finally:
                tr.OVERRIDES=old
if __name__ == "__main__":
    unittest.main()
