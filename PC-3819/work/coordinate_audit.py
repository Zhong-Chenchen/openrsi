import csv,re,json,math
A=list(csv.DictReader(open('PC-3819/work/baseline/table_2112_118.csv')))
B=list(csv.DictReader(open('PC-3819/work/baseline/table_2512_113.csv')))
# parse sexagesimal RA/DEC into degrees
def coord(ra,dec):
 m=re.match(r'(\d+)h(\d+)m([0-9.]+)s',ra); n=re.match(r'([+-])(\d+)d(\d+)m([0-9.]+)s',dec)
 if not (m and n): return None
 r=15*(int(m.group(1))+int(m.group(2))/60+float(m.group(3))/3600); d=(1 if n.group(1)=='+' else -1)*(int(n.group(2))+int(n.group(3))/60+float(n.group(4))/3600); return r,d
def namecoord(s):
 # JHHMMSS.ss+DDMMSS.s, only the explicit J-coordinate part
 m=re.search(r'J(\d{2})(\d{2})(\d{2}(?:\.\d+)?)([+-])(\d{2})(\d{2})(\d{2}(?:\.\d+)?)',s)
 if not m:return None
 ra=15*(int(m.group(1))+int(m.group(2))/60+float(m.group(3))/3600); d=(1 if m.group(4)=='+' else -1)*(int(m.group(5))+int(m.group(6))/60+float(m.group(7))/3600);return ra,d
# pair alias rows from candidate list by names, then calculate coordinate separations
aliases=json.load(open('PC-3819/work/baseline/name_candidates.json'))
out=[]
for q in aliases:
 if any(c['name_exact'] for c in q['candidates']):continue
 a=next(x for x in A if x['source']==q['a']); c=q['candidates'][0]; b=next(x for x in B if x['source']==c['b']); ca=coord(a['ra'],a['dec']); cb=namecoord(b['source']); sep=None
 if ca and cb:
  dra=(ca[0]-cb[0])*math.cos(math.radians((ca[1]+cb[1])/2)); ddec=ca[1]-cb[1]; sep=math.sqrt(dra*dra+ddec*ddec)*3600
 out.append({'a':a['source'],'b':b['source'],'a_ra':a['ra'],'a_dec':a['dec'],'decoded_b':cb,'arcsec_sep':sep,'dz':c['dz'],'ref2112':a['ref']})
print(json.dumps({'n':len(out),'aliases':out},indent=2))
