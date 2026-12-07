import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from check_news_boundary import validate
import verify_news_deployment as deploy
from check_content_links import internal_links


class Guards(unittest.TestCase):
    def test_astool_checksum_survives_both_generators(self):
        from build_seo import astool_download_options, read_javascript_data
        entry=read_javascript_data('assets/downloads.js','AL_GHAD_DOWNLOADS')['astool']
        for english in (False,True):
            self.assertIn(entry['portable_checksum'],astool_download_options(entry,english))
            self.assertNotIn('javascript:',astool_download_options(dict(entry,portable_checksum='javascript:bad'),english))

    def test_masareef_download_is_in_shared_manifest(self):
        from build_seo import read_javascript_data
        entry=read_javascript_data('assets/downloads.js','AL_GHAD_DOWNLOADS')['masareef']
        self.assertEqual(entry['files'][0]['url'],
            'https://github.com/Abdealmalk007/MasareefPlus/releases/download/v2.0.1/MasareefPlus.apk')
        self.assertTrue(entry['files'][0]['recommended'])

    def test_valid_and_broken_internal_links(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            page=root/'index.html'
            page.write_text('<a href="/index.html">Home</a>',encoding='utf8')
            internal_links(root)
            page.write_text('<a href="/missing/">Broken</a>',encoding='utf8')
            with self.assertRaises(ValueError):internal_links(root)

    def test_boundary_accepts_news_rejects_catalog_and_new_files(self):
        validate(['assets/news.json','en/news/index.html'])
        for name in ('assets/products.js','software/index.html','unexpected-new.html'):
            with self.assertRaises(ValueError):
                validate(['assets/news.json',name])

    def test_public_success_requires_matching_bytes(self):
        class Response:
            status=200
            def __init__(self,body):self.body=body
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,*args):return self.body
        def fetch(request,**kwargs):
            path=request.full_url.split('alghad.digital/',1)[1].split('?',1)[0]
            return Response((deploy.ROOT/path).read_bytes())
        with patch('urllib.request.urlopen',side_effect=fetch):
            deploy.verify(attempts=1)
        with patch('urllib.request.urlopen',return_value=Response(b'stale successful HTTP 200')):
            with self.assertRaises(RuntimeError):deploy.verify(attempts=1)


if __name__=='__main__':unittest.main()
