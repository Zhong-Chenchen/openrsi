import csv,re,json,sys
A=list(csv.DictReader(open('PC-3819/work/baseline/table_2112_118.csv')));B=list(csv.DictReader(open('PC-3819/work/baseline/table_2512_113.csv')))
def compact(s): return re.sub(r'[^A-Z0-9]','',s.upper())
def coordkey(s):
 s=compact(s); s=s.replace('SDSS','')
 # retain leading coordinate tokens from J names; punctuation already removed
 m=re.search(r'J?(\d{5,6})',s)
 return m.group(1) if m else None
out=[]
for a in A:
 na=compact(a['source']); ka=coordkey(a['source']); cand=[]
 for b in B:
  nb=compact(b['source']); kb=coordkey(b['source'])
  # exact compact or coordinate-prefix match (>=5 digits); do not call this accepted
  if na==nb or (ka and kb and (ka[:6]==kb[:6] or ka[:5]==kb[:5])):
   cand.append({'b':b['source'],'zb':float(b['z']),'dz':float(b['z'])-float(a['z']),'name_exact':na==nb,'coord_prefix':ka and kb})
 if cand: out.append({'a':a['source'],'za':float(a['z']),'ref':a['ref'],'candidates':cand})
print(json.dumps(out,indent=2))
