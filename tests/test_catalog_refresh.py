"""Real CLI acceptance/rejection and reverse-isolation checks in disposable copies."""
import hashlib
import os
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def hashes(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}


with TemporaryDirectory() as directory:
    work = Path(directory) / 'site'
    shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns('.git','node_modules','__pycache__','.pytest_cache','qa-*','QA'))
    def run(*args, valid=True):
        result = subprocess.run([sys.executable, *args], cwd=work, capture_output=True, text=True, encoding='utf8',
                                env=dict(os.environ,PYTHONIOENCODING='utf-8'))
        assert (result.returncode == 0) == valid, result.stdout + result.stderr
        print(result.stdout if valid else 'CONTENT_REJECTION_PASS '+result.stderr.splitlines()[-1])
    run('scripts/validate_content.py')
    before = hashes(work)
    run('scripts/build_software_hub.py')
    assert hashes(work) == before, 'No-op catalog build changed the published site'
    seed = work / 'assets/software-hub/seed-verified.json'
    original = seed.read_bytes()
    rows = json.loads(original)
    fixture = dict(id='qa-isolation-fixture',name='QA fixture',sections=['windows'],category='productivity',
        url='https://example.org/',description_ar='برنامج اختباري غير منشور',description_en='Unpublished test fixture',
        license='MIT',license_source='https://example.org/license',checked_at='2026-12-07',source_verified=True)
    seed.write_text(json.dumps(rows+[dict(fixture,source_verified=False)]),encoding='utf8')
    before=hashes(work)
    run('scripts/build_software_hub.py')
    assert hashes(work)==before,'Unapproved entry was published'
    seed.write_text(json.dumps(rows+[fixture]),encoding='utf8')
    before = hashes(work)
    old_pages = {p:p.read_text(encoding='utf8') for p in work.glob('**/software/**/index.html')}
    run('scripts/build_software_hub.py')
    after = hashes(work)
    changed = {p for p in before.keys()|after.keys() if before.get(p)!=after.get(p)}
    expected = {'assets/software-hub/catalog.json','assets/software-hub/search-data.js'}
    for prefix in ('','en/'):
        expected.update(prefix+p for p in ['software/index.html','software/windows/index.html',
            'software/windows/apps/qa-isolation-fixture/index.html'])
    assert changed == expected, changed ^ expected
    for p, text in old_pages.items():
        ids = re.findall(r'data-id="([^"]+)"',text)
        now = re.findall(r'data-id="([^"]+)"',p.read_text(encoding='utf8'))
        assert [i for i in now if i!='qa-isolation-fixture'] == ids, p
    # This covers all news bytes/timestamps and every unrelated route, not just counts.
    print('CATALOG_ISOLATION_PASS exact outputs=',sorted(changed))
    for bad in (rows+[rows[0]], rows+[dict(fixture,source_verified='true')], rows+[dict(fixture,sections=['invalid'])]):
        seed.write_text(json.dumps(bad),encoding='utf8')
        before=hashes(work)
        run('scripts/build_software_hub.py',valid=False)
        assert hashes(work)==before, 'Rejected input modified outputs'
    seed.write_text('{broken json',encoding='utf8')
    before=hashes(work)
    run('scripts/build_software_hub.py',valid=False)
    assert hashes(work)==before
    # Fixtures exist only in this temporary copy and are removed on context exit.
    seed.write_bytes(original)
    before=hashes(work)
    run('scripts/build_learning.py')
    after=hashes(work)
    changed={p for p in before.keys()|after.keys() if before.get(p)!=after.get(p)}
    assert all(p.startswith(('articles/','en/articles/')) or p in {
        'software/courses/index.html','en/software/courses/index.html','robots.txt','assets/software-hub/search-data.js'} for p in changed),changed
    print('ARTICLE_ISOLATION_PASS',len(changed),'allowed outputs')
    before=hashes(work)
    run('scripts/build_arcade.py')
    after=hashes(work)
    changed={p for p in before.keys()|after.keys() if before.get(p)!=after.get(p)}
    assert all(p.startswith(('software/gaming/','en/software/gaming/')) or p=='software/sitemap.xml' for p in changed),changed
    print('GAMING_ISOLATION_PASS',len(changed),'allowed outputs')
    # ProTech additions use the existing bilingual templates in a staged copy.
    raw=subprocess.check_output(['node','-e',"global.window={};require('./assets/products.js');process.stdout.write(JSON.stringify(window.AL_GHAD_PRODUCTS[0]));"],cwd=work,text=True,encoding='utf8')
    product=json.loads(raw)
    product.update(id='qa-product-fixture',title='QA product fixture',status='public')
    with (work/'assets/products.js').open('a',encoding='utf8') as f:
        f.write('\nwindow.AL_GHAD_PRODUCTS.push('+json.dumps(product)+');\n')
    with (work/'scripts/build_seo.py').open('a',encoding='utf8') as f:
        f.write("\nPROGRAM_USE_CASES['qa-product-fixture'] = PROGRAM_USE_CASES['smart-excel']\n")
        f.write("PROGRAM_SEARCH_INTENTS['qa-product-fixture'] = 'QA fixture'\n")
    en_source=work/'scripts/build_en.py'
    en_source.write_text(en_source.read_text(encoding='utf8').replace('PAGES=[',
        "CATALOG['qa-product-fixture'] = CATALOG['smart-excel']\nPAGES=[",1),encoding='utf8')
    for name in ('news.json','industry-news.json','top5-news.json'):
        (work/'assets'/name).write_text('BROKEN NEWS FIXTURE',encoding='utf8')
    before=hashes(work)
    catalogs={p:(work/p).read_text(encoding='utf8') for p in ('programs/index.html','en/programs/index.html')}
    run('scripts/add_product.py','qa-product-fixture')
    after=hashes(work)
    changed={p for p in before.keys()|after.keys() if before.get(p)!=after.get(p)}
    assert changed=={'programs/index.html','en/programs/index.html','sitemap.xml',
        'programs/qa-product-fixture/index.html','en/programs/qa-product-fixture/index.html',
        'docs/programs/qa-product-fixture/README.md'},changed
    for p,original_page in catalogs.items():
        pattern=r'class="program-details" href="([^"]+)"'
        before_ids=re.findall(pattern,original_page)
        after_ids=re.findall(pattern,(work/p).read_text(encoding='utf8'))
        assert [i for i in after_ids if 'qa-product-fixture' not in i]==before_ids,p
        downloads=r'https://github\.com/Abdealmalk007/[^"\s<>]+/releases/download/[^"\s<>]+'
        assert set(re.findall(downloads,original_page)) <= set(re.findall(downloads,(work/p).read_text(encoding='utf8'))),p
    print('PROTECH_ADD_ISOLATION_PASS 6 outputs; existing order preserved; broken news ignored')
