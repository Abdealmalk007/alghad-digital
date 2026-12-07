"""Offline source gate. Invalid input must fail before generators write outputs."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def https(value):
    try:
        url = urlsplit(value)
        return url.scheme == 'https' and bool(url.hostname) and not url.username and not url.password
    except (TypeError, ValueError):
        return False


def validate_software(rows, sections, categories):
    seen = set()
    if not isinstance(rows, list):
        raise ValueError('Software input must be a list')
    for row in rows:
        ident = row.get('id', '')
        if not isinstance(ident, str) or not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', ident) or ident in seen:
            raise ValueError(f'Invalid or duplicate software ID: {ident}')
        seen.add(ident)
        if type(row.get('source_verified')) is not bool:
            raise ValueError(f'{ident}: source_verified must be a boolean')
        for key in ('name', 'description_ar', 'description_en', 'license', 'checked_at'):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f'{ident}: missing {key}')
        for key in ('url', 'license_source'):
            if not https(row.get(key)):
                raise ValueError(f'{ident}: invalid {key}')
        if not isinstance(row.get('sections'), list) or not row['sections'] or not set(row['sections']) <= set(sections):
            raise ValueError(f'{ident}: invalid sections')
        if row.get('category') not in categories:
            raise ValueError(f'{ident}: invalid category')


def main():
    from build_software_hub import load_catalog
    from build_learning import articles
    from build_seo import read_javascript_data, safe_release
    load_catalog()
    articles()
    products = read_javascript_data('assets/products.js', 'AL_GHAD_PRODUCTS')
    ids = [p['id'] for p in products]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate ProTech product IDs')
    downloads = read_javascript_data('assets/downloads.js', 'AL_GHAD_DOWNLOADS')
    if not set(downloads) <= set(ids):
        raise ValueError('Download references unknown product')
    for ident, entry in downloads.items():
        for asset in entry.get('files', []):
            if not safe_release(asset.get('url'), entry.get('repository')):
                raise ValueError(f'{ident}: invalid release URL')
    json.loads((ROOT / 'assets/release-facts.json').read_text(encoding='utf8'))
    print('CONTENT_VALIDATION_PASS software, bilingual articles, products and downloads')


if __name__ == '__main__':
    main()
