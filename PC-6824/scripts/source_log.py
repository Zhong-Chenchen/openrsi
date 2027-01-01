"""Record public URLs and digests. Do not publish retrieved material."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

print('local_name\thttp\tretrieval_utc\tbytes\tsha256\turl')
for row in Path('local/requests.tsv').read_text().splitlines():
    name, status, url = row.split('\t')
    path = Path('local/web') / name
    if not path.exists():
        assert status == '000'
        print(name, status, '-', '-', '-', url, sep='\t')
        continue
    stat = path.stat()
    time = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(timespec='seconds')
    digest = sha256()
    with path.open('rb') as src:
        for chunk in iter(lambda: src.read(1048576), b''):
            digest.update(chunk)
    print(name, status, time, stat.st_size, digest.hexdigest(), url, sep='\t')
