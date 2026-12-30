import sys
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import verify_news_deployment as deployment
from home_front_news import brief


class DeploymentTests(unittest.TestCase):
    def test_connection_failure_does_not_request_rebuild(self):
        with patch('urllib.request.urlopen', side_effect=TimeoutError()):
            with self.assertRaises(deployment.ProbeUnavailable):
                deployment.verify(1)

    def test_missing_file_needs_recovery(self):
        with patch('urllib.request.urlopen', side_effect=HTTPError('url', 404, '', {}, None)):
            with self.assertRaisesRegex(RuntimeError, 'missing'):
                deployment.verify(1)

    def test_stale_then_fresh(self):
        paths = deployment.FILES
        self.assertEqual(len(set(paths)), 18)
        replies = []
        for stale in (True, False):
            for path in paths:
                reply = MagicMock()
                response = reply.__enter__.return_value
                response.status = 200
                response.read.return_value = (b'old' if stale and path == 'en/cars/index.html'
                                              else (deployment.ROOT / path).read_bytes())
                replies.append(reply)
        with patch('urllib.request.urlopen', side_effect=replies) as request:
            deployment.verify(2, delay=0)
            self.assertEqual(request.call_count, 36)

    def test_product_word_boundaries(self):
        self.assertIn('Chrome', brief({'title_en': 'Chrome security update'}, 'security', True))


if __name__ == '__main__':
    unittest.main()
