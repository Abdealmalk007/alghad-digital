"""Offline synthetic acceptance fixtures for the morning edition."""
import copy
import datetime as dt
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import morning, build_news_stream as stream, home_front_news as front, home_hub
from arabic_coverage import has_arabic_headline
from translate_news import decorate_item

D1="2026-12-29T04:30:00Z"
D2="2026-12-30T04:30:00Z"
D3="2026-12-31T04:30:00Z"
AR="\u062e\u0628\u0631 \u062a\u0642\u0646\u064a \u062c\u062f\u064a\u062f"
MISSING="Untranslated unique technology report"
def gen(i,stamp=D1,missing=False):
    return dict(url=f"https://example.com/news?id={i}",title=(MISSING if missing else f"Technology report number {i}"),
                title_ar=None if missing else AR+str(i),translation_status="unavailable" if missing else "machine",
                source="fixture",source_name="Synthetic publisher",language="en",published_at=stamp)
def row(i, title, stamp=D1, score=60, missing=False):
    g=gen(i,stamp,missing)
    g.update(title=title,original_title=title,title_en=title,ranking_score=score,rank=1,source_name=f"Fixture {i}")
    return g
def top(stamp=D1,**groups):
    return dict(generated_at=stamp,topics=groups)
def general(rows,stamp=D1,active=True):
    return dict(generated_at=stamp,articles=rows,sources=[dict(active=active)])
def industry():
    return dict(topics={k:dict(articles=[gen(10+i) for i in range(3)]) for k in ("ai","companies","cars")})
def bilingual(stamp=D1):
    return top(stamp,tech=[row(100,"New hardware device",stamp)])
class MorningAcceptance(unittest.TestCase):
    def test_partial_translation_allows_valid_arabic_and_english_only(self):
        data=general([gen(i) for i in range(5)]+[gen(99,missing=True)])
        morning.validate(data,bilingual(),industry())
        with patch.object(stream,"approved_news_photos",return_value={}):
            self.assertIn(MISSING,stream.report(data,industry(),True))
            self.assertNotIn(MISSING,stream.report(data,industry(),False))
    def test_translation_severe_failure_rejects_and_preserves_input(self):
        data=general([gen(i) for i in range(3)]+[gen(i,missing=True) for i in range(3,12)])
        old=copy.deepcopy(data)
        with self.assertRaisesRegex(ValueError,"translation|Arabic"):
            morning.validate(data,bilingual(),industry())
        self.assertEqual(data,old)
        with self.assertRaises(ValueError):
            morning.validate(general([gen(i,missing=True) for i in range(8)]),bilingual(),industry())
        with self.assertRaises(ValueError):
            morning.validate(general([gen(i) for i in range(5)]+[gen(i,missing=True) for i in range(5,20)]),bilingual(),industry())
    def test_dedup_guard_counts_meaningful_identity(self):
        repeated=[dict(gen(1),url=f"https://example.com/news?id=1&utm_source={i}#ref") for i in range(8)]
        with self.assertRaisesRegex(ValueError,"Insufficient"):
            morning.validate(general(repeated),bilingual(),industry())
        self.assertNotEqual(front.identity(gen(1)),front.identity(gen(2)))
        self.assertEqual(front.identity(gen(1)),front.identity(dict(gen(1),url="https://example.com/news/?UTM_Source=x&id=1#ref")))
    def test_unavailable_status_overrides_stale_arabic(self):
        self.assertFalse(has_arabic_headline(dict(gen(1,missing=True),title_ar=AR)))
        item=gen(3)
        item["title"]=MISSING
        self.assertEqual(decorate_item(item,{}),"unavailable")
        self.assertFalse(has_arabic_headline(item))
    def test_english_only_not_discarded_by_30_story_cap(self):
        many=[gen(i) for i in range(40)]
        unknown=gen(999,missing=True); unknown["published_at"]="2026-12-28T04:00:00Z"
        data=general(many+[unknown])
        with patch.object(stream,"approved_news_photos",return_value={}):
            self.assertIn(unknown["url"],[a["url"] for _,a in stream.edition(data,{},True)])
            self.assertNotIn(unknown["url"],[a["url"] for _,a in stream.edition(data,{},False)])
    def test_fresh_riyadh_edition_lead_over_previous_day(self):
        a=row(1,"Critical vulnerability in operating system",D1,99)
        b=row(2,"OpenAI launches new model",D2,60)
        c=row(3,"Windows end of support notice",D3,55)
        p1=top(D1,security=[a]); p2=top(D2,security=[a],ai=[b]); p3=top(D3,ai=[b],software=[c])
        for en in (False,True):
            selected=[front.select_stories(p,en)[0][1]["url"] for p in (p1,p2,p3)]
            self.assertEqual(selected,[a["url"],b["url"],c["url"]])
            self.assertEqual(front.render(p2,en),front.render(p2,en))
            self.assertEqual(front.select_stories(top(D2,security=[a]),en)[0][1]["url"],a["url"])
    def test_all_four_scenes_and_safe_context(self):
        cases=(("ai","New AI model released"),("security","Critical vulnerability disclosed"),("software","Windows end of support notice"),("tech","Launch of a new processor"))
        for en in (False,True):
            results=[]
            for i,(cat,title) in enumerate(cases):
                g=row(i,title,D1,99)
                payload=top(D1,**{cat:[g]})
                html=front.render(payload,en)
                self.assertIn("morning-"+cat,html)
                self.assertIn(g["url"],html)
                self.assertIn("Fixture "+str(i),html)
                self.assertEqual(html.count('class="morning-brief"'),1)
                results.append(front.brief(g,cat,en))
            self.assertEqual(len(set(results)),4)
        g=row(9,"A television screen and artificial intelligence",D1)
        self.assertNotIn("agents",front.brief(g,"ai",True).lower())
        self.assertNotIn("AGENTS",front.brief(g,"ai",True))
    def test_english_only_home_and_hub_with_arabic_alternative(self):
        missing=row(2,MISSING,D1,90,True); ar=row(1,"Existing news article",D1,50)
        payload=top(D1,tech=[missing,ar])
        self.assertIn(MISSING,front.render(payload,True))
        self.assertNotIn(MISSING,front.render(payload,False))
        self.assertNotIn(MISSING,home_hub.top_markup(False,payload))
    def test_scheduling_source_failure_and_pages_recover(self):
        old="2026-12-28T21:27:33Z"
        for hour, minute, stamp, expected in [(7,29,old,"skip"),(7,30,old,"refresh"),(8,0,old,"refresh"),(8,0,D1,"skip"),(13,30,D1,"skip")]:
            with patch.object(morning,"verify") as v:
                now=dt.datetime(2026,12,29,hour,minute,tzinfo=morning.LOCAL)
                self.assertEqual(morning.plan("schedule",stamp,now),expected)
                self.assertEqual(v.call_count,1 if stamp==D1 and hour>=8 else 0)
        with patch.object(morning,"verify",side_effect=RuntimeError("simulated Pages mismatch")):
            now=dt.datetime(2026,12,29,8,0,tzinfo=morning.LOCAL)
            self.assertEqual(morning.plan("schedule",D1,now),"recover")
        data=general([gen(i) for i in range(8)],active=False)
        with self.assertRaises(ValueError): morning.validate(data,bilingual(),industry())
        ind=industry();ind["topics"]["cars"]["articles"]=[]
        with self.assertRaisesRegex(ValueError,"cars"): morning.validate(general([gen(i) for i in range(8)]),bilingual(),ind)
    def test_bilingual_guard_rejects_arabic_only_lead(self):
        a=row(1,"",score=99)
        a.update(title=AR,original_title=AR,title_en="")
        with self.assertRaisesRegex(ValueError,"bilingual"):
            morning.validate(general([gen(i) for i in range(8)]),top(D1,tech=[a]),industry())
if __name__=="__main__": unittest.main(verbosity=2)
