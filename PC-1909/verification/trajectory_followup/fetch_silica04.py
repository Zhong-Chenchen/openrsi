"""Fetch frozen SiO2_04 validation objects with the checked GCS fetcher."""
import concurrent.futures
import csv
from pathlib import Path
import fetch

HERE=Path(__file__).resolve().parent
fetch.EVENTS=HERE/'fetch_silica04_events.jsonl'
fetch.DEST.mkdir(parents=True,exist_ok=True)
with (HERE/'silica04_selection.csv').open(newline='',encoding='utf-8') as f:
    rows=list(csv.DictReader(f))
fetch.emit({'event':'start','jobs':len(rows),'workers':2})
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    list(pool.map(lambda r:fetch.fetch_one(r['identifier'],'silica04',r['url']),rows))
fetch.emit({'event':'finished','jobs':len(rows)})
