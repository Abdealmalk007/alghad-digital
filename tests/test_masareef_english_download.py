"""Keep the verified Android artifact in the English card after regeneration."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import build_en as en

product = next(x for x in en.seo.read_javascript_data('assets/products.js', 'AL_GHAD_PRODUCTS') if x['id'] == 'masareef')
downloads = en.seo.read_javascript_data('assets/downloads.js', 'AL_GHAD_DOWNLOADS')
verified = next(f['url'] for f in downloads['masareef']['files'] if f['recommended'])

def render(entries, status=None):
    return en.brand_card(product if status is None else dict(product, status=status), entries)

assert product['status'] == 'published', 'Test the canonical status of Masareef Plus'
assert verified in render(downloads), 'Regeneration lost the official recommended APK'
assert verified not in render(downloads, 'draft'), 'Unpublished card must not include the APK'
assert 'Download APK' not in render({}), 'Missing release must not show a download button'
assert 'Details and download (Arabic)' in render({}), 'Preserve the canonical Arabic download page as fallback'
for bad in ('https://example.invalid/demo.apk', 'https://github.com/Abdealmalk007/MasareefPlus/releases/tag/demo.apk'):
    entries = {'masareef': {**downloads['masareef'], 'files': [{'url': bad, 'recommended': True}]}}
    assert 'Download APK' not in render(entries), 'Reject domains and non-download paths'
print('MASAREEF_EN_GENERATOR_PASS six checks')
