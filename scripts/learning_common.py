"""Shared static layout for courses and original technical articles."""
import html
import json

DOMAIN = 'https://alghad.digital'


def esc(value):
    return html.escape(str(value), quote=True)


def shell(lang, route, title, description, content, schema=None):
    en = lang == 'en'
    prefix = '/en' if en else ''
    url = DOMAIN + prefix + route
    schema_tag = ''
    if schema:
        payload = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
        schema_tag = '<script type="application/ld+json">' + payload + '</script>'
    return f'''<!doctype html>
<html lang="{lang}" dir="{'ltr' if en else 'rtl'}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | {'ALGHAD DIGITAL' if en else 'الغد الرقمي'}</title><meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="ar" href="{DOMAIN}{route}"><link rel="alternate" hreflang="en" href="{DOMAIN}/en{route}"><link rel="alternate" hreflang="x-default" href="{DOMAIN}{route}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{url}"><meta property="og:type" content="{'article' if schema and schema.get('@type') == 'TechArticle' else 'website'}">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="color-scheme" content="dark light"><link rel="icon" href="/favicon.ico">
<script src="/assets/v7-theme.js"></script><link rel="stylesheet" href="/assets/fonts/plex.css?v=5.3.1">
<link rel="stylesheet" href="/assets/software-hub/hub.css?v=3"><link rel="stylesheet" href="/assets/learning.css?v=1">
<script defer src="/assets/software-hub/hub.js?v=4"></script>{schema_tag}</head>
<body><a class="hub-skip" href="#main">{'Skip to content' if en else 'انتقل إلى المحتوى'}</a>
<header class="hub-header"><a class="hub-brand" href="{prefix}/"><img src="/assets/brand/dawn-g.svg" width="42" height="42" alt="">{'ALGHAD DIGITAL' if en else 'الغد الرقمي'}</a><nav aria-label="{'Learning navigation' if en else 'التعلم والمعرفة'}"><a href="{prefix}/software/courses/">{'Free courses' if en else 'كورسات مجانية'}</a><a href="{prefix}/articles/">{'Technical articles' if en else 'المقالات التقنية'}</a><button id="hub-theme" type="button">{'Theme' if en else 'المظهر'}</button></nav></header>
<main id="main" class="hub-shell learning-shell">{content}</main>
<footer class="hub-shell"><a href="{prefix}/privacy/">{'Privacy' if en else 'الخصوصية'}</a> · <a href="{prefix}/">{'Home' if en else 'الرئيسية'}</a> · {'ALGHAD DIGITAL' if en else 'الغد الرقمي'}</footer></body></html>'''
