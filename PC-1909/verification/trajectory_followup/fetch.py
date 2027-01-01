"""Fetch the frozen public trajectory sample, preserving partial downloads.

At most two requests are active. HEAD supplies length and GCS MD5. Partial
files are resumed only with a validated HTTP range response. Attempts and
hashes are appended to fetch_events.jsonl.
"""
import base64
import concurrent.futures
import csv
import datetime
import hashlib
import json
import threading
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEST = ROOT / 'sources' / 'raw' / 'trajectory_followup'
EVENTS = HERE / 'fetch_events.jsonl'
LOCK = threading.Lock()

def emit(event):
    event['utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    line = json.dumps(event, sort_keys=True)
    with LOCK:
        with EVENTS.open('a', encoding='utf-8') as out:
            out.write(line + '\n')
        print(line, flush=True)

def checksum(path, algorithm):
    digest = hashlib.new(algorithm)
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(block)
    return digest.digest()

def fetch_one(identifier, arm, url):
    final = DEST / (identifier + '_' + arm + '.json')
    partial = DEST / (identifier + '_' + arm + '.partial')
    item = {'id': identifier, 'arm': arm, 'url': url}
    try:
        request = urllib.request.Request(url, method='HEAD', headers={'Accept-Encoding': 'identity'})
        with urllib.request.urlopen(request, timeout=45) as response:
            size = int(response.headers.get('x-goog-stored-content-length') or response.headers['Content-Length'])
            hashes = response.headers.get_all('x-goog-hash', [])
            md5 = next((v.strip()[4:] for line in hashes for v in line.split(',')
                        if v.strip().startswith('md5=')), None)
            if md5 is None:
                raise ValueError('HEAD has no GCS MD5')
            emit({**item, 'event':'head', 'status':response.status, 'size':size,
                  'md5_base64':md5, 'generation':response.headers.get('x-goog-generation'),
                  'etag':response.headers.get('ETag')})
        if size == 0:
            emit({**item, 'event':'empty_object'})
            return
        if final.exists():
            if final.stat().st_size != size or base64.b64encode(checksum(final,'md5')).decode() != md5:
                raise ValueError('existing complete file does not match metadata')
            emit({**item, 'event':'verified_existing', 'size':size, 'sha256':checksum(final,'sha256').hex()})
            return
        for attempt in range(1,4):
            position = partial.stat().st_size if partial.exists() else 0
            if position > size:
                raise ValueError('partial file exceeds expected size')
            if position == size:
                break
            headers = {'Accept-Encoding':'identity'}
            if position:
                headers['Range'] = 'bytes=%d-' % position
            try:
                request = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(request, timeout=90) as response:
                    if position and (response.status != 206 or not response.headers.get('Content-Range','').startswith('bytes %d-' % position)):
                        raise ValueError('resume response does not start at requested byte')
                    with partial.open('ab') as out:
                        while True:
                            block = response.read(512 * 1024)
                            if not block:
                                break
                            out.write(block)
                    emit({**item, 'event':'download', 'attempt':attempt, 'status':response.status,
                          'start':position, 'size_now':partial.stat().st_size,
                          'content_range':response.headers.get('Content-Range')})
            except Exception as exc:
                emit({**item, 'event':'download_error', 'attempt':attempt, 'start':position,
                      'size_now':partial.stat().st_size if partial.exists() else 0,
                      'error':type(exc).__name__ + ': ' + str(exc)})
        if not partial.exists() or partial.stat().st_size != size:
            raise ValueError('incomplete after three attempts')
        actual_md5 = base64.b64encode(checksum(partial,'md5')).decode()
        if actual_md5 != md5:
            raise ValueError('GCS MD5 mismatch')
        sha = checksum(partial,'sha256').hex()
        partial.rename(final)
        emit({**item, 'event':'verified', 'size':size, 'md5_base64':actual_md5, 'sha256':sha})
    except Exception as exc:
        emit({**item, 'event':'failed', 'error':type(exc).__name__ + ': ' + str(exc)})

def main():
    DEST.mkdir(parents=True, exist_ok=True)
    with (HERE / 'selection.csv').open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    jobs = [(row['identifier'], arm, row[arm + '_url']) for row in rows for arm in ('default','p')]
    emit({'event':'start', 'jobs':len(jobs), 'workers':2})
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda args: fetch_one(*args), jobs))
    emit({'event':'finished', 'jobs':len(jobs)})

if __name__ == '__main__':
    main()
