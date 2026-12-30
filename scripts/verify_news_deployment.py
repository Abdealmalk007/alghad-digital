"""Verify actual public bytes after Pages rebuild; never triggers deployment."""
import argparse
import hashlib
import time
import os
from datetime import datetime, timezone
from http.client import HTTPException
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ('assets/news.json', 'assets/industry-news.json', 'assets/top5-news.json',
         'index.html', 'en/index.html', 'news/index.html', 'en/news/index.html', 'assets/site-search-index.js',
         'assets/news-data.js', 'assets/industry-news-data.js') + tuple(
             prefix + route + '/index.html' for prefix in ('', 'en/')
             for route in ('ai-news', 'tech-companies', 'cars', 'top-5'))


class ProbeUnavailable(OSError):
    # An unavailable endpoint is not evidence of a stale deployment.
    pass


def digest(data):
    # Git may check out CRLF on Windows; Pages serves LF from the same commit.
    return hashlib.sha256(data.replace(b'\r\n', b'\n')).hexdigest()


def verify(attempts=12, delay=10):
    expected = {p: digest((ROOT / p).read_bytes()) for p in FILES}
    failures = []
    for attempt in range(attempts):
        failures = []
        unavailable = []
        for path, expected_hash in expected.items():
            request = urllib.request.Request('https://alghad.digital/' + path + '?verify=' + expected_hash[:16],
                                             headers={'User-Agent': 'AlghadDeploymentCheck/1.0', 'Cache-Control': 'no-cache'})
            try:
                with urllib.request.urlopen(request, timeout=15) as response:
                    actual = digest(response.read(5_000_001))
                    if response.status != 200 or actual != expected_hash:
                        failures.append(path + ': public bytes do not match committed snapshot')
            except (OSError, HTTPException) as error:
                if getattr(error, 'code', None) == 404:
                    failures.append(path + ': missing')
                else:
                    unavailable.append(path)
                    break
        if unavailable:
            if attempt + 1 == attempts:
                raise ProbeUnavailable('Cannot confirm Pages response for ' + unavailable[0])
            time.sleep(delay)
            continue
        if not failures:
            summary = os.getenv("GITHUB_STEP_SUMMARY")
            if summary:
                with open(summary, "a", encoding="utf8") as out:
                    print("Pages verified at", datetime.now(timezone.utc).isoformat(),
                          "UTC ·", len(FILES), "files · news digest", expected["assets/news.json"], file=out)
            print('PUBLIC_NEWS_DEPLOYMENT_PASS' , len(FILES), 'LF-normalized SHA-256 matches')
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
