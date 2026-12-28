"""Unseen English headline with no translation stays on EN, never an Arabic headline."""
import copy
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from build_news_stream import edition,report
from home_front_news import render as front
from home_hub import top_markup
from build_top5 import render_body
from build_site_search import article_record
import build_seo
import translate_news
MARKER="Unseen zero-success translation checkpoint"
URI="https://theverge.com/qa-unseen-checkpoint"
class Coverage(unittest.TestCase):
 def setUp(self):
  self.gen=json.loads((ROOT/"assets/news.json").read_text(encoding="utf8"))
  self.ind=json.loads((ROOT/"assets/industry-news.json").read_text(encoding="utf8"))
  self.top=json.loads((ROOT/"assets/top5-news.json").read_text(encoding="utf8"))
  self.cfg=json.loads((ROOT/"config/top5_categories.json").read_text(encoding="utf8"))
  self.genrow=dict(self.gen["articles"][0],title=MARKER,url=URI,language="en",translation_status="unavailable",title_ar=None)
  self.genrow.pop("translation_provider",None)
  self.gen["articles"].insert(0,self.genrow)
  self.toprow=copy.deepcopy(next(a for rows in self.top["topics"].values() for a in rows))
  self.toprow.update(original_title=MARKER,title_ar="",title_en=MARKER,summary_ar="",summary_en="",url=URI,ranking_score=9999,published_at=self.top["generated_at"])
  self.top["topics"]["ai"].insert(0,self.toprow)
 def test_english_only_stream(self):
  synthetic={"generated_at":self.gen["generated_at"],"articles":[dict(self.genrow,source="theverge",source_name="Fixture",published_at=self.gen["generated_at"])]}
  self.assertNotIn(MARKER,report(synthetic,{},False))
  self.assertTrue(any(x["url"]==URI for _,x in edition(synthetic,{},True)))
 def test_english_only_top5_and_home(self):
  for render in (lambda en:front(self.top,en),lambda en:top_markup(en,self.top),lambda en:render_body("en" if en else "ar",self.cfg,self.top)):
   self.assertNotIn(MARKER,render(False))
   self.assertIn(MARKER,render(True))
 def test_english_only_search_record(self):
  row=article_record(self.genrow,"tech",0)
  self.assertEqual(row["lang"],"en")
  self.assertEqual(row["url"],"/en/news/")
 def test_industry_renderer_filters(self):
  row=dict(self.ind["topics"]["ai"]["articles"][0],title=MARKER,title_ar=None,translation_status="unavailable",language="en",url=URI)
  self.ind["topics"]["ai"]["articles"].insert(0,row)
  with TemporaryDirectory() as td,patch.object(build_seo,"ROOT",Path(td)):
   build_seo.render_industry(self.ind,"ai")
   self.assertNotIn(MARKER,(Path(td)/"ai-news/index.html").read_text(encoding="utf8"))
if __name__=="__main__":unittest.main()
