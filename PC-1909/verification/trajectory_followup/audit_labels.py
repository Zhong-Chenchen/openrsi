"""Count overlapping summary message labels for the frozen SiO2 samples."""
import csv
from collections import Counter,defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
for batch in ('03','04'):
    source=ROOT/'sources'/'raw'/('SiO2_'+batch+'_summary.txt')
    rows={}
    for line in source.read_text(encoding='utf-8').splitlines():
        fields=line.split(', ',8)
        assert len(fields)==9 and fields[0] not in rows
        rows[fields[0]]=fields
    selection=HERE/('silica_selection.csv' if batch=='03' else 'silica04_selection.csv')
    with selection.open(newline='',encoding='utf-8') as f:
        samples=list(csv.DictReader(f))
    groups=defaultdict(Counter)
    for sample in samples:
        message=rows[sample['identifier']][1]
        counts=groups[sample['status']]
        counts['selected']+=1
        for label in ('XML is malformed','Float overflow','Electronic convergence reached: False',
                      'Electronic convergence reached: True','Ionic convergence reached: True',
                      'Ionic convergence reached: False'):
            counts[label]+=int(label in message)
        counts['empty_message']+=int(message=='')
    for status,counts in sorted(groups.items()):
        print(batch,status,dict(counts))
