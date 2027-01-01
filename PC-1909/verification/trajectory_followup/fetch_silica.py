"""Download the frozen SiO2 sample using the same checked public fetcher."""
import concurrent.futures
import csv
from pathlib import Path
import fetch

HERE=Path(__file__).resolve().parent
fetch.EVENTS=HERE/'fetch_silica_events.jsonl'
fetch.DEST.mkdir(parents=True,exist_ok=True)
with (HERE/'silica_selection.csv').open(newline='',encoding='utf-8') as f:
    rows=list(csv.DictReader(f))
fetch.emit({'event':'start','jobs':len(rows),'workers':2})
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    list(pool.map(lambda r:fetch.fetch_one(r['identifier'],'silica',r['url']),rows))
fetch.emit({'event':'finished','jobs':len(rows)})
