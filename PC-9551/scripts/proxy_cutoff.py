import csv,math,statistics,sys
base=sys.argv[1] if len(sys.argv)>1 else 'results/figS1_points.csv'
for fn,kind in [(base,'s1')]:
 rows=list(csv.DictReader(open(fn)))
 for r in rows:
  r['kx']=float(r['kx']); r['spectrum']=float(r['log_spectrum']) if 'log_spectrum' in r else float(r['spectrum']); r['Wi']=int(r['Wi'])
 print('SOURCE',kind)
 for panel in ['velocity','stretch']:
  for wi in sorted(set(r['Wi'] for r in rows)):
   q=sorted([r for r in rows if r['panel']==panel and r['Wi']==wi and 1<=r['kx']<=79],key=lambda r:r['kx'])
   if len(q)<10:continue
   base=statistics.median([r['spectrum'] for r in q if 1<=r['kx']<=5])
   cut=None
   for r in q:
    if r['kx']>5 and r['spectrum']<base-1:
     cut=r['kx'];break
   print(panel,wi,'baseline',round(base,3),'k_drop1',round(cut,3) if cut else 'none','ell',round(1/cut,5) if cut else 'none')
