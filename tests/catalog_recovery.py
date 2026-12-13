"""Run with python tests/catalog_recovery.py. No writes to the working tree."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import shutil
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import refresh_catalog as refresh


class Recovery(unittest.TestCase):
    def test_section_and_rollback(self):
        with TemporaryDirectory(dir=ROOT.parent) as tmp:
            root = Path(tmp)
            assets = root / 'assets/software-hub'
            for folder in ['software', 'en/software', 'assets/software-hub', 'assets/tools']:
                shutil.copytree(ROOT / folder, root / folder)
            for file in ['assets/tools.json', 'scripts/build_en.py']:
                (root / file).parent.mkdir(exist_ok=True)
                shutil.copy2(ROOT / file, root / file)
            hub = refresh.hub
            with patch.object(refresh, 'ROOT', root), patch.object(hub, 'R', root), patch.object(hub, 'A', assets), patch.dict(hub.SECTIONS, {'qa-only': ('QA', 'QA')}):
                seed = assets / 'seed-verified.json'
                rows = hub.read(seed)
                sample = dict(rows[0], id='qa-tool', name='QA Tool', sections=['android', 'qa-only'], url='https://example.org/')
                def save(extra):
                    seed.write_text(json.dumps(rows + extra), encoding='utf8')
                def snapshot():
                    return {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file() and p != seed}
                before = snapshot()
                save([sample])
                replace = refresh.os.replace
                def fail(source, dest):
                    if dest == assets / 'catalog.json' and source.suffix != '.bak':
                        raise OSError('injected write failure')
                    replace(source, dest)
                with patch.object(refresh.os, 'replace', fail), self.assertRaisesRegex(OSError, 'injected'):
                    refresh.main()
                self.assertEqual(before, snapshot())
                refresh.main()
                for prefix in ('software', 'en/software'):
                    for section in ('', 'android', 'qa-only'):
                        markup = (root / prefix / section / 'index.html').read_text('utf8')
                        self.assertIn('id="app-qa-tool"', markup)
                        self.assertIn('/software/qa-only/', markup)
                self.assertIn('hub-en-qa-tool', (assets / 'search-data.js').read_text('utf8'))
                sitemap = (root / 'software/sitemap.xml').read_text('utf8')
                for lang in ('ar', 'en'):
                    url = hub.route('qa-only', lang)
                    self.assertEqual(sitemap.count(hub.DOMAIN + url), 1)
                    page = (root / url.strip('/') / 'index.html').read_text('utf8')
                    self.assertIn('v8-navigation', page)
                    self.assertIn('rel="canonical" href="' + hub.DOMAIN + url + '"', page)
                valid = snapshot()
                refresh.main()
                self.assertEqual(valid, snapshot())
                for invalid in ([sample, sample], [dict(sample, name='')]):
                    save(invalid)
                    with self.assertRaises(ValueError):
                        refresh.main()
                    self.assertEqual(valid, snapshot())


if __name__ == '__main__':
    unittest.main()
