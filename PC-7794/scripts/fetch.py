#!/usr/bin/env python3
"""Download specified public-domain Gutenberg e-books for the experiment."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json, urllib.request

BOOKS = {
    '158': ('Emma', 'train'),
    '2701': ('Moby Dick', 'train'),
    '76': ('Adventures of Huckleberry Finn', 'train'),
    '84': ('Frankenstein', 'train'),
    '1661': ('The Adventures of Sherlock Holmes', 'train'),
    '98': ('A Tale of Two Cities', 'fiction_test'),
    '174': ('The Picture of Dorian Gray', 'fiction_test'),
    '35': ('The Time Machine', 'fiction_test'),
    '11': ("Alice's Adventures in Wonderland", 'fiction_test'),
    '18': ('The Federalist Papers', 'nonfiction_test'),
    '4938': ('U.S. Presidential Inaugural Addresses', 'nonfiction_test'),
}
OUT = Path('data/raw'); OUT.mkdir(parents=True, exist_ok=True)
MANIFEST = Path('data/manifest.json')
PINNED = {x['id']: x for x in json.loads(MANIFEST.read_text())} if MANIFEST.exists() else {}

def fetch(item):
    book, (title, split) = item
    path = OUT / f'{book}.txt'
    url = f'https://www.gutenberg.org/files/{book}/{book}-0.txt'
    if not path.exists():
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'academic research reproduction'}), timeout=60) as r:
                data = r.read()
        except Exception as exc:
            print(f'primary failed {book}: {type(exc).__name__}: {exc}', flush=True)
            url = f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt'
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'academic research reproduction'}), timeout=60) as r:
                data = r.read()
        path.write_bytes(data)
    else:
        data = path.read_bytes()
    digest = sha256(data).hexdigest()
    if book in PINNED and digest != PINNED[book]['sha256']:
        raise RuntimeError(f'Pinned corpus bytes changed for e-book {book}; expected {PINNED[book]["sha256"]}, got {digest}')
    result = {'id': book, 'title': title, 'split': split, 'url': PINNED.get(book, {}).get('url', url),
              'bytes': len(data), 'sha256': digest}
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return result

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        metadata = list(pool.map(fetch, BOOKS.items()))
    if not PINNED:
        MANIFEST.write_text(json.dumps(metadata, indent=2, ensure_ascii=False)+'\n')
