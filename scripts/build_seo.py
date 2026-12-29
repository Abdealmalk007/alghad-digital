#!/usr/bin/env python3
"""Build crawlable Arabic pages and a complete sitemap for alghad.digital.
Python 3.11+ and Node.js 22+. No external dependencies or tokens.
This script is safe to run repeatedly from GitHub Actions.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
from editorial_order import rank_products, rank_news, news_art
from pathlib import Path
from html import unescape
from software_sources import render as render_software_sources
from build_software_hub import nav as software_hub_nav
from global_tech_editorial import publisher_highlights
from urllib.parse import quote
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "https://alghad.digital"
PAGES_DIR = ROOT / "programs"
SOCIAL_IMAGE = DOMAIN + "/assets/social/alghad-digital.png"
DEVELOPER_URL = DOMAIN + "/protech/"
FOUNDER_NAME = "Abdulmalik Ali Hamza"
FOUNDER_CREDIT = f"{FOUNDER_NAME} — Founder of Alghad Digital (Jeel Alghad) and ProTech."
FOUNDER_PERSON = {"@type": "Person", "name": FOUNDER_NAME}
PROGRAM_SEARCH_INTENTS = {
    'windows-ready': 'تنزيل برامج ما بعد الفورمات',
    "astool": "برنامج إدارة أسطول السيارات والسائقين والصيانة",
    "protech-music": "مشغل موسيقى وصوتيات Android مع قوائم تشغيل وواتساب والتنزيلات",
    "smart-excel": "برنامج تحليل بيانات Excel والإحصاءات",
    "stone": "برنامج إدارة الرخام والبورسلان",
    "marble": "برنامج إدارة وتسليم أعمال الرخام",
    "reports": "برنامج تقارير العمل اليومية",
    "hr": "برنامج إدارة الموارد البشرية والموظفين",
    "download": "تطبيق تحميل الفيديو والصوت للأندرويد",
    "kitchen": "برنامج تصميم المطابخ ثنائي وثلاثي الأبعاد",
    "care": "برنامج صيانة وتحسين نظام Windows",
    "google-maps-reviews-tracker": "متابعة تقييمات الفروع وتحليل مراجعات العملاء على خرائط Google",
    "quotes": "برنامج عروض الأسعار والعقود",
}

PROGRAM_CONTENT_LASTMOD = "2026-12-19"  # descriptions and SEO links updated
RELATED_PROGRAMS = {
    "smart-excel": ["hr", "reports", "google-maps-reviews-tracker"],
    "reports": ["hr", "smart-excel", "astool"],
    "hr": ["reports", "smart-excel", "astool"],
    "download": ["protech-music", "masareef", "reports"],
    "marble": ["stone", "quotes", "kitchen"],
    "stone": ["marble", "quotes", "kitchen"],
    "kitchen": ["stone", "marble", "quotes"],
    "care": ["windows-ready", "smart-excel", "download"],
    "quotes": ["stone", "marble", "hr"],
    "google-maps-reviews-tracker": ["hr", "reports", "smart-excel"],
    "protech-music": ["download", "masareef", "reports"],
    "astool": ["hr", "reports", "google-maps-reviews-tracker"],
    "windows-ready": ["care", "download", "smart-excel"],
}

PROGRAM_USE_CASES = {
    'windows-ready': ['تجهيز ويندوز ببرامج أساسية من مصادرها الرسمية', 'معاينة قائمة التنزيل والتثبيت قبل بدء التنفيذ', 'إدارة تنزيل البرامج المختارة من واجهة عربية أو إنجليزية'],
    "astool": ["إدارة السيارات والسائقين", "متابعة الوقود والصيانة", "تقارير المصروفات وتنبيهات المستندات"],
    "protech-music": ["تشغيل الصوتيات بدون إنترنت", "فرز صوتيات واتساب والتنزيلات والتسجيلات", "إنشاء قوائم تشغيل وتخصيص مؤثرات الصوت"],
    "smart-excel": ["تحليل جداول Excel", "مراجعة البيانات والإحصاءات", "إعداد تقارير تحليلية"],
    "stone": ["إدارة مخزون الرخام والبورسلان", "متابعة العقود والعملاء", "تقارير الألواح والمواد والفواتير"],
    "marble": ["تنظيم تسليمات الرخام", "أرشفة الطلبات والعقود", "تصدير تقارير التسليم والمرفقات"],
    "reports": ["إنشاء تقارير عمل يومية", "تخصيص حقول وأقسام التقارير", "متابعة أعمال الموظفين والفرق"],
    "hr": ["إدارة بيانات الموظفين", "متابعة الحضور والإجازات", "إعداد الرواتب وتقارير الموارد البشرية"],
    "download": ["تنظيم تنزيلات Android", "تشغيل ملفات الفيديو والصوت", "إدارة مكتبة الوسائط المحلية"],
    "kitchen": ["تصميم المطابخ ثنائي وثلاثي الأبعاد", "تخطيط الخزائن والفتحات", "إعداد قوائم القص والتصنيع"],
    "care": ["تشخيص مشكلات Windows", "إدارة بدء التشغيل والأداء", "أدوات الصيانة ونقاط الاستعادة"],
    "google-maps-reviews-tracker": ["متابعة تقييمات الفروع وتغيرها", "تحليل المراجعات وإدارة الشكاوى", "تقارير السمعة حسب الفرع"],
    "quotes": ["إنشاء عروض الأسعار", "تنظيم العقود والمستندات", "متابعة سجلات العملاء والمشاريع"],
}



def breadcrumbs_schema(canonical: str, title: str) -> dict:
    segments = canonical.removeprefix(DOMAIN).strip("/").split("/")
    items = [{"@type": "ListItem", "position": 1, "name": "الغد الرقمي", "item": DOMAIN + "/"}]
    if segments and segments[0] == "programs" and len(segments) == 2:
        items.append({"@type": "ListItem", "position": 2, "name": "برامج ProTech",
                      "item": DOMAIN + "/programs/"})
    items.append({"@type": "ListItem", "position": len(items) + 1,
                  "name": title.split("|")[0].strip(), "item": canonical})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": items}



def esc(v: object) -> str:
    return html.escape(str(v or ""), quote=True)


def read_json(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def read_javascript_data(path: str, export_name: str):
    code = (
        "const fs=require('fs'); const vm=require('vm');"
        "const scope={window:{}};"
        "vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),scope,{timeout:1500});"
        "process.stdout.write(JSON.stringify(scope.window[process.argv[2]]));"
    )
    result = subprocess.run(
        ["node", "-e", code, str(ROOT / path), export_name],
        capture_output=True, text=True, encoding="utf-8", errors="strict", timeout=12, check=True,
    )
    return json.loads(result.stdout)


def safe_repo(url: str) -> bool:
    return bool(re.fullmatch(r"https://github\.com/Abdealmalk007/[A-Za-z0-9_.-]+", url or ""))


def safe_release(url: str, repository: str) -> bool:
    prefix = "https://github.com/Abdealmalk007/" + repository + "/releases/"
    return bool(url and url.startswith(prefix) and re.fullmatch(
        r"https://github\.com/Abdealmalk007/[A-Za-z0-9_.-]+/releases/(tag|download)/[^\s?#]+",
        url,
    ))


def astool_download_options(entry, english=False):
    repo=entry.get("repository","")
    legacy=entry.get("legacy_url")
    options=[]
    if not english:
        for f in entry.get("files",[]):
            url=f.get("url","")
            if not f.get("recommended") and safe_release(url,repo):
                options.append('<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">Beta 8 المحمولة (ZIP)</a>')
    if safe_release(legacy,repo):
        options.append('<a href="'+esc(legacy)+'" target="_blank" rel="noopener noreferrer">'+
                       ('Previous Beta 6 ZIP' if english else 'Beta 6 السابقة (ZIP)')+'</a>')
    checksum=entry.get('portable_checksum')
    if safe_release(checksum,repo):
        options.append('<a href="'+esc(checksum)+'" target="_blank" rel="noopener noreferrer">'+
                       ('Portable ZIP checksum' if english else 'بصمة النسخة المحمولة ZIP')+'</a>')
    title='Other versions' if english else 'خيارات أخرى'
    warning=('Unsigned Windows 11 x64 preview. Keep a backup and try it in a separate account or VM. '
             'Upgrades from older databases are not certified.' if english else
             'نسخة تجريبية غير موقّعة لويندوز 11 بنواة 64 بت. خذ نسخة احتياطية وجرّبها في حساب مستقل أو محاكي. لم تُعتمد ترقية قواعد البيانات من الإصدارات السابقة.')
    return ('<span id="portable-beta7" aria-hidden="true"></span><section id="portable-beta8" class="more release-facts">'
            '<h2>'+title+'</h2><p>'+' · '.join(options)+'</p><p>'+warning+'</p></section>')


def schema_script(data: dict | list) -> str:
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    encoded = encoded.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return '<script type="application/ld+json">' + encoded + "</script>"


def page(*, title: str, description: str, canonical: str, content: str,
         schema: dict | list, asset_prefix: str = "../") -> str:
    description = description.strip()[:205]
    home = asset_prefix
    english_url = DOMAIN + "/en/" + canonical.removeprefix(DOMAIN).lstrip("/")
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="description" content="{esc(description)}">
  <meta name="theme-color" content="#071522">
  <title>{esc(title)}</title>
  <link rel="canonical" href="{esc(canonical)}">
  <link rel="alternate" hreflang="ar" href="{esc(canonical)}">
  <link rel="alternate" hreflang="en" href="{esc(english_url)}">
  <link rel="alternate" hreflang="x-default" href="{esc(canonical)}">
  <link rel="icon" href="/favicon.ico?v=6" sizes="any">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg?v=6">
  <link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png?v=6">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png?v=6">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png?v=6">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=6">
  <link rel="manifest" href="/site.webmanifest">
  <link rel="stylesheet" href="{home}assets/seo-pages.css">
  <link rel="stylesheet" href="/assets/share.css?v=2">
  <link rel="stylesheet" href="/assets/global-tech-sources.css?v=1">
  <link rel="stylesheet" href="/assets/refinement.css?v=1">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="ar_SA">
  <meta property="og:site_name" content="الغد الرقمي">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{SOCIAL_IMAGE}">
  <meta property="og:image:secure_url" content="{SOCIAL_IMAGE}">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Alghad Digital — ProTech Software">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{SOCIAL_IMAGE}">
  {schema_script(schema)}
  {schema_script(breadcrumbs_schema(canonical, title))}
</head>
<body>
  <a href="#main" class="skip">تجاوز إلى المحتوى</a>
  <header class="site-header">
    <nav class="shell header-inner" aria-label="التنقل الرئيسي">
      <a class="brand" href="{home}"><span class="brand-logo"><img src="{home}icon-192.png?v=6" alt="" width="38" height="38"></span><span>الغد <strong>الرقمي</strong><small>ALGHAD DIGITAL</small></span></a>
      <div class="nav-links"><a href="{home}programs/">برامج ProTech</a><a href="{home}windows-office/">برامج الويندوز والاوفيس</a><a href="{home}protech/">عن برو تك</a><a href="{home}top-5/">TOP 5</a><a href="{home}free-windows-tools/">برامج Windows</a><a href="{home}#contact">تواصل معنا</a><a class="lang-toggle" lang="en" dir="ltr" hreflang="en" href="{esc(english_url.removeprefix(DOMAIN))}" aria-label="Switch to English">EN</a></div>
    </nav>
  </header>
  <main id="main" class="shell content">{content}</main>
  <footer class="site-footer">
    <div class="shell"><strong>الغد الرقمي — Alghad Digital</strong>
      <span>برامج وحلول تقنية وأخبار من مصادرها الأصلية.</span>
      <p class="program-rights">© 2026 ProTech · Alghad Digital. All Rights Reserved — جميع الحقوق محفوظة. تبقى تراخيص المكونات مفتوحة المصدر سارية.</p>
      <a href="{home}protech/">مطوّر البرامج Pro Tech</a>
      <a href="mailto:admin@alghad.digital">admin@alghad.digital</a>
    </div>
  </footer>
  <script defer src="/assets/share.js?v=2"></script>
</body>
</html>
"""


def render_product(product: dict, downloads: dict, products: list | None = None) -> None:
    slug = product["id"]
    assert re.fullmatch("[a-z0-9-]+", slug)
    title = str(product["title"])
    status = product["status"] == "public"
    canonical = DOMAIN + "/programs/" + slug + "/"
    platform = "، ".join(product.get("platforms", []))
    desc = product.get("description", "")
    details = product.get("details", "")
    features = product.get("features", [])
    use_cases = PROGRAM_USE_CASES[slug]
    image = product.get("preview", "")
    assert re.fullmatch(r"assets/previews/[a-z0-9-]+\.(?:svg|png)", image) and (ROOT/image).is_file(), image
    assert (ROOT / image).is_file(), image
    feature_html = "".join("<li>" + esc(feature) + "</li>" for feature in features[:5])
    use_case_html = "".join("<li>" + esc(use_case) + "</li>" for use_case in use_cases)
    repo = product.get("github", "")
    item = downloads.get(slug, {})
    preferred=next((file for file in item.get("files",[]) if file.get("recommended")
                    and safe_release(file.get("url"),item.get("repository",""))),None)
    if preferred:
        links='<a class="button" href="'+esc(preferred["url"])+'" target="_blank" rel="noopener noreferrer">↓ تنزيل مباشر</a>'
    else:
        links='<span class="muted">التنزيل قريبًا — لا يوجد إصدار عام متاح</span>'
    if slug=="care" and preferred:
        # Explicit, separate first-party downloads for both Portable and optional Setup.
        links=links.replace("↓ تنزيل مباشر","↓ تنزيل Portable EXE (دون تثبيت)",1)
        for f in item.get("files",[]):
            name=f.get("url","").rsplit("/",1)[-1]
            if f.get("recommended") or not safe_release(f.get("url"),item.get("repository","")):
                continue
            label=("↓ تنزيل Setup EXE (تثبيت اختياري)" if name=="ProTech_Windows_Care_Installer_v3.3.1.exe"
                   else "↓ تنزيل Portable ZIP" if name=="ProTech_Windows_Care_Portable.zip" else None)
            if label is None:
                raise ValueError("Unexpected Windows Care download: "+name)
            links+='<a class="button care-download-option" href="'+esc(f["url"])+'" target="_blank" rel="noopener noreferrer">'+label+'</a>'
    if slug in ("stone","quotes","care") and preferred:
        links+='<span class="stone-release-pending">نسخة Beta تجريبية غير موقّعة رقميًا. قد يظهر تحذير Windows SmartScreen؛ تحقّق من SHA-256.</span>'
    verified={}
    if preferred and (ROOT/"assets"/"release-facts.json").is_file():
        store=json.loads((ROOT/"assets"/"release-facts.json").read_text(encoding="utf-8"))
        release_fact=store.get("releases",{}).get(slug,{})
        if release_fact.get("version")==item.get("version") and release_fact.get("repository")==item.get("repository"):
            verified=next((x for x in release_fact.get("assets",[])
                           if x["url"]==preferred["url"] and x["bytes"]==preferred["bytes"]),{})
            if verified:
                verified={**verified,"published_at":release_fact["published_at"]}
    if preferred and verified.get("sha256") and re.fullmatch(r"[0-9a-f]{64}",verified["sha256"]):
        release_details=(
          '<section class="more release-facts">'
          '<h2>تحميل النسخة التجريبية والتحقق منها</h2>'
          '<p>حالة الإصدار: <strong>Beta / Preview</strong>. '
          'تاريخ النشر: '+esc(verified["published_at"][:10])+
          '. حجم ملف التحميل: '+str(round(preferred["bytes"]/1048576,1))+' MB.</p>'
          '<p>بصمة SHA-256 الصادرة من بيانات GitHub Releases:</p>'
          '<pre><code dir="ltr">'+esc(verified["sha256"])+'</code></pre>'
          + '</section>'
        )
    elif preferred:
        release_details='<section class="more"><h2>معلومات الإصدار</h2><p>النسخة Beta متاحة عبر GitHub، ولم نتحقق من بصمة SHA-256 رقمية لعرضها حاليًا.</p></section>'
    else:
        release_details='<section class="more"><h2>حالة الإتاحة</h2><p>لا يتوفر ملف تثبيت عام مؤكَّد لهذا البرنامج حاليًا؛ تابع حالة المشروع في مستودعه عند نشره.</p></section>'

    if slug=="astool" and preferred:
        links+='<span class="muted">Setup.exe · ويندوز 11 (64 بت) · إصدار تجريبي غير موقّع</span>'
        release_details=release_details.replace('<section class=', '<section id="setup-beta8" class=', 1)
        release_details+=astool_download_options(item)

    if slug == 'windows-ready' and preferred:
        checksum_url=item.get('checksum','')
        if safe_release(checksum_url,item.get('repository','')):
            release_details+='<p><a href="'+esc(checksum_url)+'" rel="noopener noreferrer">ملف بصمة SHA-256 الرسمي</a></p>'

    intent = PROGRAM_SEARCH_INTENTS[slug]
    info = "Beta / Preview" if preferred else "مستودع منشور بلا تنزيل" if status else "قريبًا"
    keywords = ", ".join([title, "الغد الرقمي", "ProTech", platform, str(product.get("category", ""))])
    meta = f'{"تنزيل " if preferred else ""}{title}، {intent} من ProTech (بروتك) على الغد الرقمي. {desc} الحالة: {info}.'
    if slug == 'windows-ready':
        meta = 'نسخة محمولة من ProTech لتجهيز ويندوز 11. اختر البرامج الأساسية ونزّلها من مصادرها الرسمية، وراجع قائمة التنزيل قبل البدء.'
    by_id = {p["id"]: p for p in (products or [])}
    related_items = "".join(
        f'<li><a href="../{rid}/">{esc(by_id[rid]["title"])} — {esc(PROGRAM_SEARCH_INTENTS.get(rid, "تطبيق إدارة المصاريف والميزانية للأندرويد"))}</a></li>'
        for rid in RELATED_PROGRAMS.get(slug, []) if rid in by_id)
    related_html = (f'<section class="more"><h2>برامج ذات صلة من ProTech</h2><ul class="features">{related_items}</ul></section>'
                    if related_items else "")
    content = f"""
      <div class="breadcrumbs"><a href="../../">الغد الرقمي</a> / <a href="../">برامج ProTech</a> / {esc(title)}</div>
      <div class="product-layout">
        <section>
          <span class="eyebrow">PROTECH SOFTWARE / {esc(product.get("category", "برامج"))}</span>
          <h1>{esc(title)}</h1>
          <p class="hero-desc">{esc(desc)}</p>
          <p class="program-purpose">من يبحث عن {esc(intent)} يمكنه هنا التعرف على ميزات {esc(title)} وحالة إصداره الفعلية وروابطه الرسمية، دون عرض نسخ غير متاحة.</p>
          <div class="chips"><span>{esc(info)}</span><span>{esc(platform)}</span><span>الإصدار: {esc(product.get("version", "غير محدد"))}</span></div>
          <p class="long-description">{esc(details)}</p>

          <section class="more search-use-cases">
            <h2>ماذا ينجز {esc(title)}؟</h2>
            <p>صُممت صفحة البرنامج لتجيب بوضوح عن الاستخدامات التي يبحث عنها المستخدم قبل التنزيل أو طلب الدعم.</p>
            <ul class="features">{use_case_html}</ul>
          </section>
          <h2>مميزات {esc(title)}</h2>
          <ul class="features">{feature_html}</ul>
          <div class="actions">{links}</div>
          {release_details}
          {program_documentation(product)}
          <section class="more">
            <h2>متطلبات التشغيل</h2>
            <p>المنصات المعلنة: {esc(platform)}. تحقق من صفحة الإصدار الرسمية لمعرفة توافق الإصدار مع جهازك؛ لم يتم تأكيد الحد الأدنى لإصدارات النظام هنا.</p>
          </section>
          <section class="more">
            <h2>الأسئلة الشائعة</h2>
            <details><summary>هل النسخة جاهزة للاستخدام النهائي؟</summary>
              <p>{"الإصدار الحالي تجريبي (Beta/Preview)، وليس إصدارًا مستقرًا معتمدًا." if preferred else "لا يتوفر تنزيل عام موثَّق حاليًا."}</p></details>
            <details><summary>من أين أحمل البرنامج؟</summary>
              <p>{"اتبع رابط GitHub Releases المعروض أعلاه وتحقق من اسم الملف قبل تشغيله." if preferred else "انتظر نشر رابط الإصدار العام عبر صفحة المشروع الرسمية."}</p></details>
            <details><summary>كيف أتحقق من سلامة الملف؟</summary>
              <p>قارن قيمة SHA-256 عندما تتوفر، واطّلع على <a href="../../security/">إرشادات الأمان والتوقيع الرقمي</a>.</p></details>
          </section>
        </section>
        <aside><img class="cover" width="960" height="540" src="../../{esc(image)}" alt="رسم توضيحي لبرنامج {esc(title)}"><p>الصورة توضيحية وليست لقطة فعلية من التطبيق.</p></aside>
      </div>
      {related_html}
      <section class="more"><h2>استكشف برامجنا الأخرى</h2><p>تصفح <a href="../">جميع برامج ProTech</a>، أو تابع <a href="../../news/">أخبار التقنية</a> و<a href="../../free-windows-tools/">برامج Windows المجانية</a>.</p></section>
    """
    app_schema = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": title,
        "description": desc,
        "url": canonical,
        "image": DOMAIN + "/" + image,
        "publisher": {"@type": "Organization", "name": "ProTech", "alternateName": ["Pro Tech", "بروتك"], "url": DEVELOPER_URL},
        "operatingSystem": platform,
        "applicationCategory": "BusinessApplication" if slug in {"stone", "marble", "reports", "hr", "porcelain", "quotes"} else "UtilitiesApplication",
        "featureList": features[:5],
        "inLanguage": "ar",
        "keywords": use_cases,
    }
    if product.get("version") and product["version"] != "—":
        app_schema["softwareVersion"] = product["version"]
    if preferred:
        app_schema["downloadUrl"] = preferred["url"]
    if safe_repo(repo):
        app_schema["sameAs"] = repo
    target = PAGES_DIR / slug / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    from site_review_phase12 import arrange_program
    html=page(title=(f"{title} — {intent}" if slug == "protech-music"
                                  else f"{title} — {intent} | ProTech"),
        description=meta, canonical=canonical, content=content,
        schema=app_schema, asset_prefix="../../")
    target.write_text(arrange_program(html,item,False),encoding="utf-8",newline="\n")


def catalog_artwork(product: dict, *, first=False) -> str:
    loading = 'loading="eager" fetchpriority="high"' if first else 'loading="lazy"'
    image=product.get("preview","")
    if not re.fullmatch(r"assets/previews/[a-z0-9-]+\.(?:svg|png)",image) or not (ROOT/image).is_file():
        raise ValueError("Missing program artwork: "+str(image))
    return (f'<a class="directory-program-art" href="{esc(product["id"])}/" aria-label="{esc(product["title"])}">'
            f'<img src="/{esc(image)}" alt="{esc(product.get("previewAlt") or product["title"])}" '
            f'width="960" height="540" {loading} decoding="async"></a>')


def render_catalog(products: list, downloads: dict) -> None:
    items = []
    products=rank_products(products,downloads)
    for product in products:
        slug = product["id"]
        name = product["title"]
        category = product.get("category", "")
        state = ("متاح للتنزيل" if product["status"] == "published" else "منشور" if product["status"] == "public" else "قريبًا جدًا")
        item=downloads.get(slug,{})
        preferred=next((x for x in item.get("files",[]) if x.get("recommended") and
                        safe_release(x.get("url",""),item.get("repository",""))),None)
        link=('<a class="button" href="'+esc(preferred["url"])+'" rel="noopener noreferrer" target="_blank">↓ تنزيل مباشر</a>'
              if preferred else '' if product['status']=='published' else '<span class="muted">التنزيل قريبًا</span>')
        link='<div class="directory-actions"><a class="program-details" href="'+esc(slug)+'/">تفاصيل</a>'+link+'</div>'
        if slug in ("stone","quotes","care") and preferred:
            link+='<p class="muted">Beta · مُثبّت Windows غير موقّع رقميًا. تحقق من SHA-256 قبل الاستخدام.</p>'
        items.append(f'<article class="directory-card">{catalog_artwork(product, first=not items)}<h2><a href="{esc(slug)}/">{esc(name)}</a></h2><p>{esc(product.get("description", ""))}</p><span>{esc(category)} · {esc(state)}</span>{link}</article>')
    text = f"""<div class="breadcrumbs"><a href="../">الغد الرقمي</a> / برامج ProTech</div>
      <span class="eyebrow">ALGHAD DIGITAL / PROTECH SOFTWARE</span>
      <h1>برامج برو تك (ProTech) على الغد الرقمي</h1>
      <p class="hero-desc">تصفح أسماء البرامج ووصفها ومميزاتها وروابط التنزيل الرسمية عند توفرها. تظهر البرامج قيد التطوير بحالة «قريبًا جدًا» دون تحميل غير موثق.</p>
      <div class="directory-grid">{''.join(items)}</div>"""
    schema = {"@context": "https://schema.org", "@type": "CollectionPage",
        "name": "برامج ProTech | الغد الرقمي",
        "url": DOMAIN + "/programs/",
        "mainEntity": {"@type": "ItemList", "itemListElement": [
            {"@type":"ListItem","position":i+1,"url":DOMAIN+"/programs/"+p["id"]+"/","name":p["title"]} for i,p in enumerate(products)
        ]}}
    target = PAGES_DIR / "index.html"
    target.write_text(page(title="برامج ProTech | الغد الرقمي — تحميل برامج Windows وAndroid",
        description="تصفح برامج ProTech على موقع الغد الرقمي: Download Anything PRO وProTech HR وKitchen CAD Pro وبرامج Windows وAndroid الأخرى.",
        canonical=DOMAIN+"/programs/", content=text, schema=schema), encoding="utf-8", newline="\n")


def render_windows_office() -> None:
    """Publish verified Microsoft CDN installation-image download buttons."""
    url = DOMAIN + "/windows-office/"
    title = "برامج الويندوز والاوفيس"
    description = (
        "روابط Microsoft الرسمية لتنزيل Windows 10 ISO، وتنزيل Windows 11 ISO وOffice IMG بالعربية والإنجليزية."
    )
    content = (
        '<div class="breadcrumbs"><a href="../">الغد الرقمي</a> / '+title+'</div>'
        '<span class="eyebrow">WINDOWS &amp; OFFICE / MICROSOFT DIRECT MEDIA</span>'
        '<h1>'+title+'</h1>'
        '<p class="hero-desc">روابط Microsoft الرسمية: صفحات Windows 10 ISO، وتنزيل ملفات Windows 11 وOffice مباشرة.</p>'
        + render_software_sources("ar")
    )
    schema = {
        "@context":"https://schema.org", "@type":"CollectionPage",
        "name":title, "url":url, "inLanguage":"ar",
        "about":["Microsoft Windows","Microsoft Office"],
    }
    output = ROOT / "windows-office" / "index.html"
    output.parent.mkdir(parents=True,exist_ok=True)
    html = page(
        title=title+" | الغد الرقمي", description=description,
        canonical=url, content=content, schema=schema,
    )
    html = html.replace("</head>",
        '<link rel="stylesheet" href="/assets/microsoft-direct.css?v=1">\n</head>', 1)
    output.write_text(html,encoding="utf-8",newline="\n")

from arabic_coverage import has_arabic_headline

def translated_article_html(item: dict, url: str) -> str:
    """Use a translated headline when verified; retain original for transparency."""
    original = str(item.get("title", ""))
    translated = (
        item.get("translation_status") == "machine"
        and isinstance(item.get("title_ar"), str)
        and len(item["title_ar"]) >= 4
    )
    title = item["title_ar"] if translated else original
    language = "ar" if translated else ("en" if item.get("language") == "en" else "ar")
    result = ('<h2><a lang="' + language + '" dir="auto" '
              'rel="noopener noreferrer" target="_blank" href="' + esc(url) + '">'
              + esc(title) + ' ↗</a></h2>')
    if translated:
        result += ('<p class="original-news-title" lang="en" dir="ltr">'
                   + esc(original) + '</p><p class="translation-disclaimer">'
                   + "ترجمة آلية من الغد الرقمي، والعنوان الأصلي أعلاه للمراجعة."
                   + '</p>')
    elif item.get("translation_status") == "unavailable":
        result += ('<p class="translation-disclaimer">'
                   + "الترجمة العربية غير متاحة، ويظهر العنوان الأصلي."
                   + '</p>')
    return result


def render_news(news: dict) -> None:
    # Show a source-balanced selection before the mixed news stream; no duplicates.
    top_path=Path(__file__).resolve().parents[1]/"assets/top5-news.json"
    topics=json.loads(top_path.read_text(encoding="utf8")).get("topics",{})
    all_articles = rank_news([item for item in news.get("articles", []) if has_arabic_headline(item)],news.get("generated_at"),topics)
    top_five_articles = publisher_highlights(all_articles, each=2)
    priority_urls = {item["url"] for item in top_five_articles}

    def render_card(item: dict) -> str:
        title, url = item.get("title", ""), item.get("url", "")
        if not title or not re.fullmatch(r"https://[^\s<>\"']+", url or ""):
            return ""
        return (
            '<article class="directory-card news-article">' + news_art(item) + '<span>'
            + esc(item.get("source_name", "")) + " · "
            + esc(item.get("published_at", "")[:10]) + " · "
            + esc(item.get("category", "")) + "</span>"
            + translated_article_html(item, url) + "</article>"
        )

    global_items = [render_card(item) for item in top_five_articles]
    items = [render_card(item) for item in all_articles if item.get("url") not in priority_urls]
    global_items = [html for html in global_items if html]
    items = [html for html in items if html]
    global_headlines = ""
    if global_items:
        global_headlines = (
            '<section class="global-tech-headlines" aria-labelledby="global-tech-headlines-title">'
            '<h2 id="global-tech-headlines-title">أبرز الأخبار العالمية المترجمة</h2>'
            '<p>عناوين مختارة وفق الحداثة والأهمية التقنية من المواقع العالمية الخمسة. '
            'الترجمة آلية عند توفرها، ويظهر الناشر الأصلي وتاريخ النشر ورابط المقال.</p>'
            '<div class="directory-grid news-grid">' + "".join(global_items) + '</div></section>'
        )
    global_ids=("theverge","techcrunch","arstechnica","wired","engadget")
    global_sources=[s for sid in global_ids for s in news.get("sources",[]) if s["id"]==sid]
    directory='<section class="global-tech-sources" aria-label="مصادر الأخبار التقنية العالمية">'
    directory+='<h2>أبرز خمسة مصادر تقنية عالمية</h2>'
    directory+='<p>عناوين مختصرة مترجمة إلى العربية عند توفرها، مع رابط للمقال الأصلي. المصدر قد يظهر حتى عند تعذر جلب خلاصته مؤقتًا.</p>'
    directory+='<nav class="global-tech-source-links" aria-label="روابط مصادر التقنية العالمية">'
    for item in global_sources:
        directory+='<a href="'+esc(item["url"])+'" target="_blank" rel="noopener noreferrer">'+esc(item["name"])+' ↗</a>'
    directory+='</nav></section>'
    text = f"""<div class="breadcrumbs"><a href="../">الغد الرقمي</a> / الأخبار التقنية</div>
      <span class="eyebrow">TECH NEWS / ARABIC SOURCES</span>
      <h1>آخر الأخبار التقنية والتكنولوجيا</h1>
      <p class="hero-desc">عناوين أخبار التقنية من مواقع عربية موثوقة، تتجدد عند نجاح عملية التحديث اليومي. نعرض العنوان والمصدر والتاريخ فقط؛ الخبر الكامل محفوظ لناشره الأصلي.</p>
      <p class="updated">آخر تحديث بيانات: {esc(news.get("generated_at", "")[:16].replace("T"," "))} UTC</p>
      {directory}
      {global_headlines}
      <h2 class="global-other-news-title">بقية الأخبار التقنية من المصادر المعتمدة</h2>
      <div class="directory-grid news-grid">{''.join(items) if items else '<p>الأخبار غير متاحة حاليًا، يرجى مراجعة المصادر مباشرة.</p>'}</div>"""
    schema = {"@context":"https://schema.org","@type":"CollectionPage",
        "name":"آخر الأخبار التقنية العربية | الغد الرقمي","url":DOMAIN+"/news/"}
    out = ROOT/"news"/"index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(title="آخر الأخبار التقنية العربية اليوم | الغد الرقمي — Alghad Digital",
        description="آخر أخبار الذكاء الاصطناعي والأمن السيبراني والهواتف والتكنولوجيا العربية، مع روابط المصادر الأصلية والتحديث اليومي على موقع الغد الرقمي.",
        canonical=DOMAIN+"/news/",content=text,schema=schema), encoding="utf-8", newline="\n")


def render_industry(data: dict, topic: str) -> None:
    mapping={
      "ai":("ai-news","أخبار الذكاء الاصطناعي الرسمية","ChatGPT وOpenAI وClaude وDeepSeek وGemini",
            "أخبار الذكاء الاصطناعي من OpenAI وGoogle وغيرها، مع روابط المصدر الرسمي وتاريخ نشر الخبر."),
      "companies":("tech-companies","أخبار الشركات التقنية الكبرى","NVIDIA وAMD وApple وSamsung وHuawei",
            "أحدث أخبار شركات NVIDIA وAMD وApple وSamsung وGoogle وMicrosoft، وأخبار الشركات من مصادرها الرسمية."),
      "cars":("cars","أخبار السيارات والتقنيات الحديثة","Toyota وHonda وPorsche وSubaru",
            "عناوين أخبار السيارات الجديدة والكهربائية والقيادة الذكية من المواقع الرسمية لشركات السيارات.")
    }
    slug,title,brands,description=mapping[topic]
    canonical=DOMAIN+"/"+slug+"/"
    content_data=data["topics"][topic]
    news=[]
    for item in [row for row in content_data["articles"] if has_arabic_headline(row)][:18]:
        link=item["url"]
        assert link.startswith("https://") and item["official"] is True
        news.append(
            '<article class="directory-card news-article">' + news_art(item) + '<span>'
            + esc(item["source_name"]) + " · "
            + esc(item["published_at"][:10]) + " · "
            + "مصدر رسمي</span>"
            + translated_article_html(item, link) + "</article>"
        )
    sites=[]
    for source in data["sources"]:
        if topic not in source["topics"]:continue
        text=source["name"]+("" if source["feed_available"] else " (رابط متابعة فقط)")
        sites.append('<a href="'+esc(source["url"])+'" target="_blank" rel="noopener noreferrer">'+esc(text)+" ↗</a>")
    body=f"""<div class="breadcrumbs"><a href="../">الغد الرقمي</a> / {esc(title)}</div>
      <span class="eyebrow">OFFICIAL NEWSROOM HEADLINES / ALGHAD DIGITAL</span>
      <h1>{esc(title)}</h1>
      <p class="hero-desc">{esc(description)} نحتفظ بالعناوين بلغتها الأصلية؛ قراءة التفاصيل تتم عبر موقع الناشر.</p>
      <p class="updated">آخر فحص للخلاصات: {esc(data["generated_at"][:16].replace("T"," "))} UTC</p>
      <div class="directory-grid news-grid">{''.join(news) if news else '<p>لا تتوفر أخبار حديثة مؤكدة لهذا القسم حاليًا.</p>'}</div>
      <section class="more"><h2>غرف الأخبار والمصادر الرسمية</h2>
      <p>المصادر التي لا تتوفر منها تغذية RSS معتمدة تظهر كرابط متابعة، دون اختلاق أخبار أو نسبها إلى الشركة.</p>
      <nav class="industry-static-source-list" aria-label="روابط المصادر الرسمية">{' '.join(sites)}</nav></section>
      <section class="more"><h2>أقسام إخبارية أخرى</h2>
      <p><a href="../ai-news/">أخبار الذكاء الاصطناعي</a> · <a href="../tech-companies/">أخبار الشركات التقنية</a> ·
      <a href="../cars/">أخبار السيارات</a> · <a href="../news/">الأخبار التقنية العربية</a></p></section>
    """
    schema={"@context":"https://schema.org","@type":"CollectionPage",
        "name":title,"description":description,
        "url":canonical,"inLanguage":"ar"}
    out=ROOT/slug/"index.html"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(page(title=title+" | الغد الرقمي — Alghad Digital",
        description=description+" "+brands,
        canonical=canonical,content=body,schema=schema),
        encoding="utf-8",newline="\n")


def render_brand(products: list[dict], downloads: dict) -> None:
    cards=[]
    public_downloads=0
    for product in products:
        slug=product["id"]
        title=str(product["title"])
        intent=PROGRAM_SEARCH_INTENTS[slug]
        item=downloads.get(slug,{})
        released=product["status"]=="public"
        has_download=released and safe_release(item.get("release"),item.get("repository",""))
        if has_download:
            availability="إصدار Beta/Preview متاح للتنزيل"
            public_downloads+=1
        elif released:
            availability="المستودع منشور؛ لا يوجد تنزيل عام مؤكد"
        else:
            availability="قيد التطوير — قريبًا"
        preferred=next((x for x in item.get("files",[]) if x.get("recommended") and
                        safe_release(x.get("url",""),item.get("repository",""))),None)
        action=('<a class="button" href="'+esc(preferred["url"])+'" target="_blank" rel="noopener noreferrer">↓ تنزيل مباشر</a>'
                if preferred else '<span class="muted">التنزيل قريبًا</span>')
        cards.append(
            '<article class="directory-card brand-product-card">'

            +'<h2><a href="../programs/'+esc(slug)+'/">'+esc(title)+'</a></h2>'
            +'<p>'+esc(intent)+'</p>'
            +'<p class="brand-product-status">'+esc(availability)+'</p>'
            +'<div class="brand-card-actions"><a class="program-details" href="../programs/'+esc(slug)+'/">تفاصيل</a>'+action+'</div>'
            +'</article>'
        )
    expected_public_downloads = sum(
        1 for product in products
        if product["status"] == "public"
        and safe_release(
            downloads.get(product["id"], {}).get("release"),
            downloads.get(product["id"], {}).get("repository", ""),
        )
    )
    assert len(cards) == len(products) and public_downloads == expected_public_downloads
    body=f"""<div class="breadcrumbs"><a href="../">الغد الرقمي</a> / برو تك</div>
      <span class="eyebrow">PRO TECH / PROTECH SOFTWARE</span>
      <h1>برو تك (ProTech) — برامج الغد الرقمي</h1>
      <p class="hero-desc">برو تك (ProTech)، ويُكتب أيضًا «بروتك» أو Pro Tech، هو مطوّر البرامج التي يعرضها موقع الغد الرقمي (Alghad Digital). تتخصص المشاريع في إدارة الأعمال والتصميم والإنتاجية وتطبيقات Windows وAndroid.</p>
      <section class="more"><h2>أين أجد الموقع الرسمي؟</h2>
      <p>الموقع الرسمي للبرامج هو <a href="../">alghad.digital — الغد الرقمي</a>. ولمن يبحث بعبارة «جيل الغد» للوصول إلى برامج Pro Tech: الاسم المعتمد للموقع هو «الغد الرقمي» وعنوانه <strong>alghad.digital</strong>، ولا توجد حاجة للانتقال إلى نطاق آخر.</p>
      <p>يمكنك الاطلاع على <a href="https://github.com/Abdealmalk007" target="_blank" rel="noopener noreferrer">حساب GitHub المرتبط بالمطور</a>، ومقارنة الإصدارات وملفات التنزيل المعتمدة على صفحات البرامج الرسمية.</p></section>
      <section class="more"><h2>برامج ProTech للأعمال والتصميم والإنتاجية</h2>
      <p>تُعرض البرامج حسب حالتها الفعلية: ثمانية برامج لها ملفات تنزيل Beta/Preview مؤكدة، ومشروع واحد قيد التطوير. لا يعني نشر ملف تجريبي أنه إصدار مستقر.</p>
      <div class="directory-grid brand-products">{''.join(cards)}</div></section>
      <section class="more"><h2>برامج للأعمال والأفراد</h2>
      <p>تخدم بعض مشاريع ProTech المصانع والمعارض وفرق التصميم والإدارة، بما فيها برامج الرخام والموارد البشرية والتقارير وتصميم المطابخ. كما توجد مشاريع للأفراد مثل Download Anything PRO وأدوات Windows، مع توضيح حالة التطوير لكل مشروع.</p>
      <p>للتعرّف على آخر النسخ المتاحة، افتح <a href="../#downloads">قسم التنزيلات الرسمية</a> أو اقرأ <a href="../security/">إرشادات التحقق من SHA-256</a>.</p></section>
      <section class="more"><h2>تواصل مع مطور ProTech</h2>
      <p>للاستفسار عن أحد البرامج أو دعم التثبيت: <a href="mailto:admin@alghad.digital">admin@alghad.digital</a>. البريد المعروض هو وسيلة التواصل الحالية، ولا ندّعي امتلاك عنوان بريد على نطاق الموقع لم يتم إعداده.</p></section>"""
    body = body.replace(
      "</h1>",
      '</h1><section class="more" lang="en" dir="ltr">'
      '<h2>Founder</h2><p>' + esc(FOUNDER_CREDIT) + '</p></section>',
      1,
    )
    schema={
      "@context":"https://schema.org",
      "@type":"AboutPage",
      "name":"برو تك (ProTech) — مطوّر برامج الغد الرقمي",
      "url":DEVELOPER_URL,
      "inLanguage":"ar",
      "mainEntity":{
        "@type":"Organization",
        "@id":DOMAIN+"/#protech",
        "name":"ProTech",
        "founder": FOUNDER_PERSON,
        "alternateName":["Pro Tech","برو تك","بروتك"],
        "url":DEVELOPER_URL,
        "logo":DOMAIN+"/icon-512.png",
        "sameAs":["https://github.com/Abdealmalk007"]
      }
    }
    out=ROOT/"protech"/"index.html"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(page(
      title="برو تك (ProTech) — مطوّر برامج إدارة الأعمال والتصميم | الغد الرقمي",
      description="ProTech أو Pro Tech (بروتك): المطور الرسمي لبرامج الرخام والمطابخ والموارد البشرية والتقارير وأدوات Windows وAndroid على موقع الغد الرقمي alghad.digital.",
      canonical=DEVELOPER_URL,content=body,schema=schema
    ),encoding="utf-8",newline="\n")


def render_tools(tools: dict) -> None:
    items = []
    for tool in tools.get("items", []):
        url=tool.get("url","")
        if not url.startswith("https://"):continue
        items.append(f"""<article class="directory-card tool-card">
            <img width="960" height="540" loading="lazy" src="../{esc(tool.get('image',''))}?v=vendor-1" alt="الأيقونة الأصلية لبرنامج {esc(tool.get('name',''))}">
            <h2>{esc(tool.get('name',''))}</h2><p>{esc(tool.get('description',''))}</p>
            <span>{esc(tool.get('license',''))} · {esc(tool.get('category',''))}</span>
            <p><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">الموقع الرسمي وتحميل البرنامج ↗</a></p></article>""")
    text = f"""<div class="breadcrumbs"><a href="../">الغد الرقمي</a> / برامج Windows</div>
      <span class="eyebrow">FREE WINDOWS TOOLS</span>
      <h1>أفضل برامج Windows المجانية والمفيدة</h1>
      <p class="hero-desc">أدوات Windows موصى بتجربتها من مواقعها الرسمية، منها Rufus وVentoy وEverything وVLC وMicrosoft PowerToys. تراخيص البرامج تختلف، وبعضها مجاني للاستخدام غير التجاري فقط. الأيقونات الأصلية تُعرض للتعريف فقط وحقوقها لأصحابها.</p>
      {software_hub_nav("ar")}
      <div class="directory-grid vendor-tool-grid">{''.join(items)}</div>"""
    schema={"@context":"https://schema.org","@type":"CollectionPage",
        "name":"أفضل برامج ويندوز المجانية | الغد الرقمي","url":DOMAIN+"/free-windows-tools/"}
    out=ROOT/"free-windows-tools"/"index.html"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(page(title="أفضل برامج Windows المجانية | الغد الرقمي — تحميل رسمي",
        description="أدوات Windows مجانية ومفيدة: Everything، Rufus، Ventoy، IrfanView، VLC، File Converter، FDM، Microsoft PowerToys، Concat مع شرح وروابط رسمية.",
        canonical=DOMAIN+"/free-windows-tools/",content=text,schema=schema),encoding="utf-8",newline="\n")


def update_home(products: list) -> None:
    path=ROOT/"index.html"
    html_text=path.read_text(encoding="utf-8")
    def replace(pattern: str,replacement: str) -> None:
        nonlocal html_text
        html_text,count=re.subn(pattern, lambda _:replacement, html_text, count=1, flags=re.S)
        if count != 1:raise RuntimeError("Could not find unique homepage SEO target: "+pattern[:70])

    replace(r'<title>.*?</title>',
        '<title>الغد الرقمي | برامج Pro Tech (بروتك) للأعمال والتصميم</title>')
    replace(r'<meta name="description" content="[^"]*">',
        '<meta name="description" content="الغد الرقمي (Alghad Digital) يعرض برامج Pro Tech وبروتك للأعمال والرخام والمطابخ. لمن يبحث عن جيل الغد: الموقع الرسمي alghad.digital.">')
    replace(r'<meta property="og:title" content="[^"]*">',
        '<meta property="og:title" content="الغد الرقمي — برامج ProTech | Alghad Digital">')
    replace(r'<meta property="og:description" content="[^"]*">',
        '<meta property="og:description" content="الموقع الرسمي لبرامج Pro Tech وبروتك على الغد الرقمي، مع روابط التنزيل المعتمدة ومشاريع التصميم والإدارة.">')
    social_meta = f"""<!-- SOCIAL PREVIEW START -->
  <meta property="og:image" content="{SOCIAL_IMAGE}">
  <meta property="og:image:secure_url" content="{SOCIAL_IMAGE}">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Alghad Digital — ProTech Software">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="الغد الرقمي | برامج Pro Tech">
  <meta name="twitter:description" content="الغد الرقمي: برامج Pro Tech وبروتك للأعمال والتصميم.">
  <meta name="twitter:image" content="{SOCIAL_IMAGE}">
<!-- SOCIAL PREVIEW END -->"""
    if "<!-- SOCIAL PREVIEW START -->" in html_text:
        replace(r"<!-- SOCIAL PREVIEW START -->.*?<!-- SOCIAL PREVIEW END -->", social_meta)
    else:
        replace(r"</head>", social_meta + "\n</head>")

    if 'class="hub-legacy-nav"' not in html_text:
        replace(r'<div class="windows-tools-toolbar">', software_hub_nav("ar")+'<div class="windows-tools-toolbar">')
    card_labels = {"hr": "إدارة الموارد البشرية والموظفين — ProTech HR",
                   "smart-excel": "تحليل بيانات Excel — SmartExcelAnalyzer",
                   "astool": "إدارة المركبات والسائقين — أسطول ASTOOL"}
    cards = ''.join(f'<a href="programs/{esc(p["id"])}/">{esc(card_labels.get(p["id"],p["title"]))}</a>' for p in products)
    if (ROOT/"programs/masareef/index.html").is_file():
        cards += '<a href="programs/masareef/">تنظيم المصاريف الشخصية — مصاريف بلس</a>'
    directory = f"""<!-- SEO DIRECTORY START -->
    <section class="seo-home-directory" aria-labelledby="seo-directory-title">
      <div class="shell">
        <span class="section-kicker">PROTECH / SOFTWARE INDEX</span>
        <h2 id="seo-directory-title">برامج برو تك من الغد الرقمي</h2>
        <p>الغد الرقمي (Alghad Digital) يعرض برامج برو تك (ProTech) لويندوز وأندرويد. تعرّف على البرامج وروابط الإصدارات المتاحة على الموقع الرسمي alghad.digital، المعروف سابقًا باسم «جيل الغد».</p>
        <nav class="seo-directory-links" aria-label="صفحات برامج ProTech">
          {cards}
        </nav>
        <div class="seo-directory-extras"><a href="protech/">تعرّف على برو تك (ProTech)</a><a href="programs/">جميع البرامج</a><a href="news/">أخبار التقنية</a><a href="ai-news/">أخبار الذكاء الاصطناعي</a><a href="tech-companies/">أخبار الشركات</a><a href="cars/">أخبار السيارات</a><a href="free-windows-tools/">برامج Windows المجانية</a><a href="windows-office/">برامج الويندوز والاوفيس</a></div>
      </div>
    </section>
<!-- SEO DIRECTORY END -->"""
    if "<!-- SEO DIRECTORY START -->" in html_text:
        replace(r"<!-- SEO DIRECTORY START -->.*?<!-- SEO DIRECTORY END -->", directory)
    else:
        replace(r"</main>",directory+"\n</main>")
    organization={
      "@context":"https://schema.org",
      "@graph":[
        {
          "@type":"Organization",
          "@id":DOMAIN+"/#protech",
          "name":"ProTech",
          "alternateName":["Pro Tech","برو تك","بروتك"],
          "url":DEVELOPER_URL,
          "description":"مطور برامج إدارة الأعمال والتصميم وتطبيقات Windows وAndroid.",
          "logo":DOMAIN+"/icon-512.png",
          "email":"admin@alghad.digital",
          "sameAs":["https://github.com/Abdealmalk007"]
        },
        {
          "@type":"WebSite",
          "@id":DOMAIN+"/#website",
          "name":"الغد الرقمي",
          "alternateName":["Alghad Digital","alghad.digital"],
          "url":DOMAIN+"/",
          "inLanguage":"ar",
          "description":"الموقع الرسمي لبرامج ProTech وروابط الإصدارات المتاحة وأخبار التقنية.",
          "publisher":{"@id":DOMAIN+"/#protech"}
        }
      ]}
    script = "<!-- SEO JSONLD START -->"+schema_script(organization)+"<!-- SEO JSONLD END -->"
    if "<!-- SEO JSONLD START -->" in html_text:
        replace(r"<!-- SEO JSONLD START -->.*?<!-- SEO JSONLD END -->",script)
    else:
        replace(r"</head>", script+"\n</head>")
    # Schema must always match real, visible FAQ questions and answers.
    faq_match = re.search(
        r'<section class="faq-section[^"]*"\s+id="faq".*?</section>',
        html_text, flags=re.S,
    )
    if faq_match is None:
        raise RuntimeError("Homepage visible FAQ is missing")
    qa_list = re.findall(
        r'<details>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>',
        faq_match.group(0), flags=re.S,
    )
    if not 3 <= len(qa_list) <= 12:
        raise RuntimeError("Unexpected FAQ entry count")
    faq_entities = []
    for question_html, answer_html in qa_list:
        question = unescape(re.sub(r'<[^>]*>', ' ', question_html)).replace('+', ' ')
        answer = unescape(re.sub(r'<[^>]*>', ' ', answer_html))
        question = re.sub(r'\s+', ' ', question).strip()
        answer = re.sub(r'\s+', ' ', answer).strip()
        if len(question) < 15 or len(answer) < 30:
            raise RuntimeError("FAQ entry is too short for accurate structured data")
        faq_entities.append({
            "@type": "Question",
            "name": question,
            "acceptedAnswer": {"@type": "Answer", "text": answer},
        })
    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": faq_entities,
    }
    faq_script = (
        "<!-- FAQ JSONLD START -->"
        + schema_script(faq_schema)
        + "<!-- FAQ JSONLD END -->"
    )
    if "<!-- FAQ JSONLD START -->" in html_text:
        replace(r"<!-- FAQ JSONLD START -->.*?<!-- FAQ JSONLD END -->", faq_script)
    else:
        replace(r"</head>", faq_script + "\n</head>")
    path.write_text(html_text,encoding="utf-8",newline="\n")


def update_sitemap(products: list) -> None:
    urls=["/","/programs/","/news/","/top-5/","/free-windows-tools/","/ai-news/","/tech-companies/","/cars/","/about/","/security/","/privacy/","/protech/"]+[
        "/programs/"+p["id"]+"/" for p in products]+["/windows-office/"]
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    top=ET.Element(f"{{{ns}}}urlset")
    for url in urls:
        element=ET.SubElement(top,f"{{{ns}}}url")
        ET.SubElement(element,f"{{{ns}}}loc").text=DOMAIN+url
        if url.startswith("/programs/"):
            ET.SubElement(element,f"{{{ns}}}lastmod").text=PROGRAM_CONTENT_LASTMOD
    tree=ET.ElementTree(top)
    ET.indent(tree,space="  ")
    tree.write(ROOT/"sitemap.xml",encoding="utf-8",xml_declaration=True)
    (ROOT/"robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: "+DOMAIN+"/sitemap-index.xml\nSitemap: "+DOMAIN+"/software/sitemap.xml\nSitemap: "+DOMAIN+"/sitemap.xml\n",encoding="utf-8")
    print("SITEMAP_URLS="+str(len(urls)))


def program_documentation(product: dict, english: bool = False) -> str:
    """Publish factual support and rights information without claiming an MCP server."""
    public = product["status"] == "public"
    repo = product.get("github", "")
    if english:
        license_text = (
            'All Rights Reserved for the current ProTech-owned source. Written permission is required for use, copying, modification or distribution. '
            'Earlier releases published under MIT retain their original terms. Third-party licenses remain applicable.'
            if public else 'This private project is under development. All Rights Reserved. '
            'Contact ProTech for written permission to use, copy, modify or distribute it.'
        )
        title, mcp_title, support_title = 'License and ownership', 'MCP and AI integrations', 'Documentation and support'
        mcp = 'An MCP server or ChatGPT integration has not been verified for this program. No server commands or API credentials are required by this website.'
        docs = 'Read the project guide (Markdown)'
        contact = 'For installation, licensing or support, contact ProTech using the official email below.'
    else:
        license_text = (
            'All Rights Reserved — جميع الحقوق محفوظة للمصدر الحالي المملوك لـ ProTech. يلزم إذن كتابي للاستخدام أو النسخ أو التعديل أو التوزيع. '
            'الإصدارات السابقة المنشورة بترخيص MIT تحتفظ بشروطها الأصلية، وتبقى تراخيص المكونات الخارجية سارية.'
            if public else 'هذا المشروع خاص وقيد التطوير. All Rights Reserved — جميع الحقوق محفوظة. '
            'يتطلب استخدامه أو نسخه أو تعديله أو توزيعه إذنًا كتابيًا من ProTech.'
        )
        title, mcp_title, support_title = 'الترخيص وحقوق الملكية', 'الربط مع MCP والمساعدات الذكية', 'التوثيق والدعم'
        mcp = 'لم يتم التحقق من وجود خادم MCP أو تكامل ChatGPT لهذا البرنامج. لا يتطلب هذا الموقع أوامر تشغيل خادم أو إدخال مفاتيح API.'
        docs = 'قراءة دليل البرنامج (Markdown)'
        contact = 'للاستفسار عن التثبيت أو التراخيص أو الدعم، تواصل عبر بريد ProTech الرسمي أدناه.'
    if product["id"] == "quotes":
        if english:
            license_text = ("ProTech-owned source: All Rights Reserved. Users may download, install and run "
                            "the official beta under the public binary usage terms in the GitHub repository. "
                            "Repackaging, redistribution and modification require permission; third-party "
                            "licenses and earlier MIT grants, if any, remain in force.")
        else:
            license_text = ("جميع الحقوق محفوظة لكود ProTech الأصلي. يُسمح بتنزيل النسخة التجريبية الرسمية "
                            "وتثبيتها وتشغيلها وفق شروط استخدام الملف التنفيذي المنشورة بالمستودع. "
                            "إعادة التوزيع أو تعديل كود ProTech تتطلب إذنًا كتابيًا؛ وتبقى تراخيص الأطراف الثالثة سارية.")
    source = (f'<p><a href="{esc(repo)}" target="_blank" rel="noopener noreferrer">GitHub · README / LICENSE</a></p>'
              if public and safe_repo(repo) else '')
    return (f'<section class="more en-info-block program-documentation" id="documentation">'
            f'<h2>{support_title}</h2><p>{contact}</p>'
            f'<p><a href="/docs/programs/{esc(product["id"])}/README.md">{docs}</a></p>{source}'
            '<a href="mailto:admin@alghad.digital">admin@alghad.digital</a>'
            f'<h2>{mcp_title}</h2><p>{mcp}</p>'
            f'<h2>{title}</h2><p>{license_text}</p>'
            '<p class="program-rights">© 2026 ProTech · Alghad Digital. All Rights Reserved.</p>'
            '</section>')


def write_program_guides(products: list, downloads: dict) -> None:
    """Generate one guide per catalog product from the same verified website data."""
    for product in products:
        slug = product["id"]
        target = ROOT / "docs" / "programs" / slug / "README.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        release = downloads.get(slug, {})
        files = [f for f in release.get("files", [])
                 if safe_release(f.get("url"), release.get("repository", ""))]
        repo = product.get("github", "")
        features = '\n'.join('- ' + feature for feature in product["features"])
        links = '\n'.join(f'- [{f["label"]}]({f["url"]})' for f in files) or 'لا يتوفر تنزيل عام موثّق حاليًا.'
        license_text = ('All Rights Reserved لكود ProTech الأصلي. النسخة التنفيذية الرسمية مسموح بتنزيلها '
                        'واستخدامها وفق BINARY_USAGE_TERMS.md، دون ترخيص إعادة توزيع المصدر أو تعديله. '
                        'تراخيص الطرف الثالث تبقى مستقلة.'
                        if slug == "quotes" else
                        'All Rights Reserved للمصدر الحالي المملوك لـ ProTech؛ راجع LICENSE وإشعارات التبعيات. '
                        'الإصدارات السابقة المنشورة تحت MIT تحتفظ بشروطها الأصلية. يلزم إذن كتابي للاستخدام أو النسخ أو التعديل أو التوزيع بموجب الترخيص الحالي.'
                        if product["status"] == "public" else
                        'All Rights Reserved — ملكية خاصة. يلزم إذن كتابي من ProTech للاستخدام أو النسخ أو التعديل أو التوزيع.')
        source = f'[README وLICENSE في المستودع الرسمي]({repo})' if safe_repo(repo) else 'المستودع الخاص غير منشور.'
        content = f'''# {product["title"]}

{product["description"]}

{product["details"]}

## المزايا الرئيسية

{features}

## الإصدار والمنصات

- الإصدار المعلن: {product["version"]}.
- المنصات المعلنة: {" / ".join(product["platforms"])}.
- حالة الإتاحة: {"Beta / Preview — إصدار تجريبي" if files else "قيد التطوير — لا يوجد تنزيل عام موثّق"}.
- الحد الأدنى لإصدار النظام والذاكرة: غير متحقق؛ راجع ملاحظات الإصدار.

## التثبيت والتشغيل

{links}

اختر الملف الموافق لمنصتك من الروابط الرسمية. راجع تعليمات الإصدار، واحتفظ بنسخة من بياناتك قبل التحديث. قارن SHA-256 عند نشره؛ لا تعطّل حماية النظام لمعالجة تحذيرات التوقيع. لا توجد أوامر بناء أو تثبيت dependencies عامة تنطبق على جميع البرامج.

## المصدر ومتطلبات البناء

{source}

هذا دليل للمنتج، وليس إثباتًا لبناء مصدر البرنامج أو اجتياز اختباراته. اتبع تعليمات المستودع الخاصة بإصداره؛ لم يُفحص بناء هذا البرنامج ضمن تحسين الموقع.

## MCP وChatGPT

لم يتم التحقق من وجود خادم MCP أو تكامل ChatGPT لهذا البرنامج. لا توجد أوامر `start:mcp` أو أسماء tools موثّقة هنا. أدوات MCP المستخدمة لصيانة الموقع ليست ميزة مضمّنة في البرنامج.

## الصور والعرض

[صفحة التفاصيل العربية](https://alghad.digital/programs/{slug}/) · [English details](https://alghad.digital/en/programs/{slug}/)

الصور الموجودة على الموقع رسوم توضيحية؛ ليست لقطات شاشة فعلية معتمدة للتطبيق.

## الترخيص وحقوق الملكية

© 2026 ProTech · Alghad Digital. All Rights Reserved للمحتوى والأعمال الخاصة، مع احترام التراخيص المنشورة سابقًا وحقوق المكونات الخارجية.

{license_text}

## التواصل والدعم

[admin@alghad.digital](mailto:admin@alghad.digital) · [alghad.digital](https://alghad.digital/)
'''
        target.write_text(content, encoding="utf-8", newline="\n")


def main() -> None:
    products = read_javascript_data("assets/products.js","AL_GHAD_PRODUCTS")
    downloads=read_javascript_data("assets/downloads.js","AL_GHAD_DOWNLOADS")
    news=read_json("assets/news.json")
    tools=read_json("assets/tools.json")
    industry=read_json("assets/industry-news.json")
    assert len(products)>=10 and len(set(x["id"] for x in products))==len(products)
    assert not {"recorder","omar","reem"} & {x["id"] for x in products}
    generated=[p for p in products if p["id"]!="masareef"]
    write_program_guides(generated, downloads)
    for product in generated:render_product(product,downloads,products)
    render_catalog(products,downloads)
    render_windows_office()
    render_brand(generated,downloads)
    render_news(news)
    for topic in ("ai","companies","cars"):
        render_industry(industry,topic)
    render_tools(tools)
    update_home(products)
    update_sitemap(products)  # include Arabic-only Masareef Plus
    print("SEO_PAGES="+str(10+len(products))+" PROGRAMS="+str(len(products)))


if __name__=="__main__":
    main()
