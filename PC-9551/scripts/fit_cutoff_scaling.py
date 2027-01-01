import re,math,statistics,sys
rows=[]
section=None
for line in open(sys.argv[1] if len(sys.argv)>1 else 'results/proxy_cutoff.txt'):
 if line.startswith('SOURCE '):
  section=line.strip()
  continue
 if section != 'SOURCE s1':
  continue
 m=re.match(r'(velocity|stretch) ([0-9]+) .* k_drop1 ([0-9.]+)',line)
 if m: rows.append((m.group(1),int(m.group(2)),float(m.group(3))))
for p in ['velocity','stretch']:
 q=[x for x in rows if x[0]==p];x=[math.log10(w) for _,w,k in q];y=[math.log10(k) for _,w,k in q];xm=sum(x)/len(x);ym=sum(y)/len(y);b=sum((a-xm)*(v-ym) for a,v in zip(x,y))/sum((a-xm)**2 for a in x);print(p,'k_c ~ Wi^',b,'intercept',ym-b*xm,'n',len(q),'range',min(k for _,_,k in q),max(k for _,_,k in q))
 # Leave-one-out slopes to show robustness interval
 bs=[]
 for i in range(len(q)):
  z=q[:i]+q[i+1:];xx=[math.log10(w) for _,w,k in z];yy=[math.log10(k) for _,w,k in z];x0=sum(xx)/len(xx);y0=sum(yy)/len(yy);bs.append(sum((a-x0)*(v-y0) for a,v in zip(xx,yy))/sum((a-x0)**2 for a in xx))
 print('loo',min(bs),max(bs))
