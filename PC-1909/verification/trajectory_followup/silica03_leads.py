"""Summarize exploratory SiO2_03 event lead times in returned frames."""
import ast
import statistics
from pathlib import Path

HERE=Path(__file__).resolve().parent
rows=[ast.literal_eval(line) for line in (HERE/'silica_explore_output.txt').read_text().splitlines()
      if line.startswith('{')]
for status in ('electronic_false','ionic_limit','clean'):
    group=[row for row in rows if row['status']==status and 'error' not in row]
    print('GROUP',status,'valid',len(group),'frames_min_median_max',
          min(r['frames'] for r in group),statistics.median(r['frames'] for r in group),max(r['frames'] for r in group))
    for event in ('first_force_event','first_contact'):
        found=[r for r in group if r[event] is not None]
        leads=[r['frames']-r[event] for r in found]
        print(event,'ever',len(found),'before_last',sum(v>=1 for v in leads),
              'lead_ge_5',sum(v>=5 for v in leads),'lead_ge_10',sum(v>=10 for v in leads),
              'leads',leads)
    both=[r for r in group if r['first_force_event'] is not None and r['first_contact'] is not None]
    print('both',len(both),'force_first',sum(r['first_force_event']<r['first_contact'] for r in both),
          'same_frame',sum(r['first_force_event']==r['first_contact'] for r in both),
          'contact_first',sum(r['first_force_event']>r['first_contact'] for r in both))
