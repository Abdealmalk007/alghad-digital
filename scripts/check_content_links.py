"""Preserve published routes and check recommended release URLs without downloading binaries."""
import argparse
import concurrent.futures
import subprocess
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit, unquote
from html.parser import HTMLParser
from pathlib import Path
from build_seo import read_javascript_data

ROOT = Path(__file__).resolve().parents[1]


def internal_links(root):
    class Links(HTMLParser):
        def __init__(self):
            super().__init__()
            self.links=[]
        def handle_starttag(self,tag,attrs):
            attrs=dict(attrs)
            if tag=='a' and attrs.get('href'):
                self.links.append(attrs['href'])
    failures=[]
    count=0
    for page in root.rglob('*.html'):
        if any(p.startswith('qa-') or p in ('node_modules','QA','.git') for p in page.relative_to(root).parts):
            continue
        parser=Links()
        parser.feed(page.read_text(encoding='utf8'))
        for href in parser.links:
            url=urlsplit(href)
            if (url.netloc and url.netloc!='alghad.digital') or url.scheme not in ('','http','https') or not url.path:
                continue
            path=unquote(url.path)
            target=(root/path.lstrip('/')) if path.startswith('/') else page.parent/path
            if target.is_dir():target=target/'index.html'
            count+=1
            if not target.is_file():failures.append(f'{page.relative_to(root)} -> {href}')
    if failures:
        raise ValueError('Broken internal destinations: '+'; '.join(failures))
    print('INTERNAL_LINKS_PASS',count)


def check_url(url):
    error = None
    for attempt in range(2):
        try:
            request = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'AlghadLinkCheck/1.0'})
            with urllib.request.urlopen(request, timeout=20) as response:
                if response.status not in (200, 206):
                    raise ValueError(f'HTTP {response.status}')
                return url, response.status, None
        except (OSError, ValueError) as failure:
            error = str(failure)
            if attempt == 0:
                time.sleep(1)
    return url, None, error


def preserved_routes(base):
    if not base or set(base) == {'0'}:
        base = 'origin/main'
    files = subprocess.check_output(['git','ls-tree','-r','--name-only',base],cwd=ROOT,text=True).splitlines()
    routes = [p for p in files if p.endswith('.html')]
    if not routes:
        raise ValueError('No baseline routes found')
    missing = [p for p in routes if not (ROOT/p).is_file()]
    if missing:
        raise ValueError('Removed published routes: '+', '.join(missing))
    print('ROUTE_PRESERVATION_PASS',len(routes))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--base',default='origin/main')
    parser.add_argument('--offline',action='store_true')
    args=parser.parse_args()
    preserved_routes(args.base)
    internal_links(ROOT)
    if args.offline:
        return
    downloads=read_javascript_data('assets/downloads.js','AL_GHAD_DOWNLOADS')
    urls=sorted({f['url'] for entry in downloads.values() for f in entry.get('files',[]) if f.get('recommended')})
    if not urls:
        raise ValueError('No essential downloads found')
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(check_url,urls))
    for url,status,error in results:
        print(status or 'FAILED',url,error or '')
    if any(error for _,_,error in results):
        raise SystemExit('Essential downloads failed live verification (including network/access errors)')
    print('ESSENTIAL_DOWNLOADS_PASS',len(urls))


if __name__=='__main__':
    main()
