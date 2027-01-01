"""Freeze a deterministic, status-stratified sample before reading trajectories."""
import csv
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'verification' / 'li15_budget'))
from baseline import classify, read_arm

SEED = 'PC1909-trajectory-20270101'

def main():
    default, potim = read_arm('default'), read_arm('p')
    groups = {('ionic_limit','clean'): [], ('clean','clean'): [],
              ('ionic_limit','ionic_limit'): [], ('clean','ionic_limit'): []}
    for identifier, p_row in potim.items():
        if identifier not in default:
            continue
        transition = classify(default[identifier]), classify(p_row)
        if transition in groups:
            digest = hashlib.sha256((SEED + '|' + identifier).encode()).hexdigest()
            groups[transition].append((digest, identifier))
    expected = {('ionic_limit','clean'): 94, ('clean','clean'): 671,
                ('ionic_limit','ionic_limit'): 4, ('clean','ionic_limit'): 1}
    for group, values in groups.items():
        values.sort()
        assert len(values) == expected[group], (group, len(values))
    print('seed', SEED)
    for group, values in groups.items():
        print('population', group, len(values))
    output = Path(__file__).with_name('selection.csv')
    with output.open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(('transition','split','rank','identifier','digest','default_url','p_url'))
        for group, limit in ((('ionic_limit','clean'),12), (('clean','clean'),6),
                             (('ionic_limit','ionic_limit'),4), (('clean','ionic_limit'),1)):
            for rank, (digest, identifier) in enumerate(groups[group][:limit],1):
                split = ('discovery' if rank % 2 else 'holdout') if limit in (12,6) else 'negative_control'
                suffix=identifier.removeprefix('Li15Si4_02_')
                base='https://storage.googleapis.com/gresearch/crystal-relaxations/'
                default_url=base+'Li15Si4_02/data/02_'+suffix+'.json'
                p_url=base+'Li15Si4_02_p/data/02_'+suffix+'.json'
                writer.writerow((group[0]+'->'+group[1],split,rank,identifier,digest,default_url,p_url))
    print('selected_pairs', sum((12,6,4,1)))
    print('selection_sha256', hashlib.sha256(output.read_bytes()).hexdigest())

if __name__ == '__main__':
    main()
