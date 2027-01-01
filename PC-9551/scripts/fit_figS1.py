import csv,math,statistics,sys
rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'results/figS1_points.csv')))
for r in rows:r['kx']=float(r['kx']);r['log_spectrum']=float(r['log_spectrum']);r['Wi']=int(r['Wi'])
def fit(q):
 x=[math.log10(r['kx']) for r in q];y=[r['log_spectrum'] for r in q];xm=sum(x)/len(x);ym=sum(y)/len(y);b=sum((a-xm)*(v-ym) for a,v in zip(x,y))/sum((a-xm)**2 for a in x);return b
for lo,hi in [(1,10),(1,20)]:
 print('window',lo,hi)
 for panel in ['velocity','stretch']:
  z=[]
  for wi in sorted(set(r['Wi'] for r in rows)):
   q=[r for r in rows if r['panel']==panel and r['Wi']==wi and lo<=r['kx']<=hi and ((panel=='velocity' and -10<=r['log_spectrum']<=-1) or (panel=='stretch' and -2<=r['log_spectrum']<=8))]
   if len(q)>4:z.append(fit(q));print(panel,wi,fit(q),len(q))
  print(panel,'range',min(z),max(z),'mean',statistics.mean(z))
