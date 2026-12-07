"""Update changed software fragments only; never read or write news snapshots."""
import json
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


def main():
    # Validate and prepare every output before writing any file.
    items = hub.load_catalog()
    old = hub.read(hub.A / 'catalog.json')['items']
    previous = {row['id']: row for row in old}
    current = {row['id']: row for row in items}
    removed = previous.keys() - current.keys()
    if removed:
        raise ValueError(f'Removing published IDs needs an explicit redirect plan: {sorted(removed)}')
    outputs = {}
    windows = [row for row in items if 'windows' in row['sections']]
    for section in ['', *hub.SECTIONS]:
        before = [row for row in old if not section or section in row['sections']]
        after = [row for row in items if not section or section in row['sections']]
        if before == after:
            continue
        for lang in ('ar', 'en'):
            target = ROOT / hub.route(section, lang).strip('/') / 'index.html'
            rendered = decorate_markup(hub.page(lang, section, after), lang == 'en', windows)
            outputs[target] = replace_grids(target.read_text(encoding='utf8'), rendered)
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
    for path, text in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf8', newline='\n')
    print('CATALOG_REFRESH_PASS', len(outputs), 'outputs; news and page shells untouched')


if __name__ == '__main__':
    main()
