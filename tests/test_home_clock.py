"""Full-shell and daily fragments must use one news snapshot clock."""
import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import home_hub,home_front_news
D1="2026-12-29T04:30:00Z"
D2="2026-12-30T04:30:00Z"
AR="\u062e\u0628\u0631 \u062a\u0642\u0646\u064a \u062c\u062f\u064a\u062f"
def item(url,title,stamp,score):
 return dict(url=url,title_ar=AR,title_en=title,original_title=title,source_name="Synthetic",published_at=stamp,ranking_score=score,rank=1)
class SharedClock(unittest.TestCase):
 def test_full_generator_uses_same_general_refresh_stamp_as_daily_fragments(self):
  a=item("https://example.com/a","Critical vulnerability",D1,99)
  b=item("https://example.com/b","AI model",D2,60)
  with tempfile.TemporaryDirectory() as td, patch.object(home_hub,"ROOT",Path(td)),patch.object(home_hub,"news_art",return_value=""):
   root=Path(td)
   (root/"assets/software-hub").mkdir(parents=True)
   for rel,val in {
      "assets/software-hub/catalog.json":{"items":[]},
      "assets/articles.json":[],
      "assets/top5-news.json":{"generated_at":D1,"topics":{"security":[a],"ai":[b]}},
      "assets/news.json":{"generated_at":D2,"articles":[]}
   }.items():
    (root/rel).write_text(json.dumps(val),encoding="utf8")
   for en in (False,True):
    h='<html><head></head><body><section class="'+("en-hero" if en else "hero")+'"></section><section id="news"></section><!-- APPROVED_NEXT_BEGIN --></body></html>'
    generated=home_hub.add_blocks(h,en)
    frag=generated.split(home_front_news.START)[1].split(home_front_news.END)[0]
    self.assertIn("home-front-lead morning-ai",frag)
    self.assertIn("https://example.com/b",frag)
    self.assertEqual(home_hub.add_blocks(generated,en),generated)
if __name__=="__main__":unittest.main(verbosity=2)
