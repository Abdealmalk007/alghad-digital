"""Fail closed on tracked OR untracked writes outside the daily news boundary."""
import subprocess

ALLOWED = {
    'assets/news.json', 'assets/news-data.js', 'assets/industry-news.json',
    'assets/industry-news-data.js', 'assets/top5-news.json',
    'assets/translation-cache.json', 'assets/top5-translation-cache.json',
    'assets/site-search-index.js',
}
ALLOWED.update(prefix + route + 'index.html' for prefix in ('', 'en/')
               for route in ('', 'news/', 'top-5/', 'ai-news/', 'tech-companies/', 'cars/'))


def validate(paths):
    unexpected = set(paths) - ALLOWED
    if unexpected:
        raise ValueError('News modified files outside allowlist: ' + ', '.join(sorted(unexpected)))


def main():
    paths = []
    for args in (['diff', '--name-only', '-z', 'HEAD'], ['ls-files', '--others', '--exclude-standard', '-z']):
        paths.extend(p for p in subprocess.check_output(['git', *args]).decode('utf8').split('\0') if p)
    validate(paths)
    print('NEWS_WRITE_BOUNDARY_PASS', len(paths), 'paths')


if __name__ == '__main__':
    main()
