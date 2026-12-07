"""Verify actual public bytes after Pages rebuild; never triggers deployment."""
import argparse
import hashlib
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ('assets/news.json', 'assets/industry-news.json', 'assets/top5-news.json',
         'index.html', 'en/index.html', 'news/index.html', 'en/news/index.html')


def digest(data):
    # Git may check out CRLF on Windows; Pages serves LF from the same commit.
    return hashlib.sha256(data.replace(b'\r\n', b'\n')).hexdigest()


def verify(attempts=12, delay=10):
    expected = {p: digest((ROOT / p).read_bytes()) for p in FILES}
    failures = []
    for attempt in range(attempts):
        failures = []
        for path, expected_hash in expected.items():
            request = urllib.request.Request('https://alghad.digital/' + path + '?verify=' + expected_hash[:16],
                                             headers={'User-Agent': 'AlghadDeploymentCheck/1.0', 'Cache-Control': 'no-cache'})
            try:
                with urllib.request.urlopen(request, timeout=15) as response:
                    actual = digest(response.read(5_000_001))
                    if response.status != 200 or actual != expected_hash:
                        failures.append(path + ': public bytes do not match committed snapshot')
            except OSError as error:
                failures.append(path + ': ' + str(error))
        if not failures:
            print('PUBLIC_NEWS_DEPLOYMENT_PASS', len(FILES), 'LF-normalized SHA-256 matches')
            return
        if attempt + 1 < attempts:
            time.sleep(delay)
    raise RuntimeError('; '.join(failures))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--attempts', type=int, default=12)
    args = parser.parse_args()
    if args.attempts < 1:
        parser.error('--attempts must be positive')
    verify(args.attempts)
