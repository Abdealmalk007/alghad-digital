# إضافة محتوى دون تغيير الأخبار أو ترتيب الموقع

المتطلبات: Python 3.12+ وNode.js 22+. الأوامر من جذر المستودع.
ابدأ بفرع مستقل من أحدث `main`، ثم أضف المحتوى المعتمد فقط. لا تشغّل
`update-tech-news` يدويًا لاختبار برنامج أو لعبة أو مقال، ولا تعدّل ملفات الأخبار.

## برنامج مجاني من ناشر خارجي

عدّل `assets/software-hub/seed-verified.json`؛ توزيعات Linux الإضافية في
`assets/software-hub/distros-v82.json`. لا تعدّل `catalog.json` يدويًا.

الحقول المطلوبة: `id` فريد بحروف صغيرة وأرقام وشرطات، `name`, `sections`,
`category`, `url`, `description_ar`, `description_en`, `license`,
`license_source`, `checked_at`, `source_verified` بقيمة boolean.
اعتمد المصدر والرخصة قبل جعل `source_verified: true`؛ القيمة `false` لا تُنشر.
المنصات: `windows`, `linux`, `android`, `macos`، مع تصنيفات اختيارية مثل
`gaming`, `github`, `ai`, `security`, `developers`. لا تنسب دعم منصة دون توثيق.
قيم `category` المقبولة محددة في `scripts/build_software_hub.py` باسم `CATS`.
إذا أضفت أيقونة مصرّحًا بها، سجّل `icon`, `icon_source`, `icon_sha256`.

```powershell
python scripts/validate_content.py
python scripts/build_software_hub.py
python tests/test_catalog_refresh.py
git diff --stat
git diff --check
```

الأمر الافتراضي يحدّث شبكات البطاقات والفلاتر والعدادات في الأقسام المتأثرة فقط،
والفهرس العام وفهرس البحث. برنامج Windows يحصل أيضًا على صفحتي مشاركة دائمتين.
لا يغيّر الصفحة الرئيسية أو دفعة الأخبار أو تواريخها أو غلاف التنقل.
ترتيب العناصر السابقة يبقى كما هو؛ الإضافة تدخل موضعها حسب السياسة التحريرية
والنجوم الحالية والاسم. لا تغيّر `FEATURED` أو قياسات النجوم أثناء إضافة عادية.
قائمة `PLATFORMS` تحتفظ بتدقيق العناصر القديمة؛ العناصر الجديدة تستخدم `sections`.
إزالة معرّف منشور مرفوضة حتى تُراجع خطة الروابط والتحويلات.
`--full-site` متاح للترحيلات الشاملة القديمة فقط، وليس أمر إضافة محتوى روتينيًا.

## برنامج ProTech جديد

1. أضف سجلًا إلى `assets/products.js`: `id`, `title`, `english`, `category`,
   `description`, `details`, `platforms`, `version`, `status`, `github`, `features`,
   `preview` وحقول العرض الموجودة في السجلات الحالية. يلزم `status: public`
   أو `published` وموافقة فعلية على النشر؛ لا تضف مشاريع غير معتمدة.
2. أضف الترجمة الإنجليزية في `CATALOG` داخل `scripts/build_en.py`
   (tagline، summary، features)، وحالات الاستخدام العربية إلى `PROGRAM_USE_CASES`
   في `scripts/build_seo.py`، وعبارة البحث المطلوبة في `PROGRAM_SEARCH_INTENTS`.
3. استخدم صورة أصلية/مصرّحًا بها في `assets/previews/`. عند وجود إصدار عام، أضف
   روابطه إلى `assets/downloads.js` وحقائقه الموثقة إلى `assets/release-facts.json`.
   لا تخترع رابطًا أو حجمًا أو SHA-256. لا تضف ملفًا تنفيذيًا إلى مستودع الموقع.
4. شغّل `python scripts/add_product.py your-product-id`. هذا الأمر يولّد في
   نسخة مؤقتة ثم ينقل ستة مخرجات محددة: صفحتي التفاصيل، دليلي البرامج AR/EN،
   README الخاص بالبرنامج، و`sitemap.xml`. يحفظ الغلاف الحالي للدليل وترتيب
   البرامج القديمة، ولا يعيد بناء الرئيسية أو الأخبار. يرفض الكتابة فوق صفحة
   منتج قائمة؛ تحديث إصدار قائم يحتاج diff موجهًا مستقلًا.
5. شغّل `python scripts/check_content_links.py` و`python tests/test_catalog_refresh.py`.
   اختبر صفحتي المنتج والتنزيل والمشاركة والبريد وواتساب محليًا قبل طلب الدمج.

## مقال عربي/إنجليزي

المصدر `assets/articles.json`. الحقول: `slug` فريد، `date`، `category`،
`sources` من سجلات `name` و`url` باستخدام HTTPS، و`ar` و`en`، لكل منهما
`title`, `description`, `category`, `sections`. كل قسم يتضمن `title` و`text`
ويمكن إضافة `code`. احتفظ بترتيب السجلات القائمة؛ أضف السجل في الموضع المقصود.

```powershell
python scripts/validate_content.py
python scripts/build_learning.py
python tests/test_catalog_refresh.py
```

يبني المقالات والدورات وخريطة المقالات وفهرس بحثها فقط، ويطبّق الغلاف على هذه
الصفحات تحديدًا. اختيارات مقالات الرئيسية مستقلة في `scripts/home_hub.py`؛
لا تغيّرها تلقائيًا عند إضافة مقال.

## لعبة أو رابط لعبة

أداة ألعاب تُضاف عبر manifest البرامج مع `sections: ["gaming", ...]`.
روابط اللعب الرسمية والتحميلات الموثقة في `scripts/build_arcade.py` ضمن
`OFFICIAL_BROWSER_GAMES` و`DOWNLOADS`؛ اتبع شكل tuple الحالي حرفيًا، مع النصين
العربي والإنجليزي والرابط الرسمي ومعلومات الترخيص. `GAMES` يخص الألعاب المحلية
القديمة؛ لا تفترض أن إضافة tuple تكفي لتنفيذ لعبة جديدة.

شغّل `python scripts/build_arcade.py` ثم `node tests/arcade-routes-test.cjs`
و`python tests/test_catalog_refresh.py`. المخرجات محصورة بصفحات الألعاب
وخريطة البرامج. لا تنسخ صور Poki أو صور ناشر؛ وثّق الإذن قبل أي صورة جديدة.
صور الأخبار تمر حصريًا عبر قائمة الصور المصرّح بها؛ الخبر غير المزود بصورة
مصرّح بها يبقى بلا صورة، ولا تستخدم صورة عامة بديلة.

## حارس طلبات الدمج والتراجع

`site-quality.yml` يعمل على `pull_request` إلى `main` بصلاحية قراءة فقط، ويختبر:
صحة البيانات والتكرارات، إضافة وهمية ثم التخلص من نسختها المؤقتة، مدخلات
معطوبة، الأخبار مع ملفات كتالوج ناقصة/تالفة، بقاء آخر دفعة عند انقطاع المصادر،
ثبات ملفات الأخبار وترتيب العناصر عند تعديل الكتالوج، بقاء المسارات المنشورة،
وروابط التنزيل الأساسية. فشل الشبكة يُعرض كفشل تحقق؛ ليس إثباتًا أن التنزيل محذوف.

```powershell
python tests/test_news_catalog_isolation.py
python tests/test_catalog_refresh.py
python tests/test_content_guards.py
python tests/test_top5_shell_refresh.py
python tests/test_news_original_photos.py
python scripts/check_content_links.py --base origin/main
python scripts/check_priority_seo.py
```

قبل commit راجع `git diff`، ولا تُدرج fixtures أو تقارير المتصفح أو بيانات أخبار
جديدة ضمن إضافة البرنامج. للتراجع عن commit محتوى منشور استخدم `git revert <commit>`
على فرع مراجعة ثم أعد الفحوص. للتراجع عن تجربة غير ملتزم بها احتفظ برقعة أولًا
(`git diff --binary`)، ثم راجع الملفات المحددة قبل استعادتها. لا تستخدم
`git reset --hard` أو حذفًا شاملًا، ولا تُسقط صفحة منشورة دون خطة توافق.

جدولة الأخبار الأربع محفوظة. فحص `check_news_boundary.py` يمنع أي مخرج خارج
القائمة المسموحة، بما فيه الملفات الجديدة؛ وفحص `verify_news_deployment.py`
يقارن الملفات المنشورة فعليًا بالنسخة بعد طلب Pages المعتاد. تشغيل الأخير
للقراءة فقط لا ينشر شيئًا. نجاح البناء وحده لا يثبت وصول الدفعة إلى الجمهور.
