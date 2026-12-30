import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from home_front_news import REVIEWED, reviewed, render
class EditorialTests(unittest.TestCase):
    def make(self,url,e):
        return dict(url=url,title_en=e[0],title_ar="خبر عربي تجريبي",source_name=e[1],published_at=e[2],translation_status="translated",ranking_score=50)
    def test_identity(self):
        for url,e in REVIEWED.items():
            item=self.make(url,e)
            self.assertEqual(reviewed(item),e)
            self.assertEqual(reviewed(dict(item,url=url+"?utm_source=fixture")),e)
            for change in (dict(title_en="Changed headline"),dict(source_name="Other"),dict(published_at="2026-12-29T00:00:00Z"),dict(url="https://example.com/story")):
                self.assertIsNone(reviewed(dict(item,**change)))
    def test_bilingual(self):
        for url,e in REVIEWED.items():
            item=self.make(url,e)
            payload=dict(generated_at=max(e[2], "2026-12-29T00:00:00Z"),topics={{"ai":"ai","security":"security","software":"windows","tech":"tech"}[e[3]]:[item]})
            for en in (True,False):
                html=render(payload,en)
                self.assertIn("morning-"+e[3],html)
                self.assertIn(e[6 if en else 5],html)
                self.assertIn("Reviewed summary" if en else "ملخص مراجع",html)
    def test_unseen(self):
        url,e=next(iter(REVIEWED.items()))
        item=self.make("https://example.com/story",e)
        html=render(dict(generated_at=max(e[2], "2026-12-29T00:00:00Z"),topics={"tech":[item]}),True)
        self.assertIn("Headline-based reading context",html)
        self.assertNotIn("Reviewed summary",html)
        self.assertNotIn(e[6],html)
if __name__=="__main__": unittest.main(verbosity=2)
