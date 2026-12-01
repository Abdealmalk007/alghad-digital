"""Arabic-first course directory with explicit language and cost evidence."""
import json
from pathlib import Path

from learning_common import esc, shell

ROOT = Path(__file__).resolve().parents[1]


def all_courses():
    from build_courses import records
    rows = json.loads((ROOT / 'assets/software-hub/courses-ar.json').read_text(encoding='utf-8'))
    for row in records():
        ident, category, name, provider, url, ar, en, level = row
        rows.append(dict(id=ident, category=category, name=name, name_en=name, provider=provider,
                         url=url, description_ar=ar, description_en=en, level=level,
                         languages=['en'], format='course', free_content=True))
    ids = set()
    from build_courses import CATS
    for row in rows:
        if row['id'] in ids or row['category'] not in CATS or not row['url'].startswith('https://'):
            raise ValueError('Invalid or duplicate course: ' + row['id'])
        if row['free_content'] is not True or not set(row['languages']) <= {'ar', 'en'}:
            raise ValueError('Course must have free content and a supported language')
        ids.add(row['id'])
    return rows


def render(lang):
    from build_courses import CATS
    en = lang == 'en'
    i = int(en)
    rows = all_courses()
    title = 'Free Arabic technology courses' if en else 'كورسات تقنية عربية مجانية'
    desc = ('Explore free Arabic technology courses by specialty, level and language, with official learning links and clear account and certificate requirements.' if en else
            'تعلم التقنية بكورسات عربية مجانية مصنفة حسب التخصص والمستوى واللغة، بروابط رسمية وتوضيح متطلبات الحساب والشهادات.')
    cards = []
    for row in rows:
        languages = row['languages']
        language = ('Arabic and English' if en else 'العربية والإنجليزية') if len(languages) == 2 else (('Arabic' if en else 'العربية') if languages == ['ar'] else ('English' if en else 'الإنجليزية'))
        level = ('Beginner' if en else 'مبتدئ') if row['level'] == 'beginner' else ('Intermediate' if en else 'متوسط')
        name = row.get('name_en', row['name']) if en else row['name']
        description = row['description_en' if en else 'description_ar']
        search = ' '.join([row['name'], row.get('name_en', ''), row['provider'], row['description_ar'], row['description_en'], *CATS[row['category']], language])
        note = row.get('certificate_en' if en else 'certificate_ar', 'Certificate terms vary by provider.' if en else 'شروط الشهادة تختلف حسب الجهة.')
        account = ('Account required' if en else 'يتطلب حسابًا') if row.get('account_required') else ('See provider requirements' if en else 'راجع متطلبات الجهة')
        evidence = ''
        if row.get('evidence_url'):
            evidence = f'<a href="{esc(row["evidence_url"])}" target="_blank" rel="noopener noreferrer">{("Free-content source" if en else "مصدر التحقق من المجانية")}</a> · <time datetime="{row["checked_at"]}">{row["checked_at"]}</time>'
        cards.append(f'''<article class="hub-card" id="course-{esc(row['id'])}" data-id="{esc(row['id'])}" data-category="{row['category']}" data-sections="courses" data-language="{' '.join(languages)}" data-level="{row['level']}" data-search="{esc(search)}">
<div class="learning-badges"><span>{language}</span><span>{'Free content' if en else 'محتوى مجاني'}</span></div><h2 dir="auto">{esc(name)}</h2><p class="hub-category">{esc(row['provider'])}</p><p class="hub-desc">{esc(description)}</p><p class="hub-meta">{esc(CATS[row['category']][i])} · {level} · {account}</p><p class="hub-note">{esc(note)}</p><p class="learning-evidence">{evidence}</p><div class="hub-actions"><a class="hub-primary" href="{esc(row['url'])}" target="_blank" rel="noopener noreferrer">{'Start learning' if en else 'ابدأ التعلم'}</a></div></article>''')
    options = ''.join(f'<option value="{key}">{esc(label[i])}</option>' for key, label in CATS.items())
    arabic_count = sum('ar' in row['languages'] for row in rows)
    content = f'''<section class="hub-hero learning-hero"><p class="learning-eyebrow">{'LEARN AT YOUR PACE' if en else 'تعلم بالوتيرة التي تناسبك'}</p><h1>{title}</h1><p>{desc}</p><div class="learning-stats"><span><strong>{arabic_count}</strong> {'Arabic or bilingual options' if en else 'دورة ووحدة بالعربية أو باللغتين'}</span><span><strong>{len(CATS)}</strong> {'specialties' if en else 'تخصصًا تقنيًا'}</span><span><strong>{len(rows)}</strong> {'total learning options' if en else 'خيارًا تعليميًا إجمالًا'}</span></div><p>{'Free learning does not include paid software, cloud usage or certification exams. Older courses may use earlier tool versions.' if en else 'مجانية التعلم لا تشمل تراخيص البرامج المدفوعة أو استهلاك الخدمات السحابية أو اختبارات الاعتماد. قد تستخدم الدورات الأقدم إصدارات سابقة من الأدوات.'}</p></section>
<div class="hub-toolbar"><label>{'Search courses' if en else 'ابحث عن كورس'}<input id="hub-search" type="search" placeholder="Python, SQL, UX…"></label><label>{'Specialty' if en else 'التخصص'}<select id="hub-category"><option value="">{'All specialties' if en else 'جميع التخصصات'}</option>{options}</select></label><label>{'Content language' if en else 'لغة المحتوى'}<select id="hub-language"><option value="">{'All languages' if en else 'جميع اللغات'}</option><option value="ar" {'selected' if not en else ''}>{'Arabic available' if en else 'العربية متاحة'}</option><option value="en">{'English available' if en else 'الإنجليزية متاحة'}</option></select></label><label>{'Level' if en else 'المستوى'}<select id="hub-level"><option value="">{'All levels' if en else 'كل المستويات'}</option><option value="beginner">{'Beginner' if en else 'مبتدئ'}</option><option value="intermediate">{'Intermediate' if en else 'متوسط'}</option></select></label><button id="hub-clear" type="button">{'Clear filters' if en else 'مسح المرشحات'}</button><p id="hub-count" aria-live="polite">{len(rows)} / {len(rows)}</p></div><noscript><p>{'All courses are displayed. Interactive filters require JavaScript.' if en else 'جميع الدورات معروضة. تحتاج المرشحات التفاعلية إلى JavaScript.'}</p></noscript><p id="hub-empty" hidden>{'No matches. Try another specialty or language.' if en else 'لا توجد نتائج. جرّب تخصصًا أو لغة أخرى.'}</p><div class="hub-grid">{''.join(cards)}</div>'''
    return shell(lang, '/software/courses/', title, desc, content)
