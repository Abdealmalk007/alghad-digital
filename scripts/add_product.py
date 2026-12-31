"""Stage one approved new ProTech product without rebuilding news or homepages."""
import argparse
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def stage(ident):
    import build_seo as ar
    import build_en as en
    from build_v8 import apply
    from build_contact_security import patch
    from news_fragments import replace_fragment
    from ui_refinement import annotate_platforms
    from store_release_links import apply as apply_store, validate as validate_store, release_map
    from validate_content import main as validate
    validate()
    products=ar.read_javascript_data('assets/products.js','AL_GHAD_PRODUCTS')
    downloads=ar.read_javascript_data('assets/downloads.js','AL_GHAD_DOWNLOADS')
    product=next(p for p in products if p['id']==ident)
    if product['status'] not in ('public','published') or ident in {'recorder','omar','reem'}:
        raise ValueError('Only explicitly approved public products may be added')
    if ident not in ar.PROGRAM_USE_CASES or ident not in ar.PROGRAM_SEARCH_INTENTS or ident not in en.CATALOG:
        raise ValueError('Add Arabic use cases, search intent and English CATALOG translation before publishing')
    catalogs={route:(ROOT/route/'index.html').read_text(encoding='utf8')
              for route in ('programs','en/programs')}
    ar.render_product(product,downloads)
    en.render_product(product,downloads,ar.read_json('assets/release-facts.json'))
    ar.write_program_guides([product],downloads)
    ar.render_catalog(products,downloads)
    en.render_catalog(products,downloads)
    for route,original in catalogs.items():
        target=ROOT/route/'index.html'
        generated=target.read_text(encoding='utf8')
        marker=('div','en-grid' if route.startswith('en/') else 'directory-grid')
        updated=replace_fragment(original,generated,marker,marker)
        # Collection metadata comes from the renderer, while all shell markup stays intact.
        pattern=r'<script type="application/ld\+json">(.*?)</script>'
        def collection(match):
            return '"CollectionPage"' in match[1] and '"ItemList"' in match[1]
        new=next((m[0] for m in re.finditer(pattern,generated,re.S) if collection(m)),None)
        if new:
            updated=re.sub(pattern,lambda m:new if collection(m) else m[0],updated,flags=re.S)
        target.write_text(annotate_platforms(updated),encoding='utf8',newline='\n')
    for prefix in ('','en/'):
        route='/'+prefix+'programs/'+ident+'/'
        target=ROOT/route.strip('/')/'index.html'
        target.write_text(apply(target.read_text(encoding='utf8'),route),encoding='utf8',newline='\n')
        patch(route,{'/programs/'+ident+'/':product['title']})
    store_entries=validate_store(json.loads((ROOT/'config/microsoft-store-releases.json').read_text(encoding='utf8')))
    store_mapping=release_map(store_entries,downloads)
    for relative in ('programs/index.html','en/programs/index.html',f'programs/{ident}/index.html',f'en/programs/{ident}/index.html'):
        p=ROOT/relative
        p.write_text(apply_store(p.read_text(encoding='utf8'),store_entries,downloads,relative.startswith('en/')),encoding='utf8',newline='\n')
    (ROOT/'assets/store-listings-data.js').write_text('window.AL_GHAD_STORE_LINKS = '+json.dumps(store_mapping,ensure_ascii=False,sort_keys=True)+';\n',encoding='utf8',newline='\n')
    sitemap=ROOT/'sitemap.xml'
    ns='http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('',ns)
    tree=ET.parse(sitemap)
    existing={n.text for n in tree.getroot().iter('{'+ns+'}loc')}
    for prefix in ('','en/'):
        url=ar.DOMAIN+'/'+prefix+'programs/'+ident+'/'
        if url not in existing:
            node=ET.SubElement(tree.getroot(),'{'+ns+'}url')
            ET.SubElement(node,'{'+ns+'}loc').text=url
    tree.write(sitemap,encoding='utf8',xml_declaration=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('id')
    parser.add_argument('--stage',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args()
    if not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',args.id):
        parser.error('Invalid product ID')
    if args.stage:
        stage(args.id)
        return
    if any((ROOT/prefix/'programs'/args.id/'index.html').exists() for prefix in ('','en')):
        raise ValueError('Existing product: use a reviewed targeted update; this command only adds new pages')
    with TemporaryDirectory() as directory:
        work=Path(directory)/'site'
        shutil.copytree(ROOT,work,ignore=shutil.ignore_patterns('.git','node_modules','__pycache__','.pytest_cache','qa-*','QA'))
        subprocess.run([sys.executable,'scripts/add_product.py',args.id,'--stage'],cwd=work,check=True)
        outputs=['programs/index.html','en/programs/index.html','sitemap.xml','assets/store-listings-data.js',
                 f'programs/{args.id}/index.html',f'en/programs/{args.id}/index.html',
                 f'docs/programs/{args.id}/README.md']
        prepared={name:(work/name).read_bytes() for name in outputs}
        for name,data in prepared.items():
            target=ROOT/name
            target.parent.mkdir(parents=True,exist_ok=True)
            if name == 'assets/store-listings-data.js' and target.exists():
                if target.read_bytes().replace(b'\r\n', b'\n') == data:
                    continue
            target.write_bytes(data)
    print('PRODUCT_ADD_PASS',args.id,len(outputs),'outputs; news and homepages untouched')


if __name__=='__main__':main()
