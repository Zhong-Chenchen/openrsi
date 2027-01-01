"""Fetch the back of the same frozen queue while the original reader processes the front."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from acquire import RAW, HERE, inventory, work, retrieve, fetch, EVENTS

TEMP = RAW.parent / 'paired-prefetch'
LOG = HERE / 'prefetch.jsonl'


def ahead(job):
    row, arm = job
    stem = row['identifier'] + '_' + arm
    dest = RAW/(stem+'.json')
    if dest.exists() or dest.with_suffix('.partial').exists():
        return
    retrieve(job)
    file = TEMP/dest.name
    if not file.exists():
        return
    try:
        os.link(file, dest)
    except FileExistsError:
        assert fetch.checksum(file, 'sha256') == fetch.checksum(dest, 'sha256')


def run():
    TEMP.mkdir(exist_ok=True)
    fetch.DEST, fetch.EVENTS = TEMP, LOG
    jobs = list(work(inventory()))
    order = {(row['identifier'],arm):i for i,(row,arm) in enumerate(jobs)}
    fetch.emit(dict(event='start', workers=6, length=len(jobs)))
    with ThreadPoolExecutor(max_workers=6) as pool:
        for top in range(len(jobs),0,-36):
            pending = [order[x['id'],x['arm']] for x in map(json.loads,EVENTS.read_text().splitlines())
                       if x['event']=='head']
            if top-36 <= max(pending,default=-1)+30:
                break
            list(pool.map(ahead, reversed(jobs[top-36:top])))
    fetch.emit(dict(event='finished'))


if __name__ == '__main__':
    run()
