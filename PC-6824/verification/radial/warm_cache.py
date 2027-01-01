"""Best-effort readahead for the shared, read-only 264 MB source cache during the current runs."""
from pathlib import Path
from datetime import datetime, timezone
import mmap
import time

files = sorted(Path('local/oqmd').glob('*.npy'))
assert len(files)==7 and sum(p.stat().st_size for p in files)<280_000_000
maps = []
for p in files:
    with p.open('rb') as f:
        maps.append(mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ))

start = time.monotonic()
latest = [Path(p)/'report.json' for p in ('local/advance-r6/ref-80366-cuda','local/radial/seed42-80366',
                                        'local/duration/fit-42-80366','local/duration/fit-123-80366')]
while time.monotonic()-start<10800 and not all(f.exists() for f in latest):
    t = time.monotonic()
    samples = sum(sum(m[::4096]) for m in maps)
    print(datetime.now(timezone.utc).isoformat(), samples, round(time.monotonic()-t,3),flush=True)
    time.sleep(12)
print('closed')
