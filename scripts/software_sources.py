#!/usr/bin/env python3
"""Official Microsoft CDN-only, one-click bilingual installation media.

All URL entries have been checked from Windows using HTTPS HEAD, with
Content-Disposition: attachment and Content-Length > 4GB on 2026-11-14.
The direct-media section has no mirrors or landing pages. Windows 10 has a separate section of official Microsoft ISO pages.
Office .img images are mountable installation media, not renamed ISOs.
"""
from dataclasses import dataclass
from html import escape
from urllib.parse import urlsplit

WIN11_CDN = "https://software-static.download.prss.microsoft.com/dbazure/888969d5-f34g-4e03-ac9d-1f9786c66749/"
OFFICE_CDN = "https://officecdn.microsoft.com/db/492350F6-3A01-4F97-B9C0-C7C6DDF67D60/media/"

@dataclass(frozen=True)
class DirectImage:
    language: str
    url: str
    size_bytes: int

@dataclass(frozen=True)
class DirectEdition:
    name: str
    description_ar: str
    description_en: str
    image_type: str
    support_status: str
    downloads: tuple[DirectImage,DirectImage]

SOURCES = (
    DirectEdition(
        "Windows 11 — 25H2 x64",
        "ملف Windows 11 25H2 الرسمي متعدد الإصدارات Home/Pro، بنواة 64 بت. إصدار محدد وليس ضمانًا بأنه أحدث إصدار متاح.",
        "Official Windows 11 25H2 x64 multi-edition Home/Pro disc image. A specific release, not a claim that it is the latest version.",
        "ISO","supported",
        (
            DirectImage("ar",WIN11_CDN+"26200.6584.250915-1905.25h2_ge_release_svc_refresh_CLIENT_CONSUMER_x64FRE_ar-sa.iso",7437086720),
            DirectImage("en",WIN11_CDN+"26200.6584.250915-1905.25h2_ge_release_svc_refresh_CLIENT_CONSUMER_x64FRE_en-us.iso",7736125440),
        ),
    ),
    DirectEdition(
        "Office 2024 — Home Retail",
        "صورة تثبيت Office Home 2024 الرسمية. تتطلب ترخيصًا متوافقًا؛ صورة IMG قابلة للتركيب وليست ملف ISO.",
        "Official Office Home 2024 retail installation image. Requires a matching license; mountable IMG, not an ISO.",
        "IMG","supported",
        (
            DirectImage("ar",OFFICE_CDN+"ar-SA/Home2024Retail.img",5326252032),
            DirectImage("en",OFFICE_CDN+"en-US/Home2024Retail.img",5524717568),
        ),
    ),
    DirectEdition(
        "Office 2024 — Professional Plus Retail",
        "صورة تثبيت Office Professional Plus 2024 Retail من خوادم Microsoft؛ لا تعني توفر ترخيص أو تفعيل.",
        "Office Professional Plus 2024 Retail disc image directly from Microsoft's CDN; does not include a license or activation.",
        "IMG","supported",
        (
            DirectImage("ar",OFFICE_CDN+"ar-SA/ProPlus2024Retail.img",5326252032),
            DirectImage("en",OFFICE_CDN+"en-US/ProPlus2024Retail.img",5524717568),
        ),
    ),
    DirectEdition(
        "Office 2021 — Professional Plus Retail",
        "إصدار قديم متوقف الدعم الأمني منذ 13 أكتوبر 2026؛ يقتصر عرضه على احتياجات التوافق والنسخ القديمة.",
        "Legacy product: security support ended October 13, 2026. Only for compatibility/archival requirements.",
        "IMG","unsupported",
        (
            DirectImage("ar",OFFICE_CDN+"ar-SA/ProPlus2021Retail.img",4880416768),
            DirectImage("en",OFFICE_CDN+"en-US/ProPlus2021Retail.img",5060157440),
        ),
    ),
)

ALLOWED_HOSTS=frozenset(("officecdn.microsoft.com","software-static.download.prss.microsoft.com"))

def validate()->None:
    assert len(SOURCES)==4
    assert sum(len(x.downloads) for x in SOURCES)==8
    seen=set()
    for product in SOURCES:
        assert product.image_type in ("ISO","IMG")
        assert product.support_status in ("supported","unsupported")
        assert {p.language for p in product.downloads}=={"ar","en"}
        for media in product.downloads:
            parsed=urlsplit(media.url)
            assert parsed.scheme=="https" and parsed.hostname in ALLOWED_HOSTS
            assert not parsed.query and not parsed.fragment
            assert parsed.path.lower().endswith("."+product.image_type.lower())
            assert media.size_bytes>4_000_000_000
            assert media.url not in seen
            seen.add(media.url)

validate()

def render_windows10_pages(lang: str) -> str:
    en=lang=="en"
    title="Windows 10 Pro / Home — 22H2 ISO" if en else "ويندوز 10 برو / هوم — 22H2 ISO"
    info=("Choose Windows 10 (multi-edition), then Arabic or English and x64 or x86 on Microsoft's website. Select Pro during installation with a valid Pro license. These buttons open Microsoft pages; they are not direct ISO files."
          if en else "اختر Windows 10 متعدد الإصدارات، ثم العربية أو الإنجليزية ونواة 64 أو 32 بت على موقع Microsoft. اختر Pro أثناء التثبيت بترخيص Pro صالح. الزران يفتحان صفحتَي Microsoft ولا ينزّلان ملف ISO مباشرة.")
    warning=("Standard support for Windows 10 Home and Pro ended on October 14, 2025. Use this older release only when needed for compatibility or testing."
             if en else "انتهى الدعم المعتاد لإصداري Windows 10 Home وPro في 14 أكتوبر 2025. استخدم هذا الإصدار عند الحاجة للتوافق أو الاختبار.")
    buttons={
       "ar":'<a class="button microsoft-direct-file" href="https://www.microsoft.com/ar-sa/software-download/windows10ISO" hreflang="ar" lang="ar" dir="rtl">تنزيل صورة قرص Windows 10 (ملف ISO) - Microsoft</a>',
       "en":'<a class="en-btn en-btn-outline microsoft-direct-file" href="https://www.microsoft.com/en-us/software-download/windows10ISO" hreflang="en" lang="en" dir="ltr">Download Windows 10 Disc Image (ISO File)</a>',
    }
    cls="en-section" if en else "more"
    primary,secondary=("en","ar") if en else ("ar","en")
    return ('<section id="windows10-iso" class="'+cls+' external-software-sources" aria-labelledby="windows10-iso-title">'
            '<h2 id="windows10-iso-title">'+escape(title)+'</h2><p>'+escape(info)+'</p>'
            '<div class="microsoft-direct-actions">'+buttons[primary]+buttons[secondary]+'</div>'
            '<p class="external-software-notice">'+escape(warning)+'</p></section>')


def render_windows10_ltsc(lang: str) -> str:
    en=lang=="en"
    title="Windows 10 Enterprise LTSC 2021 — fewer bundled apps" if en else "ويندوز خفيف — Windows 10 Enterprise LTSC 2021"
    info="Official, unmodified English evaluation ISO, for specialized devices and testing. LTSC has fewer bundled consumer apps; it is not a separate Lite edition or a guarantee of faster performance." if en else "نسخة تقييم إنجليزية أصلية غير معدلة للأجهزة المتخصصة والاختبار. تحتوي LTSC على تطبيقات استهلاكية مدمجة أقل، وليست إصدار Lite مستقلًا أو ضمانًا لتحسين الأداء."
    warning="90-day evaluation, not a free permanent license. Regular support ends January 12, 2027. A valid Enterprise license and appropriate installation media are required for production use." if en else "تقييم لمدة 90 يومًا وليس ترخيصًا دائمًا مجانيًا. ينتهي الدعم المعتاد في 12 يناير 2027. يتطلب الاستخدام الإنتاجي ترخيص Enterprise ووسائط تثبيت مناسبة."
    urls=['https://software-download.microsoft.com/download/db/444969d5-f34g-4e03-ac9d-1f9786c69161/19044.1288.211006-0501.21h2_release_svc_refresh_CLIENT_LTSC_EVAL_x64FRE_en-us.iso', 'https://software-download.microsoft.com/download/sg/444969d5-f34g-4e03-ac9d-1f9786c69161/19044.1288.211006-0501.21h2_release_svc_refresh_CLIENT_LTSC_EVAL_x86FRE_en-us.iso']
    buttons="".join('<a class="button microsoft-direct-file" href="'+url+'" lang="en" dir="ltr">'+label+'</a>' for url,label in zip(urls,("English ISO · x64 · 4.90 GB","English ISO · x86 · 3.45 GB")))
    cls="en-section" if en else "more"
    return ('<section id="windows10-ltsc" class="'+cls+' external-software-sources" aria-labelledby="windows10-ltsc-title"><h2 id="windows10-ltsc-title">'+escape(title)+'</h2><p>'+escape(info)+'</p><div class="microsoft-direct-actions">'+buttons+'</div><p class="external-software-notice">'+escape(warning)+'</p></section>')


def render(lang:str)->str:
    if lang not in ("ar","en"):raise ValueError("Unsupported locale")
    en=lang=="en"
    title="Windows & Office — Microsoft direct downloads" if en else "تحميل Windows وOffice مباشرة من Microsoft"
    intro=("Choose Arabic or English and download the original installation image directly from Microsoft's CDN. "
           "Each button points to the file itself, not a download portal or third-party site."
           if en else "اختر اللغة العربية أو الإنجليزية لتنزيل صورة التثبيت الأصلية من خوادم Microsoft مباشرة. "
           "كل زر يشير إلى الملف نفسه، دون مواقع وسيطة أو صفحات تنزيل خارجية.")
    note=("Office images use the .img extension (mountable in Windows), not .iso. "
          "A legitimate Windows or Office product license is still required. "
          "Office 2021 support ended October 13, 2026. Availability and CDN file paths can change at Microsoft's discretion."
          if en else "صور Office تأتي بامتداد IMG ويمكن تركيبها في Windows، وليست ISO حرفيًا. "
          "تنزيل الملف لا يتضمن ترخيصًا أو تفعيلًا. "
          "انتهى دعم Office 2021 في 13 أكتوبر 2026. قد تغيّر Microsoft توافر الملفات أو مسارات CDN مستقبلًا.")
    cards=[]
    for edition in SOURCES:
        desc=edition.description_en if en else edition.description_ar
        provenance=("Microsoft original CDN • ISO" if en else "خوادم Microsoft الأصلية • ISO") if edition.image_type=="ISO" else (
            "Microsoft original CDN • mountable IMG" if en else "خوادم Microsoft الأصلية • صورة IMG قابلة للتركيب")
        if edition.support_status=="unsupported":
            provenance+=(" • Support ended" if en else " • انتهى الدعم")
        buttons=[]
        for media in edition.downloads:
            language=("Arabic" if en else "تنزيل عربي") if media.language=="ar" else ("English" if en else "تنزيل إنجليزي")
            size=f"{media.size_bytes/1e9:.2f} GB"
            caption=(f"Download {language}" if en else language)
            aria=(f"Download {edition.name} {language} {edition.image_type}, {size}" if en
                  else f"تنزيل {edition.name} {language} {edition.image_type} بحجم {size}")
            klass="en-btn en-btn-outline" if en else "button"
            buttons.append(
                '<a class="'+klass+' microsoft-direct-file"'
                ' href="'+escape(media.url,quote=True)+'"'
                ' aria-label="'+escape(aria,quote=True)+'"'
                ' data-microsoft-file="'+edition.image_type.lower()+'"'
                ' data-download-language="'+media.language+'"'
                '>'+escape(caption)+' · '+edition.image_type+' · '+size+'</a>'
            )
        cards.append(
            '<article class="external-software-source microsoft-direct-source">'
            '<h3>'+escape(edition.name)+'</h3>'
            '<p>'+escape(desc)+'</p>'
            '<p class="source-provenance">'+escape(provenance)+'</p>'
            '<div class="microsoft-direct-actions">'+''.join(buttons)+'</div>'
            '</article>'
        )
    cls="en-section" if en else "more"
    return (
        '<section id="windows-office-downloads" class="'+cls+' external-software-sources" aria-labelledby="windows-office-sources-title">'
        '<h2 id="windows-office-sources-title">'+escape(title)+'</h2>'
        '<p>'+escape(intro)+'</p>'
        '<div class="external-sources-grid microsoft-direct-grid">'+''.join(cards)+'</div>'
        '<p class="external-software-notice">'+escape(note)+'</p>'
        '</section>'+render_windows10_pages(lang)+render_windows10_ltsc(lang)
    )

if __name__=="__main__":
    for language in ("ar","en"):
        value=render(language)
        assert value.count('class="external-software-source microsoft-direct-source"')==4
        assert value.split('</section>',1)[0].count("microsoft-direct-file")==8
        assert "/ar-sa/software-download/windows10ISO" in value and "/en-us/software-download/windows10ISO" in value
        print("MICROSOFT_DIRECT_MEDIA",language,"links=8","cards=4","chars="+str(len(value)))
