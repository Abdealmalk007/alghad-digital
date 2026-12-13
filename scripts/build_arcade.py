"""Bilingual Alghad arcade and verified, non-mirrored download directory."""
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET
import re
from social_links import render as render_social

ROOT=Path(__file__).resolve().parents[1]
DOMAIN='https://alghad.digital'
CSS='<link rel="stylesheet" href="/assets/arcade.css?v=2">'
ARCADE='software/gaming/'
GAMES=(
 ('sprint', 'سباق الفجر', 'Dawn Sprint', 'سباق', 'Racing',
  'بدّل المسارات وتفادَ العوائق. إلى أي مسافة تستطيع الوصول؟', 'Switch lanes, dodge obstacles, and see how far you can go.',
  'استخدم الأسهم يمينًا ويسارًا أو أزرار الاتجاه على الشاشة.', 'Use the left and right arrow keys, or the buttons on screen.', '◆'),
 ('memory', 'تحدي الذاكرة', 'Memory Match', 'ذاكرة', 'Memory',
  'اقلب البطاقات واعثر على الأزواج في أقل عدد من المحاولات.', 'Turn over cards and match every pair in as few turns as possible.',
  'افتح بطاقتين في كل دور. تبقى البطاقات المتطابقة مكشوفة.', 'Reveal two cards per turn. Matching pairs stay visible.', '▦'),
 ('lights', 'أطفئ الأنوار', 'Lights Out', 'ألغاز', 'Puzzle',
  'أطفئ جميع الأنوار. كل ضغطة تغيّر المربع وجيرانه.', 'Turn off every light. Each move flips one tile and its neighbours.',
  'اضغط على مربع لتبديل حالته وحالة المربعات الملاصقة له أفقيًا وعموديًا.', 'Tap a tile to toggle it and the tiles directly above, below, left and right.', '✦'),
 ('tic-tac-toe', 'إكس أو', 'Tic-Tac-Toe', 'كلاسيكية', 'Classic',
  'كوّن صفًا من ثلاث علامات قبل خصمك.', 'Get three marks in a row before your opponent does.',
  'اختر خانة فارغة. الفوز بثلاث علامات أفقيًا أو عموديًا أو قطريًا.', 'Choose an empty square. Three in a line, column, or diagonal wins.', '✕'),
 ('snake', 'الثعبان', 'Snake', 'كلاسيكية', 'Classic',
  'اجمع الطعام واكبر من دون الاصطدام بالجدار أو بذيلك.', 'Collect food and grow without hitting a wall or your own tail.',
  'استخدم مفاتيح الأسهم أو أزرار الاتجاه على الشاشة.', 'Use the arrow keys or the direction buttons on screen.', '▰'),
)
# Verified stable x64 Windows package examples, checked 2026-12-05; numbers are MiB.
DOWNLOADS=(
 ('supertuxkart','SuperTuxKart','https://supertuxkart.net/Download','1.5','690',
  'Windows · macOS · Linux · Android','سباقات كارت ثلاثية الأبعاد.',
  '3D kart racing.','اللعب الفردي دون حساب؛ السباق عبر الإنترنت قد يتطلب حسابًا.',
  'No account for solo play; online races may require an account.','racing'),
 ('supertux','SuperTux','https://github.com/SuperTux/supertux/releases/tag/v0.7.0.1','0.7.0.1','299',
  'Windows · macOS · Linux','منصات كلاسيكية وقفز ومراحل ثلجية.',
  'Classic platforming with snowy levels.','لعب فردي دون حساب.',
  'Single-player, no account.','classic'),
 ('openttd','OpenTTD','https://www.openttd.org/downloads/openttd-releases/latest','15.3','8.5',
  'Windows · macOS · Linux','أنشئ شبكة نقل بالقطارات والحافلات والسفن.',
  'Build a transport network of trains, buses, and ships.','يحتاج تنزيل حزمة OpenGFX المجانية عند أول تشغيل إذا لم تكن مثبتة.',
  'Downloads the free OpenGFX base graphics on first launch if needed.','strategy'),
 ('widelands','Widelands','https://github.com/widelands/widelands/releases/tag/v1.3.1','1.3.1','437',
  'Windows · macOS · Linux','ابنِ مستوطنة ونظّم الإنتاج والتجارة.',
  'Build a settlement and manage production and trade.','اللعب الفردي دون حساب.',
  'No account for single-player.','strategy'),
 ('openra','OpenRA','https://www.openra.net/download/','20250330','58.4',
  'Windows · macOS · Linux','إصدارات حديثة من ألعاب الاستراتيجية الكلاسيكية.',
  'Modern takes on classic real-time strategy games.','قد يلزم جلب ملفات اللعبة من المصدر عند التشغيل الأول.',
  'First launch may require downloading original game data.','strategy'),
 ('voxelibre','VoxeLibre + Luanti','https://github.com/luanti-org/luanti/releases/tag/5.18.1','Luanti 5.18.1','11.8',
  'Windows · macOS · Linux · Android','استكشاف وبناء وبقاء في عالم مكعبات.',
  'Explore, build and survive in a voxel world.','حجم المشغّل فقط؛ ثبّت VoxeLibre مجانًا من ContentDB بعد تشغيل Luanti.',
  'Engine installer size only. Install the free VoxeLibre game from ContentDB after launching Luanti.','sandbox'),
)
VOX='https://content.luanti.org/packages/Wuzzy/mineclone2/'

def route(lang,slug=''):
    return ('/en/' if lang=='en' else '/')+ARCADE+(f'play/{slug}/' if slug else '')

def labels(lang,ar,en):
    return en if lang=='en' else ar

def assets(text):
    return text.replace(CSS,'').replace('</head>',CSS+'</head>',1)

OFFICIAL_BROWSER_GAMES=(
 ('subway-surfers','Subway Surfers','ركض ومهارة','Running and reflexes','◆'),
 ('drift-boss','Drift Boss','سيارات وانجراف','Driving and drifting','⚑'),
 ('ludo-king','Ludo King','لعبة لوحية','Board game','▦'),
 ('stickman-hook','Stickman Hook','قفز ومهارة','Jumping and skill','✦'),
 ('drive-mad','Drive Mad','سيارات وتوازن','Driving and balance','△'),
 ('master-chess','Master Chess','شطرنج وتفكير','Chess and strategy','♟'),
)

# Only photographs/screenshots for which reuse and attribution were verified.
GAME_PHOTOS = {
    'supertuxkart': ('QwertyChouskie', 'SuperTuxKart_in-race_(2018).png', '4.0', 405,
                     'سباق في حلبة معبد الكاكاو', 'A race on the Cocoa Temple track'),
    'openttd': ('Writeroscar · OpenTTD / OpenGFX', 'OpenTTD-1.2.0-nl.png', '3.0', 441,
                'شبكة قطارات وطرق في لعبة OpenTTD', 'Train and road networks in OpenTTD'),
}


def game_photo(key, lang):
    if key not in GAME_PHOTOS:
        return ''
    author, source, version, height, ar, en = GAME_PHOTOS[key]
    credit = labels(lang, 'لقطة لعب · صُغّرت', 'Gameplay screenshot · resized')
    return (f'<figure class="arc-photo"><img src="/assets/game-photos/{key}.webp" alt="{escape(labels(lang, ar, en))}" '
            f'width="720" height="{height}" loading="lazy" decoding="async">'
            f'<figcaption>{credit} · <a href="https://commons.wikimedia.org/wiki/File:{source}">{escape(author)}</a>'
            f' · <a href="https://creativecommons.org/licenses/by-sa/{version}/">CC BY-SA {version}</a></figcaption></figure>')


def render_portal(lang):
    tr=lambda ar,en:labels(lang,ar,en)
    def game_card(g):
        ident,name,genre_ar,genre_en,sig=g
        url='https://poki.com/'+('en' if lang=='en' else 'ar')+'/g/'+ident
        return (f'<article class="arc-card arc-memory"><div class="arc-symbol" aria-hidden="true">{sig}</div>'
                f'<div class="arc-card-body"><span class="arc-tag">{tr(genre_ar,genre_en)}</span><h3 dir="auto">{name}</h3>'
                f'<a class="arc-link" href="{url}" rel="noopener noreferrer">{tr("العب على بوكي","Play on Poki")} <span aria-hidden="true">↗</span></a></div></article>')
    featured_url='https://poki.com/'+('en' if lang=='en' else 'ar')+'/g/level-devil'
    featured_desc=tr('الوصول إلى الباب يبدو سهلًا، إلى أن تتحرّك المنصّات وتظهر الفخاخ في طريقك.', 'Getting to the door sounds easy until the platforms move and traps spring up in your path.')
    featured=(f'<article class="arc-featured" id="featured-game" aria-labelledby="featured-game-title">'
              f'<div><span class="arc-kicker">{tr("اللعبة المميّزة","FEATURED GAME")}</span>'
              '<h3 id="featured-game-title" lang="en" dir="ltr">Level Devil</h3>'
              f'<p>{featured_desc}</p><p class="arc-note">{tr("لعبة منصّات مجانية من Unept · اللعب على Poki","Free platformer by Unept · Play on Poki")}</p>'
              f'<a class="arc-button" href="{featured_url}" rel="noopener noreferrer">{tr("العب الآن على بوكي","Play now on Poki")} <span aria-hidden="true">↗</span></a></div>'
              '<svg width="135" height="105" viewBox="0 0 135 105" fill="none" aria-hidden="true" focusable="false">'
              '<rect x="81" y="15" width="34" height="54" rx="3" stroke="#65e8d5" stroke-width="3"/>'
              '<circle cx="104" cy="43" r="2.5" fill="#65e8d5"/>'
              '<path d="M11 82h30m12 0h18m11-13h40M19 75l6-12 6 12m21-21 5-9 5 9m-34-13 7-10 8 7" stroke="#f9c76a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
              '</svg></article>')
    def download_card(d):
        ident,name,url,version,size,systems,ar,en,note_ar,note_en,genre=d
        ext=(f'<a class="arc-secondary" href="{VOX}" rel="noopener noreferrer">{tr("صفحة VoxeLibre الرسمية","Official VoxeLibre listing")}</a>'
             if ident=='voxelibre' else '')
        return (f'<article class="arc-card arc-download" id="game-{ident}">{game_photo(ident, lang)}<div class="arc-card-body">'
                f'<span class="arc-tag">{tr("مجانية","Free")}</span><h3 dir="auto">{name}</h3><p>{tr(ar,en)}</p>'
                f'<dl><div><dt>{tr("الأنظمة","Systems")}</dt><dd dir="ltr">{systems}</dd></div>'
                f'<div><dt>{tr("مثال ويندوز 64 بت","Windows x64 example")}</dt><dd dir="ltr">{version} · {size} MiB</dd></div></dl>'
                f'<p class="arc-note">{tr(note_ar,note_en)}</p><a class="arc-link" href="{url}" rel="noopener noreferrer" '
                f'aria-label="{tr("تنزيل رسمي: ","Official download: ")}{name}">{tr("التحميل الرسمي","Official download")} <span aria-hidden="true">↗</span></a>{ext}</div></article>')
    return (f'<section class="arc-portal" aria-label="{tr("قسم الألعاب","Games portal")}">'
            f'<div class="arc-hero"><div><p class="arc-kicker">{tr("استراحة ممتعة من الغد الرقمي","ALGHAD DIGITAL GAMES")}</p>'
            f'<h1>{tr("بوابة الألعاب","Games hub")}</h1>'
            f'<p>{tr("العب مباشرةً في المتصفح، أو اختر لعبة مجانية لتحميلها من مصدرها الرسمي.","Play in your browser or find a free game to download from its official source.")}</p>'
            f'<nav class="arc-jump" aria-label="{tr("أقسام الألعاب","Games sections")}"><a class="arc-button" href="#play-now">{tr("العب الآن","Play now")}</a>'
            f'<a class="arc-ghost" href="#free-games">{tr("حمّل مجانًا","Free downloads")}</a>'
            f'<a class="arc-ghost" href="#gaming-news">{tr("أخبار الألعاب","Gaming news")}</a>'
            f'<a class="arc-ghost" href="#gaming-tools">{tr("أدوات الألعاب","Gaming utilities")}</a></nav></div>'
            '<div class="arc-emblem" aria-hidden="true"><svg width="150" height="120" viewBox="0 0 150 120" fill="none">'
            '<path d="M40 40h70c13 0 22 11 25 28l4 21c2 10-9 16-16 9l-17-17H44L27 98c-7 7-18 1-16-9l4-21c3-17 12-28 25-28Z" stroke="currentColor" stroke-width="4"/>'
            '<path d="M33 62h21M43.5 52v21M68 65h14M75 9v17M67 17h16" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>'
            '<circle cx="105" cy="59" r="4" fill="#fbd082"/><circle cx="115" cy="69" r="4" fill="#65e8d5"/></svg></div></div>'
            f'<section class="arc-region" id="play-now" aria-labelledby="play-now-title"><span class="arc-kicker">{tr("٠١ / ألعاب المتصفح","01 / PLAY IN YOUR BROWSER")}</span>'
            f'<h2 id="play-now-title">{tr("العب الآن","Play now")}</h2><p>{tr("ألعاب مجانية معروفة. يفتح اللعب مباشرة على موقع Poki.","Popular free games. Play opens on Poki.")}</p>'
            f'{featured}'
            f'<div class="arc-grid arc-play-grid">{"".join(game_card(g) for g in OFFICIAL_BROWSER_GAMES)}</div></section>'
            f'<section class="arc-region" id="gaming-news"><h2>{tr("أخبار الألعاب","Gaming news")}</h2><p>{tr("تابع الإصدارات وتحديثات المنصات من مصادرها.","Follow releases and platform updates from their sources.")}</p>'
            '<a class="arc-link" href="https://store.steampowered.com/news/">Steam News ↗</a> · '
            '<a class="arc-link" href="https://news.xbox.com/">Xbox Wire ↗</a></section>'
            f'<section class="arc-region" id="free-games" aria-labelledby="free-games-title"><span class="arc-kicker">{tr("٠٢ / تنزيلات رسمية","02 / OFFICIAL DOWNLOADS")}</span>'
            f'<h2 id="free-games-title">{tr("حمّل مجانًا","Free downloads")}</h2>'
            f'<p>{tr("ستنتقل إلى الناشر أو مستودعه الرسمي. حجم الملف تقريبي للإصدار الموضّح ويختلف حسب النظام.","Links go to the publisher or its official repository. Sizes are approximate for the listed build and vary by platform.")}</p>'
            f'<div class="arc-grid arc-download-grid">{"".join(download_card(d) for d in DOWNLOADS)}</div></section></section>')

def player(lang,g):
    ident,ar,en,genre_ar,genre_en,desc_ar,desc_en,help_ar,help_en,sig=g
    tr=lambda a,e:labels(lang,a,e);p='/en/' if lang=='en' else '/'
    heading=tr(ar,en);desc=tr(desc_ar,desc_en);here=DOMAIN+route(lang,ident);other=route(tr('en','ar'),ident)
    links=''.join(f'<a href="{route(lang,x[0])}">{tr(x[1],x[2])}</a>' for x in GAMES if x[0]!=ident)
    return f'''<!doctype html>
<html lang="{lang}" dir="{tr("rtl","ltr")}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#101D35">
<title>{escape(heading)} | {tr("بوابة الألعاب","Games hub")}</title>
<meta name="description" content="{escape(desc)}"><link rel="canonical" href="{here}">
<link rel="alternate" hreflang="ar" href="{DOMAIN+route("ar",ident)}"><link rel="alternate" hreflang="en" href="{DOMAIN+route("en",ident)}"><link rel="alternate" hreflang="x-default" href="{DOMAIN+route("ar",ident)}">
<meta property="og:title" content="{escape(heading)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{here}"><meta property="og:type" content="website">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'; connect-src 'none'">
<link rel="icon" href="/favicon.ico"><script src="/assets/v7-theme.js"></script><link rel="stylesheet" href="/assets/fonts/plex.css?v=5.3.1"><link rel="stylesheet" href="/assets/software-hub/hub.css?v=3">{CSS}
<link rel="stylesheet" href="/assets/arcade-play.css?v=1"><script defer src="/assets/arcade-play.js?v=1"></script><link rel="stylesheet" href="/assets/share.css?v=2"><script defer src="/assets/share.js?v=2"></script><link rel="stylesheet" href="/assets/social-links.css?v=1"></head>
<body class="arc-game-page"><a class="hub-skip" href="#main">{tr("انتقل إلى المحتوى","Skip to content")}</a>
<header class="arc-player-header hub-shell"><a class="hub-brand" href="{p}"><img width="42" height="42" src="/assets/brand/dawn-g.svg" alt=""> {tr("الغد الرقمي","Alghad Digital")}</a>
<nav aria-label="{tr("التنقّل","Navigation")}"><a href="{route(lang)}">{tr("كل الألعاب","All games")}</a><a href="{other}" hreflang="{tr("en","ar")}" lang="{tr("en","ar")}">{tr("English","العربية")}</a></nav></header>
<main id="main" class="hub-shell arc-player-main"><nav class="arc-crumb" aria-label="{tr("مسار الصفحة","Breadcrumb")}"><a href="{route(lang)}">{tr("الألعاب","Games")}</a><span aria-hidden="true"> / </span><span aria-current="page">{heading}</span></nav>
<section class="arc-player" data-arcade-game="{ident}" aria-labelledby="game-title"><div class="arc-player-intro"><div><p class="arc-kicker">{tr(genre_ar,genre_en)}</p>
<h1 id="game-title">{heading}</h1><p>{desc}</p></div><div class="arc-symbol" aria-hidden="true">{sig}</div></div>
<p id="arc-instructions">{tr(help_ar,help_en)}</p><button type="button" class="arc-button" data-arcade-start aria-describedby="arc-instructions">{tr("ابدأ اللعب","Start game")}</button>
<noscript><p>{tr("فعّل JavaScript في متصفحك لتشغيل اللعبة.","Enable JavaScript in your browser to play.")}</p></noscript>
<div data-arcade-stage hidden></div></section>
<section class="arc-other" aria-labelledby="arc-other-title"><h2 id="arc-other-title">{tr("جرّب لعبة ثانية","Try another game")}</h2><div>{links}</div></section></main>
{render_social(lang=="en")}<footer class="hub-shell"><a href="{p}privacy/">{tr("الخصوصية","Privacy")}</a> · <a href="{route(lang)}">{tr("قسم الألعاب","Arcade")}</a> · {tr("الغد الرقمي","ALGHAD DIGITAL")}</footer></body></html>
'''

def main():
    ns='http://www.sitemaps.org/schemas/sitemap/0.9'; ET.register_namespace('',ns); q='{'+ns+'}'
    sitemap=ROOT/'software/sitemap.xml'; root=ET.parse(sitemap).getroot()
    for lang in ('ar','en'):
        parent=ROOT/route(lang).strip('/')
        p=parent/'index.html'; source=p.read_text(encoding='utf-8')
        source=re.sub(r'<!-- ARCADE_PORTAL_BEGIN -->.*?<!-- ARCADE_PORTAL_END -->','',source,flags=re.S)
        source=re.sub(r'<div class="hub-hero">.*?</div>', '', source, count=1, flags=re.S)
        if '<main id="main" class="hub-shell">' not in source:raise ValueError(p)
        marker='<main id="main" class="hub-shell">'
        source=source.replace(marker,marker+'<!-- ARCADE_PORTAL_BEGIN -->'+render_portal(lang)+'<!-- ARCADE_PORTAL_END -->',1)
        if 'id="gaming-tools"' not in source:
            source=source.replace('<nav class="hub-sections"',f'<h2 id="gaming-tools" class="arc-tools-title">{labels(lang,"أدوات الألعاب","Gaming utilities")}</h2><nav class="hub-sections"',1)
        title=labels(lang,'ألعاب مجانية للمتصفح والتحميل | الغد الرقمي','Free Browser Games & Downloads | Alghad Digital')
        summary=labels(lang,'العب ألعابًا مجانية على بوكي، وتابع أخبار الألعاب، واعثر على تنزيلات رسمية.','Play free browser games on Poki, read gaming news, and find official free downloads.')
        source=re.sub(r'<title>[^<]+</title>',f'<title>{title}</title>',source,count=1)
        for prop,key,value in [('name','description',summary),('property','og:description',summary),('property','og:title',title),('property','og:url',DOMAIN+route(lang))]:
            tag=f'<meta {prop}="{key}" content="{escape(value)}">'
            pattern=f'<meta {prop}="{key}" content="[^"]*"[^>]*>'
            if re.search(pattern,source):source=re.sub(pattern,lambda _:tag,source,count=1)
            else:source=source.replace('</head>',tag+'</head>',1)
        source=source.replace('>Giming</a>', '>الألعاب</a>').replace('>أدوات الألعاب</strong>', '>الألعاب</strong>')
        p.write_text(assets(source),encoding='utf-8',newline='\n')
        legacy={DOMAIN+route(lang,g[0]) for g in GAMES}
        for item in list(root):
            if item.findtext(q+'loc') in legacy:root.remove(item)
    ET.indent(root)
    sitemap.write_text(ET.tostring(root,encoding='unicode',xml_declaration=True)+'\n',encoding='utf-8',newline='\n')

if __name__=='__main__': main()
