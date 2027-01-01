import csv,math,sys
rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'results/figS2_points.csv')))
for r in rows:r['kx']=float(r['kx']);r['log_spectrum']=float(r['log_spectrum'])
def fit(q):
 x=[math.log10(r['kx']) for r in q];y=[r['log_spectrum'] for r in q];xm=sum(x)/len(x);ym=sum(y)/len(y);return sum((a-xm)*(v-ym) for a,v in zip(x,y))/sum((a-xm)**2 for a in x)
for panel in ['velocity','stretch']:
 for kind in ['ensemble','instantaneous_1','instantaneous_2']:
  q=[r for r in rows if r['panel']==panel and r['kind']==kind and 1<=r['kx']<=10]
  if len(q)>4:print(panel,kind,'slope[1,10]=',fit(q),'n',len(q),'kx',q[0]['kx'],q[-1]['kx'])
