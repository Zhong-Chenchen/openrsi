import csv,math,statistics,sys
rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'results/figS1_points.csv')))
for r in rows:r['kx']=float(r['kx']);r['log_spectrum']=float(r['log_spectrum']);r['Wi']=int(r['Wi'])
for panel in ['velocity','stretch']:
 print('PANEL',panel)
 for drop in [0.5,1.0,1.5]:
  vals=[]
  print('drop_decades',drop)
  for wi in sorted(set(r['Wi'] for r in rows)):
   q=sorted([r for r in rows if r['panel']==panel and r['Wi']==wi and 1<=r['kx']<=79],key=lambda x:x['kx'])
   base=statistics.median([r['log_spectrum'] for r in q if 1<=r['kx']<=5]);cut=None
   for r in q:
    if r['kx']>5 and r['log_spectrum']<base-drop:cut=r['kx'];break
   if cut:
    vals.append((wi,cut));print(wi,round(cut,3),round(1/cut,5))
  x=[math.log10(a) for a,b in vals];y=[math.log10(b) for a,b in vals];xm=sum(x)/len(x);ym=sum(y)/len(y);b=sum((u-xm)*(v-ym) for u,v in zip(x,y))/sum((u-xm)**2 for u in x);print('fit exponent',round(b,4))
