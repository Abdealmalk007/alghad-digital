"""Riyadh publication guard. No state outside the committed snapshot."""
import json
import os
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

from arabic_coverage import has_arabic_headline
from home_front_news import select_stories, edition_payload
from build_news_stream import safe_url, story_identity
from verify_news_deployment import verify

LOCAL = ZoneInfo("Asia/Riyadh")


def due(stamp, now):
    previous = datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(LOCAL)
    cutoff = datetime.combine(now.astimezone(LOCAL).date(), time(7, 30), LOCAL)
    return previous < cutoff <= now


def validate(general, top, industry=None):
    rows = general["articles"]
    distinct = {story_identity(a["url"]) for a in rows if safe_url(a.get("url"))}
    translated = {story_identity(a["url"]) for a in rows
                  if safe_url(a.get("url")) and has_arabic_headline(a)}
    if len(distinct) < 5 or not any(s["active"] for s in general["sources"]):
        raise ValueError("Insufficient live sources or distinct stories")
    # Partial translation is acceptable when the Arabic edition still has
    # meaningful coverage. English-only articles remain available in English.
    # Severe degradation preserves the last published snapshot.
    if len(translated) < 5 or len(translated) * 2 < len(distinct):
        raise ValueError("Insufficient Arabic translation coverage; preserve previous edition")
    if industry is not None:
        for topic in ("ai", "companies", "cars"):
            articles = industry["topics"][topic]["articles"]
            if len({story_identity(a["url"]) for a in articles
                    if safe_url(a.get("url")) and has_arabic_headline(a)}) < 3:
                raise ValueError("Insufficient translated industry coverage: " + topic)
    if not select_stories(edition_payload(top, general)):
        raise ValueError("No recent bilingual lead")


def load(name):
    return json.loads(Path("assets", name + ".json").read_text(encoding="utf8"))


def plan(event, stamp, now):
    if event != "schedule" or due(stamp, now):
        return "refresh"
    if now.astimezone(LOCAL).time() < time(7, 30):
        return "skip"
    try:
        verify(attempts=2, delay=4)
    except RuntimeError as error:
        print(error)
        return "recover"
    return "skip"


if __name__ == "__main__":
    general = load("news")
    if os.getenv("CHECK_SCHEDULE"):
        action = plan(os.environ["GITHUB_EVENT_NAME"], general["generated_at"], datetime.now(LOCAL))
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf8") as output:
            print("action=" + action, file=output)
        print("MORNING_GUARD", "event="+os.environ["GITHUB_EVENT_NAME"],
              "cron="+os.getenv("SCHEDULE_EXPRESSION", ""),
              "riyadh="+datetime.now(LOCAL).isoformat(),
              "snapshot="+general["generated_at"], "action="+action)
        summary = os.getenv("GITHUB_STEP_SUMMARY")
        if summary:
            now = datetime.now(LOCAL)
            cutoff = datetime.combine(now.date(), time(7, 30), LOCAL)
            with open(summary, "a", encoding="utf8") as out:
                print("### Riyadh edition check", file=out)
                print(now.isoformat(), "·", action, "· committed edition", general["generated_at"], file=out)
                if action == "refresh" and now >= cutoff:
                    print("Minutes after 07:30 target:", int((now-cutoff).total_seconds() // 60), file=out)
        print(action)
    else:
        validate(general, load("top5-news"), load("industry-news"))
