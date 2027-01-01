"""Verify frozen selections against locally retained GCS MD5 and SHA-256."""
import base64
import csv
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
RAW=HERE.parents[1]/'sources'/'raw'/'trajectory_followup'
groups=[('selection.csv','fetch_events.jsonl',('default','p')),
        ('silica_selection.csv','fetch_silica_events.jsonl',('silica',)),
        ('silica04_selection.csv','fetch_silica04_events.jsonl',('silica04',))]
total=0
for selection,events_name,arms in groups:
    with (HERE/selection).open(newline='',encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    events={}
    for line in (HERE/events_name).read_text(encoding='utf-8').splitlines():
        event=json.loads(line)
        if event['event'] in ('verified','verified_existing'):
            events[(event['id'],event['arm'])]=event
    expected=[(row['identifier'],arm) for row in rows for arm in arms]
    assert len(set(expected))==len(expected)
    for identifier,arm in expected:
        event=events[(identifier,arm)]
        path=RAW/(identifier+'_'+arm+'.json')
        sha=hashlib.sha256()
        md5=hashlib.md5()
        with path.open('rb') as f:
            for block in iter(lambda:f.read(1024*1024),b''):
                sha.update(block)
                md5.update(block)
        assert path.stat().st_size==event['size']
        assert sha.hexdigest()==event['sha256']
        if 'md5_base64' in event:
            assert base64.b64encode(md5.digest()).decode()==event['md5_base64']
        print(identifier,arm,'bytes',path.stat().st_size,'sha256',sha.hexdigest(),'MATCH')
    print('SELECTION',selection,'verified',len(expected))
    total+=len(expected)
print('Public input integrity PASS',total,'objects')
