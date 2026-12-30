"""Bilingual editorial lead, refreshed with the existing TOP 5 snapshot."""
from datetime import datetime, timezone
from html import escape
from math import isfinite
import re
from zoneinfo import ZoneInfo

from editorial_order import timestamp
from build_news_stream import safe_url, story_identity
from arabic_coverage import has_arabic_headline

START = '<!-- HOME_FRONT_NEWS_START -->'
END = '<!-- HOME_FRONT_NEWS_END -->'
LINK = '<link rel="stylesheet" href="/assets/home-front-news.css?v=1">'
GROUPS = {
    'ai': ('الذكاء الاصطناعي', 'Artificial intelligence', ('ai',)),
    'security': ('الأمن السيبراني', 'Cybersecurity', ('security',)),
    'tech': ('التقنيات الجديدة', 'New technology', ('emerging', 'tech', 'computers', 'smartphones', 'apple', 'android')),
    'software': ('البرامج والأنظمة', 'Software & systems', ('windows', 'software')),
}
RIYADH = ZoneInfo('Asia/Riyadh')

def esc(value):
    return escape(str(value or ''), quote=True)

def score(item):
    try:
        value = float(item.get('ranking_score') or 0)
        return value if isfinite(value) else 0
    except (ValueError, TypeError):
        return 0

def impact(item):
    text = item.get("title_en") or item.get("original_title") or ""
    if re.search(r"zero.day|actively exploited|critical vulnerability|data breach|mass outage", text, re.I):
        return 32
    if re.search(r"end of support|rolls out|recall|security update", text, re.I):
        return 12
    return 0


# Source-reviewed notes (2026-12-29), exact identity required.
REVIEWED = {
    "https://news.samsung.com/global/samsung-to-showcase-new-odyssey-gaming-monitor-lineup-at-ces-2027": [
        "Samsung To Showcase New Odyssey Gaming Monitor Lineup at CES 2027",
        "Samsung", "2026-12-30T08:00:00Z", "tech",
        "سامسونج تستعد لعرض ست شاشات ألعاب من سلسلة Odyssey في CES 2027",
        "تضم التشكيلة شاشة Neo G9 بعرض فائق بنسبة 32 إلى 9 وقياس 57 بوصة، وشاشات OLED يصل معدل التحديث في بعضها إلى 720 هرتز.",
        "The range includes a 57-inch Neo G9 with a 32:9 aspect ratio. Select OLED models reach refresh rates of up to 720 Hz.",
    ],
    "https://techcrunch.com/2026/12/28/openai-thinks-perplexity-could-help-put-a-speed-limit-on-ai-researchers-see-some-blind-spots/": [
        "Can a word-guessing game keep AI under control?",
        "TechCrunch",
        "2026-12-28T21:27:00Z",
        "ai",
        "هل يصلح مقياس توقع الكلمات لضبط وتيرة تطوير الذكاء الاصطناعي؟",
        "تقترح OpenAI استخدام مقياس الحيرة (Perplexity) لضبط وتيرة تطوير النماذج؛ لكن تقييمات METR الأولية تشير إلى أن المقياس وحده قد لا يعكس تطور قدرات الاستدلال.",
        "OpenAI proposes pacing model development using perplexity, a text-prediction metric. Preliminary METR research suggests it may miss advances in reasoning."
    ],
    "https://www.bleepingcomputer.com/news/security/halopsa-urges-self-hosted-users-to-go-offline-amid-zero-day-attacks/": [
        "HaloPSA urges self-hosted users to go offline amid zero-day attacks",
        "BleepingComputer",
        "2026-12-28T19:59:35Z",
        "security",
        "HaloPSA تدعو إلى فصل الخوادم ذاتية الاستضافة غير المرقعة إثر استغلال ثغرة يوم الصفر",
        "توصي الشركة بعزل النسخ المتأثرة ذاتية الاستضافة، وتثبيت الإصلاح، وإجراء فحوص للاشتباه بالاختراق وفق إرشاداتها الرسمية.",
        "The vendor recommends taking affected self-hosted instances offline, installing the patch and checking for compromise using its official guidance."
    ],
    "https://news.samsung.com/global/reimagining-television-in-the-age-of-agentic-ai": [
        "[Editorial] Reimagining Television in the Age of Agentic AI",
        "Samsung",
        "2026-12-28T08:00:00Z",
        "ai",
        "رأي من سامسونج: مستقبل التلفاز في عصر وكلاء الذكاء الاصطناعي",
        "يطرح مسؤول في سامسونج رؤية لتلفاز يفهم السياق ويتصرف بناءً على احتياجات المشاهد، مع التأكيد على الخصوصية وموافقة المستخدم؛ وليس إعلانًا عن إطلاق جهاز.",
        "A Samsung executive outlines a vision for TVs that understand context and act for viewers, emphasizing privacy and consent. This is an editorial, not a product launch."
    ],
    "https://www.neowin.net/news/new-hidden-official-god-mode-for-potential-windows-11-27h2-found-heres-how-to-enable-it/": [
        "Unofficial PowerShell script enables new hidden official Windows 11 \"God Mode\"",
        "Neowin",
        "2026-12-27T09:06:01Z",
        "software",
        "سكربت غير رسمي يكشف لوحة الإعدادات المخفية في نسخة تجريبية من Windows 11",
        "السكربت مخصص للبنية التجريبية 29728.1002 فقط، وقد تكون الواجهة بطيئة. الميزة ليست إطلاقًا عامًا لنظام Windows 11.",
        "The unofficial script targets experimental build 29728.1002 only; the interface may be slow. This is not a general Windows 11 release."
    ]
}

def reviewed(item):
    url = item.get("url")
    if not url or not safe_url(url):
        return None
    match = next((entry for key, entry in REVIEWED.items() if story_identity(key) == story_identity(url)), None)
    if (match and (item.get("title_en") or item.get("original_title")) == match[0]
            and item.get("source_name") == match[1]
            and timestamp(item.get("published_at")) == timestamp(match[2])):
        return match
    return None

def brief(item, name, en):
    # Original context only. Never copy feed descriptions.
    title = item.get("title_en") or item.get("original_title") or ""
    checked = reviewed(item)
    if checked:
        return checked[6 if en else 5]
    if re.search("zero.day", title, re.I):
        return ("A zero-day can be exploited before a fix is available. Check the original advisory for affected systems."
                if en else "قد تُستغل ثغرة اليوم الصفري قبل توفر إصلاح لها. راجع التنبيه الأصلي لمعرفة الأنظمة المتأثرة.")
    if re.search("television", title, re.I) and re.search(r"\bagents?\b", title, re.I) and name == "ai":
        return ("The publisher explores how AI agents could change the way viewers interact with their TVs."
                if en else "يستعرض المقال كيف يمكن لوكلاء الذكاء الاصطناعي تغيير طريقة تفاعل المشاهد مع التلفزيون.")
    if re.search("end of support", title, re.I):
        return ("End of support can affect future updates for users of older versions."
                if en else "قد يؤثر انتهاء الدعم على حصول مستخدمي الإصدارات القديمة على التحديثات المقبلة.")
    products = re.findall(r"\b(?:Windows 1[01]|Android|iPhone|Galaxy|Chrome|ChatGPT|Gemini|Copilot|Linux|macOS|iOS|OpenAI|Microsoft|Samsung|Google|Apple|Nvidia)\b", title, re.I)
    subject = " / ".join(dict.fromkeys(products[:2])) or GROUPS[name][int(en)]
    source = item.get("source_name") or ("The publisher" if en else "المصدر")
    if re.search(r"security update|patch|vulnerability|breach", title, re.I):
        return (f"For {subject}, check the affected versions and whether a patch or mitigation is available."
                if en else f"بالنسبة إلى {subject}، تحقّق من الإصدارات المتأثرة وما إذا كان الإصلاح أو إجراء التخفيف متاحًا.")
    if name == "ai" and re.search(r"privacy|data protection|personal data|consent", title, re.I):
        return ("AI privacy changes can affect what data is collected and which settings are under users' control."
                if en else "قد تؤثر تغييرات خصوصية الذكاء الاصطناعي في البيانات التي تُجمع والإعدادات التي يتحكم بها المستخدم.")
    if name == "ai" and re.search(r"model|benchmark|research|evaluation", title, re.I):
        return ("Compare the benchmark, test conditions and intended use before judging a model's performance."
                if en else "قارن معيار القياس وظروف الاختبار والاستخدام المقصود قبل الحكم على أداء النموذج.")
    if name == "ai" and re.search(r"\bagents?\b|automation", title, re.I):
        return ("Check which tasks are automated, what permissions are required and where human oversight applies."
                if en else "تحقّق من المهام المؤتمتة والصلاحيات اللازمة والمواضع التي تتطلب إشرافًا بشريًا.")
    if name == "software" and re.search(r"update|release|version|rollout", title, re.I):
        return ("Software changes may roll out gradually; check compatibility, version and availability for your device."
                if en else "قد تصل تغييرات البرامج تدريجيًا؛ تحقّق من الإصدار والتوافق وتوقيت الإتاحة لجهازك.")
    if name == "tech" and re.search(r"processor|chip|device|battery|hardware", title, re.I):
        return ("Check the confirmed specifications, workload and availability before comparing this technology."
                if en else "تحقّق من المواصفات المؤكدة ونوع الاستخدام والإتاحة قبل مقارنة هذه التقنية بغيرها.")
    if re.search(r"launches|unveils|introduces", title, re.I):
        return (f"{source} covers a new launch involving {subject}."
                if en else f"يعرض {source} تفاصيل الإعلان الجديد المتعلق بـ {subject}.")
    # Honest headline-based reader context, not a claimed article summary.
    context = {
        "ai": ("Consider the capabilities, limitations and intended use.", "انتبه إلى القدرات والقيود والاستخدام المقصود."),
        "security": ("Check the source advisory for scope and recommended actions.", "راجع تنبيه المصدر لمعرفة نطاق التأثير والإجراءات الموصى بها."),
        "software": ("Check version, compatibility and support period.", "تحقّق من الإصدار والتوافق ومدة الدعم."),
        "tech": ("Distinguish reported developments from confirmed availability.", "ميّز بين التطورات المعلنة والإتاحة المؤكدة.")
    }
    return context[name][0 if en else 1]


def key(item):
    return (-score(item)-impact(item), -timestamp(item.get('published_at')), item.get('url', ''))

def identity(item):
    return story_identity(item['url'])

def edition_payload(top, general):
    """One successful general-news clock for all homepage generators."""
    return dict(top, generated_at=general["generated_at"])


def select_stories(payload, en=False):
    generated = timestamp(payload.get('generated_at'))
    if not generated:
        return []
    groups = payload.get('topics') or {}
    edition_day = local_time(payload['generated_at']).date()
    def edition_key(item):
        # Prioritise stories from the new Riyadh calendar day if available.
        # The score and impact still choose the strongest within that day.
        published_day = local_time(item.get('published_at')).date()
        return (published_day != edition_day, *key(item))
    candidates = {}
    for name, (_, _, keys) in GROUPS.items():
        valid = []
        for topic in keys:
            for row in groups.get(topic, []):
                if (not en and not has_arabic_headline(row)) or not re.search(
                        r"[a-zA-Z]{3}", row.get("title_en") or row.get("original_title") or ""):
                    continue
                date = timestamp(row.get('published_at'))
                if (not date or not 0 <= generated-date <= 48*3600
                        or not safe_url(row.get('url'))
                        or not (row.get('title_ar') or row.get('original_title'))
                        or not (row.get('title_en') or row.get('original_title'))):
                    continue
                valid.append(row)
        candidates[name] = sorted(valid, key=edition_key)
    result, seen, sources = [], set(), set()
    for name, rows in sorted(candidates.items(), key=lambda pair:
            edition_key(pair[1][0]) if pair[1] else (float("inf"),)):
        for prefer_diverse in (True, False):
            chosen = next((i for i in rows if identity(i) not in seen and
                (not prefer_diverse or i.get('source_name') not in sources)), None)
            if chosen is not None:
                result.append((name,chosen))
                seen.add(identity(chosen)); sources.add(chosen.get('source_name'))
                break
    # Sparse feeds still show useful distinct headlines, never filler.
    if len(result) < 4:
        pool = sorted(((name,item) for name,rows in candidates.items() for item in rows),
                      key=lambda pair:edition_key(pair[1]))
        for name,item in pool:
            if identity(item) in seen:
                continue
            result.append((name,item));seen.add(identity(item))
            if len(result)==4:
                break
    # The strongest story becomes the lead. The existing registry alone can grant art.
    result.sort(key=lambda pair:edition_key(pair[1]))
    return result[:4]

def local_time(value):
    stamp=timestamp(value)
    return datetime.fromtimestamp(stamp, timezone.utc).astimezone(RIYADH) if stamp else None

def render(payload,en=False):
    title='Top technology stories' if en else 'أبرز أخبار التقنية'
    label='ALGHAD DAILY' if en else 'الغد الرقمي | الأخبار'
    read='All technology news' if en else 'جميع الأخبار'
    programs='Explore our programs' if en else 'برامجنا'
    updated='Last successful refresh' if en else 'آخر تحديث ناجح'
    tz='Riyadh time' if en else 'بتوقيت الرياض'
    prefix='/en/' if en else '/'
    date=local_time(payload.get('generated_at'))
    meta=(f'{updated}: <time datetime="{esc(date.isoformat())}">{date:%Y-%m-%d · %H:%M}</time> · {tz}'
          if date else ('Update time unavailable' if en else 'وقت التحديث غير متاح'))
    wrapper='home-front-news' if en else 'shell home-front-news'
    parts=[f'<section class="{wrapper}" id="home-front-news" aria-labelledby="home-front-news-title">',
           f'<header class="home-front-header"><div><span class="home-front-kicker">{label}</span><h2 id="home-front-news-title">{title}</h2><p class="home-front-updated">{meta}</p></div>',
           f'<div class="home-front-actions"><a class="home-front-all" href="{prefix}news/">{read} <span aria-hidden="true">↗</span></a><a href="{prefix}programs/">{programs}</a></div></header>']
    stories=select_stories(payload,en)
    if not stories:
        parts.append('<p class="home-front-empty">'+('No recent verified headlines available.' if en else 'لا توجد عناوين حديثة متاحة حاليًا.')+'</p>')
    else:
        parts.append('<div class="home-front-grid">')
        for idx,(name,item) in enumerate(stories):
            heading=item.get('title_en' if en else 'title_ar') or item.get('original_title')
            checked = reviewed(item)
            if checked:
                name = checked[3]
                if not en:
                    heading = checked[4]
            source=item.get('source_name') or item.get('source') or ('Publisher' if en else 'الناشر')
            category=GROUPS[name][int(en)]
            published=local_time(item.get('published_at'))
            lead=' home-front-lead' if idx==0 else ''
            rank=("Top story today" if en else "أبرز خبر اليوم") if idx == 0 else f"{idx+1:02d}"
            extra = ""
            url = esc(item["url"])
            if idx == 0:
                lead += " morning-" + name
                if re.search(r"\b(?:gaming monitors?|OLED displays?)\b", item.get("title_en") or item.get("original_title") or "", re.I):
                    lead += " morning-display"
                action = "Read story" if en else "اقرأ الخبر"
                note = ("Reviewed summary" if en else "ملخص مراجع") if checked else ("Headline-based reading context" if en else "سياق للقراءة مستند إلى العنوان")
                extra = (f'<p class="morning-brief"><strong>{note}:</strong> {esc(brief(item,name,en))}</p>'
                         f'<a class="morning-read" href="{url}" target="_blank" rel="noopener noreferrer">{action} ↗</a>')
            # Keep translated title clear, and always link to the original publisher.
            parts.append(f'<article class="home-front-card{lead}"><div class="home-front-card-copy"><div class="home-front-card-top"><span class="home-front-rank">{rank}</span><span class="home-front-category">{category}</span></div>'
                f'<h3><a class="home-front-headline" href="{esc(item["url"])}" target="_blank" rel="noopener noreferrer" dir="auto">{esc(heading)}</a></h3>'
                f'<p class="home-front-source"><a href="{url}" target="_blank" rel="noopener noreferrer"><bdi>{esc(source)}</bdi></a> <span aria-hidden="true">·</span> <time datetime="{esc(published.isoformat())}">{published:%Y-%m-%d · %H:%M}</time></p>{extra}</div></article>')
        parts.append('</div>')
    parts.append('<p class="home-front-note">'+('Selected headlines; links open original publishers. Translations may be automated.' if en else 'مختارات إخبارية بروابط مباشرة إلى الناشرين الأصليين. قد تكون بعض العناوين مترجمة آليًا.')+'</p></section>')
    return ''.join(parts)

def apply_front(text,en,payload):
    fragment=START+render(payload,en)+END
    pattern=re.escape(START)+r'.*?'+re.escape(END)
    count=len(re.findall(pattern,text,re.S))
    if count>1: raise ValueError('Duplicate home front news fragment')
    if count:
        text=re.sub(pattern,lambda _:fragment,text,count=1,flags=re.S)
    else:
        anchor='<section class="en-hero"' if en else '<section class="hero"'
        if text.count(anchor)!=1:
            raise ValueError('Expected a single home hero')
        text=text.replace(anchor,fragment+anchor,1)
    if LINK not in text:
        text=text.replace('</head>',LINK+'</head>',1)
    return text
