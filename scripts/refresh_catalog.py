"""Update changed software fragments only; never read or write news snapshots."""
import json
import os
import re
import xml.etree.ElementTree as ET
from tempfile import TemporaryDirectory
from pathlib import Path

import build_software_hub as hub
from build_item_share import decorate_markup, page as detail, windows_route
from news_fragments import FragmentSpans, replace_fragment

ROOT = Path(__file__).resolve().parents[1]


def replace_grids(original, rendered):
    old = sorted(FragmentSpans(original, ('div', 'hub-grid')).spans)
    new = sorted(FragmentSpans(rendered, ('div', 'hub-grid')).spans)
    if not old or len(old) != len(new):
        raise ValueError('Catalog grid structure changed; review the template migration')
    for (a, b), (c, d) in reversed(list(zip(old, new))):
        original = original[:a] + rendered[c:d] + original[b:]
    for tag in [('select', '#hub-category'), ('p', '#hub-count')]:
        original = replace_fragment(original, rendered, tag, tag)
    return original


def publish(outputs):
    """Stage on the same volume and roll back completed replacements on error."""
    if not outputs:
        return
    with TemporaryDirectory(dir=ROOT) as temp:
        staged = {}
        backups = {}
        for index, (target, text) in enumerate(outputs.items()):
            staged[target] = Path(temp) / str(index)
            staged[target].write_text(text, encoding='utf8', newline='\n')
            if target.exists():
                backups[target] = Path(temp) / f'{index}.bak'
                backups[target].write_bytes(target.read_bytes())
        changed = []
        try:
            for target, source in staged.items():
                target.parent.mkdir(parents=True, exist_ok=True)
                os.replace(source, target)
                changed.append(target)
        except BaseException:
            for target in reversed(changed):
                if target in backups:
                    os.replace(backups[target], target)
                else:
                    target.unlink()
            raise


def include_sections(original, rendered, lang):
    # Preserve customized tiles and their artwork when adding a section.
    for key in hub.SECTIONS:
        href = f'href="{hub.route(key, lang)}"'
        tile = '<a class="hub-tile" ' + href
        if tile in original:
            continue
        start = rendered.index(tile)
        end = rendered.index('</a>', start) + 4
        insert = original.index('</nav>', original.index('<nav class="hub-sections"'))
        original = original[:insert] + rendered[start:end] + original[insert:]
    if 'id="hub-section"' in original and 'id="hub-section"' in rendered:
        original = replace_fragment(original, rendered, ('select', '#hub-section'), ('select', '#hub-section'))
    return original


def main():
    # Validate and prepare every output before writing any file.
    for key in hub.SECTIONS:
        if not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', key):
            raise ValueError(f'Invalid section slug: {key}')
    items = hub.load_catalog()
    old = hub.read(hub.A / 'catalog.json')['items']
    previous = {row['id']: row for row in old}
    current = {row['id']: row for row in items}
    removed = previous.keys() - current.keys()
    if removed:
        raise ValueError(f'Removing published IDs needs an explicit redirect plan: {sorted(removed)}')
    outputs = {}
    previous_sections = {key for row in old for key in row['sections']}
    added = set(hub.SECTIONS) - previous_sections
    if previous_sections - set(hub.SECTIONS):
        raise ValueError('Cannot remove published sections')
    if added:
        sitemap = ROOT / 'software/sitemap.xml'
        tree = ET.parse(sitemap).getroot()
        namespace = 'http://www.sitemaps.org/schemas/sitemap/0.9'
        ET.register_namespace('', namespace)
        ns = '{' + namespace + '}'
        locations = {node.text for node in tree.iter(ns + 'loc')}
        for key in sorted(added):
            for lang in ('ar', 'en'):
                url = hub.DOMAIN + hub.route(key, lang)
                if url not in locations:
                    entry = ET.SubElement(tree, ns + 'url')
                    ET.SubElement(entry, ns + 'loc').text = url
        ET.indent(tree)
        outputs[sitemap] = ET.tostring(tree, encoding='utf-8', xml_declaration=True).decode() + '\n'
    windows = [row for row in items if 'windows' in row['sections']]
    for section in ['', *hub.SECTIONS]:
        before = [row for row in old if not section or section in row['sections']]
        after = [row for row in items if not section or section in row['sections']]
        if before == after and not added:
            continue
        for lang in ('ar', 'en'):
            target = ROOT / hub.route(section, lang).strip('/') / 'index.html'
            rendered = decorate_markup(hub.page(lang, section, after), lang == 'en', windows)
            if not target.exists():
                if before or not after:
                    raise ValueError(f'Missing published template or empty section: {section}')
                from build_v8 import apply
                outputs[target] = apply(rendered, hub.route(section, lang))
                continue
            original = target.read_text(encoding='utf8')
            updated = replace_grids(original, rendered) if before != after else original
            if added:
                updated = include_sections(updated, rendered, lang)
            if updated != original:
                outputs[target] = updated
    for item in windows:
        if previous.get(item['id']) == item:
            continue
        for en in (False, True):
            target = ROOT / windows_route(item['id'], en).strip('/') / 'index.html'
            outputs[target] = detail(item, en)
    if old != items:
        outputs[hub.A / 'catalog.json'] = json.dumps({'version': 1, 'items': items}, ensure_ascii=False, indent=2) + '\n'
        # Preserve article/course records and their order; only replace program records.
        search = hub.A / 'search-data.js'
        prefix = 'window.AL_GHAD_HUB_SEARCH = '
        records = json.loads(search.read_text(encoding='utf8').removeprefix(prefix).strip().removesuffix(';'))
        records = [r for r in records if not r['id'].startswith('hub-')]
        programs = []
        for row in items:
            for lang in ('ar', 'en'):
                programs.append(dict(id='hub-'+lang+'-'+row['id'], kind='program', lang=lang,
                    title=row['name'], description=row['description_'+lang],
                    content=row['description_ar']+' '+row['description_en'],
                    category=' · '.join(row['sections']),
                    aliases=' '.join([row['name'], row['category'], *row['sections'], row['description_ar'], row['description_en']]),
                    url=('/en' if lang == 'en' else '')+'/software/#app-'+row['id']))
        payload = json.dumps(programs + records, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c').replace('>', '\\u003e')
        outputs[search] = prefix + payload + ';\n'
    publish(outputs)
    print('CATALOG_REFRESH_PASS', len(outputs), 'outputs; news and page shells untouched')


if __name__ == '__main__':
    main()
